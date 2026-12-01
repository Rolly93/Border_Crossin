"""Prueba de correos y WhatsApp de punta a punta. Usa solo el entorno docker-compose.test.yml."""

import email
import email.policy
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

LAMBDA, MAILHOG = os.environ["LAMBDA"], os.environ["MAILHOG"]
# Entregados antes de hoy ya no salen en el tablero; misma hora que el backend.
TODAY = datetime.now(ZoneInfo("America/Matamoros"))
RUN = uuid.uuid4().hex[:6].upper()
ADMIN = {"username": "admin", "password": "Prueba12345!"}
GAFET = "ANAM2025LOTE0T0000000009"
failed = 0


def request(method, url, body=None, headers=None):
    payload = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, payload, {"Content-Type": "application/json", **(headers or {})}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, raw


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  -> {detail}" if detail != "" else ""))


def stats():
    return request("GET", LAMBDA)[1]


def lambda_post(key, body):
    return request("POST", LAMBDA, body, {"x-api-key": key})


def inbox(to):
    _, data = request("GET", MAILHOG + "/api/v2/messages?limit=250")
    return [m for m in data["items"] if any(f"{t['Mailbox']}@{t['Domain']}" == to for t in m["To"])]


def wait_mail(to, count):
    for _ in range(10):
        if len(inbox(to)) >= count:
            break
        time.sleep(0.5)
    return inbox(to)


def subject(mails):
    return mails[0]["Content"]["Headers"]["Subject"][0] if mails else "sin correo"


def html_of(mail):
    msg = email.message_from_string(mail["Raw"]["Data"], policy=email.policy.default)
    body = msg.get_body(("html",)).get_content()
    return body.split("</style>")[-1]


class Install:
    """Una instalación del backend, con su administrador, operador y unidad."""

    def __init__(self, url):
        self.url, self.token = url, None
        person = {"lastName": "Prueba", "dateOfBirth": "1990-01-01"}
        s, d = self.call("POST", "/user/login", ADMIN)
        if s != 200:
            self.must("POST", "/employees/create", {
                **person, **ADMIN, "firstName": "Admin", "role": "csr", "employeeType": "csr",
                "rfc": "GODE561231GR8", "email": "admin@example.com", "isAdmin": True,
            })
            d = self.must("POST", "/user/login", ADMIN)
        self.token = next(v for v in d.values() if isinstance(v, str) and v.count(".") == 2)
        if not self.must("GET", "/employees/operators"):
            self.must("POST", "/employees/create", {
                **person, "firstName": "Operador", "role": "operador", "employeeType": "operador",
                "rfc": "PEGJ900101AB8", "licenseNumber": "LIC12345", "licenseExpiration": "2035-01-01",
                "gafetId": GAFET,
            })
        self.op = self.must("GET", "/employees/operators")[0]
        if not self.op["unit"]:
            unit = self.must("POST", "/unit/create", {
                "plates": "TEST123", "unitNumber": "T-01", "state": "ACTIVA",
                "tag": "ANAM2025LOTE0T0000000001", "typeUnit": "trailer_53ft",
            })
            self.must("POST", f"/unit/{unit['id']}/assign", {"driverId": self.op["id"]})

    def call(self, method, path, body=None):
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        return request(method, self.url + path, body, headers)

    def must(self, method, path, body=None):
        s, d = self.call(method, path, body)
        if s >= 400:
            sys.exit(f"PREPARACION FALLIDA {method} {self.url}{path}: {s} {d}")
        return d

    def client(self, label, emails, on=True):
        name = f"Cliente {label} {RUN}"
        self.must("POST", "/client/create", {"name": name, "phonenumber": "N/A", "emailService": on, "email": emails})
        return next(c["id"] for c in self.must("GET", "/client/all") if c["name"].lower() == name.lower())

    def create(self, client_id, tracking, operation="northbound", consolidated=False):
        body = {
            "tracking_number": tracking, "customer_tracking": f"REF{RUN}", "type_operation": operation,
            "cliente": client_id, "origen": "Nuevo Laredo", "destination": "Laredo", "truck": str(self.op["id"]),
        }
        if consolidated:
            body |= {"service_type": "consolidated", "consolidate_guide": [
                {"client_id": client_id, "guide_number": f"GUIA{RUN}", "pieces": 2, "weight": 10.5}]}
        else:
            body |= {"service_type": "trailer_53ft", "trailer_number": "TR100", "plates": "PL100",
                     "state": "TX", "seal": "SE100"}
        return self.call("POST", "/shipment/create", body)

    def ship(self, tracking):
        rows = self.must("GET", "/shipment/?limit=100")["data"]
        return next(r for r in rows if r["tracking_number"] == tracking)

    def update(self, ship, *events):
        ship = {**ship, "events": list(ship["events"] or []) + list(events)}
        return self.call("PUT", f"/shipment/{ship['id']}/update", ship)


