"""Prueba de correos y WhatsApp de punta a punta. Usa solo el entorno docker-compose.e2e.yml."""

import email
import email.policy
import importlib.util
import json
import os
import random
import re
import string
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
check("llave desconocida rechazada", lambda_post("incorrecta", mail)[0] == 403)
check("sin llave rechazada", request("POST", LAMBDA, mail)[0] == 403)
check("correo incompleto rechazado", lambda_post("test-full-key", {"to": []})[0] == 400)
check("WhatsApp incompleto rechazado", lambda_post("test-full-key", {"channel": "whatsapp", "params": ["x"]})[0] == 400)
check("canal desconocido rechazado", lambda_post("test-full-key", {"channel": "sms"})[0] == 400)
s, d = lambda_post("test-full-key", {"channel": "whatsapp", "params": ["meta-falla", "b", "c"]})
check("rechazo de Meta se informa", s == 502 and "131030" in d["detail"], d)

print("== Empresas en DynamoDB (registry, cuotas, vigencia, llaves)")
sys.path[:0] = ["/aws/assignation_notifier", "/aws/tenants"]
import email_sender  # noqa: E402
import registry  # noqa: E402
import store  # noqa: E402

token_mails = []


class RecordSES:
    """SES falso para los correos de alta: solo los guarda."""

    def send_email(self, Source, Destination, Message):
        token_mails.append({"to": Destination["ToAddresses"], "html": Message["Body"]["Html"]["Data"]})
        return {"MessageId": "e2e"}


email_sender.ses_client = RecordSES()
spec = importlib.util.spec_from_file_location("admin_app", "/aws/admin_api/handler.py")
admin_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(admin_app)


def company(rfc):
    return registry.get_company(rfc)[1]


def set_fields(rfc, **fields):
    names = {f"#{k}": k for k in fields}
    store.update(store.company_key(company(rfc)["tenant_id"]),
                 "SET " + ", ".join(f"#{k} = :{k}" for k in fields),
                 {f":{k}": v for k, v in fields.items()}, names=names)


def letters(n):
    return "".join(random.choice(string.ascii_uppercase) for _ in range(n))


RFC = f"{letters(3)}{random.randint(0, 999999):06}{RUN[:3]}"
key = f"e2e-key-{RUN.lower()}"
data = {"rfc": RFC, "company_name": f"Transportes Prueba {RUN}", "scac": letters(4),
        "onboarding_email": f"alta-{RUN.lower()}@example.com"}
s, d = registry.register_company(data, actor="e2e", token=key)
check("alta de empresa", s == 201 and d["max_users"] == 15 and d["max_emails"] == 12000
      and d["services"] == ["email", "whatsapp"], (s, d))
check("la respuesta no trae la llave ni su hash", key not in json.dumps(d) and store.hash_token(key) not in json.dumps(d))
check("la llave llega al correo de alta", bool(token_mails) and token_mails[-1]["to"] == [data["onboarding_email"]]
      and key in token_mails[-1]["html"])
for label, change, field in (
    ("RFC", {"scac": letters(4), "company_name": f"Otra {RUN}"}, "RFC"),
    ("SCAC", {"rfc": f"{letters(4)}900101{RUN[:3]}", "company_name": f"Otra {RUN}"}, "SCAC"),
    ("nombre", {"rfc": f"{letters(4)}900101{RUN[:3]}", "scac": letters(4),
                "company_name": f"  transportes  PRUEBA, {RUN.lower()}"}, "nombre de empresa"),
):
    s, d = registry.register_company({**data, **change})
    check(f"repetido en DynamoDB: {label}", s == 409 and d.get("fields") == [field], (s, d))
check("RFC no valido rechazado", registry.register_company({**data, "rfc": "XX"})[0] == 400)

s, d = lambda_post(key, {"action": "status"})
check("estado de la empresa", s == 200 and d["services"] == ["email", "whatsapp"] and d["max_users"] == 15, d)

registry.update_company(RFC, {"max_emails": 2})
many = [f"q{n}-{RUN.lower()}@example.com" for n in range(1, 5)]
s, _ = lambda_post(key, {**mail, "to": many})
check("cuota: un envio a 4 destinatarios cuenta 1", s == 200 and company(RFC)["emails_sent"] == 1, s)
s, _ = lambda_post(key, {**mail, "to": many[:1]})
s2, d2 = lambda_post(key, {**mail, "to": many[:1]})
check("cuota: 2 envios si, el tercero no (429)", (s, s2) == (200, 429) and company(RFC)["emails_sent"] == 2,
      (s, s2, d2))
set_fields(RFC, cycle_month="2000-01")
s, _ = lambda_post(key, {**mail, "to": [f"q4-{RUN.lower()}@example.com"]})
fresh = company(RFC)
check("mes nuevo reinicia el contador", s == 200 and fresh["emails_sent"] == 1 and fresh["cycle_month"] != "2000-01",
      (s, fresh["emails_sent"], fresh["cycle_month"]))
