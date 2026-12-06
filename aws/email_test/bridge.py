"""Lambda simulada para pruebas: ejecuta el handler real; SES entrega a MailHog y Meta es falso.

Las empresas viven en DynamoDB Local (DYNAMODB_ENDPOINT). Al arrancar crea la tabla y da de alta:
    test-email-key  -> "Solo Correo Pruebas" (solo correo)
    test-full-key   -> "Completa Pruebas"    (correo y WhatsApp)

GET /stats devuelve cuántas peticiones llegaron y los WhatsApp que se habrían enviado.
Un destinatario que empiece con "ses-falla" simula un rechazo de SES.
Un texto de WhatsApp "meta-falla" simula un rechazo de Meta.
"""

import io
import json
import os
import smtplib
import sys
import time
import urllib.error
from email.message import EmailMessage
from email.utils import make_msgid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from botocore.exceptions import BotoCoreError, ClientError

AWS = os.environ.get("AWS_DIR", "/aws")
sys.path[:0] = [f"{AWS}/assignation_notifier", f"{AWS}/tenants", f"{AWS}/infra"]
import email_sender  # noqa: E402
import handler  # noqa: E402
import registry  # noqa: E402
import whatsapp_sender  # noqa: E402
from create_table import create_table  # noqa: E402

stats = {"requests": 0, "email": 0, "whatsapp": 0, "messages": []}

SEEDS = (
    ("test-email-key", {"rfc": "SOC010101AB1", "company_name": "Solo Correo Pruebas", "scac": "SOCO",
                        "onboarding_email": "alta-solo@example.com", "services": ["email"]}),
    ("test-full-key", {"rfc": "COM010101AB2", "company_name": "Completa Pruebas", "scac": "COMP",
                       "onboarding_email": "alta-completa@example.com", "services": ["email", "whatsapp"]}),
)


class FakeSES:
    def send_email(self, Source, Destination, Message):
        to = Destination["ToAddresses"]
        if any(t.startswith("ses-falla") for t in to):
            raise ClientError({"Error": {"Code": "MessageRejected", "Message": "prueba"}}, "SendEmail")
        mail = EmailMessage()
        mail["From"] = Source
        mail["To"] = ", ".join(to)
        mail["Subject"] = Message["Subject"]["Data"]
        mail["Message-ID"] = make_msgid()
        mail.set_content(Message["Body"]["Text"]["Data"])
        mail.add_alternative(Message["Body"]["Html"]["Data"], subtype="html")
        with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ["SMTP_PORT"])) as smtp:
            smtp.send_message(mail)
        return {"MessageId": mail["Message-ID"]}


def fake_meta(url, payload, token):
    texts = [p["text"] for p in payload["template"]["components"][0]["parameters"]]
    if "meta-falla" in texts:
        body = json.dumps({"error": {"code": 131030, "message": "prueba"}}).encode()
        raise urllib.error.HTTPError(url, 400, "Bad Request", {}, io.BytesIO(body))
    stats["messages"].append({"to": payload["to"], "template": payload["template"]["name"], "params": texts})
    return {"messages": [{"id": "wamid.test"}]}


email_sender.ses_client = FakeSES()
whatsapp_sender._post_meta = fake_meta


def seed() -> None:
    """Espera a DynamoDB Local, crea la tabla y las empresas de prueba (si ya existen, las deja)."""
    for _ in range(60):
        try:
            create_table()
            break
        except (BotoCoreError, ClientError, OSError):
            time.sleep(1)
    else:
        sys.exit("DynamoDB Local no respondió")
    for token, data in SEEDS:
        status, body = registry.register_company(data, actor="bridge", token=token)
        if status not in (201, 409):
            sys.exit(f"No se pudo dar de alta {data['company_name']}: {status} {body}")


class Bridge(BaseHTTPRequestHandler):
    def _reply(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        self._reply(200, json.dumps(stats))

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        stats["requests"] += 1
        try:
            data = json.loads(body)
            if "action" not in data:
                stats[data.get("channel", "email")] += 1
        except (ValueError, KeyError, AttributeError, TypeError):
            pass
        result = handler.lambda_handler({"headers": dict(self.headers), "body": body}, None)
        self._reply(result["statusCode"], result["body"])


seed()
ThreadingHTTPServer(("0.0.0.0", 9000), Bridge).serve_forever()
