"""Alta y control de empresas en DynamoDB. Solo lo usa la Lambda de administración (y las pruebas).

Cada función devuelve (status HTTP, cuerpo). Ninguna respuesta incluye la llave ni su hash:
la llave solo viaja por correo a onboarding_email.
"""

import calendar
import re
import secrets
import unicodedata
import uuid
from datetime import datetime, timezone

import store
from botocore.exceptions import ClientError
from common import current_cycle_month, now_ts
from mailer import send_token_email
from pydantic import ValidationError
from schemas import (  # noqa: F401  (DEFAULT_* y parse_expiration los usan el CLI y las pruebas)
    DEFAULT_MAX_EMAILS,
    DEFAULT_MAX_USERS,
    MAX_MONTHS,
    CompanyOut,
    RegisterCompany,
    RenewCompany,
    UpdateCompany,
    parse_expiration,
    validation_error,
)


# ---------------------------------------------------------------- ayudas


def normalize_name(name: str) -> str:
    """'Transportes  Ríos, S.A.' -> 'TRANSPORTES RIOS SA' (para que no se repita el nombre)."""
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c)).upper()
    text = re.sub(r"[^A-Z0-9 ]", "", text)
    return " ".join(text.split())


def add_months(ts: int, months: int) -> int:
    moment = datetime.fromtimestamp(ts, tz=timezone.utc)
    month_index = moment.month - 1 + months
    year, month = moment.year + month_index // 12, month_index % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return int(moment.replace(year=year, month=month, day=day).timestamp())


def public_view(company: dict) -> dict:
    """Solo los campos de CompanyOut: la llave, su hash y las llaves internas no salen."""
    expired = int(company.get("expiration_date", 0)) < now_ts()
    return CompanyOut.model_validate({**company, "expired": expired}).model_dump()


def _tenant_id_for(rfc: str) -> str | None:
    guard = store.get(store.guard_key("RFC", (rfc or "").strip().upper()), consistent=True)
    return guard["tenant_id"] if guard else None


def _load(rfc: str) -> tuple[dict | None, tuple[int, dict] | None]:
    tenant_id = _tenant_id_for(rfc)
    company = store.get_company(tenant_id, consistent=True) if tenant_id else None
    if company is None:
        return None, (404, {"error": "No existe una empresa con ese RFC"})
    return company, None


def _audit(actor: str) -> dict:
    return {":by": actor or "desconocido", ":at": now_ts()}


def _put(key: dict, item: dict) -> dict:
    return {
        "Put": {
            "TableName": store.TABLE_NAME,
            "Item": store.to_item({**key, **item}),
            "ConditionExpression": "attribute_not_exists(pk)",
        }
    }


# ---------------------------------------------------------------- operaciones


def register_company(data: dict, actor: str = "cli", token: str | None = None) -> tuple[int, dict]:
    """Da de alta la empresa y envía la llave a onboarding_email.

    `token` fijo solo para pruebas; normalmente se genera aquí y no se guarda.
    """
    try:
        data = RegisterCompany.model_validate(data)
    except ValidationError as exc:
        return validation_error(exc)
    rfc, scac, company_name = data.rfc, data.scac, data.company_name
    onboarding_email, services = data.onboarding_email, data.services
    max_users, max_emails = data.max_users, data.max_emails
    norm_name = normalize_name(company_name)
    if not 2 <= len(norm_name) <= 200:
        return 400, {"error": "company_name debe tener de 2 a 200 letras o números", "fields": ["company_name"]}

    now = now_ts()
    if data.expiration_date is None:
        expiration_ts = add_months(now, 1)
    else:
        expiration_ts = data.expiration_date
        if expiration_ts <= now:
            return 400, {"error": "expiration_date debe ser una fecha futura", "fields": ["expiration_date"]}

    tenant_id = str(uuid.uuid4())
    raw_token = token or secrets.token_urlsafe(32)
    token_hash = store.hash_token(raw_token)
    guard = {"tenant_id": tenant_id}

    items = [
        _put(store.guard_key("RFC", rfc), guard),
        _put(store.guard_key("SCAC", scac), guard),
        _put(store.guard_key("NAME", norm_name), guard),
        _put(
            store.company_key(tenant_id),
            {
                "tenant_id": tenant_id,
                "rfc": rfc,
                "company_name": company_name,
                "normalized_name": norm_name,
                "scac": scac,
                "onboarding_email": onboarding_email,
                "expiration_date": expiration_ts,
                "services": services,
                "max_users": max_users,
                "active_users": 0,
                "max_emails": max_emails,
                "emails_sent": 0,
                "cycle_month": current_cycle_month(now),
                "active": True,
                "token_hash": token_hash,
                "created_at": now,
                "updated_at": now,
                "updated_by": actor or "desconocido",
            },
        ),
        _put(store.token_key(token_hash), guard),
    ]

    try:
        store.db().transact_write_items(TransactItems=items)
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") != "TransactionCanceledException":
            raise
        reasons = exc.response.get("CancellationReasons") or []
        taken = [
            label
            for label, reason in zip(("RFC", "SCAC", "nombre de empresa"), reasons)
            if reason.get("Code") == "ConditionalCheckFailed"
        ]
        what = ", ".join(taken) or "RFC, SCAC o nombre de empresa"
        return 409, {"error": f"Ya existe una empresa con ese {what}", "fields": taken}

    sent, err = send_token_email(onboarding_email, company_name, raw_token, expiration_ts)
    if not sent:
        return 502, {
            "error": "Empresa registrada, pero falló el envío del correo con la llave "
            "(usa rotate-token para enviar una nueva)",
            "detail": err,
            "tenant_id": tenant_id,
        }

    return 201, {
        "status": "registered",
        "tenant_id": tenant_id,
        "rfc": rfc,
        "services": services,
        "max_users": max_users,
        "max_emails": max_emails,
        "expiration_date": expiration_ts,
        "token_sent_to": onboarding_email,
    }


