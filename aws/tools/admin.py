"""Administración de empresas desde tu PC, por la API de administración (Cognito + MFA).

Reemplaza al CLI que usaba tus credenciales de AWS: todo pasa por la misma puerta que usará la
app de administración, con tu usuario del grupo "admins", contraseña y código de MFA.

    python aws/tools/admin.py setup                 (una vez, tras sam deploy)
    python aws/tools/admin.py list
    python aws/tools/admin.py show     --rfc ABC010101AB1
    python aws/tools/admin.py register --rfc ABC010101AB1 --name "Transportes X" --scac ABCD --email it@x.com
        [--expires YYYY-MM-DD] [--max-users 15] [--max-emails 12000] [--services email whatsapp]
    python aws/tools/admin.py renew    --rfc ABC010101AB1 [--months 1]   (misma llave, mes siguiente)
    python aws/tools/admin.py revoke   --rfc ABC010101AB1
    python aws/tools/admin.py activate --rfc ABC010101AB1
    python aws/tools/admin.py update   --rfc ABC010101AB1 [--max-users N] [--max-emails N] [--services ...] [--email x]
    python aws/tools/admin.py rotate   --rfc ABC010101AB1   (solo si la llave se filtró)
    python aws/tools/admin.py shell                  (un inicio de sesión, varios comandos)

La llave de una empresa nunca se muestra: llega por correo a su onboarding_email.
"""

import argparse
import getpass
import json
import shlex
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CONFIG = Path(__file__).resolve().parent / "admin.json"  # en .gitignore
STACK = "xborder-admin"
FIELDS = ("region", "user_pool_id", "client_id", "api_url")


# ---------------------------------------------------------------- configuración


def setup(stack: str) -> int:
    """Lee las salidas de sam deploy (solo lectura) o las pide. No son secretos."""
    values: dict[str, str] = {}
    try:
        out = subprocess.run(
            ["aws", "cloudformation", "describe-stacks", "--stack-name", stack, "--output", "json", "--no-cli-pager"],
            capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL,
        )
        if out.returncode == 0:
            stack_info = json.loads(out.stdout)["Stacks"][0]
            outputs = {o["OutputKey"]: o["OutputValue"] for o in stack_info.get("Outputs", [])}
            values = {
                "region": stack_info["StackId"].split(":")[3],
                "user_pool_id": outputs.get("UserPoolId", ""),
                "client_id": outputs.get("AppClientId", ""),
                "api_url": outputs.get("AdminApiUrl", ""),
            }
            print(f"Datos leídos del stack {stack}.")
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        pass
    for field in FIELDS:
        if not values.get(field):
            values[field] = input(f"{field}: ").strip()
    if not values["api_url"].startswith("https://"):
        print("api_url debe empezar con https://")
        return 1
    CONFIG.write_text(json.dumps(values, indent=2), encoding="utf-8")
    print(f"Guardado en {CONFIG}")
    return 0


