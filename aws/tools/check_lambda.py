"""Revisa por que la Lambda rechaza la llave. Solo lee: no cambia ni envia nada.

Uso: doble clic en check_lambda.bat, o:  python aws/tools/check_lambda.py
Nunca muestra llaves ni tokens. Con sesion de AWS CLI revisa tambien la Lambda y la tabla DynamoDB.
"""

import ast
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from package import PACKAGES

ROOT = Path(__file__).resolve().parent.parent.parent
ENV_FILE = ROOT / "backend" / ".env"
FUNCTION = "xborder_email_notifier"
DEFAULT_TABLE = "xborder_tenants"
NEEDED = (
    "SES_SENDER_EMAIL",
    "WHATSAPP_TOKEN",
    "WHATSAPP_PHONE_NUMBER_ID",
    "WHATSAPP_TEMPLATE",
    "WHATSAPP_API_VERSION",
    "SUPPORT_WHATSAPP_TO",
    "SUPPORT_EMAIL_TO",
)
problems: list[str] = []


def ok(text: str) -> None:
    print(f"  [OK]    {text}")


def bad(text: str) -> None:
    problems.append(text)
    print(f"  [ERROR] {text}")


def info(text: str) -> None:
    print(f"  [?]     {text}")


def read_env() -> dict[str, str]:
    values: dict[str, str] = {}
    for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            name, value = line.split("=", 1)
            values[name.strip()] = value.strip().strip("\"'")
    return values


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):  # la llave no se reenvia a otra direccion
        return None


