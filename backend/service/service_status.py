"""Estado de la licencia de servicios de AWS (correo y WhatsApp) de esta instalación.

No es un error del servidor: si la licencia venció, se suspendió, la llave no es válida o se
acabó el límite de correos del mes, se avisa a los usuarios en la aplicación y no se alerta a
soporte (la alerta saldría por la misma Lambda, que la rechaza).

El estado se guarda en `service_status` (una fila): lo marca un envío rechazado y lo
actualiza la consulta {"action": "status"} a la Lambda, como máximo cada CHECK_EVERY.
"""

import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from database import SessionLocal
from integrations.aws_lambda_client import ServiceBlocked
from integrations.deps.aws_dep import get_lambda_client
from repository.service_status_repository import ServiceStatusRepository

logger = logging.getLogger(__name__)

CHECK_EVERY = timedelta(minutes=15)
EXPIRING_DAYS = 7
STATUS_TIMEOUT = 5.0

_TEXTS = {
    "expired": (
        "Licencia vencida",
        "Los correos a tus clientes no se están enviando porque la licencia venció{since}. "
        "Contacta a tu proveedor para renovarla. Embarques, XML y lo demás siguen funcionando.",
    ),
    "suspended": (
        "Servicio suspendido",
        "Los correos a tus clientes no se están enviando porque el servicio está suspendido. "
        "Contacta a tu proveedor. Embarques, XML y lo demás siguen funcionando.",
    ),
    "invalid_key": (
        "Llave de servicio no válida",
        "Los correos a tus clientes no se están enviando: la llave de este servidor no es "
        "válida (pudo haberse cambiado). Pide la nueva a tu proveedor; el administrador del "
        "servidor la cambia con configure-aws.ps1.",
    ),
    "email_quota": (
        "Límite mensual de correos alcanzado",
        "No se enviarán más correos a tus clientes hasta el día 1 del próximo mes, o hasta "
        "que tu proveedor amplíe el límite.",
    ),
    "not_contracted": (
        "Correo no contratado",
        "Tu licencia no incluye el envío de correos a clientes. Contacta a tu proveedor si lo necesitas.",
    ),
}
BLOCKING = set(_TEXTS)


def _now() -> datetime:
    return datetime.now()


def record_blocked(code: str) -> None:
    """Un envío fue rechazado por la licencia. Nunca lanza."""
    if code not in BLOCKING:
        return
    db = SessionLocal()
    try:
        repo = ServiceStatusRepository(db)
        row = repo.get()
        repo.save(row, code=code, expiration=row.expiration_date if row else None, checked_at=_now())
        logger.warning("Servicio de AWS bloqueado: %s", code)
    except Exception:
        logger.exception("No se pudo guardar el estado del servicio de AWS")
    finally:
        db.close()


def _code_from_status(status: dict) -> str | None:
    if "email" not in status.get("services", []):
        return "not_contracted"
    sent, limit = status.get("emails_sent"), status.get("max_emails")
    this_month = datetime.now(UTC).strftime("%Y-%m")
    if (
        isinstance(sent, int)
        and isinstance(limit, int)
        and status.get("cycle_month") == this_month
        and sent >= limit
    ):
        return "email_quota"
    return None


def _refresh(repo: ServiceStatusRepository) -> None:
    client = get_lambda_client(timeout=STATUS_TIMEOUT)
    row = repo.get()
    expiration = row.expiration_date if row else None
    code = row.code if row else None
    try:
        status = client.get_status()
        code = _code_from_status(status)
        if isinstance(status.get("expiration_date"), int):
            expiration = datetime.fromtimestamp(status["expiration_date"])
    except ServiceBlocked as blocked:
        code = blocked.code
    except Exception:
        # Sin respuesta: se conserva lo último conocido y se reintenta en CHECK_EVERY.
        logger.warning("No se pudo consultar el estado del servicio de AWS")
    repo.save(row, code=code, expiration=expiration, checked_at=_now())


def current(db: Session, refresh: bool = False) -> dict:
    """Lo que se muestra a los usuarios. severity: ok | warning | error."""
    if get_lambda_client() is None:
        return {"state": "not_configured", "severity": "ok"}

    repo = ServiceStatusRepository(db)
    row = repo.get()
    if refresh or row is None or row.checked_at is None or row.checked_at < _now() - CHECK_EVERY:
        _refresh(repo)
        row = repo.get()

    expiration = row.expiration_date if row else None
    days_left = (expiration.date() - _now().date()).days if expiration else None
    result = {
        "state": "ok",
        "severity": "ok",
        "expirationDate": expiration.date().isoformat() if expiration else None,
        "daysLeft": days_left,
    }
    if row and row.code in BLOCKING:
        title, message = _TEXTS[row.code]
        # Con la licencia rechazada la fecha guardada puede ser vieja: solo se muestra si ya pasó.
        past = expiration if expiration and expiration <= _now() else None
        since = f" el {past:%d/%m/%Y}" if row.code == "expired" and past else ""
        return {**result, "state": row.code, "severity": "error", "title": title,
                "expirationDate": past.date().isoformat() if past else None, "daysLeft": None,
                "message": message.format(since=since)}
    if days_left is not None and days_left <= EXPIRING_DAYS:
        when = "hoy" if days_left <= 0 else ("mañana" if days_left == 1 else f"en {days_left} días")
        return {
            **result,
            "state": "expiring",
            "severity": "warning",
            "title": "La licencia está por vencer",
            "message": f"La licencia vence {when} ({expiration:%d/%m/%Y}). Al vencer dejan de "
            "enviarse los correos a tus clientes. Contacta a tu proveedor para renovarla.",
        }
    return result
