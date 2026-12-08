<<<<<<< HEAD
from datetime import UTC, datetime, time

from fastapi import HTTPException, status
from sqlalchemy import and_, exists, or_, select
from sqlalchemy.orm import Session

from model.db_model import Consolidate, ShipmentAssign, ShipmentEventModel, Trailer
from repository.base_repository import BaseRepository
from schema.shipment_shcema import (
    EventCategory,
    ServiceType,
    ServiceTypeUnionRequestUpdate,
    ShipmentCreateRequest,
)

=======
from datetime import UTC, date, datetime, time, timedelta

from fastapi import HTTPException, status
from sqlalchemy import and_, exists, func, or_, select
from sqlalchemy.orm import Session

from model.db_model import (
    Client,
    Consolidate,
    ShipmentAssign,
    ShipmentEventModel,
    Trailer,
    UnitTruck,
)
from repository.base_repository import BaseRepository
from schema.shipment_shcema import (
    EventCategory,
    HistorySortField,
    HistoryStatus,
    ServiceType,
    ServiceTypeUnionRequestUpdate,
    ShipmentCreateRequest,
    SortDirection,
)

# Columnas de evento del historial: (categoría, fecha u observaciones).
_EVENT_SORT = {
    HistorySortField.PICK_UP: (EventCategory.PICK_UP, "time"),
    HistorySortField.DEPARTURE: (EventCategory.DEPARTURE, "time"),
    HistorySortField.CLEAR_MEX: (EventCategory.CLEAR_MEX, "time"),
    HistorySortField.MEX_INSPECCION: (EventCategory.MEX_INSPECCION, "time"),
    HistorySortField.MEX_NOTES: (EventCategory.MEX_INSPECCION, "notes"),
    HistorySortField.CLEAR_USA: (EventCategory.CLEAR_USA, "time"),
    HistorySortField.USA_INSPECCION: (EventCategory.USA_INSPECCION, "time"),
    HistorySortField.USA_NOTES: (EventCategory.USA_INSPECCION, "notes"),
    HistorySortField.DELIVER: (EventCategory.DELIVERY, "time"),
    HistorySortField.DELIVER_NOTES: (EventCategory.DELIVERY, "notes"),
}
_JOINED_SORT = {HistorySortField.CLIENTE, HistorySortField.TRUCK, HistorySortField.TRAILER}


def _first_guide():
    return (
        select(func.min(Consolidate.guide_number))
        .where(Consolidate.trip_assigned_id == ShipmentAssign.id)
        .scalar_subquery()
    )


def _history_sort_expr(field: HistorySortField):
    """Expresión SQL para ordenar por una columna de la tabla del historial."""
    if field in _EVENT_SORT:
        category, kind = _EVENT_SORT[field]
        column = (
            ShipmentEventModel.event_time if kind == "time" else ShipmentEventModel.notes
        )
        # Igual que la tabla: se muestran todos los eventos (también de cancelados).
        return (
            select(func.max(column))
            .where(
                ShipmentEventModel.trip_assigned_id == ShipmentAssign.id,
                ShipmentEventModel.category == category.value,
            )
            .scalar_subquery()
        )
    return {
        HistorySortField.TRACKING_NUMBER: ShipmentAssign.tracking_number,
        HistorySortField.CUSTOMER_TRACKING: ShipmentAssign.customer_tracking,
        HistorySortField.TRAILER: func.coalesce(Trailer.trailer_number, _first_guide()),
        HistorySortField.CLIENTE: Client.name,
        HistorySortField.TRUCK: UnitTruck.unit_number,
        HistorySortField.ASSIGNATION: ShipmentAssign.assigned_day,
        HistorySortField.TYPE_OPERATION: ShipmentAssign.type_operation,
        HistorySortField.ORIGEN: ShipmentAssign.origen,
        HistorySortField.DESTINATION: ShipmentAssign.destination,
    }[field]


