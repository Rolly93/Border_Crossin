"""Alerta a soporte por WhatsApp (Meta Cloud API): {"channel": "whatsapp", "params": [3 textos]}.

El destino es siempre SUPPORT_WHATSAPP_TO: una llave filtrada no puede escribir a otros números.
"""

import json
import logging
import os
import re
import urllib.error
import urllib.request

from common import response

logger = logging.getLogger()

META_TIMEOUT = 8  # menor que el timeout del backend (10 s)
WHATSAPP_PARAMS = 3  # variables de la plantilla
MAX_PARAM_LENGTH = 200
# Meta rechaza parámetros con saltos de línea, tabs o >4 espacios seguidos.
_WHITESPACE = re.compile(r"\s+")


def _clean_param(value: str) -> str:
    return _WHITESPACE.sub(" ", value).strip()[:MAX_PARAM_LENGTH] or "-"


def _post_meta(url: str, payload: dict, token: str) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=META_TIMEOUT) as reply:
        return json.loads(reply.read())


def _meta_error(exc: urllib.error.HTTPError) -> str:
    try:
        error = json.loads(exc.read())["error"]
        if error.get("code") == 190:  # el texto de Meta puede incluir el token
            return "190: token de WhatsApp inválido o vencido"
        return f"{error.get('code')}: {error.get('message')}"
    except (ValueError, KeyError, TypeError, AttributeError):
        return f"HTTP {exc.code}"


def send_whatsapp(body: dict) -> dict:
    params = body.get("params")
    if (
        not isinstance(params, list)
        or len(params) != WHATSAPP_PARAMS
        or not all(isinstance(p, str) for p in params)
    ):
        return response(400, {"error": f"params debe ser una lista de {WHATSAPP_PARAMS} textos"})

    names = (
        "WHATSAPP_TOKEN",
        "WHATSAPP_PHONE_NUMBER_ID",
        "WHATSAPP_TEMPLATE",
        "WHATSAPP_API_VERSION",
        "SUPPORT_WHATSAPP_TO",
    )
    token, phone_id, template, version, to = (os.environ.get(n, "").strip() for n in names)
    if not all((token, phone_id, template, version, to)):
        return response(500, {"error": "WhatsApp no configurado en la Lambda"})

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template,
            "language": {"code": os.environ.get("WHATSAPP_TEMPLATE_LANG", "").strip() or "es_MX"},
            "components": [
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": _clean_param(p)} for p in params],
                }
            ],
        },
    }
    try:
        result = _post_meta(f"https://graph.facebook.com/{version}/{phone_id}/messages", payload, token)
    except urllib.error.HTTPError as exc:
        detail = _meta_error(exc)
        logger.error("Meta rechazó el mensaje: %s", detail)
        return response(502, {"error": "Meta rechazó el mensaje", "detail": detail})
    except (OSError, ValueError) as exc:
        # Sin traza: el texto de la excepción puede incluir el token.
        logger.error("No se pudo conectar con Meta: %s", type(exc).__name__)
        return response(502, {"error": "No se pudo conectar con Meta"})

    messages = result.get("messages") or [{}]
    return response(200, {"status": "sent", "message_id": messages[0].get("id")})
