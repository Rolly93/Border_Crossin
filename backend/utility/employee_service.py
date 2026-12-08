<<<<<<< HEAD
=======
import logging
>>>>>>> feature/migrate-types-to-fastapi
from datetime import date
from typing import Literal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from stdnum.mx import rfc as rfc_validator

<<<<<<< HEAD
=======
from integrations.aws_lambda_client import AssignationLambdaClient, UserLimitReached
>>>>>>> feature/migrate-types-to-fastapi
from model.db_model import Employee
from repository import DriverRepository, EmployeeRepository, UserRepository
from schema.cargo_schema import CargoTypeEnum
from schema.employee_schema import (
    EmployeeBaseResponse,
    EmployeeCreateUnion,
    EmployeeDriverResponse,
    EmployeeRequestDash,
    EmployeeResponseUnion,
<<<<<<< HEAD
=======
    EmployeeUpdateUnion,
>>>>>>> feature/migrate-types-to-fastapi
    EmployeeUserResponse,
    OperatorOptionResponse,
    PaginatedEmployeeResponse,
    TypeUnit,
)
from schema.token_schema import InitialTokenPayload, TokenPayload
from utility.driver_service import DriverService
from utility.user_service import UserService


<<<<<<< HEAD
class EmployeeService:

    def __init__(self, db: Session):
=======
logger = logging.getLogger(__name__)


class EmployeeService:

    def __init__(self, db: Session, aws_client: AssignationLambdaClient | None = None):
>>>>>>> feature/migrate-types-to-fastapi
        self._employee_repo = EmployeeRepository(db)
        self._user_repo = UserRepository(db)
        self._driver_repo = DriverRepository(db)
        self._user_service = UserService(db)
        self._driver_service = DriverService(db)
<<<<<<< HEAD
=======
        self._aws_client = aws_client

    def _check_user_limit(self) -> None:
        """Informa a AWS los usuarios activos (ya con el nuevo, sin confirmar).

        Solo un 409 de la Lambda (límite contratado) detiene el alta. Sin AWS configurado no hay
        límite, y si AWS no responde se permite: la operación diaria no depende de AWS.
        """
        if self._aws_client is None:
            return
        try:
            self._aws_client.report_users(self._user_repo.count_active_users())
        except UserLimitReached as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Límite de usuarios alcanzado ({exc.max_users}). "
                "Contacta a tu proveedor para ampliarlo.",
            ) from None
        except Exception as exc:  # red, 403 (vencido) o 5xx: no bloquea el alta
            logger.warning("No se pudo informar los usuarios a AWS: %s", type(exc).__name__)
