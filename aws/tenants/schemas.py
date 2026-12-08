"""Forma de los datos de empresas: lo que entra a la API de administración / CLI y lo que sale.

Una sola definición para registry.py, el CLI y la Lambda de administración. Los mensajes de
error van en español porque los ve quien administra (CLI o app).

- RegisterCompany / UpdateCompany / RenewCompany: lo que se acepta.
- CompanyOut: lo que se muestra. Nunca la llave ni su hash (no existen en el modelo).
"""

import re
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

Service = Literal["email", "whatsapp"]
DEFAULT_SERVICES: list[Service] = ["email", "whatsapp"]
DEFAULT_MAX_USERS = 15
DEFAULT_MAX_EMAILS = 12_000
MAX_MONTHS = 24

_RFC = re.compile(r"^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$")
_SCAC = re.compile(r"^[A-Z]{2,4}$")
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _strict_int(value: object, field: str, low: int, high: int) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{field} debe ser un número entero")
    try:
        number = int(value)  # acepta "15" del CLI
    except (TypeError, ValueError):
        raise ValueError(f"{field} debe ser un número entero") from None
    if isinstance(value, float) and value != number:
        raise ValueError(f"{field} debe ser un número entero")
    if not low <= number <= high:
        raise ValueError(f"{field} debe estar entre {low} y {high}")
    return number


def _email(value: object) -> str:
    email = str(value or "").strip().lower()
    if not _EMAIL.match(email):
        raise ValueError("onboarding_email no es un correo válido")
    return email


def _services(value: object) -> list[Service]:
    if not isinstance(value, list) or not value:
        raise ValueError("services debe ser una lista con: email, whatsapp")
    services = sorted({str(s).strip().lower() for s in value})
    if not all(s in DEFAULT_SERVICES for s in services):
        raise ValueError("services debe ser una lista con: email, whatsapp")
    return services  # type: ignore[return-value]


def parse_expiration(raw: object) -> int | None:
    """Timestamp Unix o 'YYYY-MM-DD' (fin de ese día, UTC). None = no válido."""
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str):
        text = raw.strip()
        if text.isdigit():
            return int(text)
        try:
            day = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            return None
        return int(day.timestamp()) + 86_399
    return None


class _Input(BaseModel):
    # Un campo desconocido es un error (p. ej. "max_user"), no algo que se ignora en silencio.
    model_config = ConfigDict(extra="forbid")


class RegisterCompany(_Input):
    rfc: str
    company_name: str
    scac: str
    onboarding_email: str
    services: list[Service] = Field(default_factory=lambda: list(DEFAULT_SERVICES))
    max_users: int = DEFAULT_MAX_USERS
    max_emails: int = DEFAULT_MAX_EMAILS
    # Timestamp Unix ya resuelto; None = un mes desde hoy.
    expiration_date: int | None = None

    @field_validator("rfc", mode="before")
    @classmethod
    def _rfc(cls, value: object) -> str:
        rfc = str(value or "").strip().upper()
        if not _RFC.match(rfc):
            raise ValueError("El RFC no es válido")
        return rfc

    @field_validator("scac", mode="before")
    @classmethod
    def _scac(cls, value: object) -> str:
        scac = str(value or "").strip().upper()
        if not _SCAC.match(scac):
            raise ValueError("El SCAC debe tener de 2 a 4 letras")
        return scac

    @field_validator("company_name", mode="before")
    @classmethod
    def _name(cls, value: object) -> str:
        name = " ".join(str(value or "").split())
        if not 2 <= len(name) <= 200:
            raise ValueError("company_name debe tener de 2 a 200 caracteres")
        return name

    @field_validator("onboarding_email", mode="before")
    @classmethod
    def _email(cls, value: object) -> str:
        return _email(value)

    @field_validator("services", mode="before")
    @classmethod
    def _services(cls, value: object) -> list[Service]:
        return _services(value)

    @field_validator("max_users", mode="before")
    @classmethod
    def _max_users(cls, value: object) -> int:
        return _strict_int(value, "max_users", 1, 1_000)

    @field_validator("max_emails", mode="before")
    @classmethod
    def _max_emails(cls, value: object) -> int:
        return _strict_int(value, "max_emails", 1, 1_000_000)

    @field_validator("expiration_date", mode="before")
    @classmethod
    def _expiration(cls, value: object) -> int | None:
        if value in (None, ""):
            return None
        parsed = parse_expiration(value)
        if parsed is None:
            raise ValueError("expiration_date debe ser YYYY-MM-DD o timestamp Unix")
        return parsed


class UpdateCompany(_Input):
    """Lo único que se edita después del alta. RFC, SCAC y nombre no cambian."""

    services: list[Service] | None = None
    max_users: int | None = None
    max_emails: int | None = None
    onboarding_email: str | None = None

    @field_validator("services", mode="before")
    @classmethod
    def _services(cls, value: object) -> list[Service]:
        return _services(value)

    @field_validator("onboarding_email", mode="before")
    @classmethod
    def _email(cls, value: object) -> str:
        return _email(value)

    @field_validator("max_users", mode="before")
    @classmethod
    def _max_users(cls, value: object) -> int:
        return _strict_int(value, "max_users", 1, 1_000)

    @field_validator("max_emails", mode="before")
    @classmethod
    def _max_emails(cls, value: object) -> int:
        return _strict_int(value, "max_emails", 1, 1_000_000)


class RenewCompany(_Input):
    months: int = 1

    @field_validator("months", mode="before")
    @classmethod
    def _months(cls, value: object) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"months debe ser un entero de 1 a {MAX_MONTHS}")
        return _strict_int(value, "months", 1, MAX_MONTHS)


class CompanyOut(BaseModel):
    """Lo que la API y el CLI muestran de una empresa. Sin llave ni hash."""

    model_config = ConfigDict(extra="ignore")

    tenant_id: str
    rfc: str
    company_name: str
    scac: str
    onboarding_email: str
    services: list[Service]
    active: bool
    expiration_date: int
    expired: bool = False
    max_users: int
    active_users: int = 0
    max_emails: int
    emails_sent: int = 0
    cycle_month: str | None = None
    users_reported_at: int | None = None
    created_at: int | None = None
    updated_at: int | None = None
    updated_by: str | None = None


def validation_error(exc: ValidationError) -> tuple[int, dict]:
    """(400, {"error": ..., "fields": [...]}) con los mensajes en español."""
    fields, messages = [], []
    for item in exc.errors(include_url=False, include_input=False):
        field = ".".join(str(part) for part in item["loc"]) or "body"
        if item["type"] == "extra_forbidden":
            message = f"{field}: campo no permitido"
        elif item["type"] == "missing":
            message = f"Falta el dato obligatorio: {field}"
        else:
            message = str(item["msg"]).removeprefix("Value error, ")
        fields.append(field)
        messages.append(message)
    return 400, {"error": "; ".join(messages), "fields": fields}
