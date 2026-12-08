from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from schema.employee_schema import TypeUnit
<<<<<<< HEAD
=======
from utility.field_crypto import SensitiveInOptional, SensitiveOutOptional
>>>>>>> feature/migrate-types-to-fastapi


class UnitState(StrEnum):
    ACTIVA = "ACTIVA"
    MANTENIMIENTO = "MANTENIMIENTO"
    BAJA = "BAJA"


class UnitIn(BaseModel):
    plates: str = Field(min_length=1, max_length=50)
    unitNumber: str = Field(min_length=1, max_length=20)
    state: Literal[UnitState.ACTIVA, UnitState.BAJA, UnitState.MANTENIMIENTO]
<<<<<<< HEAD
    tag: str = Field(default="ANAM2025LOTE0T0000000001", max_length=24)
=======
    tag: SensitiveInOptional = Field(default=None, max_length=24)
>>>>>>> feature/migrate-types-to-fastapi
    typeUnit: Literal[TypeUnit.TRAILER, TypeUnit.UNIT_TRUCK]

    @field_validator("plates", "unitNumber", mode="before")
    @classmethod
    def _strip_upper(cls, value: str) -> str:
        return str(value).strip().upper()

    @field_validator("tag", mode="before")
    @classmethod
    def _clean_tag(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = str(value).strip()
        return cleaned or None


class UnitOut(BaseModel):
    id: int
    plates: str
    unitNumber: str | None
    status: UnitState
    typeUnit: TypeUnit
<<<<<<< HEAD
    tag: str | None
=======
    tag: SensitiveOutOptional
>>>>>>> feature/migrate-types-to-fastapi
    driverId: int | None
    driverName: str | None
    assignedAt: datetime | None


class AssignIn(BaseModel):
    driverId: int


class AssignmentOut(BaseModel):
    id: int
    driverId: int
    driverName: str
    assignedBy: int
    assignedAt: datetime
    releasedAt: datetime | None
