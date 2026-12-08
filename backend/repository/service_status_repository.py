from datetime import datetime

from sqlalchemy.orm import Session

from model.db_model import ServiceStatus


class ServiceStatusRepository:
    """Estado de la licencia de AWS. Solo existe una fila."""

    def __init__(self, db: Session):
        self._db = db

    def get(self) -> ServiceStatus | None:
        return self._db.query(ServiceStatus).order_by(ServiceStatus.id).first()

    def save(
        self,
        row: ServiceStatus | None,
        *,
        code: str | None,
        expiration: datetime | None,
        checked_at: datetime,
    ) -> ServiceStatus:
        if row is None:
            row = ServiceStatus()
            self._db.add(row)
        row.code = code
        row.expiration_date = expiration
        row.checked_at = checked_at
        self._db.commit()
        return row
