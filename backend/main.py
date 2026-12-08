import asyncio
import os
import time
from contextlib import asynccontextmanager
from urllib.parse import quote

from fastapi import Depends, FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from config import environment

# Antes de tocar la base de datos: no arranca si la configuración no es del ambiente.
environment.check()

from database import engine  # noqa: E402
from model.db_model import Base
from routes.client_route import router as client_router
from routes.employee_route import router as employee_router
from routes.notification_router import router as notifications_router
from routes.sftp_route import router as sftp_router
from routes.shipment import router as shipment_router
from routes.system_route import health_router
from routes.system_route import router as system_router
from routes.unit_route import router as unit_router
from routes.user import router as user_router
from service import alerting
from service.logging_config import get_logger, setup_logging
from service.sftp_dispatcher import find_pending_to_resume, process_sends
from utility.db_errors import duplicate_message
from utility.field_crypto import use_client_key
from utility.schema_upgrade import (
    encrypt_personal_data,
    upgrade_sftp_schema,
    upgrade_shipment_schema,
    upgrade_unit_schema,
)

# Configure structured logging early
log_level = os.getenv("LOG_LEVEL", "INFO")
json_logs = os.getenv("JSON_LOGS", "true").lower() == "true"
setup_logging(log_level=log_level, json_logs=json_logs)
logger = get_logger(__name__)

Base.metadata.create_all(bind=engine)
upgrade_unit_schema(engine)
upgrade_shipment_schema(engine)
# Antes que SFTP: con una FERNET_KEY equivocada se detiene aquí, sin cambiar nada.
encrypt_personal_data(engine)
upgrade_sftp_schema(engine)

# Rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["1000/minute"])

FRONTEND_URL = os.getenv("FRONTEND_URL", "").strip().strip("\"'").rstrip("/")
# XBorder Desktop: el mismo servidor entrega la aplicación (Frontend/dist) y la API.
FRONTEND_DIST = os.path.realpath(os.getenv("FRONTEND_DIST", "").strip()) if os.getenv("FRONTEND_DIST", "").strip() else ""

_background_tasks: set[asyncio.Task] = set()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Envíos SFTP que quedaron pendientes por un reinicio: se reanudan.
    if pending := find_pending_to_resume():
        logger.info("sftp_resume_pending", count=len(pending))
        task = asyncio.create_task(process_sends(pending))
        _background_tasks.add(task)
        task.add_done_callback(_background_tasks.discard)
    yield


# La documentación de la API no se publica en producción.
_docs = {"docs_url": None, "redoc_url": None, "openapi_url": None} if environment.is_production() else {}
app = FastAPI(lifespan=lifespan, dependencies=[Depends(use_client_key)], **_docs)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Log startup
logger.info("application_starting", environment=environment.current())


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    client_ip = request.client.host if request.client else "unknown"

    logger.info(
        "request_started",
        method=request.method,
        path=request.url.path,
        client_ip=client_ip,
        user_agent=request.headers.get("user-agent", ""),
    )

    try:
        response = await call_next(request)
        process_time = time.time() - start_time

        logger.info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            process_time_ms=round(process_time * 1000, 2),
            client_ip=client_ip,
        )
        return response
    except Exception as e:
        process_time = time.time() - start_time
        # Dato repetido: error del usuario. No se registra ni se alerta a soporte.
        if request.method != "GET" and (message := duplicate_message(e)):
            logger.info(
                "duplicate_rejected", method=request.method, path=request.url.path
            )
            return JSONResponse(status_code=409, content={"detail": message})
        logger.error(
            "request_failed",
            method=request.method,
            path=request.url.path,
            error=str(e),
            process_time_ms=round(process_time * 1000, 2),
            client_ip=client_ip,
        )
        # Error no controlado = bug del servidor: se registra, se alerta a soporte y el
        # usuario recibe un código. Se responde aquí (dentro de CORS) para que el
        # navegador pueda leer el mensaje.
        title, detail, location = alerting.describe_exception(e)
        error_id = alerting.report(
            "unhandled",
            title,
            detail,
            location,
            alerting.RequestContext(path=request.url.path, method=request.method),
        )
        code = f" Código: {error_id}" if error_id else ""
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error interno del servidor. Ya se notificó a soporte.{code}"},
        )


@app.exception_handler(RequestValidationError)
async def hide_rejected_values(_: Request, exc: RequestValidationError):
    # Sin "input": devolvería contraseñas y datos ya descifrados.
    detail = [
        {"type": e["type"], "loc": e["loc"], "msg": e["msg"].removeprefix("Value error, ")}
        for e in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


def _frontend_file(path: str) -> str | None:
    """Archivo de Frontend/dist para esa ruta, sin salir de la carpeta."""
    candidate = os.path.realpath(os.path.join(FRONTEND_DIST, path.lstrip("/")))
    if candidate.startswith(FRONTEND_DIST + os.sep) and os.path.isfile(candidate):
        return candidate
    return None


@app.exception_handler(StarletteHTTPException)
async def report_server_http_errors(request: Request, exc: StarletteHTTPException):
    # XBorder Desktop: lo que no es de la API es de la aplicación (archivo o index.html).
    if (
        exc.status_code == 404
        and FRONTEND_DIST
        and request.method in ("GET", "HEAD")
        and "endpoint" not in request.scope
    ):
        if file := _frontend_file(request.url.path):
            return FileResponse(file)
        if "text/html" in request.headers.get("accept", ""):
            return FileResponse(os.path.join(FRONTEND_DIST, "index.html"), headers={"Cache-Control": "no-cache"})
    # Página del frontend abierta en la dirección del backend: se manda al frontend.
    # Siempre a FRONTEND_URL (fija); las llamadas de la API reciben su 404 normal.
    if (
        exc.status_code == 404
        and FRONTEND_URL
        and request.method == "GET"
        and "endpoint" not in request.scope
        and "text/html" in request.headers.get("accept", "")
    ):
        query = f"?{request.url.query}" if request.url.query else ""
        path = quote("/" + request.url.path.lstrip("/"))
        return RedirectResponse(f"{FRONTEND_URL}{path}{query}", status_code=302)
    # Solo errores del servidor (>= 500); los 4xx son del usuario y no se alertan.
    if exc.status_code >= 500:
        alerting.report(
            "http_5xx",
            f"HTTP {exc.status_code}: {str(exc.detail)[:200]}",
            location=f"{request.method} {request.url.path}",
            ctx=alerting.RequestContext(path=request.url.path, method=request.method),
        )
    return await http_exception_handler(request, exc)


# CORS configuration - configurable via env for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=environment.cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["Content-Type", "Authorization", "X-Client-Key"],
)

app.include_router(user_router)
app.include_router(health_router)
app.include_router(shipment_router)
app.include_router(notifications_router)
app.include_router(client_router)
app.include_router(employee_router)
app.include_router(sftp_router)
app.include_router(system_router)
app.include_router(unit_router)

if FRONTEND_DIST:
    # Los archivos con hash no cambian nunca: el navegador los guarda.
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
