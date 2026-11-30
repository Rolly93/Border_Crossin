"""Avisos por correo (Amazon SES) y alertas a soporte por WhatsApp (Meta Cloud API).

Contrato (el mismo que usa el backend en AssignationLambdaClient):
    Header:   x-api-key: <llave de la empresa>   (también se acepta x-api-token)
    Correo:   {"to": ["a@b.com", ...], "subject": "...", "html": "<p>...</p>"}
    WhatsApp: {"channel": "whatsapp", "params": [instalación, error, fecha]}
    Consulta: {"action": "services"} -> servicios de la llave; no envía nada (instalador)

Cada empresa tiene su llave y sus servicios contratados. Sin el servicio: 403, no se envía.

Variables de entorno:
    TENANTS           {"empresa": {"key_sha256": "...", "services": ["email", "whatsapp"]}}
                      (ver aws/create_tenant_key.py)
    LAMBDA_API_TOKEN  llave única anterior, con todos los servicios (opcional)
    SES_SENDER_EMAIL, AWS_REGION
    WHATSAPP_TOKEN, WHATSAPP_PHONE_NUMBER_ID, WHATSAPP_TEMPLATE, WHATSAPP_API_VERSION,
    SUPPORT_WHATSAPP_TO, WHATSAPP_TEMPLATE_LANG (es_MX por defecto)
"""

import hashlib
import hmac
import html as html_lib
import json
import logging
import os
import re
import urllib.error
import urllib.request

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()

ses_client = boto3.client(
    "ses",
    region_name=os.environ.get("AWS_REGION", "us-east-1"),
)

EMAIL, WHATSAPP = "email", "whatsapp"
MAX_RECIPIENTS = 50  # límite de SES por mensaje
META_TIMEOUT = 8  # menor que el timeout del backend (10 s)
WHATSAPP_PARAMS = 3  # variables de la plantilla
MAX_PARAM_LENGTH = 200
_TAGS = re.compile(r"<[^>]+>")
# Meta rechaza parámetros con saltos de línea, tabs o >4 espacios seguidos.
_WHITESPACE = re.compile(r"\s+")


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def _services_for(headers: dict) -> set[str] | None:
    """Servicios contratados por la llave recibida; None si la llave no es válida."""
    provided = (headers.get("x-api-key") or headers.get("x-api-token") or "").encode()
    if not provided:
        return None

    legacy = os.environ.get("LAMBDA_API_TOKEN")
    if legacy and hmac.compare_digest(provided, legacy.encode()):
        return {EMAIL, WHATSAPP}

    digest = hashlib.sha256(provided).hexdigest()
    try:
        tenants = json.loads(os.environ.get("TENANTS") or "{}")
        for tenant in tenants.values():
            if hmac.compare_digest(digest, tenant["key_sha256"]):
                return set(tenant.get("services", []))
        # Solo el inicio del hash (nunca la llave), para compararlo con TENANTS.
        logger.warning(
            "Llave rechazada: hash %s..., empresas en TENANTS: %d",
            digest[:8],
            len(tenants),
        )
    except (ValueError, KeyError, TypeError, AttributeError):
        logger.error("La variable TENANTS no tiene el formato esperado")
    return None


def _plain_text(html_body: str) -> str:
    """Respaldo en texto para clientes de correo que no muestran HTML."""
    text = re.sub(r"<(br|/p|/h\d|/tr|/li)\s*/?>", "\n", html_body, flags=re.I)
    return html_lib.unescape(_TAGS.sub("", text)).strip()