def _history_search(word: str):
    """El texto aparece en algún dato visible del embarque (sin distinguir mayúsculas)."""
    def has(column):
        # autoescape: un % o _ escrito por el usuario se busca literal.
        return column.icontains(word, autoescape=True)

    return or_(
        has(ShipmentAssign.tracking_number),
        has(ShipmentAssign.customer_tracking),
        has(ShipmentAssign.origen),
        has(ShipmentAssign.destination),
        has(ShipmentAssign.type_operation),
        has(ShipmentAssign.cfdi_uuid),
        has(ShipmentAssign.cancel_reason),
        has(Client.name),
        has(UnitTruck.unit_number),
        has(Trailer.trailer_number),
        has(Trailer.plates),
        has(Trailer.seal),
        exists(
            select(Consolidate.id).where(
                Consolidate.trip_assigned_id == ShipmentAssign.id,
                has(Consolidate.guide_number),
            )
        ),
        exists(
            select(ShipmentEventModel.id).where(
                ShipmentEventModel.trip_assigned_id == ShipmentAssign.id,
                has(ShipmentEventModel.notes),
            )
        ),
    )

>>>>>>> feature/migrate-types-to-fastapi
_EDITABLE_FIELDS = {
    "tracking_number",
    "customer_tracking",
    "type_operation",
    "origen",
    "destination",
<<<<<<< HEAD
=======
    "cfdi_uuid",
>>>>>>> feature/migrate-types-to-fastapi
}
_TRAILER_FIELDS = {"trailer_number", "plates", "state", "seal"}


class ShipmentRepository(BaseRepository[ShipmentAssign]):
    def __init__(self, db: Session):
        super().__init__(db, model=ShipmentAssign)

        self._db_shipment_event = ShipmentEventModel
        self._db = db

    def get_by_tracking(self, tracking_number: str) -> ShipmentAssign | None:
        return (
            self._db.query(ShipmentAssign)
            .filter(ShipmentAssign.tracking_number == tracking_number)
            .first()
        )

<<<<<<< HEAD
    def delete_shipment(
        self, shipment_to_inactive: ShipmentAssign, who_deleted: int
    ) -> str | None:
        shipment_to_inactive.is_active = False
=======
    def get_active_by_cfdi(
        self, cfdi_uuid: str, exclude_id: int | None = None
    ) -> ShipmentAssign | None:
        query = self._db.query(ShipmentAssign).filter(
            ShipmentAssign.cfdi_uuid == cfdi_uuid,
            ShipmentAssign.is_active.is_(True),
        )
        if exclude_id is not None:
            query = query.filter(ShipmentAssign.id != exclude_id)
        return query.first()

    def delete_shipment(
        self, shipment_to_inactive: ShipmentAssign, who_deleted: int, reason: str
    ) -> str | None:
        shipment_to_inactive.is_active = False
        shipment_to_inactive.cancel_reason = reason
        shipment_to_inactive.canceled_at = datetime.now(tz=UTC)
