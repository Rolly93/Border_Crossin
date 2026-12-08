import os
<<<<<<< HEAD
=======
from datetime import datetime
>>>>>>> feature/migrate-types-to-fastapi

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text

from config import environment
from database import engine
from deps.auth import CurrentUser, get_current_user, require_admin
<<<<<<< HEAD
from deps.service import AppErrorSvc, SystemConfigService
from utility.app_error_service import AppErrorOut
=======
from deps.service import AppErrorSvc, DBSession, SystemConfigService
from service import service_status, update_service
from utility.app_error_service import AppErrorOut
from utility.field_crypto import server_public_key
>>>>>>> feature/migrate-types-to-fastapi

# Health check router (no auth required)
health_router = APIRouter(tags=["health"])

# System config router (requires auth)
router = APIRouter(
    prefix="/system", tags=["system"], dependencies=[Depends(get_current_user)]
)


@health_router.get("/health")
def health_check():
    """Health check endpoint for load balancers and Docker healthchecks."""
    db_status = "disconnected"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        pass

    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "database": db_status,
        "environment": environment.current(),
        "version": os.getenv("APP_VERSION", "dev"),
    }


<<<<<<< HEAD
=======
@health_router.get("/system/public-key")
def get_public_key() -> dict[str, str]:
    """Llave pública con la que el navegador cifra los datos sensibles que envía."""
    return {"key": server_public_key()}


@router.get("/service-status")
def service_status_view(db: DBSession, current_user: CurrentUser, refresh: bool = False):
    """Licencia de correo/WhatsApp para el aviso de la aplicación. refresh: solo administradores."""
    return service_status.current(db, refresh=refresh and getattr(current_user, "is_admin", False))


class UpdateSchedule(BaseModel):
    # Sin fecha = ahora. Con fecha: ISO con zona horaria (la del navegador).
    at: datetime | None = None


@router.get("/updates")
def updates_view(current_user: CurrentUser):
    """Versión nueva (solo administradores), actualización programada y último resultado."""
    return update_service.view(is_admin=bool(getattr(current_user, "is_admin", False)))


@router.post("/updates/schedule", dependencies=[Depends(require_admin)])
def updates_schedule(data: UpdateSchedule, current_user: CurrentUser):
    who = getattr(current_user, "email", None) or str(current_user.sub)
    return update_service.schedule(data.at, requested_by=who)


@router.delete("/updates/schedule", dependencies=[Depends(require_admin)])
def updates_cancel():
    return update_service.cancel()


>>>>>>> feature/migrate-types-to-fastapi
class ScacRequest(BaseModel):
    scac: str = Field(min_length=2, max_length=4)

    @field_validator("scac")
    @classmethod
    def normalize(cls, value: str) -> str:
        value = value.strip().upper()
        if not value.isalpha():
            raise ValueError("El SCAC solo puede contener letras")
        return value


@router.get(
    "/errors",
    response_model=list[AppErrorOut],
    dependencies=[Depends(require_admin)],
)
def list_server_errors(
    service: AppErrorSvc, limit: int = Query(default=50, ge=1, le=500)
) -> list[AppErrorOut]:
    """Últimos errores del servidor registrados (los que se alertan a soporte)."""
    return service.list_latest(limit)


@router.get("/config")
def get_config(
    service: SystemConfigService,
    current_user: CurrentUser,
):

    return {"scac": service.get_scac()}


@router.put("/config")
def set_config(
    data: ScacRequest,
    service: SystemConfigService,
    current_user: CurrentUser,
):
    return {"scac": service.set_scac(data.scac)}