def _send_email(body: dict) -> dict:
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
        return _response(
            400, {"error": "Faltan datos obligatorios: to (lista), subject, html"}
        )
    if len(to) > MAX_RECIPIENTS:
        return _response(400, {"error": f"Máximo {MAX_RECIPIENTS} destinatarios"})

    sender_email = os.environ.get("SES_SENDER_EMAIL")
    if not sender_email:
        return _response(500, {"error": "Remitente SES no configurado"})

    try:
        ses_response = ses_client.send_email(
            Source=sender_email,
            Destination={"ToAddresses": to},
            Message={
                "Subject": {"Data": subject.strip()[:998], "Charset": "UTF-8"},
                "Body": {
                    "Html": {"Data": html_body, "Charset": "UTF-8"},
                    "Text": {"Data": _plain_text(html_body), "Charset": "UTF-8"},
                },
            },
        )
    except ClientError as exc:
        return _response(
            502, {"error": "Error al enviar correo en SES", "detail": str(exc)}
        )

    return _response(
        200,
        {
            "status": "sent",
            "message_id": ses_response.get("MessageId"),
            "recipients": to,
        },
    )


def _clean_param(value: str) -> str:
    return _WHITESPACE.sub(" ", value).strip()[:MAX_PARAM_LENGTH] or "-"


def _post_meta(url: str, payload: dict, token: str) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=META_TIMEOUT) as response:
        return json.loads(response.read())


def _meta_error(exc: urllib.error.HTTPError) -> str:
    try:
        error = json.loads(exc.read())["error"]
        if error.get("code") == 190:  # el texto de Meta puede incluir el token
            return "190: token de WhatsApp inválido o vencido"
        return f"{error.get('code')}: {error.get('message')}"
    except (ValueError, KeyError, TypeError, AttributeError):
        return f"HTTP {exc.code}"


def _send_whatsapp(body: dict) -> dict:
    params = body.get("params")
    if (
        not isinstance(params, list)
        or len(params) != WHATSAPP_PARAMS
        or not all(isinstance(p, str) for p in params)
    ):
        return _response(
            400, {"error": f"params debe ser una lista de {WHATSAPP_PARAMS} textos"}
        )

    names = (
        "WHATSAPP_TOKEN",
        "WHATSAPP_PHONE_NUMBER_ID",
        "WHATSAPP_TEMPLATE",
        "WHATSAPP_API_VERSION",
        "SUPPORT_WHATSAPP_TO",
    )
    token, phone_id, template, version, to = (
        os.environ.get(n, "").strip() for n in names
    )
    if not all((token, phone_id, template, version, to)):
        return _response(500, {"error": "WhatsApp no configurado en la Lambda"})

    # El destino es siempre soporte: una llave filtrada no puede escribir a otros números.
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template,
            "language": {
                "code": os.environ.get("WHATSAPP_TEMPLATE_LANG", "").strip() or "es_MX"
            },
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": _clean_param(p)} for p in params
                    ],
                }
            ],
        },
    }
    try:
        result = _post_meta(
            f"https://graph.facebook.com/{version}/{phone_id}/messages", payload, token
        )
    except urllib.error.HTTPError as exc:
        detail = _meta_error(exc)
        logger.error("Meta rechazó el mensaje: %s", detail)
        return _response(502, {"error": "Meta rechazó el mensaje", "detail": detail})
    except (OSError, ValueError) as exc:
        # Sin traza: el texto de la excepción puede incluir el token.
        logger.error("No se pudo conectar con Meta: %s", type(exc).__name__)
        return _response(502, {"error": "No se pudo conectar con Meta"})

    messages = result.get("messages") or [{}]
    return _response(200, {"status": "sent", "message_id": messages[0].get("id")})


def lambda_handler(event, context):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    services = _services_for(headers)
    if services is None:
        return _response(403, {"error": "Acceso no autorizado"})

    try:
        raw_body = event.get("body") or "{}"
        body = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except json.JSONDecodeError:
        return _response(400, {"error": "JSON inválido"})
    if not isinstance(body, dict):
        return _response(400, {"error": "JSON inválido"})

    if body.get("action") == "services":
        return _response(200, {"services": sorted(services)})

    channel = body.get("channel", EMAIL)
    if channel not in (EMAIL, WHATSAPP):
        return _response(400, {"error": "channel debe ser email o whatsapp"})
    if channel not in services:
        return _response(403, {"error": f"Servicio no contratado: {channel}"})

    return _send_whatsapp(body) if channel == WHATSAPP else _send_email(body)