>>>>>>> feature/migrate-types-to-fastapi

    @staticmethod
    def validate_rfc(rfc_value: str) -> str:
        clean_rfc = rfc_value.strip().upper()
        # is_valid y no validate: validate lanza excepciones propias (500) si es inválido.
        if not rfc_validator.is_valid(clean_rfc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
<<<<<<< HEAD
                detail=f"Invalid RFC format: {rfc_value}",
=======
                detail="El RFC no es válido",
>>>>>>> feature/migrate-types-to-fastapi
            )
        return clean_rfc

    # ------------------------------------------------------------------
    # Consultas
    # ------------------------------------------------------------------

    def get_all_employees(
        self, page: int = 1, limit: int = 10
    ) -> PaginatedEmployeeResponse:
        employees, total_records = self._employee_repo.get_paginated(page, limit)
        offset = (page - 1) * limit
        return PaginatedEmployeeResponse(
            data=[
                EmployeeBaseResponse(
                    id=e.id,
                    firstName=e.name.title(),
                    lastName=str(e.last_name).title(),
                    role=CargoTypeEnum(e.role),
                    rfc=e.rfc.upper(),
                    hireDate=e.hire_date,
                    stillEmployee=e.still_employee,
                    dateOfBirth=e.date_birth,
                )
                for e in employees
            ],
            totalRecords=total_records,
            hasNextPage=(offset + limit) < total_records,
            page=page,
            limit=limit,
        )

    def get_employee_info(
        self, id: int, cargoType: Literal["csr", "operador"]
    ) -> EmployeeResponseUnion:
        if not (employee := self._employee_repo.get_active_by_id(id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado"
            )
        if employee.role != cargoType:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El empleado {id} no es de tipo '{cargoType}'",
            )

        if cargoType == CargoTypeEnum.CSR:
            if not (user := self._user_repo.get_by_employee_id(employee.id)):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="El empleado no tiene cuenta de usuario",
                )
            return EmployeeUserResponse(
                id=employee.id,
                username=user.username,
                email=user.email,
                isAdmin=user.is_admin,
                password="*******",
                firstName=employee.name,
                lastName=employee.last_name,
                role=CargoTypeEnum(employee.role),
                rfc=employee.rfc,
                dateOfBirth=employee.date_birth,
                hireDate=employee.hire_date,
                stillEmployee=employee.still_employee,
            )

        if not (driver := self._driver_repo.get_by_employee_id(employee.id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Operador no encontrado",
            )
        return EmployeeDriverResponse(
            id=employee.id,
            firstName=employee.name,
            lastName=employee.last_name,
            role=CargoTypeEnum(employee.role),
            rfc=employee.rfc,
            dateOfBirth=employee.date_birth,
            hireDate=employee.hire_date,
            stillEmployee=employee.still_employee,
            licenseNumber=driver.license_number,
            licenseExpiration=driver.expiration_date,
<<<<<<< HEAD
            gafetId=driver.gafet_id,
=======
            gafetId=driver.gafet_id or "",
>>>>>>> feature/migrate-types-to-fastapi
        )

    def list_operators(self) -> list[OperatorOptionResponse]:
        # Sin operadores es un estado válido (lista vacía), no un 404: el
        # formulario de embarque muestra el aviso.
        return [
            OperatorOptionResponse(
                id=employee.id,
                firstName=f"{employee.name} {employee.last_name}",
                unit=unit.unit_number if unit else None,
                typeUnit=TypeUnit(unit.type_unit) if unit and unit.type_unit else None,
            )
            for employee, unit in self._driver_repo.get_active_operators_with_unit()
        ]

    # ------------------------------------------------------------------
    # Alta de empleados
    # ------------------------------------------------------------------

<<<<<<< HEAD
    def _validate_account(self, data: EmployeeCreateUnion, clean_rfc: str) -> None:
        """Valida todo antes de escribir, para no dejar registros a medias."""
        if self._employee_repo.get_employee(clean_rfc):
=======
    def _validate_account(
        self,
        data: EmployeeCreateUnion | EmployeeUpdateUnion,
        clean_rfc: str,
        current: Employee | None = None,
    ) -> None:
        """Valida todo antes de escribir, para no dejar registros a medias.

        Con `current` (edición) sus propios datos no cuentan como repetidos.
        """
        own_id = current.id if current else None

        def taken(owner_id: int | None, found: bool) -> bool:
            return found and (own_id is None or owner_id != own_id)

        other = self._employee_repo.get_employee(clean_rfc)
        if taken(other.id if other else None, other is not None):
>>>>>>> feature/migrate-types-to-fastapi
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe un empleado con ese RFC",
            )

        if data.employeeType == CargoTypeEnum.CSR:
<<<<<<< HEAD
            if self._user_repo.get_username(data.username.strip()):
=======
            user = self._user_repo.get_username(data.username.strip())
            if taken(user.employee_id if user else None, user is not None):
>>>>>>> feature/migrate-types-to-fastapi
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ese nombre de usuario ya existe",
                )
<<<<<<< HEAD
            if self._user_repo.get_email(data.email.strip().lower()):
=======
            user = self._user_repo.get_email(data.email.strip().lower())
            if taken(user.employee_id if user else None, user is not None):
>>>>>>> feature/migrate-types-to-fastapi
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Ese correo ya está registrado",
                )
            return

<<<<<<< HEAD
        if data.licenseExpiration <= date.today():
=======
        # Al editar, una licencia que ya estaba vencida no impide corregir lo demás.
        own_driver = current.driver_details if current else None
        unchanged = own_driver and own_driver.expiration_date == data.licenseExpiration
        if data.licenseExpiration <= date.today() and not unchanged:
>>>>>>> feature/migrate-types-to-fastapi
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La licencia del operador está vencida",
            )
<<<<<<< HEAD
        if self._driver_repo.find_by_license_number(data.licenseNumber.strip()):
=======
        driver = self._driver_repo.find_by_license_number(data.licenseNumber.strip())
        if taken(driver.employee_id if driver else None, driver is not None):
