"""Lambda simulada para pruebas: ejecuta el handler real; SES entrega a MailHog y Meta es falso.

GET /stats devuelve cuántas peticiones llegaron y los WhatsApp que se habrían enviado.
Un destinatario que empiece con "ses-falla" simula un rechazo de SES.
Un texto de WhatsApp "meta-falla" simula un rechazo de Meta.
"""

import io
import json
import os
import smtplib
import sys
import urllib.error
from email.message import EmailMessage
from email.utils import make_msgid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from botocore.exceptions import ClientError

sys.path.insert(0, "/lambda")
import handler

stats = {"requests": 0, "email": 0, "whatsapp": 0, "messages": []}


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


handler.ses_client = FakeSES()
handler._post_meta = fake_meta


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
            stats[json.loads(body).get("channel", "email")] += 1
        except (ValueError, KeyError, AttributeError):
            pass
        result = handler.lambda_handler({"headers": dict(self.headers), "body": body}, None)
        self._reply(result["statusCode"], result["body"])


ThreadingHTTPServer(("0.0.0.0", 9000), Bridge).serve_forever()
