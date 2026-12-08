from datetime import date
from enum import StrEnum
from typing import Annotated, Literal

<<<<<<< HEAD
from pydantic import BaseModel, EmailStr, Field

from schema.cargo_schema import CargoTypeEnum
=======
from pydantic import BaseModel, EmailStr, Field, StringConstraints

from schema.cargo_schema import CargoTypeEnum
from utility.field_crypto import SensitiveIn, SensitiveOut


# Obligatorio para operadores; los usuarios (CSR) no llevan gafete.
GafetId = Annotated[
    SensitiveIn, StringConstraints(strip_whitespace=True, min_length=1, max_length=24)
]
LicenseNumber = Annotated[
    SensitiveIn, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)
]
>>>>>>> feature/migrate-types-to-fastapi


class EmployeeBase(BaseModel):
    id: int | None = None


class EmployeeBaseRequest(BaseModel):
    firstName: str
    lastName: str
    role: Literal[CargoTypeEnum.OPERADOR, CargoTypeEnum.CSR]
<<<<<<< HEAD
    rfc: str
=======
    rfc: SensitiveIn
>>>>>>> feature/migrate-types-to-fastapi
    # El formulario de alta no captura estos dos: por defecto, alta hoy y activo.
    hireDate: date = Field(default_factory=date.today)
    stillEmployee: bool = True
    dateOfBirth: date


class EmployeeBaseResponse(EmployeeBaseRequest):
    id: int
<<<<<<< HEAD
=======
    rfc: SensitiveOut
>>>>>>> feature/migrate-types-to-fastapi
    hireDate: date


class BoosttrapAdmin(BaseModel):
    status: str
    detail: str
    token: str
    name: str


class EmployeeRequestDash(EmployeeBaseRequest):
    id: int
<<<<<<< HEAD
=======
    rfc: SensitiveOut
>>>>>>> feature/migrate-types-to-fastapi
    status: str
    detail: str
    hireDate: date


class EmployeeUserRequest(EmployeeBaseRequest):
    employeeType: Literal[CargoTypeEnum.CSR] = CargoTypeEnum.CSR
    username: str
    email: str
    password: str
    isAdmin: bool


class EmployeeDriverRequest(EmployeeBaseRequest):
    employeeType: Literal[CargoTypeEnum.OPERADOR] = CargoTypeEnum.OPERADOR
<<<<<<< HEAD
    licenseNumber: str
    licenseExpiration: date
    gafetId: str
=======
    licenseNumber: LicenseNumber
    licenseExpiration: date
    gafetId: GafetId


class EmployeeUserUpdate(EmployeeUserRequest):
    # Vacía = conservar la actual.
    password: str | None = None
>>>>>>> feature/migrate-types-to-fastapi


class EmployeeRequest(EmployeeBase):
    firstName: str
    lastName: str
    role: str
    rfc: str
    dateOfBirth: date
    employeeType: Literal[CargoTypeEnum.OPERADOR, CargoTypeEnum.CSR] = CargoTypeEnum.CSR
    # Cargo: cuenta de usuario
    username: str | None
    email: EmailStr | None
    password: str | None
    isAdmin: bool = False
    # Operador: licencia y gafete
    licenseNumber: str | None
    licenseExpiration: date | None
    gafetId: str | None


class TypeUnit(StrEnum):
    UNIT_TRUCK = "trailer_53ft"
    TRAILER = "consolidated"


class OperatorOption(BaseModel):
    id: int
    firstName: str
    unit: str | None
    typeUnit: TypeUnit


class OperatorOptionResponse(BaseModel):
    id: int
    firstName: str
    unit: str | None
    typeUnit: TypeUnit | None


class PaginatedEmployeeResponse(BaseModel):
    data: list[EmployeeBaseResponse]
    totalRecords: int
    hasNextPage: bool
    page: int
    limit: int


class EmployeeUserResponse(EmployeeUserRequest):
    id: int
<<<<<<< HEAD
=======
    rfc: SensitiveOut
>>>>>>> feature/migrate-types-to-fastapi
    # En la respuesta siempre vienen (el default solo aplica al alta).
    hireDate: date
    stillEmployee: bool


class EmployeeDriverResponse(EmployeeDriverRequest):
    id: int
<<<<<<< HEAD
=======
    rfc: SensitiveOut
    licenseNumber: SensitiveOut
    # Registros antiguos pueden no tenerlo (vacío).
    gafetId: SensitiveOut
>>>>>>> feature/migrate-types-to-fastapi
    hireDate: date
    stillEmployee: bool


EmployeeResponseUnion = Annotated[
    EmployeeUserResponse | EmployeeDriverResponse,
    Field(discriminator="employeeType"),
]

EmployeeCreateUnion = Annotated[
    EmployeeUserRequest | EmployeeDriverRequest,
    Field(discriminator="employeeType"),
]
<<<<<<< HEAD
=======

EmployeeUpdateUnion = Annotated[
    EmployeeUserUpdate | EmployeeDriverRequest,
    Field(discriminator="employeeType"),
]
>>>>>>> feature/migrate-types-to-fastapi
