"""Revisa por que la Lambda rechaza la llave. Solo lee: no cambia ni envia nada.

Uso: doble clic en check_lambda.bat, o:  python aws/check_lambda.py
Nunca muestra llaves ni tokens. Usa AWS CLI si hay sesion; si no, pide pegar TENANTS.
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
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / "backend" / ".env"
HANDLER = ROOT / "aws" / "assignation_notifier" / "handler.py"
FUNCTION = "xborder_email_notifier"
NEEDED = (
    "TENANTS",
    "SES_SENDER_EMAIL",
    "WHATSAPP_TOKEN",
    "WHATSAPP_PHONE_NUMBER_ID",
    "WHATSAPP_TEMPLATE",
    "WHATSAPP_API_VERSION",
    "SUPPORT_WHATSAPP_TO",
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
        data=b'{"action":"services"}',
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


def check_tenants(raw: str, digest: str) -> None:
    """Explica que tiene mal TENANTS. El contenido es solo un hash, pero no se imprime."""
    text = raw.strip()
    if not text:
        return bad("TENANTS esta vacia")
    try:
        data = json.loads(text)
    except ValueError:
        if re.fullmatch(r"[0-9a-fA-F]{64}", text):
            return bad("TENANTS tiene solo el hash: falta la linea completa {\"prueba\": ...}")
        if text.startswith("TENANTS"):
            return bad("TENANTS incluye el texto 'TENANTS': el valor debe empezar con {")
        if text[0] in "'‘’“”" or "“" in text or "”" in text:
            return bad("TENANTS tiene comillas de mas o curvas")
        if "\n" in text:
            return bad("TENANTS tiene un salto de linea")
        return bad("TENANTS no es JSON valido (revisa llaves y comillas)")
    if not isinstance(data, dict):
        return bad("TENANTS tiene comillas alrededor: el valor debe empezar con {")
    if "key_sha256" in data:
        return bad("TENANTS no tiene el nombre de la empresa: {\"prueba\": {...}}")
    if not data:
        return bad("TENANTS esta vacia: {}")

    found = False
    for number, entry in enumerate(data.values(), 1):
        if not isinstance(entry, dict) or not isinstance(entry.get("key_sha256"), str):
            bad(f"TENANTS: la empresa {number} no tiene key_sha256")
            continue
        value = entry["key_sha256"]
        if value == digest:
            found = True
            services = entry.get("services")
            if services:
                ok(f"TENANTS tiene tu llave (hash {digest[:8]}...), servicios: {services}")
            else:
                bad("TENANTS tiene tu llave pero sin services")
        elif value.strip().lower() == digest:
            bad("El hash de TENANTS es el correcto pero tiene espacios o mayusculas")
        elif re.fullmatch(r"[0-9a-f]{64}", value):
            info(f"La empresa {number} tiene otro hash: {value[:8]}...")
        else:
            bad(f"El key_sha256 de la empresa {number} no es un hash (debe tener 64 caracteres)")
    if not found:
        bad(f"Ningun hash de TENANTS es el de tu llave ({digest[:8]}...)")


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
    if "APIKEY_AWS" in variables:
        info("APIKEY_AWS no se usa en la Lambda: quitala")
    if "TENANTS" in variables:
        check_tenants(variables["TENANTS"], digest)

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
        deployed = package.read("lambda_function.py").decode("utf-8-sig")
    except KeyError:
        return bad("El codigo publicado no tiene lambda_function.py en la raiz")
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        return info(f"No se pudo descargar el codigo publicado ({type(exc).__name__})")
    if same_code(deployed, HANDLER.read_text(encoding="utf-8-sig")):
        ok("El codigo publicado es igual a handler.py")
    elif "TENANTS" not in deployed:
        bad("El codigo publicado es viejo (no usa TENANTS): pega handler.py y Deploy")
    else:
        bad("El codigo publicado es distinto de handler.py: pega handler.py y Deploy")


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
        if status != 200:
            print("\n  Copia el valor de TENANTS de la Lambda, pegalo aqui y Enter (Enter solo = omitir):")
            try:
                value = input("  TENANTS> ")
            except EOFError:
                value = ""
            if value.strip():
                check_tenants(value, digest)
    return 1 if problems else 0


if __name__ == "__main__":
    code = main()
    print("\nRESULTADO")
    for problem in problems:
        print(f"  - {problem}")
    if not problems:
        print("  Todo correcto.")
    sys.exit(code)