s, _ = lambda_post(key, {**mail, "to": [f"ses-falla-{RUN.lower()}@example.com"]})
check("si SES falla, no cuenta el correo", s == 502 and company(RFC)["emails_sent"] == 1, s)
registry.update_company(RFC, {"max_emails": 12000})

registry.update_company(RFC, {"max_users": 2})
s1, d1 = lambda_post(key, {"action": "users", "active_users": 3})
s2, _ = lambda_post(key, {"action": "users", "active_users": 2})
check("usuarios: 3 de 2 rechazado (409), 2 de 2 aceptado", (s1, s2) == (409, 200) and d1.get("max_users") == 2, d1)
check("usuarios: dato no valido", lambda_post(key, {"action": "users", "active_users": "x"})[0] == 400)
registry.update_company(RFC, {"max_users": 15})

set_fields(RFC, expiration_date=int(time.time()) - 60)
s, d = lambda_post(key, mail)
check("vigencia vencida: 403 y la empresa queda inactiva", s == 403 and "vencido" in d["error"]
      and company(RFC)["active"] is False, (s, d))
check("no se reactiva una empresa vencida", registry.set_active(RFC, True)[0] == 409)
s, d = registry.renew(RFC, 1)
check("renovar: activa, vigente y misma llave", s == 200 and d["active"] and not d["expired"]
      and lambda_post(key, {"action": "status"})[0] == 200, (s, d))
registry.set_active(RFC, False)
s, d = lambda_post(key, {"action": "status"})
check("suspendida: 403", s == 403 and "suspendido" in d["error"], d)
registry.set_active(RFC, True)
check("reactivada", lambda_post(key, {"action": "status"})[0] == 200)

new_key = f"e2e-new-{RUN.lower()}"
s, d = registry.rotate_token(RFC, token=new_key)
check("llave nueva: la anterior deja de servir", s == 200 and lambda_post(key, {"action": "status"})[0] == 403
      and lambda_post(new_key, {"action": "status"})[0] == 200 and new_key in token_mails[-1]["html"], (s, d))

print("== API de administracion (Cognito simulado)")


def admin_call(route, rfc="", body=None, groups="[admins]"):
    claims = {"cognito:groups": groups, "email": "dueno@example.com"}
    event = {"routeKey": route, "pathParameters": {"rfc": rfc} if rfc else None, "body": json.dumps(body or {}),
             "requestContext": {"authorizer": {"jwt": {"claims": claims}}}}
    reply = admin_app.lambda_handler(event, None)
    return reply["statusCode"], json.loads(reply["body"])


check("sin grupo admins: 403", admin_call("GET /companies", groups="[otros]")[0] == 403)
check("sin claims: 403", admin_app.lambda_handler({"routeKey": "GET /companies"}, None)["statusCode"] == 403)
s, d = admin_call("GET /companies")
check("lista de empresas", s == 200 and any(c["rfc"] == RFC for c in d["companies"]), s)
check("la lista no trae hashes", "token_hash" not in json.dumps(d) and store.hash_token(new_key) not in json.dumps(d))
s, d = admin_call("POST /companies/{rfc}/renew", RFC, {"months": 2})
check("renovar desde la API (queda quien lo hizo)", s == 200 and d["updated_by"] == "dueno@example.com", d)
s, d = admin_call("PATCH /companies/{rfc}", RFC, {"rfc": "OTRO"})
check("RFC no se edita", s == 400, d)
check("empresa inexistente: 404", admin_call("GET /companies/{rfc}", "NOEX000000AAA")[0] == 404)
check("ruta desconocida: 404", admin_call("DELETE /companies/{rfc}", RFC)[0] == 404)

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
from stdnum.mx import rfc as rfc_check  # noqa: E402

limit_rfc = f"PRUE900101{RUN[:2]}"
limit_rfc += rfc_check.calc_check_digit(limit_rfc)  # RFC nuevo en cada corrida
set_fields("COM010101AB2", max_users=1)
s, d = main.call("POST", "/employees/create", {**csr, "rfc": limit_rfc})
check("limite de usuarios contratado (409, no se guarda)", s == 409 and "Límite de usuarios" in d["detail"], f"{s} {d}")
set_fields("COM010101AB2", max_users=15)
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

print("== Licencia: se avisa al usuario, no a soporte")
import time as _t  # noqa: E402

