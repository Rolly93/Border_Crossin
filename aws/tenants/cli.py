"""Administra las empresas que pueden usar la Lambda de avisos. Solo para el dueño.

Usa tus credenciales de AWS (aws configure / aws login). Variables: AWS_REGION (us-east-1),
DYNAMODB_TABLE (xborder_tenants), SES_SENDER_EMAIL (remitente verificado en SES).

    python aws/tenants/cli.py register --rfc ABC010101AB1 --name "Transportes X" --scac ABCD --email it@x.com
        [--expires YYYY-MM-DD] [--max-users 15] [--max-emails 12000] [--services email whatsapp]
    python aws/tenants/cli.py list
    python aws/tenants/cli.py show   --rfc ABC010101AB1
    python aws/tenants/cli.py renew  --rfc ABC010101AB1 [--months 1]
    python aws/tenants/cli.py revoke --rfc ABC010101AB1
    python aws/tenants/cli.py activate --rfc ABC010101AB1
    python aws/tenants/cli.py rotate --rfc ABC010101AB1
    python aws/tenants/cli.py update --rfc ABC010101AB1 [--max-users N] [--max-emails N]
        [--services ...] [--email nuevo@x.com]

La llave se envía por correo a la empresa; nunca se muestra aquí.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

AWS_DIR = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(AWS_DIR / "tenants"), str(AWS_DIR / "assignation_notifier")]

import registry  # noqa: E402


def _date(ts) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d") if ts else "-"


def _print_list(body: dict) -> None:
    rows = body["companies"]
    if not rows:
        print("Sin empresas.")
        return
    print(f"{'RFC':<14}{'SCAC':<6}{'EMPRESA':<30}{'VENCE':<12}{'ESTADO':<11}{'USUARIOS':<10}CORREOS (mes)")
    for c in rows:
        state = "vencida" if c["expired"] else ("activa" if c.get("active") else "suspendida")
        print(
            f"{c['rfc']:<14}{c['scac']:<6}{c['company_name'][:28]:<30}{_date(c.get('expiration_date')):<12}"
            f"{state:<11}{c.get('active_users', 0)}/{c.get('max_users', 0):<8}"
            f"{c.get('emails_sent', 0)}/{c.get('max_emails', 0)} ({c.get('cycle_month', '-')})"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    reg = commands.add_parser("register")
    reg.add_argument("--rfc", required=True)
    reg.add_argument("--name", required=True)
    reg.add_argument("--scac", required=True)
    reg.add_argument("--email", required=True, help="correo de alta: recibe la llave")
    reg.add_argument("--expires", help="YYYY-MM-DD (por defecto, un mes)")
    reg.add_argument("--max-users", type=int, default=registry.DEFAULT_MAX_USERS)
    reg.add_argument("--max-emails", type=int, default=registry.DEFAULT_MAX_EMAILS)
    reg.add_argument("--services", nargs="+", default=["email", "whatsapp"])

    commands.add_parser("list")
    for name in ("show", "revoke", "activate", "rotate"):
        commands.add_parser(name).add_argument("--rfc", required=True)
    ren = commands.add_parser("renew")
    ren.add_argument("--rfc", required=True)
    ren.add_argument("--months", type=int, default=1)
    upd = commands.add_parser("update")
    upd.add_argument("--rfc", required=True)
    upd.add_argument("--max-users", type=int)
    upd.add_argument("--max-emails", type=int)
    upd.add_argument("--services", nargs="+")
    upd.add_argument("--email")

    args = parser.parse_args()
    actor = "cli"
    if args.command == "register":
        status, body = registry.register_company(
            {
                "rfc": args.rfc,
                "company_name": args.name,
                "scac": args.scac,
                "onboarding_email": args.email,
                "expiration_date": args.expires,
                "max_users": args.max_users,
                "max_emails": args.max_emails,
                "services": args.services,
            },
            actor=actor,
        )
    elif args.command == "list":
        status, body = registry.list_companies()
        if status == 200:
            _print_list(body)
            return 0
    elif args.command == "show":
        status, body = registry.get_company(args.rfc)
    elif args.command == "renew":
        status, body = registry.renew(args.rfc, args.months, actor)
    elif args.command in ("revoke", "activate"):
        status, body = registry.set_active(args.rfc, args.command == "activate", actor)
    elif args.command == "rotate":
        status, body = registry.rotate_token(args.rfc, actor)
    else:
        changes = {
            field: value
            for field, value in (
                ("max_users", args.max_users),
                ("max_emails", args.max_emails),
                ("services", args.services),
                ("onboarding_email", args.email),
            )
            if value is not None
        }
        status, body = registry.update_company(args.rfc, changes, actor)

    if "expiration_date" in body:
        body = {**body, "expires": _date(body["expiration_date"])}
    print(json.dumps(body, ensure_ascii=False, indent=2))
    return 0 if status < 400 else 1


if __name__ == "__main__":
    sys.exit(main())
