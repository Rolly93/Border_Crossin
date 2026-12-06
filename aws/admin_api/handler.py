"""Lambda de administración de empresas (para la app de administración móvil o de escritorio).

Va detrás de un HTTP API de API Gateway con autorizador JWT de Cognito (aws/infra/template.yaml):
API Gateway rechaza (401) cualquier petición sin un token válido del user pool, y aquí además se
exige el grupo "admins". Es una Lambda distinta de la de avisos: la llave de una empresa nunca
llega a estas rutas.

    GET    /companies                     lista
    POST   /companies                     alta (envía la llave a onboarding_email)
    GET    /companies/{rfc}               detalle
    PATCH  /companies/{rfc}               max_users, max_emails, services, onboarding_email
    POST   /companies/{rfc}/renew         {"months": 1}
    POST   /companies/{rfc}/revoke
    POST   /companies/{rfc}/activate
    POST   /companies/{rfc}/rotate-token

Ninguna respuesta incluye la llave ni su hash. La lógica vive en tenants/registry.py (la misma del
CLI); aws/tools/package.py la copia junto a este archivo como app.py.
"""

import base64
import json
import logging

import registry
from common import response

logger = logging.getLogger()
ADMIN_GROUP = "admins"


def _claims(event: dict) -> dict:
    return ((event.get("requestContext") or {}).get("authorizer") or {}).get("jwt", {}).get("claims") or {}


def _groups(claims: dict) -> set[str]:
    """El HTTP API entrega las listas como texto: "[admins otros]"."""
    raw = claims.get("cognito:groups") or []
    if isinstance(raw, str):
        raw = raw.strip("[]").replace(",", " ").split()
    return {str(g).strip() for g in raw}


def _body(event: dict) -> dict | None:
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    try:
        data = json.loads(raw) if isinstance(raw, str) else raw
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def lambda_handler(event, context):
    claims = _claims(event)
    if ADMIN_GROUP not in _groups(claims):
        return response(403, {"error": "Solo administradores"})
    actor = claims.get("email") or claims.get("username") or claims.get("sub") or "desconocido"

    route = event.get("routeKey", "")
    rfc = (event.get("pathParameters") or {}).get("rfc", "")
    body = _body(event)
    if body is None:
        return response(400, {"error": "JSON inválido"})

    if route == "GET /companies":
        status, result = registry.list_companies()
    elif route == "POST /companies":
        status, result = registry.register_company(body, actor=actor)
    elif route == "GET /companies/{rfc}":
        status, result = registry.get_company(rfc)
    elif route == "PATCH /companies/{rfc}":
        status, result = registry.update_company(rfc, body, actor)
    elif route == "POST /companies/{rfc}/renew":
        status, result = registry.renew(rfc, body.get("months", 1), actor)
    elif route == "POST /companies/{rfc}/revoke":
        status, result = registry.set_active(rfc, False, actor)
    elif route == "POST /companies/{rfc}/activate":
        status, result = registry.set_active(rfc, True, actor)
    elif route == "POST /companies/{rfc}/rotate-token":
        status, result = registry.rotate_token(rfc, actor)
    else:
        return response(404, {"error": "Ruta no encontrada"})

    logger.info("%s %s -> %s por %s", route, rfc or "", status, actor)
    return response(status, result)