>>>>>>> feature/migrate-types-to-fastapi

        for event in shipment_to_inactive.events:
            event.is_active = False
            event.last_modify = datetime.now(tz=UTC)
            event.capture_by_id = who_deleted

        self.save(shipment_to_inactive)

        return shipment_to_inactive.customer_tracking

    def create(
        self,
        data: ShipmentCreateRequest,
        driver_id: int,
        service_type: ServiceType,
        user_id: int,
        new_trailer: Trailer | None,
        new_consolidate: list[Consolidate] | Consolidate | None,
    ) -> ShipmentAssign:

        consolidates_list = (
            new_consolidate
            if isinstance(new_consolidate, list)
            else ([new_consolidate] if new_consolidate is not None else [])
        )

        new_assgiment_shipment = ShipmentAssign(
            tracking_number=data.tracking_number,
            customer_tracking=data.customer_tracking,
            type_operation=data.type_operation,
            driver_id=driver_id,
            client_id=data.cliente,
            assigned_by=user_id,
            service_type=service_type,
            unit_truck_id=int(data.truck),
            origen=data.origen,
            destination=data.destination,
<<<<<<< HEAD
=======
            cfdi_uuid=data.cfdi_uuid,
>>>>>>> feature/migrate-types-to-fastapi
            is_active=True,
            trailer_id=new_trailer.id if new_trailer else None,
            consolidate_guide=consolidates_list,
        )
        return self.save(new_assgiment_shipment)

    def refresh(self, shipment: ShipmentAssign) -> ShipmentAssign:
        self._db.refresh(shipment)
        return shipment

    def get_shipment(self, id: int) -> ShipmentAssign:
        shipment_id = (
            self._db.query(ShipmentAssign).filter(ShipmentAssign.id == id).first()
        )
        if not shipment_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Shipment with {id} not found",
            )
        return shipment_id

    def update_shipment(
        self, id: int, shipment_data: ServiceTypeUnionRequestUpdate, user_id: int
    ) -> tuple[ShipmentAssign, list[ShipmentEventModel]]:

        shipment = self.get_shipment(id)

        # La respuesta trae cliente/truck como texto para mostrar (nombre, número
        # de unidad) y consolidate_guide como dicts: no se pueden asignar a las
        # columnas/relaciones, así que solo se actualizan campos escalares.
        changes = shipment_data.model_dump(
            include=_EDITABLE_FIELDS | _TRAILER_FIELDS, exclude_unset=True
        )
        for field, value in changes.items():
            target = shipment.trailer if field in _TRAILER_FIELDS else shipment
            if value is not None and target is not None:
                setattr(target, field, value)

        # Los eventos se AGREGAN al historial (no se reemplazan): sftp_send
        # referencia eventos existentes y el cascade borraría su historial.
        # El formulario reenvía todos los eventos; solo se agregan los nuevos.
        existing = {
            (e.category, e.event_time.replace(tzinfo=None, microsecond=0))
            for e in shipment.events
            if e.is_active and e.event_time
        }

        events = (
            shipment_data.events
            if isinstance(shipment_data.events, list)
            else [shipment_data.events]
        )

        new_events: list[ShipmentEventModel] = []
        for e in events:
            if e is None:
                continue
            key = (e.category.value, e.dateTime.replace(tzinfo=None, microsecond=0))
            if key in existing:
                continue
            new_event = ShipmentEventModel(
                category=e.category.value,
                event_time=e.dateTime,
                notes=e.notes,
                trip_assigned_id=id,
                capture_by_id=user_id,
            )
            shipment.events.append(new_event)
            new_events.append(new_event)

        self._db.commit()
        self._db.refresh(shipment)
        for event in new_events:
            self._db.refresh(event)
        return shipment, new_events

    def get_all_shipments(
        self, page: int = 1, limit: int = 10
    ) -> tuple[list[ShipmentAssign], int]:
        """Dashboard: embarques sin entregar + los entregados hoy."""

        today = datetime.combine(datetime.now().date(), time.min)
        delivered = and_(
            ShipmentEventModel.trip_assigned_id == ShipmentAssign.id,
            ShipmentEventModel.is_active.is_(True),
            ShipmentEventModel.category == EventCategory.DELIVERY.value,
        )
        is_delivered = exists(select(ShipmentEventModel.id).where(delivered))
        delivered_today = exists(
            select(ShipmentEventModel.id).where(
                delivered, ShipmentEventModel.event_time >= today
            )
        )

        query = self._db.query(ShipmentAssign).filter(
            ShipmentAssign.is_active.is_(True), or_(~is_delivered, delivered_today)
        )

        total = query.count()
        shipments = (
            query.order_by(ShipmentAssign.assigned_day.desc(), ShipmentAssign.id.desc())
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        return shipments, total

    def get_shipments_history(
        self,
<<<<<<< HEAD
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        client_name: int | None = None,
        driver_name: str | None = None,
        only_delivered: bool | None = None,
        delivered_event_type: str = EventCategory.DELIVERY.value,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[ShipmentAssign], int]:
        query = self._db.query(ShipmentAssign)

        if date_from is not None:
            query = query.filter(ShipmentAssign.assigned_day >= date_from)
        if date_to is not None:
            query = query.filter(ShipmentAssign.assigned_day <= date_to)
        if client_name is not None:
            query = query.filter(ShipmentAssign.client_id == client_name)
        if driver_name is not None:
            query = query.filter(ShipmentAssign.driver_id == driver_name)

        if only_delivered is not None:
            has_delivered = exists(
                select(ShipmentEventModel.id).where(
                    and_(
                        ShipmentEventModel.trip_assigned_id == ShipmentAssign.id,
                        ShipmentEventModel.is_active.is_(True),
                        ShipmentEventModel.category == delivered_event_type,
                    )
                )
            )
            query = query.filter(has_delivered if only_delivered else ~has_delivered)

        total = query.count()
        shipments = (
            query.order_by(ShipmentAssign.assigned_day.desc(), ShipmentAssign.id.desc())
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
=======
        status: HistoryStatus = HistoryStatus.DELIVERED,
        date_from: date | None = None,
        date_to: date | None = None,
        client_id: int | None = None,
        type_operation: str | None = None,
        q: str | None = None,
        sort_by: HistorySortField | None = None,
        sort_dir: SortDirection = SortDirection.DESC,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[ShipmentAssign], int]:
        """Historial: entregados, pendientes de entrega o cancelados.

        Las fechas filtran por día de asignación; date_to incluye el día completo.
        `q`: cada palabra debe aparecer en algún dato del embarque. Búsqueda y
        orden se aplican a todo el historial filtrado, antes de paginar.
        """
        query = self._db.query(ShipmentAssign)

        if status == HistoryStatus.CANCELED:
            query = query.filter(ShipmentAssign.is_active.is_(False))
        else:
            has_delivered = exists(
                select(ShipmentEventModel.id).where(
                    ShipmentEventModel.trip_assigned_id == ShipmentAssign.id,
                    ShipmentEventModel.is_active.is_(True),
                    ShipmentEventModel.category == EventCategory.DELIVERY.value,
                )
            )
            query = query.filter(
                ShipmentAssign.is_active.is_(True),
                has_delivered if status == HistoryStatus.DELIVERED else ~has_delivered,
            )

        if date_from is not None:
            query = query.filter(
                ShipmentAssign.assigned_day >= datetime.combine(date_from, time.min)
            )
        if date_to is not None:
            query = query.filter(
                ShipmentAssign.assigned_day
                < datetime.combine(date_to + timedelta(days=1), time.min)
            )
        if client_id is not None:
            query = query.filter(ShipmentAssign.client_id == client_id)
        if type_operation is not None:
            query = query.filter(ShipmentAssign.type_operation == type_operation)

        words = (q or "").split()
        if words or sort_by in _JOINED_SORT:
            # Uno a uno: no duplican filas (el conteo sigue siendo correcto).
            query = (
                query.outerjoin(Client, Client.id == ShipmentAssign.client_id)
                .outerjoin(UnitTruck, UnitTruck.id == ShipmentAssign.unit_truck_id)
                .outerjoin(Trailer, Trailer.id == ShipmentAssign.trailer_id)
            )
        for word in words:
            query = query.filter(_history_search(word))

        total = query.count()

        if sort_by is None:
            order = [ShipmentAssign.assigned_day.desc(), ShipmentAssign.id.desc()]
        else:
            expr = _history_sort_expr(sort_by)
            direction = expr.asc() if sort_dir == SortDirection.ASC else expr.desc()
            # Vacíos al final en ambos sentidos (MySQL los pone primero en ASC).
            order = [expr.is_(None), direction, ShipmentAssign.id.desc()]

        shipments = (
            query.order_by(*order).offset((page - 1) * limit).limit(limit).all()
>>>>>>> feature/migrate-types-to-fastapi
        )

        return shipments, total
