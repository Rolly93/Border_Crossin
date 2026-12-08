import logging
<<<<<<< HEAD
=======
from datetime import UTC, date
>>>>>>> feature/migrate-types-to-fastapi

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from exeption.sftp_exception import SftpConfigUnreadable
from integrations.deps.aws_dep import LambdaClientDep
from model.db_model import (
    ShipmentAssign,
    ShipmentEventModel,
    Trailer,
)
from repository import ShipmentRepository
from repository.cliente_repository import ClientServiceType
from repository.consolidated_repository import ConsolidateRepository
from repository.trailer_repository import TrailerRepository
from repository.unit_repository import UnitRepository
from schema.shipment_shcema import (
    ConsolidateGuideItemResponse,
    ConsolidateResponse,
    ConsolodateGuideCreate,
    EventCategory,
<<<<<<< HEAD
=======
    HistorySortField,
    HistoryStatus,
>>>>>>> feature/migrate-types-to-fastapi
    PaginatedShipmentResponse,
    ServiceType,
    ServiceTypeUnionRequest,
    ServiceTypeUnionRequestUpdate,
    ServiceTypeUnionResponse,
    ShipmentCreateRequest,
    ShipmentEvent,
    TrailerCreate,
<<<<<<< HEAD
    TrailerResponse,
)
from service import alerting
from service.shipment_dispatch_service import ShipmentDispatchService
=======
    SortDirection,
    TrailerResponse,
    TypeOperation,
)
from service import alerting
from service.shipment_dispatch_service import ShipmentDispatchService
from service.xml_factory import sends_xml
>>>>>>> feature/migrate-types-to-fastapi
from utility.cliente_service import ClienteService
from utility.reference_rule_service import ReferenceRuleService

logger = logging.getLogger(__name__)


class ShipmentService:
    def __init__(self, db: Session, aws_client: LambdaClientDep | None = None):
        self.db: Session = db
        self._shipment_db = ShipmentRepository(self.db)
        self._client_service = ClienteService(self.db)
        self._reference_rule = ReferenceRuleService(self.db)
        self._unit_repo = UnitRepository(self.db)
        self._trailer_repo = TrailerRepository(self.db)
        self._consolidate_repo = ConsolidateRepository(self.db)
        self._dispatchService = ShipmentDispatchService(db, aws_client)

    def get_all_shipments(
        self, page: int = 1, limit: int = 10
    ) -> PaginatedShipmentResponse:
        raw_shipments, total = self._shipment_db.get_all_shipments(page, limit)
        return PaginatedShipmentResponse(
            data=[self._to_response(s) for s in raw_shipments],
            totalRecords=total,
            hasNextPage=(page * limit) < total,
            page=page,
            limit=limit,
        )

<<<<<<< HEAD
=======
    def get_shipment_history(
        self,
        status: HistoryStatus,
        date_from: date | None = None,
        date_to: date | None = None,
        client_id: int | None = None,
        type_operation: TypeOperation | None = None,
        q: str | None = None,
        sort_by: HistorySortField | None = None,
        sort_dir: SortDirection = SortDirection.DESC,
        page: int = 1,
        limit: int = 20,
    ) -> PaginatedShipmentResponse:
        raw_shipments, total = self._shipment_db.get_shipments_history(
            status=status,
            date_from=date_from,
            date_to=date_to,
            client_id=client_id,
            type_operation=type_operation.value if type_operation else None,
            q=q,
            sort_by=sort_by,
            sort_dir=sort_dir,
            page=page,
            limit=limit,
        )
        return PaginatedShipmentResponse(
            data=[self._to_response(s) for s in raw_shipments],
            totalRecords=total,
            hasNextPage=(page * limit) < total,
            page=page,
            limit=limit,
        )

>>>>>>> feature/migrate-types-to-fastapi
    @staticmethod
    def _to_response(s: ShipmentAssign) -> ServiceTypeUnionResponse:
        valid_categories = {c.value for c in EventCategory}
        events = [
            ShipmentEvent(
                category=EventCategory(e.category), dateTime=e.event_time, notes=e.notes
            )
            for e in s.events
            if e.event_time and e.category in valid_categories
        ]
        service_shipment_data: ServiceTypeUnionResponse | None = None
<<<<<<< HEAD
=======
        # Se guarda en UTC sin zona (MySQL la pierde): se marca para el navegador.
        canceled_at = s.canceled_at
        if canceled_at is not None and canceled_at.tzinfo is None:
            canceled_at = canceled_at.replace(tzinfo=UTC)