def event(category, hour, notes="Nota de prueba"):
    return {"category": category, "dateTime": f"{TODAY:%Y-%m-%d}T{hour:02}:00:00", "notes": notes}


print("== Lambda: llaves y servicios")
to = f"lambda-{RUN.lower()}@example.com"
mail = {"to": [to], "subject": f"Prueba directa {RUN}", "html": "<p>Hola</p>"}
wa = {"channel": "whatsapp", "params": ["Instalacion", "#0  Error\nde prueba", "hoy"]}
s, _ = lambda_post("test-email-key", mail)
check("llave solo-correo envia correo", s == 200 and len(wait_mail(to, 1)) == 1, s)
before = len(stats()["messages"])
s, d = lambda_post("test-email-key", wa)
check("llave solo-correo NO envia WhatsApp", s == 403 and len(stats()["messages"]) == before, d)
s, _ = lambda_post("test-full-key", wa)
last = stats()["messages"][-1] if stats()["messages"] else {}
check("llave completa envia WhatsApp a soporte", s == 200 and last.get("to") == "520000000000", s)
check("texto de WhatsApp sin saltos de linea", last.get("params", [""] * 2)[1] == "#0 Error de prueba")
s, _ = lambda_post("test-full-key", {**wa, "to": "529999999999"})
check("no se puede elegir otro destino", stats()["messages"][-1]["to"] == "520000000000")
s1, _ = lambda_post("test-api-key", wa)
s2, _ = lambda_post("test-api-key", mail)
check("llave anterior (LAMBDA_API_TOKEN) sigue funcionando", s1 == s2 == 200)
check("llave desconocida rechazada", lambda_post("incorrecta", mail)[0] == 403)
check("sin llave rechazada", request("POST", LAMBDA, mail)[0] == 403)
check("correo incompleto rechazado", lambda_post("test-full-key", {"to": []})[0] == 400)
check("WhatsApp incompleto rechazado", lambda_post("test-full-key", {"channel": "whatsapp", "params": ["x"]})[0] == 400)
check("canal desconocido rechazado", lambda_post("test-full-key", {"channel": "sms"})[0] == 400)
s, d = lambda_post("test-full-key", {"channel": "whatsapp", "params": ["meta-falla", "b", "c"]})
check("rechazo de Meta se informa", s == 502 and "131030" in d["detail"], d)

main = Install(os.environ["API"])
for operation, consolidated in (("northbound", False), ("southbound", False), ("northbound", True), ("southbound", True)):
    label = f"{operation}-{'consolidado' if consolidated else 'trailer'}"
    print(f"== {label}")
    to = f"{label}-{RUN.lower()}@example.com"
    cid = main.client(label, [to])
    tracking = f"{operation[0]}{'C' if consolidated else 'T'}{RUN}".upper()
    s, d = main.create(cid, tracking, operation, consolidated)
    check("crear embarque", s == 201, s if s == 201 else d)
    mails = wait_mail(to, 1)
    check("correo de asignacion", len(mails) == 1, subject(mails))
    if mails:
        check("asunto correcto", subject(mails).endswith(f"Notice: {tracking}"))
        check("gafete real del operador", GAFET in html_of(mails[0]))

    before = stats()["requests"]
    s, _ = main.update(main.ship(tracking))
    check("editar sin eventos nuevos no llama a AWS", s == 200 and stats()["requests"] == before, s)

    s, d = main.update(main.ship(tracking), event("pick_up", 8), event("departure", 10),
                       event("mex_inspeccion", 11, "SELLO-MEX"), event("usa_inspeccion", 12, "SELLO-USA"),
                       event("deliver", 18, "Recibio Juan"))
    mails = wait_mail(to, 2)
    check("correo de estatus", s == 200 and len(mails) == 2, subject(mails))
    if len(mails) == 2:
        html = html_of(mails[0])
        check("fechas y notas correctas", all(x in html for x in (f"{TODAY:%m/%d/%Y} 08:00", f"{TODAY:%m/%d/%Y} 10:00", f"{TODAY:%m/%d/%Y} 18:00", "Recibio Juan")))
        text = " ".join(re.sub(r"<[^>]+>", " ", html).split())
        for country in ("Mex", "USA"):
            hour = 11 if country == "Mex" else 12
            ok = re.search(rf"{country} Inspection( \(Rojo\))?: {TODAY:%m/%d/%Y} {hour}:00 {country} New Seal: SELLO-{country.upper()}", text)
            check(f"inspeccion {country}: fecha y sello nuevo", bool(ok))
        check("recibe", "Receive: Recibio Juan" in text)
        check("guia o trailer en el correo", (f"GUIA{RUN}" if consolidated else "TR100") in html)
        check("sin valores rotos", not any(x in html for x in ("None", "{{", "{%", "{'", "{&#39;")))
    before = stats()["requests"]
    main.update(main.ship(tracking))
    check("reenviar los mismos eventos no llama a AWS", stats()["requests"] == before)