def call_api(url: str, key: str) -> tuple[int, str]:
    request = urllib.request.Request(
        url,
        data=b'{"action":"status"}',
        headers={"x-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.build_opener(_NoRedirect).open(request, timeout=20) as reply:
            return reply.status, reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except OSError as exc:
        return 0, type(exc).__name__


def check_table(table: str, region: str, digest: str) -> None:
    """Busca la llave (solo su hash) en DynamoDB y muestra el estado de su empresa."""
    key = json.dumps({"pk": {"S": f"TOKEN#{digest}"}, "sk": {"S": "META"}})
    token = aws("dynamodb", "get-item", "--table-name", table, "--key", key, region=region)
    if token is None:
        return bad(f"No se pudo leer la tabla {table} en {region} (existe? permisos?)")
    item = token.get("Item")
    if not item:
        return bad(f"Tu llave no esta en {table} (hash {digest[:8]}...): pide una nueva con rotate")
    ok(f"La llave esta en {table} (hash {digest[:8]}...)")
    tenant = item["tenant_id"]["S"]
    key = json.dumps({"pk": {"S": f"COMPANY#{tenant}"}, "sk": {"S": "STATE"}})
    company = (aws("dynamodb", "get-item", "--table-name", table, "--key", key, region=region) or {}).get("Item")
    if not company:
        return bad("La llave apunta a una empresa que no existe")
    name = company.get("company_name", {}).get("S", "?")
    expires = int(company.get("expiration_date", {}).get("N", "0"))
    services = sorted(s["S"] for s in company.get("services", {}).get("L", []))
    ok(f"Empresa: {name}, servicios: {services}")
    if not company.get("active", {}).get("BOOL"):
        bad("La empresa esta suspendida o vencida: renew / activate")
    when = datetime.fromtimestamp(expires, tz=timezone.utc).strftime("%Y-%m-%d")
    (ok if expires > datetime.now(timezone.utc).timestamp() else bad)(f"Vigente hasta {when}")


def aws(*args: str, region: str = "") -> dict | None:
    exe = shutil.which("aws")
    if not exe:
        return None
    command = [exe, *args, "--output", "json", "--no-cli-pager"]
    if region:
        command += ["--region", region]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        return json.loads(result.stdout) if result.returncode == 0 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def same_code(first: str, second: str) -> bool:
    """Compara el codigo sin contar formato ni comentarios (no lo ejecuta)."""
    try:
        return ast.dump(ast.parse(first)) == ast.dump(ast.parse(second))
    except (SyntaxError, ValueError):
        return False


def check_function(name: str, region: str, digest: str) -> None:
    config = aws("lambda", "get-function-configuration", "--function-name", name, region=region)
    if config is None:
        return bad(f"No se pudo leer la Lambda {name} en {region} (region, cuenta o permisos)")
    ok(f"Lambda {name.split(':')[-1] if ':' in name else name} encontrada en {region}")
    if config.get("Handler") == "lambda_function.lambda_handler":
        ok("Handler: lambda_function.lambda_handler")
    else:
        bad(f"Handler es {config.get('Handler')}: debe ser lambda_function.lambda_handler")
    timeout = config.get("Timeout", 0)
    (ok if timeout >= 15 else bad)(f"Timeout: {timeout} s (se recomienda 15)")

    variables = (config.get("Environment") or {}).get("Variables") or {}
    for variable in NEEDED:
        if variable not in variables:
            similar = [v for v in variables if v.strip().upper() == variable]
            bad(f"Falta la variable {variable}" + (f" (hay una parecida: '{similar[0]}')" if similar else ""))
        elif not variables[variable].strip():
            bad(f"La variable {variable} esta vacia")
    for old in ("APIKEY_AWS", "TENANTS", "LAMBDA_API_TOKEN"):
        if old in variables:
            info(f"{old} ya no se usa en la Lambda: quitala")
    check_table(variables.get("DYNAMODB_TABLE") or DEFAULT_TABLE, region, digest)

    concurrency = aws("lambda", "get-function-concurrency", "--function-name", name, region=region) or {}
    if concurrency.get("ReservedConcurrentExecutions") == 0:
        bad("La Lambda esta detenida (Throttle): usa 'Use unreserved account concurrency'")

    detail = aws("lambda", "get-function", "--function-name", name, region=region)
    location = ((detail or {}).get("Code") or {}).get("Location")
    if not location:
        return info("No se pudo leer el codigo publicado")
    try:
        with urllib.request.urlopen(location, timeout=60) as reply:
            package = zipfile.ZipFile(io.BytesIO(reply.read()))
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        return info(f"No se pudo descargar el codigo publicado ({type(exc).__name__})")
    fix = "arma el zip (python aws/tools/package.py) y subelo: Code > Upload from > .zip"
    names = set(package.namelist())
    if "store.py" not in names:
        return bad(f"El codigo publicado es viejo (sin DynamoDB): {fix}")
    different = [
        target
        for target, source in PACKAGES["notifier"].items()
        if target not in names
        or not same_code(package.read(target).decode("utf-8-sig"), source.read_text(encoding="utf-8-sig"))
    ]
    if different:
        bad(f"El codigo publicado es distinto en {', '.join(different)}: {fix}")
    else:
        ok("El codigo publicado es igual al de aws/assignation_notifier")


def check_gateway(url: str, region: str) -> str:
    """Revisa el HTTP API y devuelve la funcion a la que llama."""
    api = (urlsplit(url).hostname or "").split(".")[0]
    path = urlsplit(url).path
    routes = aws("apigatewayv2", "get-routes", "--api-id", api, region=region)
    if routes is None:
        info("No se pudo leer el HTTP API (puede ser REST API o faltar permisos)")
        return FUNCTION
    stages = aws("apigatewayv2", "get-stages", "--api-id", api, region=region) or {}
    paths = {path}
    for stage in stages.get("Items", []):
        prefix = f"/{stage.get('StageName')}"
        if path.startswith(f"{prefix}/"):
            paths.add(path[len(prefix):])
    for route in routes.get("Items", []):
        method, _, route_path = route.get("RouteKey", "").partition(" ")
        if method not in ("POST", "ANY") or route_path not in paths:
            continue
        ok(f"Ruta: {route['RouteKey']}")
        if route.get("AuthorizationType", "NONE") != "NONE" or route.get("ApiKeyRequired"):
            bad("La ruta pide autorizacion de AWS: debe quedar sin autorizador")
        target = route.get("Target", "").removeprefix("integrations/")
        integration = aws(
            "apigatewayv2", "get-integration", "--api-id", api, "--integration-id", target, region=region
        ) or {}
        match = re.search(r"arn:aws[\w-]*:lambda:([\w-]+):\d+:function:([\w-]+)(?::([\w$-]+))?", integration.get("IntegrationUri", ""))
        if not match:
            info("No se pudo leer a que Lambda llama la ruta")
            return FUNCTION
        target_region, name, alias = match.groups()
        (ok if name == FUNCTION else bad)(f"La API llama a: {name}")
        if target_region != region:
            bad(f"La API llama a otra region: {target_region}")
        if alias and alias != "$LATEST":
            bad(f"La API llama a la version '{alias}', no a la ultima")
        return name
    bad(f"El API no tiene una ruta POST para {path}")
    return FUNCTION


def main() -> int:
    print("\n1. backend/.env")
    if not ENV_FILE.exists():
        bad(f"No existe {ENV_FILE}")
        return 1
    env = read_env()
    url, key = env.get("ENDPOINT_AWS", ""), env.get("APIKEY_AWS", "")
    digest = hashlib.sha256(key.encode()).hexdigest()
    host = urlsplit(url).hostname or ""
    if urlsplit(url).scheme == "https" and host.endswith(".amazonaws.com"):
        ok("ENDPOINT_AWS")
    else:
        bad("ENDPOINT_AWS falta o no es una URL https de amazonaws.com")
    if not key:
        bad("Falta APIKEY_AWS")
    elif re.fullmatch(r"[0-9a-fA-F]{64}", key):
        bad("APIKEY_AWS tiene un hash: debe ser la llave (43 caracteres)")
    else:
        ok(f"APIKEY_AWS: {len(key)} caracteres, hash {digest[:8]}...")
    if problems:
        return 1

    print("\n2. Llamada real (no envia mensajes)")
    status, body = call_api(url, key)
    if status == 200:
        ok(f"La llave funciona: {body[:100]}")
    else:
        bad(f"Respuesta {status}: {body[:150].replace(key, '***')}")

    print("\n3. AWS")
    parts = host.split(".")
    region = parts[2] if len(parts) > 2 else ""
    if aws("sts", "get-caller-identity") is not None:
        check_function(check_gateway(url, region), region, digest)
    else:
        info("AWS CLI sin sesion. Para la revision completa: aws login  (o aws configure)")
    return 1 if problems else 0


if __name__ == "__main__":
    code = main()
    print("\nRESULTADO")
    for problem in problems:
        print(f"  - {problem}")
    if not problems:
        print("  Todo correcto.")
    sys.exit(code)
