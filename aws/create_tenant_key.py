"""Crea la llave de una empresa para la Lambda. Uso:

    python aws/create_tenant_key.py <empresa> [email] [whatsapp]

Muestra la llave (va en APIKEY_AWS del backend de esa empresa; no se puede recuperar)
y su entrada para la variable TENANTS de la Lambda (solo lleva el hash).
"""

import hashlib
import json
import secrets
import sys

SERVICES = ("email", "whatsapp")


def main() -> None:
    if len(sys.argv) < 3 or any(s not in SERVICES for s in sys.argv[2:]):
        sys.exit(__doc__)
    company, services = sys.argv[1], sorted(set(sys.argv[2:]))
    key = secrets.token_urlsafe(32)
    entry = {company: {"key_sha256": hashlib.sha256(key.encode()).hexdigest(), "services": services}}
    print(f"APIKEY_AWS={key}\n")
    print(f"TENANTS (agrega esta empresa al JSON existente):\n{json.dumps(entry)}")


if __name__ == "__main__":
    main()