>>>>>>> feature/migrate-types-to-fastapi
        truck_value = (
            getattr(s.truck, "unit_number", None)
            or getattr(s.truck, "number", None)
            or (str(s.unit_truck_id) if s.unit_truck_id is not None else "")
        )
        if s.service_type == ServiceType.CONSOLIDATED:
            service_shipment_data = ConsolidateResponse(
                id=s.id,
                tracking_number=s.tracking_number,
                assignation=s.assigned_day,
                customer_tracking=s.customer_tracking,
                type_operation=s.type_operation,
                service_type=ServiceType.CONSOLIDATED,
                cliente=s.client.name,
                origen=s.origen,
                destination=s.destination,
                truck=truck_value,
                events=events,
<<<<<<< HEAD
=======
                cfdi_uuid=s.cfdi_uuid,
                cancel_reason=s.cancel_reason,
                canceled_at=canceled_at,
>>>>>>> feature/migrate-types-to-fastapi
                consolidate_guide=[
                    ConsolidateGuideItemResponse(
                        id=g.id,
                        client_id=g.client_id,
                        guide_number=g.guide_number,
                        pieces=g.pieces,
                        weight=g.weight,
                    )
                    for g in s.consolidate_guide
                ],
            )
        if s.service_type == ServiceType.TRAILER and s.trailer:
            service_shipment_data = TrailerResponse(
                id=s.id,
                assignation=s.assigned_day,
                service_type=ServiceType.TRAILER,
                trailer_number=s.trailer.trailer_number,
                plates=s.trailer.plates,
                state=s.trailer.state,
                seal=s.trailer.seal,
                tracking_number=s.tracking_number,
                customer_tracking=s.customer_tracking,
                type_operation=s.type_operation,
                cliente=s.client.name,
                origen=s.origen,
                destination=s.destination,
                truck=truck_value,
                events=events,
<<<<<<< HEAD
=======
                cfdi_uuid=s.cfdi_uuid,
                cancel_reason=s.cancel_reason,
                canceled_at=canceled_at,
>>>>>>> feature/migrate-types-to-fastapi
            )
        if not service_shipment_data:
            raise ValueError(
                "El embarque no cuenta con un servicio válido asociado (Consolidado o Tráiler)."
            )

        return service_shipment_data

    def _build_service_response(
        self, shipment: ShipmentAssign
    ) -> TrailerResponse | ConsolidateResponse:
        return self._to_response(shipment)

    def create_shipment(
        self, data: ServiceTypeUnionRequest, user_id: int
    ) -> ShipmentAssign:
        client = self._client_service.get_client(data)

        if self._shipment_db.get_by_tracking(data.tracking_number):
            raise HTTPException(
                status.HTTP_409_CONFLICT, "Ese número de embarque ya existe"
            )

        self._reference_rule.validate(
            client_id=data.cliente,
            operation=data.type_operation,
            reference=data.customer_tracking,
        )
<<<<<<< HEAD
=======
        self._ensure_cfdi_free(data.cfdi_uuid)
>>>>>>> feature/migrate-types-to-fastapi

        # El formulario manda en `truck` el ID del operador; su unidad debe estar
        # activa y con la asignación abierta: el operador es quien maneja.
        if not (data_unit := self._unit_repo.get_unit_by_driver(data.truck)):
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                "El operador seleccionado no tiene una unidad asignada",
            )
        unit = data_unit
        if unit.state != "ACTIVA":
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"La unidad {data.truck} no está activa (estado: {unit.state})",
            )
        if not (assignment := self._unit_repo.get_open_assignment(unit.id)):
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"La unidad {data.truck} no tiene operador asignado",
            )
        if not data.service_type:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND, detail="Falta Caputar el Tipo de Servicio"
            )
        trailer_obj: Trailer | None = None
        if data.service_type == ServiceType.TRAILER:
            trailer_data = TrailerCreate(
                plates=data.plates,
                seal=data.seal,
                trailer_number=data.trailer_number,
                state=data.state,
            )
            trailer_obj = self._trailer_repo.create_trailer(trailer_data)

        # =====================================================
        # CREAR SHIPMENT
        # =====================================================

        s = ShipmentCreateRequest(
            tracking_number=data.tracking_number,
            customer_tracking=data.customer_tracking,
            type_operation=data.type_operation,
            cliente=data.cliente,
            origen=data.origen,
            truck=str(unit.id),
            destination=data.destination,
<<<<<<< HEAD
=======
            cfdi_uuid=data.cfdi_uuid,
>>>>>>> feature/migrate-types-to-fastapi
        )

        shipment = self._shipment_db.create(
            data=s,
            driver_id=assignment.driver_id,
            service_type=ServiceType(data.service_type),
            user_id=user_id,
            new_trailer=trailer_obj,
            new_consolidate=[],
        )
        # =====================================================
        # CONSOLIDATED
        # =====================================================

        if data.service_type == ServiceType.CONSOLIDATED and data.consolidate_guide:
            new_consolidate = [
                ConsolodateGuideCreate(
                    client_id=int(g.client_id),
                    trip_assigned_id=shipment.id,
                    guide_number=g.guide_number,
                    weight=g.weight,
                    pieces=g.pieces,
                )
                for g in data.consolidate_guide
            ]

            self._consolidate_obj = self._consolidate_repo.create_consolidate(
                new_consolidate, client=client
            )
            self._shipment_db.refresh(shipment)
        # =====================================================
        # Shipment Created
        # =====================================================

        if (
            client_data := self._client_service.get_client_service(
                client.id,
                ClientServiceType.EMAIL,
            )
        ) and client_data.emailService:

            self._dispatchService.notify_assigment(
                emails=client_data.emailService.email,
                data=shipment,
<<<<<<< HEAD
                unit=data_unit,
                assigment=assignment,
=======
>>>>>>> feature/migrate-types-to-fastapi
            )

        return shipment

