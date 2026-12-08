"""Lambda de avisos: correos (Amazon SES) y alertas a soporte por WhatsApp (Meta Cloud API).

Contrato (el mismo que usa el backend en AssignationLambdaClient):
    Header:   x-api-key: <llave de la empresa>   (también se acepta x-api-token)
    Correo:   {"to": ["a@b.com", ...], "subject": "...", "html": "<p>...</p>"}
    WhatsApp: {"channel": "whatsapp", "params": [instalación, error, fecha]}       -> SUPPORT_WHATSAPP_TO
    Soporte:  {"channel": "support_email", "subject": "...", "html": "..."}      -> SUPPORT_EMAIL_TO
              (alerta de errores; requiere "email" contratado y no cuenta en max_emails)
    Estado:   {"action": "status"} (o "services") -> servicios, vigencia y límites; no envía nada
    Usuarios: {"action": "users", "active_users": N} -> 409 si pasa de max_users
    Rechazos por la licencia: 403/429 con "code": invalid_key | suspended | expired |
    not_contracted | email_quota (el backend los muestra a los usuarios; no son errores).

La llave se busca en DynamoDB (store.py): empresa activa, vigente y con el servicio contratado.
Correos: máximo max_emails envíos por mes, sin importar los destinatarios (429 al pasarse). Las empresas se dan de alta con
la API de administración (aws/admin_api; desde tu PC: aws/tools/admin.py).

Variables de entorno:
    DYNAMODB_TABLE (xborder_tenants), DYNAMODB_ENDPOINT (solo pruebas), AWS_REGION
    SES_SENDER_EMAIL, SUPPORT_EMAIL_TO (correos de soporte, separados por coma)
    WHATSAPP_TOKEN, WHATSAPP_PHONE_NUMBER_ID, WHATSAPP_TEMPLATE, WHATSAPP_API_VERSION,
    SUPPORT_WHATSAPP_TO, WHATSAPP_TEMPLATE_LANG (es_MX por defecto)

Se publica como zip (aws/tools/package.py): este archivo va como lambda_function.py.
"""

import json

import quota
from auth import authenticate
from common import EMAIL, SUPPORT_EMAIL, WHATSAPP, response
from email_sender import send_email, send_support_email, validate_email
from whatsapp_sender import send_whatsapp

MAX_USERS_REPORTED = 100_000


def _status(company: dict) -> dict:
    """Lo que la instalación puede saber de su contrato. Nunca la llave ni su hash."""
    return {
        "services": sorted(company.get("services", [])),
        "expiration_date": company.get("expiration_date"),
        "max_users": company.get("max_users"),
        "active_users": company.get("active_users"),
        "max_emails": company.get("max_emails"),
        "emails_sent": company.get("emails_sent"),
        "cycle_month": company.get("cycle_month"),
    }


def _report_users(company: dict, body: dict) -> dict:
    count = body.get("active_users")
    if not isinstance(count, int) or isinstance(count, bool) or not 0 <= count <= MAX_USERS_REPORTED:
        return response(400, {"error": "active_users debe ser un entero mayor o igual a 0"})
    if not quota.report_users(company, count):
        max_users = company.get("max_users")
        return response(
            409,
            {"error": f"Límite de usuarios alcanzado ({max_users})", "max_users": max_users},
        )
    return response(200, {"active_users": count, "max_users": company.get("max_users")})


def _email(company: dict, body: dict) -> dict:
    error = validate_email(body)
    if error:
        return response(400, {"error": error})
    # Cuenta envíos, no destinatarios: un correo a 1 o a 5 personas cuenta como 1.
    if not quota.reserve_emails(company, 1):
        return response(
            429,
            {"error": "Límite mensual de correos alcanzado", "code": "email_quota",
             "max_emails": company.get("max_emails")},
        )
    result = send_email(body)
    if result["statusCode"] != 200:
        quota.release_emails(company, 1)
    return result


def lambda_handler(event, context):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    company, error = authenticate(headers)
    if error:
        return error

    try:
        raw_body = event.get("body") or "{}"
        body = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except json.JSONDecodeError:
        return response(400, {"error": "JSON inválido"})
    if not isinstance(body, dict):
        return response(400, {"error": "JSON inválido"})

    action = body.get("action")
    if action in ("status", "services"):
        return response(200, _status(company))
    if action == "users":
        return _report_users(company, body)
    if action is not None:
        return response(400, {"error": "action debe ser status o users"})

    services = set(company.get("services", []))
    channel = body.get("channel", EMAIL)
    if channel not in (EMAIL, WHATSAPP, SUPPORT_EMAIL):
        return response(400, {"error": "channel debe ser email, whatsapp o support_email"})
    if (EMAIL if channel == SUPPORT_EMAIL else channel) not in services:
        return response(403, {"error": f"Servicio no contratado: {channel}", "code": "not_contracted"})

    if channel == SUPPORT_EMAIL:
        return send_support_email(company, body)
    return send_whatsapp(body) if channel == WHATSAPP else _email(company, body)