def load_config() -> dict:
    if not CONFIG.exists():
        sys.exit("Falta la configuración: ejecuta  python aws/tools/admin.py setup")
    return json.loads(CONFIG.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- inicio de sesión (Cognito)


def _ask_new_password() -> str:
    print("Primera vez: elige tu contraseña (12+ caracteres, mayúscula, minúscula, número y símbolo).")
    while True:
        first = getpass.getpass("Contraseña nueva: ")
        if first and first == getpass.getpass("Repítela: "):
            return first
        print("No coinciden, intenta otra vez.")


def _show_mfa(email: str, secret: str) -> None:
    """Código QR en la terminal para la app de autenticación. Se genera aquí: la clave no se
    manda a ningún sitio web (un generador de QR en línea la vería)."""
    uri = f"otpauth://totp/XBorder:{urllib.parse.quote(email)}?secret={secret}&issuer=XBorder"
    print("\nActiva el MFA: en tu app de autenticación (Google Authenticator, Microsoft Authenticator,")
    print("Authy...) toca 'Agregar cuenta' y escanea este código:\n")
    try:
        import qrcode

        qr = qrcode.QRCode(border=2)
        qr.add_data(uri)
        qr.print_ascii(invert=True)
    except ImportError:
        print("(Para ver el código QR: pip install qrcode)")
    print(f"\nSi no puedes escanear, escribe esta clave a mano: {secret}")


def login(cfg: dict) -> str:
    """Access token de Cognito. La contraseña no sale de esta PC (SRP)."""
    import boto3
    from botocore import UNSIGNED
    from botocore.config import Config
    from pycognito.aws_srp import AWSSRP

    client = boto3.client("cognito-idp", region_name=cfg["region"], config=Config(signature_version=UNSIGNED))
    email = input("Correo de administrador: ").strip()
    srp = AWSSRP(email, getpass.getpass("Contraseña: "), cfg["user_pool_id"], cfg["client_id"], client=client)
    auth = srp.get_auth_params()
    try:
        reply = client.initiate_auth(AuthFlow="USER_SRP_AUTH", AuthParameters=auth, ClientId=cfg["client_id"])
        user = reply["ChallengeParameters"]["USER_ID_FOR_SRP"]
        reply = client.respond_to_auth_challenge(
            ClientId=cfg["client_id"],
            ChallengeName="PASSWORD_VERIFIER",
            ChallengeResponses=srp.process_challenge(reply["ChallengeParameters"], auth),
        )
        while "AuthenticationResult" not in reply:
            name, session = reply["ChallengeName"], reply["Session"]
            base = {"ClientId": cfg["client_id"], "ChallengeName": name, "Session": session}
            if name == "NEW_PASSWORD_REQUIRED":
                answer = {"USERNAME": user, "NEW_PASSWORD": _ask_new_password()}
            elif name == "MFA_SETUP":
                token = client.associate_software_token(Session=session)
                _show_mfa(email, token["SecretCode"])
                verified = client.verify_software_token(
                    Session=token["Session"], UserCode=input("Código de 6 dígitos: ").strip(),
                    FriendlyDeviceName="xborder-admin",
                )
                base["Session"] = verified["Session"]
                answer = {"USERNAME": user}
            elif name == "SOFTWARE_TOKEN_MFA":
                answer = {"USERNAME": user, "SOFTWARE_TOKEN_MFA_CODE": input("Código MFA: ").strip()}
            elif name == "SELECT_MFA_TYPE":
                answer = {"USERNAME": user, "ANSWER": "SOFTWARE_TOKEN_MFA"}
            else:
                sys.exit(f"Paso de inicio de sesión no soportado: {name}")
            reply = client.respond_to_auth_challenge(**base, ChallengeResponses=answer)
    except client.exceptions.NotAuthorizedException:
        sys.exit("Correo o contraseña incorrectos.")
    except (client.exceptions.CodeMismatchException, client.exceptions.EnableSoftwareTokenMFAException):
        sys.exit("Código MFA incorrecto.")
    return reply["AuthenticationResult"]["AccessToken"]


# ---------------------------------------------------------------- API de administración


def call(cfg: dict, token: str, method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
    request = urllib.request.Request(
        cfg["api_url"].rstrip("/") + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as reply:
            return reply.status, json.loads(reply.read() or b"{}")
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read() or b"{}")
        except ValueError:
            return exc.code, {"error": f"HTTP {exc.code}"}


def _date(ts) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d") if ts else "-"


def _print_list(companies: list[dict]) -> None:
    if not companies:
        print("Sin empresas.")
        return
    print(f"{'RFC':<14}{'SCAC':<6}{'EMPRESA':<30}{'VENCE':<12}{'ESTADO':<11}{'USUARIOS':<10}CORREOS (mes)")
    for c in companies:
        state = "vencida" if c.get("expired") else ("activa" if c.get("active") else "suspendida")
        print(
            f"{c['rfc']:<14}{c['scac']:<6}{c['company_name'][:28]:<30}{_date(c.get('expiration_date')):<12}"
            f"{state:<11}{c.get('active_users', 0)}/{c.get('max_users', 0):<8}"
            f"{c.get('emails_sent', 0)}/{c.get('max_emails', 0)} ({c.get('cycle_month') or '-'})"
        )


def _rfc(value: str) -> str:
    return urllib.parse.quote(value.strip().upper(), safe="")


def run(args: argparse.Namespace, cfg: dict, token: str) -> int:
    cmd = args.command
    if cmd == "list":
        status, body = call(cfg, token, "GET", "/companies")
        if status == 200:
            _print_list(body.get("companies", []))
            return 0
    elif cmd == "show":
        status, body = call(cfg, token, "GET", f"/companies/{_rfc(args.rfc)}")
    elif cmd == "register":
        status, body = call(cfg, token, "POST", "/companies", {
            "rfc": args.rfc, "company_name": args.name, "scac": args.scac, "onboarding_email": args.email,
            "expiration_date": args.expires, "max_users": args.max_users, "max_emails": args.max_emails,
            "services": args.services,
        })
    elif cmd == "renew":
        status, body = call(cfg, token, "POST", f"/companies/{_rfc(args.rfc)}/renew", {"months": args.months})
    elif cmd in ("revoke", "activate"):
        status, body = call(cfg, token, "POST", f"/companies/{_rfc(args.rfc)}/{cmd}", {})
    elif cmd == "rotate":
        if input(f"¿Cambiar la llave de {args.rfc.upper()}? La actual deja de servir (escribe SI): ").strip() != "SI":
            print("Cancelado.")
            return 0
        status, body = call(cfg, token, "POST", f"/companies/{_rfc(args.rfc)}/rotate-token", {})
    else:  # update
        changes = {k: v for k, v in (("max_users", args.max_users), ("max_emails", args.max_emails),
                                     ("services", args.services), ("onboarding_email", args.email)) if v is not None}
        status, body = call(cfg, token, "PATCH", f"/companies/{_rfc(args.rfc)}", changes)

    if "expiration_date" in body:
        body = {**body, "vence": _date(body["expiration_date"])}
    print(json.dumps(body, ensure_ascii=False, indent=2))
    return 0 if status < 400 else 1


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("setup").add_argument("--stack", default=STACK)
    sub.add_parser("shell")
    sub.add_parser("list")
    reg = sub.add_parser("register")
    reg.add_argument("--rfc", required=True)
    reg.add_argument("--name", required=True)
    reg.add_argument("--scac", required=True)
    reg.add_argument("--email", required=True, help="correo de alta: recibe la llave")
    reg.add_argument("--expires", help="YYYY-MM-DD (por defecto, un mes)")
    reg.add_argument("--max-users", type=int, default=15)
    reg.add_argument("--max-emails", type=int, default=12_000)
    reg.add_argument("--services", nargs="+", default=["email", "whatsapp"])
    for name in ("show", "revoke", "activate", "rotate"):
        sub.add_parser(name).add_argument("--rfc", required=True)
    ren = sub.add_parser("renew")
    ren.add_argument("--rfc", required=True)
    ren.add_argument("--months", type=int, default=1)
    upd = sub.add_parser("update")
    upd.add_argument("--rfc", required=True)
    upd.add_argument("--max-users", type=int)
    upd.add_argument("--max-emails", type=int)
    upd.add_argument("--services", nargs="+")
    upd.add_argument("--email")
    return p


def main() -> int:
    p = parser()
    args = p.parse_args()
    if args.command == "setup":
        return setup(args.stack)
    cfg = load_config()
    token = login(cfg)
    if args.command != "shell":
        return run(args, cfg, token)
    print("Sesión iniciada (dura 60 min). Escribe un comando sin 'python aws/tools/admin.py', o 'salir'.")
    while True:
        try:
            line = input("xborder> ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        if line in ("salir", "exit", "quit"):
            return 0
        if not line:
            continue
        try:
            sub_args = p.parse_args(shlex.split(line))
        except SystemExit:
            continue
        if sub_args.command in ("setup", "shell"):
            print("Ese comando no se usa dentro del shell.")
            continue
        run(sub_args, cfg, token)


if __name__ == "__main__":
    sys.exit(main())