print("== Sin servicio no se llama a AWS")
for label, install, emails, on in (
    ("cliente con correos apagados", main, [f"off-{RUN.lower()}@example.com"], False),
    ("cliente sin correos", main, [], False),
    ("instalacion sin AWS", Install(os.environ["API_NO_AWS"]), [f"noaws-{RUN.lower()}@example.com"], True),
):
    tracking = f"Z{uuid.uuid4().hex[:7]}".upper()
    cid = install.client(label, emails, on)
    before = stats()["requests"]
    s1, _ = install.create(cid, tracking)
    s2, _ = install.update(install.ship(tracking), event("departure", 10))
    time.sleep(1)
    check(f"{label}: 0 peticiones", (s1, s2, stats()["requests"]) == (201, 200, before), (s1, s2, stats()["requests"] - before))

print("== RFC invalido es error del usuario (400), no del servidor")
for rfc in ("BUEI591231GH9", "GODE561331GR8", "XXXX", "", "GODE56123Ñ", "GODE561231GR8X"):
    errors = len(main.must("GET", "/system/errors"))
    s, d = main.call("POST", "/employees/create", {
        "firstName": "X", "lastName": "Y", "dateOfBirth": "1990-01-01", "role": "operador",
        "employeeType": "operador", "rfc": rfc, "licenseNumber": "L2", "licenseExpiration": "2035-01-01",
        "gafetId": "ANAM2025LOTE0T0000000008"})
    check(f"RFC '{rfc}'", s == 400 and len(main.must("GET", "/system/errors")) == errors, f"{s} {d}")

print("== Dato repetido es error del usuario (4xx): no se alerta a soporte")
alerts, errors = len(stats()["messages"]), len(main.must("GET", "/system/errors"))
name = f"Duplicado {RUN}"
main.must("POST", "/client/create", {"name": name})
main.must("POST", "/client/create", {"name": f"Otro {RUN}"})
clients = {c["name"]: c["id"] for c in main.must("GET", "/client/all")}
person = {"firstName": "X", "lastName": "Y", "dateOfBirth": "1990-01-01"}
csr = {**person, "role": "csr", "employeeType": "csr", "rfc": "CORA900101AB1", "username": f"u{RUN}",
       "password": "Prueba12345!", "email": f"u{RUN.lower()}@example.com", "isAdmin": False}
driver = {**person, "role": "operador", "employeeType": "operador", "rfc": "GOMJ900101AB1",
          "licenseNumber": f"LX{RUN}", "licenseExpiration": "2035-01-01", "gafetId": f"GX{RUN}"}
unit = {"plates": "X", "unitNumber": f"N{RUN}", "state": "ACTIVA", "tag": f"T{RUN}", "typeUnit": "trailer_53ft"}
main.call("POST", "/employees/create", csr)
main.call("POST", "/employees/create", driver)
main.must("POST", "/unit/create", unit)
for label, method, path, body in (
    ("cliente", "POST", "/client/create", {"name": name}),
    ("cliente (mayusculas y espacios)", "POST", "/client/create", {"name": f"  {name.upper()} "}),
    ("cliente al editar", "PUT", f"/client/{clients[f'Otro {RUN}']}", {"name": name}),
    ("RFC", "POST", "/employees/create", {**csr, "username": "zz1", "email": "zz1@example.com"}),
    ("usuario", "POST", "/employees/create", {**csr, "rfc": "LOPA900101AB1", "email": "zz2@example.com"}),
    ("correo", "POST", "/employees/create", {**csr, "rfc": "LOPA900101AB1", "username": "zz3"}),
    ("licencia", "POST", "/employees/create", {**driver, "rfc": "LOPA900101AB1", "gafetId": "ZZ"}),
    ("gafete", "POST", "/employees/create", {**driver, "rfc": "LOPA900101AB1", "licenseNumber": "ZZ"}),
    ("numero de unidad", "POST", "/unit/create", {**unit, "tag": "ZZ"}),
    ("tag", "POST", "/unit/create", {**unit, "unitNumber": "ZZ"}),
):
    s, d = main.call(method, path, body)
    check(f"repetido: {label}", s in (400, 409), f"{s} {d}")
