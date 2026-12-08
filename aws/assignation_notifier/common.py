"""Piezas compartidas por la Lambda de avisos, la Lambda de administración y el CLI."""

import json
import time
from datetime import datetime, timezone

EMAIL, WHATSAPP = "email", "whatsapp"
# Alerta de errores por correo a soporte (tú). Va a SUPPORT_EMAIL_TO; la empresa no elige destino.
SUPPORT_EMAIL = "support_email"
DEFAULT_SERVICES = (EMAIL, WHATSAPP)


def response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, ensure_ascii=False),
    }


def now_ts() -> int:
    return int(time.time())


def current_cycle_month(ts: int | None = None) -> str:
    """Mes de facturación de correos, en UTC: "YYYY-MM"."""
    moment = datetime.fromtimestamp(now_ts() if ts is None else ts, tz=timezone.utc)
    return moment.strftime("%Y-%m")
