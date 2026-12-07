"""Prueba de humo del backend (CI): arranca la app completa en memoria y revisa lo básico.

    ENVIRONMENT=testing DATABASE_URL=sqlite:///./ci.db JWT_SECRET_KEY=... FERNET_KEY=... \
        python -m scripts.smoke_test

Ejecuta el arranque real (tablas, actualizaciones de esquema, cifrado) contra una base vacía.
"""

import sys

from fastapi.testclient import TestClient


def main() -> int:
    import main as app_module  # importa aquí: el arranque necesita las variables ya puestas

    failures: list[str] = []

    def check(name: str, ok: bool, detail: object = "") -> None:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" -> {detail}"))
        if not ok:
            failures.append(name)

    with TestClient(app_module.app) as client:
        health = client.get("/health")
        check("GET /health", health.status_code == 200 and health.json().get("status") == "ok", health.text)
        key = client.get("/system/public-key")
        check("GET /system/public-key", key.status_code == 200, key.status_code)
        protected = client.get("/shipment/")
        check("rutas protegidas piden sesión", protected.status_code in (401, 403), protected.status_code)
        schema = client.get("/openapi.json")
        check("OpenAPI se genera", schema.status_code == 200 and "paths" in schema.json(), schema.status_code)

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