s, d = main.create(clients[name], f"NT{RUN}")
check("repetido: embarque", s == 409, f"{s} {d}")
s, d = main.call("PUT", f"/client/{clients[name]}", {"name": name, "phonenumber": "1"})
check("editar un cliente sin cambiar su nombre", s == 200, f"{s} {d}")
time.sleep(1)
check("ninguno se registro ni se aviso",
      len(main.must("GET", "/system/errors")) == errors and len(stats()["messages"]) == alerts)

print("== Ambiente y consulta de servicios")
health = request("GET", main.url + "/health")[1]
check("el backend sabe que es pruebas", health.get("environment") == "testing", health)
before = stats()
check("servicios de la llave completa", lambda_post("test-full-key", {"action": "services"}) == (200, {"services": ["email", "whatsapp"]}))
check("servicios de la llave solo-correo", lambda_post("test-email-key", {"action": "services"}) == (200, {"services": ["email"]}))
check("consulta con llave incorrecta rechazada", lambda_post("incorrecta", {"action": "services"})[0] == 403)
check("la consulta no envia nada", stats()["messages"] == before["messages"])

print("== SFTP (simulador)")


def sftp_files():
    import paramiko

    with paramiko.Transport(("sftp", 22)) as t:
        t.connect(username="prueba", password="prueba")
        sftp = paramiko.SFTPClient.from_transport(t)
        files = {}
        for n in sftp.listdir("/upload"):
            with sftp.open(f"/upload/{n}") as f:
                files[n] = f.read().decode()
        return files


main.must("PUT", "/system/config", {"scac": "TEST"})
exp = next(c["id"] for c in main.must("GET", "/client/all") if c["name"] == "Expeditors")
conf = {"idClient": exp, "host": "sftp", "port": 22, "username": "prueba", "password": "mala",
        "root_folder": "/data/xml", "remote_folder": "/upload"}
current = main.must("GET", f"/sftp/connection?client_id={exp}")
if current:
    main.must("PUT", f"/sftp/update/{current['id']}", conf)
    cfg = current["id"]
else:
    cfg = main.must("POST", "/sftp/create", conf)["id"]
r = main.must("POST", f"/sftp/test/{cfg}")
check("contrasena incorrecta se informa", not r["ok"] and "incorrectos" in r["message"], r["message"])
main.must("PUT", f"/sftp/update/{cfg}", {**conf, "host": "sftp.cliente-real.com", "password": "prueba"})
r = main.must("POST", f"/sftp/test/{cfg}")
check("servidor real rechazado en pruebas", not r["ok"] and "simulador" in r["message"], r["message"])
main.must("PUT", f"/sftp/update/{cfg}", {**conf, "password": "prueba"})
r = main.must("POST", f"/sftp/test/{cfg}")
check("probar conexion", r["ok"], r["message"])
for field, value, expected in (
    ("root_folder", "C:/xml/cliente", "Docker"), ("root_folder", "/etc/xml", "dentro de"),
    ("root_folder", "../fuera", "dentro de"), ("remote_folder", "/home/prueba/upload", "no existe"),
):
    s, d = main.call("PUT", f"/sftp/update/{cfg}", {**conf, "password": "", field: value})
    check(f"carpeta rechazada al guardar: {value}", s == 400 and expected in d["detail"], f"{s} {d}")
for value in ("./backup", "expeditors"):
    d = main.must("PUT", f"/sftp/update/{cfg}", {**conf, "password": "", "root_folder": value})
    check(f"carpeta local corta: {value}", d["root_folder"] == "/data/xml/" + value.removeprefix("./"), d["root_folder"])
r = main.must("POST", f"/sftp/test/{cfg}")
check("probar conexion revisa las dos carpetas", r["ok"], r["message"])

live = []


def listen():
    with urllib.request.urlopen(main.url + "/events/stream", timeout=40) as resp:
        for line in resp:
            if line.startswith(b"data:"):
                live.append(json.loads(line[5:]))
                return


import threading

threading.Thread(target=listen, daemon=True).start()
time.sleep(1)
for operation, prefix in (("northbound", "12B"), ("southbound", "82B")):
    s, d = main.call("POST", "/shipment/create", {
        "service_type": "trailer_53ft", "tracking_number": f"W{uuid.uuid4().hex[:7]}".upper(),
        "customer_tracking": prefix + "1234567", "type_operation": operation, "cliente": exp, "origen": "A",
        "destination": "B", "truck": str(main.op["id"]), "trailer_number": "TR1", "plates": "PL1", "state": "TX", "seal": "SE1"})
    check(f"Expeditors {operation}: referencia {prefix} rechazada", s == 400, d)
