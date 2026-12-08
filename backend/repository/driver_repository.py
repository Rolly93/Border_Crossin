from sqlalchemy import select
from sqlalchemy.orm import Session

from model.db_model import DriverDetails, Employee, UnitAssignment, UnitTruck
from repository.base_repository import BaseRepository
from schema.cargo_schema import CargoTypeEnum
<<<<<<< HEAD
=======
from utility.encryption import blind_index
>>>>>>> feature/migrate-types-to-fastapi


class DriverRepository(BaseRepository[DriverDetails]):
    def __init__(self, db: Session):
        super().__init__(db, DriverDetails)

    def get_by_employee_id(self, employee_id: int) -> DriverDetails | None:
        stmt = select(DriverDetails).where(DriverDetails.employee_id == employee_id)
        return self._db.execute(stmt).scalar_one_or_none()

    def find_by_license_number(self, license_number: str) -> DriverDetails | None:
        return (
            self._db.query(DriverDetails)
<<<<<<< HEAD
            .filter(DriverDetails.license_number == license_number)
=======
            .filter(
                DriverDetails.license_number_hash
                == blind_index("license_number", license_number)
            )
>>>>>>> feature/migrate-types-to-fastapi
            .first()
        )

    def find_by_gafet_id(self, gafet_id: str) -> DriverDetails | None:
        return (
            self._db.query(DriverDetails)
<<<<<<< HEAD
            .filter(DriverDetails.gafet_id == gafet_id)
=======
            .filter(DriverDetails.gafet_id_hash == blind_index("gafet_id", gafet_id))
>>>>>>> feature/migrate-types-to-fastapi
            .first()
        )

    def get_active_operators_with_unit(
        self,
    ) -> list[tuple[Employee, UnitTruck | None]]:
        """Operadores activos con la unidad de su asignación abierta (si tienen)."""
        rows = (
            self._db.query(Employee, UnitTruck)
            .join(DriverDetails, Employee.id == DriverDetails.employee_id)
            .outerjoin(
                UnitAssignment,
                (DriverDetails.employee_id == UnitAssignment.driver_id)
                & (UnitAssignment.released_at.is_(None)),
            )
            .outerjoin(UnitTruck, UnitAssignment.unit_id == UnitTruck.id)
            .filter(
                Employee.role == CargoTypeEnum.OPERADOR.value,
                Employee.still_employee.is_(True),
            )
            .order_by(Employee.name)
            .all()
        )
        return [(employee, unit) for employee, unit in rows]