>>>>>>> feature/migrate-types-to-fastapi
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ese número de licencia ya está registrado",
            )
<<<<<<< HEAD
        if self._driver_repo.find_by_gafet_id(data.gafetId.strip()):
=======
        driver = self._driver_repo.find_by_gafet_id(data.gafetId)
        if taken(driver.employee_id if driver else None, driver is not None):
>>>>>>> feature/migrate-types-to-fastapi
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ese gafete ya está asignado a otro operador",
            )

    def register_employee_service(
        self,
        ip: str,
        data: EmployeeCreateUnion,
        current_user: TokenPayload | InitialTokenPayload | None,
        created_by_id: int | None = None,
    ) -> EmployeeRequestDash:
        # Alta inicial: mientras no exista ningún usuario se permite, sin sesión,
        # crear la primera cuenta, que siempre es administrador. En cuanto se
        # guarda, ya hay usuarios y este camino queda cerrado para siempre.
        is_bootstrap = not self._user_repo.has_any()

        if is_bootstrap:
            if data.employeeType != CargoTypeEnum.CSR:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="La primera cuenta debe ser un administrador (CSR) con usuario",
                )
        elif not getattr(current_user, "is_admin", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Solo un administrador puede registrar empleados",
            )

        clean_rfc = self.validate_rfc(data.rfc)
        self._validate_account(data, clean_rfc)

        try:
            employee = self._employee_repo.add(
                Employee(
                    name=data.firstName.strip(),
                    last_name=data.lastName.strip(),
                    role=data.employeeType.value,
                    rfc=clean_rfc,
                    date_birth=data.dateOfBirth,
                    hire_date=data.hireDate,
                    still_employee=data.stillEmployee,
                )
            )

            if data.employeeType == CargoTypeEnum.CSR:
                self._user_service.create_new_user(
                    data=data, employee=employee, is_bootstrap=is_bootstrap
                )
<<<<<<< HEAD
=======
                self._check_user_limit()
>>>>>>> feature/migrate-types-to-fastapi
            else:
                # Un operador nunca tiene cuenta ni privilegios; lo registra un admin.
                if created_by_id is None:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Inicia sesión como administrador para registrar operadores",
                    )
                self._driver_service.create_driver(
                    data=data, employee=employee, hired_by=created_by_id
                )

            # Dos altas iniciales simultáneas: solo la primera se confirma.
            if is_bootstrap and self._user_repo.count_users() > 1:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="El administrador inicial ya fue creado",
                )

            self._employee_repo.commit()
        except Exception:
            self._employee_repo.rollback()
            raise

        return EmployeeRequestDash(
            status="201",
            detail="Employee registered successfully",
            id=employee.id,
            firstName=employee.name,
            lastName=employee.last_name,
            role=CargoTypeEnum(employee.role),
            hireDate=employee.hire_date,
            stillEmployee=employee.still_employee,
            rfc=employee.rfc,
            dateOfBirth=employee.date_birth,
        )
<<<<<<< HEAD
=======

    # ------------------------------------------------------------------
    # Edición de empleados
    # ------------------------------------------------------------------

    def update_employee(
        self, id: int, data: EmployeeUpdateUnion
    ) -> EmployeeResponseUnion:
        if not (employee := self._employee_repo.get_active_by_id(id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado"
            )
        if employee.role != data.employeeType:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede cambiar el tipo de empleado",
            )

        clean_rfc = self.validate_rfc(data.rfc)
        self._validate_account(data, clean_rfc, current=employee)

        try:
            if data.employeeType == CargoTypeEnum.CSR:
                if not (user := self._user_repo.get_by_employee_id(id)):
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="El empleado no tiene cuenta de usuario",
                    )
                self._user_service.update_user(user, data)
            else:
                if not (driver := self._driver_repo.get_by_employee_id(id)):
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Operador no encontrado",
                    )
                self._driver_service.update_driver(driver, data)

            # Fecha de ingreso, estado y tipo no se editan aquí.
            employee.name = data.firstName.strip()
            employee.last_name = data.lastName.strip()
            employee.rfc = clean_rfc
            employee.date_birth = data.dateOfBirth
            self._employee_repo.commit()
        except Exception:
            self._employee_repo.rollback()
            raise

        return self.get_employee_info(id=id, cargoType=data.employeeType.value)
>>>>>>> feature/migrate-types-to-fastapi