for operation, prefix in (("northbound", "82B"), ("southbound", "12B")):
    ref = prefix + str(uuid.uuid4().int)[:7]
    tracking = f"X{uuid.uuid4().hex[:7]}".upper()
    s, d = main.call("POST", "/shipment/create", {
        "service_type": "trailer_53ft", "tracking_number": tracking, "customer_tracking": ref,
        "type_operation": operation, "cliente": exp, "origen": "Nuevo Laredo", "destination": "Laredo",
        "truck": str(main.op["id"]), "trailer_number": "TR1", "plates": "PL1", "state": "TX", "seal": "SE1"})
    check(f"Expeditors {operation} ({prefix}): crear embarque", s == 201, s if s == 201 else d)
    if s != 201:
        continue
    if operation == "southbound":
        # Por ahora no se envía XML de southbound: ni envío, ni error, ni alerta.
        errors, messages = len(main.must("GET", "/system/errors")), len(stats()["messages"])
        s, d = main.update(main.ship(tracking), event("departure", 10))
        time.sleep(3)
        sends = [x for x in main.must("GET", "/sftp/sends") if x["reference"] == ref]
        saved = [e for e in main.ship(tracking)["events"] or []]
        check("southbound: guarda el evento sin crear XML", s == 200 and not sends and len(saved) == 1, (s, sends))
        check("southbound: sin error ni alerta", (len(main.must("GET", "/system/errors")), len(stats()["messages"])) == (errors, messages))
        continue
    main.update(main.ship(tracking), event("departure", 10))
    got = []
    for _ in range(30):
        got = [(n, x) for n, x in sftp_files().items() if ref in n]
        if got:
            break
        time.sleep(1)
    check("el XML llega al SFTP", len(got) == 1 and f'ReferenciaExpd="{ref}"' in got[0][1], [n for n, _ in got])
    check("TipoOperacion es 2 (northbound)", len(got) == 1 and 'TipoOperacion="2"' in got[0][1], [x for _, x in got])
    time.sleep(2)
    sends = [x for x in main.must("GET", "/sftp/sends") if x["reference"] == ref]
    check("queda como enviado", [x["status"] for x in sends] == ["sent"], [(x["status"], x["sftp_log"]) for x in sends])
    check("aviso en vivo", bool(live) and live[0]["status"] == "SUCCESS", live)

print("== Destinatarios invalidos")
sys.path.insert(0, "/app")
from service.email import EmailNotificationDispatcher

got = EmailNotificationDispatcher._validate_emails(["a@example.com", "", "mal", " B@example.com "])
check("se omiten solo los invalidos", got == ["a@example.com", "b@example.com"], got)

print("== Falla de correo y alertas de WhatsApp")


def failing_shipment(install, label):
    """Crea un embarque cuyo correo rechaza SES. Devuelve (status, WhatsApp enviados, es error nuevo)."""
    known = any(e["title"].startswith("Correo de") for e in install.must("GET", "/system/errors"))
    tracking = f"F{uuid.uuid4().hex[:7]}".upper()
    cid = install.client(label, [f"ses-falla-{RUN.lower()}@example.com"])
    before = len(stats()["messages"])
    status, _ = install.create(cid, tracking)
    time.sleep(2)
    return status, len(stats()["messages"]) - before, not known


s, sent, is_new = failing_shipment(main, "falla")
check("si falla el correo, el embarque se guarda", s == 201, s)
if is_new:
    check("alerta activada: 1 WhatsApp", sent == 1, stats()["messages"][-1:])
else:
    print("OMITIDA alerta activada: error repetido en 15 min; usa 'down' y 'up' para repetirla")
s, sent, _ = failing_shipment(main, "falla repetida")
check("error repetido: 0 WhatsApp", (s, sent) == (201, 0), (s, sent))
s, sent, _ = failing_shipment(Install(os.environ["API_NO_WHATSAPP"]), "falla sin alerta")
check("alerta desactivada: 0 WhatsApp", (s, sent) == (201, 0), (s, sent))

print("\nErrores registrados:")
for e in main.must("GET", "/system/errors"):
    print("  -", e.get("title"), f"(x{e.get('count')})")
print(f"\n{'TODO BIEN' if not failed else f'{failed} PRUEBA(S) FALLARON'}   Bandeja: http://localhost:18025")
sys.exit(1 if failed else 0)
