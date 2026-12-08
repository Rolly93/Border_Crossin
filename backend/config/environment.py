"""En qué ambiente corre el sistema (ENVIRONMENT) y qué se permite en cada uno.

development  tu equipo, sin restricciones (valor por defecto).
testing      solo simuladores: nunca llama a AWS real ni al SFTP real de un cliente.
production   no arranca con llaves débiles, SQLite, CORS abierto o simuladores.

XB_DESKTOP=1 (XBorder Desktop, un solo .exe) permite SQLite en producción; lo demás se exige igual.
"""

import base64
import binascii
import os
from urllib.parse import urlsplit

DEVELOPMENT, TESTING, PRODUCTION = "development", "testing", "production"

LAMBDA_SIMULATORS = {"fake-lambda"}
SFTP_SIMULATORS = {"sftp"}
MIN_JWT_LENGTH = 32
# Llaves de docker-compose.yml / docker-compose.e2e.yml: son públicas en el repositorio.
_TEST_JWT_KEYS = {"only-for-the-testing-environment-not-a-secret"}


def _env(name: str) -> str:
    return (os.getenv(name) or "").strip().strip('"').strip("'")


def current() -> str:
    return _env("ENVIRONMENT").lower() or DEVELOPMENT


def is_production() -> bool:
    return current() == PRODUCTION


def is_desktop() -> bool:
    """XBorder Desktop: el .exe sirve la aplicación y la API en la red local, con SQLite."""
    return _env("XB_DESKTOP") == "1"


def cors_origins() -> list[str]:
    """Sin configurar: abierto, salvo en producción (el frontend usa el mismo origen)."""
    raw = os.getenv("CORS_ORIGINS")
    if raw is None:
        return [] if is_production() else ["*"]
    return [o.strip() for o in raw.split(",") if o.strip()]


def sftp_host_error(host: str) -> str | None:
    """Motivo por el que este ambiente no puede usar ese servidor SFTP, o None."""
    simulator = host.strip().lower() in SFTP_SIMULATORS
    if current() == TESTING and not simulator:
        return "Ambiente de pruebas: solo se permite el simulador SFTP (servidor 'sftp')"
    if is_production() and simulator:
        return "Producción: el servidor 'sftp' es el simulador de pruebas"
    return None


def _valid_fernet(key: str) -> bool:
    try:
        raw = base64.urlsafe_b64decode(key.encode())
    except (binascii.Error, ValueError):
        return False
    # Un solo byte repetido es una llave de relleno (la de pruebas).
    return len(raw) == 32 and len(set(raw)) > 1


def _uses_sqlite() -> bool:
    if url := _env("DATABASE_URL"):
        return url.lower().startswith("sqlite")
    backend = _env("DB_BACKEND").lower()
    return backend == "sqlite" or (not backend and not _env("DB_HOST"))


def problems() -> list[str]:
    """Configuración que no se permite en el ambiente actual. Nunca incluye valores."""
    env = current()
    if env not in (DEVELOPMENT, TESTING, PRODUCTION):
        return [f"ENVIRONMENT debe ser {DEVELOPMENT}, {TESTING} o {PRODUCTION}"]
    if env == DEVELOPMENT:
        return []

    found: list[str] = []
    endpoint = urlsplit(_env("ENDPOINT_AWS"))
    host = (endpoint.hostname or "").lower()

    if env == TESTING:
        if _env("ENDPOINT_AWS") and host not in LAMBDA_SIMULATORS:
            found.append("ENDPOINT_AWS: en pruebas solo se permite el simulador (fake-lambda)")
        return found

    jwt_key = _env("JWT_SECRET_KEY")
    if len(jwt_key) < MIN_JWT_LENGTH or jwt_key in _TEST_JWT_KEYS:
        found.append(f"JWT_SECRET_KEY: falta, es de pruebas o tiene menos de {MIN_JWT_LENGTH} caracteres")
    if not _valid_fernet(_env("FERNET_KEY")):
        found.append("FERNET_KEY: falta, no es válida o es de pruebas")
    if _uses_sqlite() and not is_desktop():
        found.append("Base de datos: SQLite no se permite en producción")
    if "*" in cors_origins():
        found.append("CORS_ORIGINS: '*' no se permite en producción")
    if _env("ENDPOINT_AWS"):
        if endpoint.scheme != "https" or not host or host in LAMBDA_SIMULATORS:
            found.append("ENDPOINT_AWS: debe ser una URL https:// real (o vacía si no se contrató)")
    if bool(_env("ENDPOINT_AWS")) != bool(_env("APIKEY_AWS")):
        found.append("ENDPOINT_AWS y APIKEY_AWS: configura los dos o ninguno")
    return found


def check() -> None:
    """Detiene el arranque si la configuración no corresponde al ambiente."""
    if found := problems():
        lines = "\n".join(f"  - {p}" for p in found)
        raise SystemExit(f"No se puede iniciar (ENVIRONMENT={current()}):\n{lines}")
