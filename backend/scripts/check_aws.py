"""Comprueba la conexión del backend con la Lambda de avisos. No envía correos ni WhatsApp.

    python -m scripts.check_aws           (desde backend/, usa backend/.env)
    docker compose exec backend python -m scripts.check_aws

Usa el mismo cliente que la aplicación (AssignationLambdaClient) y la consulta {"action":"status"}.
Nunca muestra la llave.
"""

import os
import sys
from datetime import datetime
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx  # noqa: E402

from config import environment  # noqa: E402
from integrations.aws_lambda_client import ServiceBlocked  # noqa: E402
from integrations.deps.aws_dep import get_lambda_client  # noqa: E402

REASONS = {
    "invalid_key": "La llave (APIKEY_AWS) no existe en la tabla de empresas: revisa que sea la que llegó por correo.",
    "expired": "La licencia de esta empresa venció: renuévala (aws/tools/admin.py renew).",
    "suspended": "La empresa está suspendida: reactívala (aws/tools/admin.py activate).",
    "not_contracted": "La empresa no tiene contratado ese servicio.",
    "email_quota": "Se acabaron los correos del mes.",
}


def main() -> int:
    print(f"Ambiente: {environment.current()}")
    client = get_lambda_client(timeout=15)
    if client is None:
        print("[--] AWS no configurado (falta ENDPOINT_AWS o APIKEY_AWS): no se envían correos ni WhatsApp.")
        return 0

    url = urlsplit(client.endpoint_url)
    print(f"[OK] ENDPOINT_AWS: {url.scheme}://{url.hostname}{url.path}")
    print(f"[OK] APIKEY_AWS: {len(client.api_key)} caracteres")

    try:
        status = client.get_status()
    except ServiceBlocked as blocked:
        print(f"[ERROR] La Lambda respondió, pero rechazó la llave: {blocked.code}")
        print(f"        {REASONS.get(blocked.code, blocked)}")
        return 1
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code
        if code == 400:
            print("[ERROR] La Lambda no reconoce {\"action\":\"status\"}: la publicada es la versión anterior.")
            print("        Sube aws/build/notifier.zip (python aws/tools/package.py).")
        else:
            print(f"[ERROR] La Lambda respondió {code}. Revisa sus registros en CloudWatch.")
        return 1
    except httpx.HTTPError as exc:
        print(f"[ERROR] No se pudo conectar con la Lambda: {type(exc).__name__}")
        return 1

    expiration = status.get("expiration_date")
    print("[OK] Conectado. La Lambda reconoce la llave.")
    print(f"     Servicios: {', '.join(status.get('services') or []) or 'ninguno'}")
    if isinstance(expiration, int):
        print(f"     Vigencia hasta: {datetime.fromtimestamp(expiration):%d/%m/%Y %H:%M}")
    print(f"     Usuarios: {status.get('active_users')} de {status.get('max_users')}")
    print(f"     Correos del mes: {status.get('emails_sent')} de {status.get('max_emails')}")
    services = status.get("services") or []
    print(f"     Alertas de errores por correo: {'sí' if 'email' in services else 'no (no contratado)'}")
    print(f"     Alertas de errores por WhatsApp: {'sí' if 'whatsapp' in services else 'no (no contratado)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