def get_company(rfc: str) -> tuple[int, dict]:
    company, error = _load(rfc)
    return error or (200, public_view(company))


def list_companies() -> tuple[int, dict]:
    companies, params = [], {
        "TableName": store.TABLE_NAME,
        "FilterExpression": "sk = :sk",
        "ExpressionAttributeValues": store.values({":sk": store.COMPANY_SK}),
    }
    while True:
        page = store.db().scan(**params)
        companies += [public_view(store.from_item(i)) for i in page.get("Items", [])]
        if "LastEvaluatedKey" not in page:
            break
        params["ExclusiveStartKey"] = page["LastEvaluatedKey"]
    companies.sort(key=lambda c: c.get("company_name", ""))
    return 200, {"companies": companies}


def update_company(rfc: str, changes: dict, actor: str = "cli") -> tuple[int, dict]:
    """Cambia max_users, max_emails, services u onboarding_email. RFC, SCAC y nombre no se editan."""
    company, error = _load(rfc)
    if error:
        return error
    try:
        fields = UpdateCompany.model_validate(changes).model_dump(exclude_unset=True)
    except ValidationError as exc:
        return validation_error(exc)
    if not fields:
        return 400, {"error": "Indica qué cambiar: max_users, max_emails, services u onboarding_email"}

    sets, attr_values = ["updated_by = :by", "updated_at = :at"], _audit(actor)
    for field, value in fields.items():
        sets.append(f"{field} = :{field}")
        attr_values[f":{field}"] = value

    store.update(store.company_key(company["tenant_id"]), "SET " + ", ".join(sets), attr_values)
    return get_company(rfc)


def renew(rfc: str, months: int = 1, actor: str = "cli") -> tuple[int, dict]:
    """Extiende la vigencia (desde hoy si ya venció) y reactiva. La llave no cambia."""
    company, error = _load(rfc)
    if error:
        return error
    try:
        months = RenewCompany(months=months).months
    except ValidationError as exc:
        return validation_error(exc)
    base = max(now_ts(), int(company.get("expiration_date", 0)))
    expiration_ts = add_months(base, months)
    store.update(
        store.company_key(company["tenant_id"]),
        "SET expiration_date = :exp, active = :on, updated_by = :by, updated_at = :at",
        {":exp": expiration_ts, ":on": True, **_audit(actor)},
    )
    return get_company(rfc)


def set_active(rfc: str, active: bool, actor: str = "cli") -> tuple[int, dict]:
    """Suspende (revoke) o reactiva una empresa vigente."""
    company, error = _load(rfc)
    if error:
        return error
    if active and int(company.get("expiration_date", 0)) < now_ts():
        return 409, {"error": "La vigencia ya venció: usa renew para extenderla y reactivar"}
    store.update(
        store.company_key(company["tenant_id"]),
        "SET active = :active, updated_by = :by, updated_at = :at",
        {":active": active, **_audit(actor)},
    )
    return get_company(rfc)


def rotate_token(rfc: str, actor: str = "cli", token: str | None = None) -> tuple[int, dict]:
    """Llave nueva enviada a onboarding_email. La anterior deja de servir en ese momento."""
    company, error = _load(rfc)
    if error:
        return error
    raw_token = token or secrets.token_urlsafe(32)
    new_hash = store.hash_token(raw_token)
    old_hash = company.get("token_hash")
    audit = _audit(actor)

    items = [_put(store.token_key(new_hash), {"tenant_id": company["tenant_id"]})]
    if old_hash:
        items.append({"Delete": {"TableName": store.TABLE_NAME, "Key": store.to_item(store.token_key(old_hash))}})
    items.append(
        {
            "Update": {
                "TableName": store.TABLE_NAME,
                "Key": store.to_item(store.company_key(company["tenant_id"])),
                "UpdateExpression": "SET token_hash = :new, updated_by = :by, updated_at = :at",
                # Si alguien la cambió al mismo tiempo, no se borra una llave que no es la que leímos.
                "ConditionExpression": "token_hash = :old" if old_hash else "attribute_not_exists(token_hash)",
                "ExpressionAttributeValues": store.values(
                    {":new": new_hash, **audit, **({":old": old_hash} if old_hash else {})}
                ),
            }
        }
    )
    try:
        store.db().transact_write_items(TransactItems=items)
    except ClientError as exc:
        if exc.response.get("Error", {}).get("Code") == "TransactionCanceledException":
            return 409, {"error": "La llave cambió al mismo tiempo; vuelve a intentarlo"}
        raise

    sent, err = send_token_email(
        company["onboarding_email"], company["company_name"], raw_token, int(company["expiration_date"])
    )
    if not sent:
        return 502, {
            "error": "La llave cambió, pero falló el envío del correo (vuelve a usar rotate-token)",
            "detail": err,
        }
    return 200, {"status": "rotated", "token_sent_to": company["onboarding_email"]}
