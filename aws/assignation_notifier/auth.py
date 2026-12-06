"""Llave de la empresa (x-api-key) -> empresa, solo si está activa y vigente."""

import logging

import store
from common import now_ts, response

logger = logging.getLogger()


def authenticate(headers: dict) -> tuple[dict | None, dict | None]:
    """Devuelve (empresa, None) o (None, respuesta de error)."""
    provided = (headers.get("x-api-key") or headers.get("x-api-token") or "").strip()
    if not provided:
        return None, response(403, {"error": "Acceso no autorizado", "code": "invalid_key"})

    company = store.get_company_by_token(provided)
    if company is None:
        # Solo el inicio del hash (nunca la llave), para buscarlo en la tabla.
        logger.warning("Llave rechazada: hash %s...", store.hash_token(provided)[:8])
        return None, response(403, {"error": "Acceso no autorizado", "code": "invalid_key"})

    if not company.get("active"):
        return None, response(403, {"error": "Servicio suspendido, contacta a tu proveedor", "code": "suspended"})

    if int(company.get("expiration_date", 0)) < now_ts():
        # Se apaga aquí mismo: la vigencia vencida deja la empresa inactiva hasta renovar.
        store.update(
            store.company_key(company["tenant_id"]),
            "SET active = :off",
            {":off": False, ":on": True},
            condition="active = :on",
        )
        logger.info("Servicio vencido: %s", company.get("rfc"))
        return None, response(403, {"error": "Servicio vencido, contacta a tu proveedor", "code": "expired"})

    return company, None