<<<<<<< HEAD
    def delete_shipmnet(self, id: int, user: int) -> str | None:
        shipment_found = self._shipment_db.get_shipment(id)

        shipment_delete = self._shipment_db.delete_shipment(shipment_found, user)
=======
    def delete_shipmnet(self, id: int, user: int, reason: str) -> str | None:
        shipment_found = self._shipment_db.get_shipment(id)
        if not shipment_found.is_active:
            raise HTTPException(
                status.HTTP_409_CONFLICT, "El embarque ya está cancelado"
            )

        shipment_delete = self._shipment_db.delete_shipment(
            shipment_found, user, reason
        )
>>>>>>> feature/migrate-types-to-fastapi
        return shipment_delete

    def update_shipment(
        self,
        shipment_id: int,
        shipment_data: ServiceTypeUnionRequestUpdate,
        user_id: int,
    ) -> tuple[ShipmentAssign, list[int]]:
        """Actualiza el embarque. Devuelve también los ids de envíos SFTP pendientes,
        que quien llama debe procesar en segundo plano (`sftp_dispatcher.process_sends`).
        """

        current = self._shipment_db.get_shipment(shipment_id)
<<<<<<< HEAD
=======
        if not current.is_active:
            raise HTTPException(
                status.HTTP_409_CONFLICT, "El embarque está cancelado; no se puede modificar"
            )
>>>>>>> feature/migrate-types-to-fastapi
        self._reference_rule.validate(
            client_id=current.client_id,
            operation=shipment_data.type_operation or current.type_operation,
            reference=shipment_data.customer_tracking or current.customer_tracking,
        )
<<<<<<< HEAD
=======
        previous_cfdi = current.cfdi_uuid
        self._ensure_cfdi_free(shipment_data.cfdi_uuid, exclude_id=shipment_id)
>>>>>>> feature/migrate-types-to-fastapi

        shipment, new_events = self._shipment_db.update_shipment(
            shipment_id, shipment_data, user_id
        )

        pending_send_ids = self._dispatch_sftp(shipment, new_events)
        # Sin eventos nuevos no hay nada que avisar: no se gasta un correo.
        if new_events:
            self._notify_status(shipment)
<<<<<<< HEAD
=======
        # UUID agregado o corregido: se reenvía el aviso de asignación con él.
        if shipment.cfdi_uuid and shipment.cfdi_uuid != previous_cfdi:
            self._notify_assignment(shipment)
>>>>>>> feature/migrate-types-to-fastapi

        return shipment, pending_send_ids

    def _dispatch_sftp(
        self, shipment: ShipmentAssign, new_events: list[ShipmentEventModel]
    ) -> list[int]:
<<<<<<< HEAD
=======
        # Sin XML para esta operación no hay envío, error ni alerta.
        if not sends_xml(shipment.type_operation):
            return []
>>>>>>> feature/migrate-types-to-fastapi
        try:
            service = self._client_service.get_client_service(
                shipment.client_id,
                ClientServiceType.SFTP,
            )
        except SftpConfigUnreadable as err:
            # El embarque ya se guardó: los envíos quedan fallidos y se alerta a soporte.
            alerting.report("sftp_config_unreadable", str(err), location=f"sftp_config:{err.config_id}")
            self._dispatchService.dispatch_events(new_events, err.config_id, unavailable_reason=str(err))
            return []

        if not service.sftService:
            return []
        sends = self._dispatchService.dispatch_events(new_events, service.sftService.id)
        return [s.id for s in sends if s.status == "pending"]

<<<<<<< HEAD
=======
    def _ensure_cfdi_free(
        self, cfdi_uuid: str | None, exclude_id: int | None = None
    ) -> None:
        """Un UUID de Carta Porte no puede estar en dos embarques activos."""
        if not cfdi_uuid:
            return
        if other := self._shipment_db.get_active_by_cfdi(cfdi_uuid, exclude_id):
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Ese UUID de Carta Porte ya está en el embarque {other.tracking_number}",
            )

    def _notify_assignment(self, shipment: ShipmentAssign) -> None:
        client_data = self._client_service.get_client_service(
            shipment.client_id, ClientServiceType.EMAIL
        )
        if client_data and client_data.emailService:
            self._dispatchService.notify_assigment(
                emails=client_data.emailService.email, data=shipment
            )

>>>>>>> feature/migrate-types-to-fastapi
    def _notify_status(self, shipment: ShipmentAssign) -> None:
        service = self._client_service.get_client_service(
            shipment.client_id,
            ClientServiceType.EMAIL,
        )
        if service.emailService:
            self._dispatchService.notify_status(
                emails=service.emailService.email,
                client_name=shipment.client.name,
                build_response=lambda: self._build_service_response(shipment=shipment),
            )