FULL = "COM010101AB2"
state = lambda refresh=True: main.must("GET", "/system/service-status" + ("?refresh=true" if refresh else ""))  # noqa: E731
d = state()
check("licencia vigente: sin aviso", d["state"] == "ok" and d["severity"] == "ok" and d["daysLeft"] > 7, d)
set_fields(FULL, expiration_date=int(_t.time()) + 3 * 86400)
d = state()
check("licencia por vencer: aviso amarillo", d["state"] == "expiring" and d["severity"] == "warning" and d["daysLeft"] == 3, d)
set_fields(FULL, emails_sent=12000, cycle_month=_t.strftime("%Y-%m", _t.gmtime()))
d = state()
check("limite de correos: aviso rojo", d["state"] == "email_quota" and d["severity"] == "error", d)
set_fields(FULL, emails_sent=0)
errors, messages = len(main.must("GET", "/system/errors")), len(stats()["messages"])
set_fields(FULL, expiration_date=int(_t.time()) - 60)
lic_to = f"licencia-{RUN.lower()}@example.com"
s, _ = main.create(main.client("Licencia", [lic_to]), f"LC{RUN}")
_t.sleep(2)
d = state(refresh=False)
check("licencia vencida: el embarque se guarda", s == 201, s)
check("licencia vencida: aviso rojo sin consultar de nuevo", d["state"] == "expired" and d["severity"] == "error"
      and "venció" in d["message"] and d["daysLeft"] is None, d)
check("licencia vencida: sin error de servidor ni alerta",
      (len(main.must("GET", "/system/errors")), len(stats()["messages"])) == (errors, messages))
check("licencia vencida: el correo no sale", len(inbox(lic_to)) == 0)
set_fields(FULL, expiration_date=int(_t.time()) + 30 * 86400, active=True)
d = state()
check("licencia renovada: el aviso desaparece", d["state"] == "ok", d)
set_fields(FULL, active=False)
check("licencia suspendida", state()["state"] == "suspended")
set_fields(FULL, active=True)
check("usuario sin sesion no ve el estado", request("GET", main.url + "/system/service-status")[0] == 401)

print("== Ambiente y consulta de servicios")
health = request("GET", main.url + "/health")[1]
check("el backend sabe que es pruebas", health.get("environment") == "testing", health)
before = stats()
s, d = lambda_post("test-full-key", {"action": "services"})
check("servicios de la llave completa", s == 200 and d["services"] == ["email", "whatsapp"], d)
s, d = lambda_post("test-email-key", {"action": "services"})
check("servicios de la llave solo-correo", s == 200 and d["services"] == ["email"], d)
check("el backend informo sus usuarios", lambda_post("test-full-key", {"action": "status"})[1]["active_users"] >= 1)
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
    """Crea un embarque cuyo correo rechaza SES.

    Devuelve (status, WhatsApp enviados, correos a soporte, es error nuevo)."""
    known = any(e["title"].startswith("Correo de") for e in install.must("GET", "/system/errors"))
    tracking = f"F{uuid.uuid4().hex[:7]}".upper()
    cid = install.client(label, [f"ses-falla-{RUN.lower()}@example.com"])
    before, mails = len(stats()["messages"]), len(inbox(SUPPORT))
    status, _ = install.create(cid, tracking)
    time.sleep(2)
    return status, len(stats()["messages"]) - before, len(inbox(SUPPORT)) - mails, not known


SUPPORT = "soporte@example.com"


s, sent, mailed, is_new = failing_shipment(main, "falla")
check("si falla el correo, el embarque se guarda", s == 201, s)
if is_new:
    check("alerta activada: 1 WhatsApp", sent == 1, stats()["messages"][-1:])
    got = inbox(SUPPORT)
    check("alerta activada: 1 correo a soporte (destino de la Lambda)", mailed == 1, mailed)
    check("el asunto dice la empresa segun AWS", bool(got) and "Completa Pruebas (COM010101AB2)" in subject(got), subject(got))
else:
    print("OMITIDA alerta activada: error repetido en 15 min; usa 'down' y 'up' para repetirla")
s, sent, mailed, _ = failing_shipment(main, "falla repetida")
check("error repetido: 0 WhatsApp y 0 correos", (s, sent, mailed) == (201, 0, 0), (s, sent, mailed))
s, sent, mailed, _ = failing_shipment(Install(os.environ["API_NO_WHATSAPP"]), "falla sin alerta")
check("licencia solo de correo: 0 WhatsApp, 1 correo a soporte", (s, sent, mailed) == (201, 0, 1), (s, sent, mailed))
s, d = lambda_post("test-full-key", {"channel": "support_email", "subject": "x", "html": "<p>x</p>", "to": ["otro@x.com"]})
check("el correo de soporte no se puede desviar", s == 200 and not inbox("otro@x.com"), (s, d))

print("\nErrores registrados:")
for e in main.must("GET", "/system/errors"):
    print("  -", e.get("title"), f"(x{e.get('count')})")
print(f"\n{'TODO BIEN' if not failed else f'{failed} PRUEBA(S) FALLARON'}   Bandeja: http://localhost:18025")
sys.exit(1 if failed else 0)
