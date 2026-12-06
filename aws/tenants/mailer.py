"""Envía la llave de acceso al correo de alta de la empresa (Amazon SES)."""

import html
from datetime import datetime, timezone

from botocore.exceptions import ClientError
from email_sender import send_raw


def send_token_email(to: str, company_name: str, raw_token: str, expiration_ts: int) -> tuple[bool, str]:
    """(True, "") si SES aceptó el correo; si no, (False, motivo). Nunca registra la llave."""
    expires = datetime.fromtimestamp(expiration_ts, tz=timezone.utc).strftime("%Y-%m-%d")
    name = html.escape(company_name)
    body = f"""
<p>Hola, {name}:</p>
<p>Esta es la llave de acceso a los avisos por correo y WhatsApp de Border Crossing.</p>
<p style="font-family:monospace;font-size:16px;padding:8px;background:#f2f2f2">{html.escape(raw_token)}</p>
<p>Vigente hasta: <b>{expires}</b> (se renueva sin cambiar la llave).</p>
<p>Pégala en el instalador cuando pida la llave de AWS, o en <code>APIKEY_AWS</code> del archivo
<code>.env</code> del servidor. No la compartas ni la reenvíes. Si crees que alguien más la tiene,
pide una nueva: la anterior dejará de funcionar.</p>
"""
    try:
        send_raw([to], f"Llave de acceso Border Crossing - {company_name}", body)
    except RuntimeError as exc:
        return False, str(exc)
    except ClientError as exc:
        return False, exc.response.get("Error", {}).get("Message") or "SES rechazó el correo"
    return True, ""
