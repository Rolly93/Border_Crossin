"""Límites de la empresa: correos por mes y usuarios activos. Operaciones atómicas en DynamoDB.

Solo escribe los contadores permitidos en NotifierTablePolicy (aws/infra/template.yaml).
Los límites (max_*) se comparan aquí con los de la empresa ya leída y nunca se nombran en
la petición: la política no deja a esta Lambda tocar esos campos.
"""

import store
from common import current_cycle_month, now_ts


def reserve_emails(company: dict, count: int) -> bool:
    """Aparta `count` envíos (un envío cuenta 1, sin importar cuántos destinatarios tenga).

    False = límite alcanzado."""
    key = store.company_key(company["tenant_id"])
    cycle = current_cycle_month()
    limit = int(company.get("max_emails", 0)) - count
    if limit < 0:
        return False

    # Mismo mes: suma si cabe.
    if store.update(
        key,
        "SET emails_sent = emails_sent + :n",
        {":n": count, ":cur": cycle, ":limit": limit},
        condition="cycle_month = :cur AND emails_sent <= :limit",
    ):
        return True

    # Mes nuevo: reinicia el contador. Si falla, es el mismo mes y ya no cabe.
    return store.update(
        key,
        "SET cycle_month = :cur, emails_sent = :n",
        {":n": count, ":cur": cycle},
        condition="cycle_month <> :cur",
    )


def release_emails(company: dict, count: int) -> None:
    """Devuelve los correos apartados si SES no los envió."""
    store.update(
        store.company_key(company["tenant_id"]),
        "SET emails_sent = emails_sent - :n",
        {":n": count, ":cur": current_cycle_month()},
        condition="cycle_month = :cur AND emails_sent >= :n",
    )


def report_users(company: dict, active_users: int) -> bool:
    """Guarda cuántos usuarios activos tiene la instalación. False = pasa de max_users."""
    if active_users > int(company.get("max_users", 0)):
        return False
    return store.update(
        store.company_key(company["tenant_id"]),
        "SET active_users = :n, users_reported_at = :now",
        {":n": active_users, ":now": now_ts()},
    )
