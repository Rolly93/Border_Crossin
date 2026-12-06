"""Correo por Amazon SES.

    A clientes:  {"to": ["a@b.com", ...], "subject": "...", "html": "<p>...</p>"}
    A soporte:   {"channel": "support_email", "subject": "...", "html": "..."} -> SUPPORT_EMAIL_TO
"""

import html as html_lib
import os
import re

import boto3
from botocore.exceptions import ClientError

from common import response

ses_client = boto3.client("ses", region_name=os.environ.get("AWS_REGION", "us-east-1"))

MAX_RECIPIENTS = 50  # límite de SES por mensaje
_TAGS = re.compile(r"<[^>]+>")


def validate_email(body: dict) -> str | None:
    """Mensaje de error, o None si el correo está completo."""
    to = body.get("to")
    subject = body.get("subject")
    html_body = body.get("html")
    if (
        not isinstance(to, list)
        or not to
        or not all(isinstance(t, str) and "@" in t for t in to)
        or not isinstance(subject, str)
        or not subject.strip()
        or not isinstance(html_body, str)
        or not html_body.strip()
    ):
        return "Faltan datos obligatorios: to (lista), subject, html"
    if len(to) > MAX_RECIPIENTS:
        return f"Máximo {MAX_RECIPIENTS} destinatarios"
    return None


def plain_text(html_body: str) -> str:
    """Respaldo en texto para clientes de correo que no muestran HTML."""
    text = re.sub(r"<(br|/p|/h\d|/tr|/li)\s*/?>", "\n", html_body, flags=re.I)
    return html_lib.unescape(_TAGS.sub("", text)).strip()


def send_raw(to: list[str], subject: str, html_body: str) -> str:
    """Envía y devuelve el MessageId. Lanza ClientError o RuntimeError."""
    sender_email = os.environ.get("SES_SENDER_EMAIL", "").strip()
    if not sender_email:
        raise RuntimeError("Remitente SES no configurado")
    reply = ses_client.send_email(
        Source=sender_email,
        Destination={"ToAddresses": to},
        Message={
            "Subject": {"Data": subject.strip()[:998], "Charset": "UTF-8"},
            "Body": {
                "Html": {"Data": html_body, "Charset": "UTF-8"},
                "Text": {"Data": plain_text(html_body), "Charset": "UTF-8"},
            },
        },
    )
    return reply.get("MessageId")


def send_support_email(company: dict, body: dict) -> dict:
    """Alerta de errores a soporte. El destino vive solo aquí (SUPPORT_EMAIL_TO, separados por coma):
    una llave filtrada no puede mandar correos a otras direcciones por este canal."""
    subject, html_body = body.get("subject"), body.get("html")
    if not isinstance(subject, str) or not subject.strip() or not isinstance(html_body, str) or not html_body.strip():
        return response(400, {"error": "Faltan datos obligatorios: subject, html"})
    to = [e.strip() for e in os.environ.get("SUPPORT_EMAIL_TO", "").split(",") if e.strip()]
    if not to:
        return response(500, {"error": "Correo de soporte no configurado en la Lambda"})
    # La empresa sale de la tabla, no de lo que diga la instalación.
    who = f"{company.get('company_name', '?')} ({company.get('rfc', '?')})"
    try:
        message_id = send_raw(to, f"[XBorder] {who}: {subject.strip()}", html_body)
    except RuntimeError as exc:
        return response(500, {"error": str(exc)})
    except ClientError as exc:
        return response(502, {"error": "Error al enviar correo en SES", "detail": str(exc)})
    return response(200, {"status": "sent", "message_id": message_id})


def send_email(body: dict) -> dict:
    """Envía un correo ya validado con validate_email."""
    try:
        message_id = send_raw(body["to"], body["subject"], body["html"])
    except RuntimeError as exc:
        return response(500, {"error": str(exc)})
    except ClientError as exc:
        return response(502, {"error": "Error al enviar correo en SES", "detail": str(exc)})
    return response(200, {"status": "sent", "message_id": message_id, "recipients": body["to"]})
