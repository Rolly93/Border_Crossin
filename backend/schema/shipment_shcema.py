<<<<<<< HEAD
=======
import re
>>>>>>> feature/migrate-types-to-fastapi
from datetime import date, datetime
from enum import Enum, StrEnum
from typing import Annotated, Any, Literal, Self

from pydantic import (
    AliasChoices,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    field_validator,
)

toUppercase = Annotated[
    str, BeforeValidator(lambda v: v.upper().strip() if isinstance(v, str) else v)
]
toCapitalCase = Annotated[
    str, BeforeValidator(lambda v: v.strip().upper() if isinstance(v, str) else v)
]
# trip_assigned.assigned_day es DATETIME; la API expone solo la fecha.
AssignationDate = Annotated[
    date, BeforeValidator(lambda v: v.date() if isinstance(v, datetime) else v)
]


<<<<<<< HEAD
=======
_UUID_RE = re.compile(
    r"^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$"
)


def _normalize_cfdi_uuid(value: Any) -> Any:
    """UUID del timbre fiscal (folio fiscal): vacío = sin UUID; se guarda en mayúsculas."""
    if value is None:
        return None
    if not isinstance(value, str):
        return value
    cleaned = value.strip().upper()
    if not cleaned:
        return None
    if not _UUID_RE.match(cleaned):
        raise ValueError(
            "UUID inválido: debe tener el formato XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"
        )
    return cleaned


CfdiUuid = Annotated[str | None, BeforeValidator(_normalize_cfdi_uuid)]


>>>>>>> feature/migrate-types-to-fastapi
class TypeOperation(StrEnum):
    SOUTHBOUND = "southbound"
    NORTHBOUND = "northbound"


<<<<<<< HEAD
=======
class HistoryStatus(StrEnum):
    DELIVERED = "delivered"
    PENDING = "pending"
    CANCELED = "canceled"


class HistorySortField(StrEnum):
    """Columnas ordenables del historial (mismas llaves que la tabla del frontend)."""

    TRACKING_NUMBER = "tracking_number"
    CUSTOMER_TRACKING = "customer_tracking"
    TRAILER = "trailer"
    CLIENTE = "cliente"
    TRUCK = "truck"
    ASSIGNATION = "assignation"
    TYPE_OPERATION = "type_operation"
    ORIGEN = "origen"
    DESTINATION = "destination"
    PICK_UP = "pick_up"
    DEPARTURE = "departure"
    CLEAR_MEX = "clear_mex"
    MEX_INSPECCION = "mex_inspeccion"
    MEX_NOTES = "mex_notes"
    CLEAR_USA = "clear_usa"
    USA_INSPECCION = "usa_inspeccion"
    USA_NOTES = "usa_notes"
    DELIVER = "deliver"
    DELIVER_NOTES = "deliver_notes"


class SortDirection(StrEnum):
    ASC = "asc"
    DESC = "desc"


>>>>>>> feature/migrate-types-to-fastapi
class ServiceType(StrEnum):
    TRAILER = "trailer_53ft"
    CONSOLIDATED = "consolidated"


class ShipmentStats(BaseModel):
    label: str
    value: int
    color: str


class EventCategory(str, Enum):
    PICK_UP = "pick_up"
    DEPARTURE = "departure"
    DELAY = "delay"
    MEX_INSPECCION = "mex_inspeccion"
    CLEAR_MEX = "clear_mex"
    USA_INSPECCION = "usa_inspeccion"
    CLEAR_USA = "clear_usa"
    SAFETY_YARD = "safety_yard"
    DELIVERY = "deliver"


class ShipmentEvent(BaseModel):
    category: EventCategory
    dateTime: datetime
    notes: str | None

    model_config = ConfigDict(from_attributes=True)


class ConsolidateGuideItem(BaseModel):
    client_id: int | str = Field(gt=0)
    guide_number: str
    pieces: int
    weight: float


class ConsolodateGuideCreate(BaseModel):
    client_id: int
    guide_number: str
    trip_assigned_id: int
    pieces: int
    weight: float


class ConsolidateGuideItemResponse(ConsolidateGuideItem):
    id: int


class ShipmentCreateRequest(BaseModel):
    """Cuerpo de POST /shipment/create. Lo que manda el formulario de embarque."""

    tracking_number: toUppercase = Field(min_length=1, max_length=100)
    customer_tracking: toUppercase = Field(min_length=1, max_length=100)
    type_operation: TypeOperation = Field(default=TypeOperation.NORTHBOUND)
    cliente: int = Field(gt=0, description="ID del cliente")
    origen: str = Field(min_length=1, max_length=200)
    truck: str = Field(min_length=1, max_length=20, description="Operador ID")
    destination: str = Field(
        min_length=1,
        max_length=200,
        validation_alias=AliasChoices("destination", "destino"),
    )
<<<<<<< HEAD
=======
    cfdi_uuid: CfdiUuid = None
>>>>>>> feature/migrate-types-to-fastapi


class ShipmentResponse(BaseModel):
    id: int
    tracking_number: toUppercase = Field(min_length=1, max_length=100)
    customer_tracking: toUppercase = Field(min_length=1, max_length=100)
    type_operation: TypeOperation = Field(default=TypeOperation.NORTHBOUND)
    cliente: str = Field(description="ID del cliente")
    origen: str = Field(min_length=1, max_length=200)
    truck: str = Field(min_length=1, max_length=20, description="Operador ID")
    destination: str = Field(
        min_length=1,
        max_length=200,
        validation_alias=AliasChoices("destination", "destino"),
    )

    events: list[ShipmentEvent] | None
<<<<<<< HEAD
=======
    # Editable: se puede agregar o corregir después de asignar.
    cfdi_uuid: CfdiUuid = None
    # Solo lectura: se llenan al cancelar el embarque.
    cancel_reason: str | None = None
    canceled_at: datetime | None = None
>>>>>>> feature/migrate-types-to-fastapi

    @field_validator("events", mode="before")
    @classmethod
    def clean_events(cls, v: Any) -> Any:
        if isinstance(v, list):
            return [item for item in v if item is not None]
        return v

    model_config = ConfigDict(from_attributes=True)


class TrailerRequest(ShipmentCreateRequest):
    service_type: Literal[ServiceType.TRAILER] = ServiceType.TRAILER
    trailer_number: str = Field(min_length=2, max_length=50)
    plates: str = Field(min_length=2, max_length=30)
    state: str = Field(min_length=1, max_length=10, default="N/A")
    seal: str = Field(min_length=2, max_length=50)


class TrailerCreate(BaseModel):
    trailer_number: str
    plates: str
    state: str
    seal: str


class ShipmentUpdate(ShipmentResponse): ...


class ConsolidateRequest(ShipmentCreateRequest):
    service_type: Literal[ServiceType.CONSOLIDATED] = ServiceType.CONSOLIDATED
    consolidate_guide: list[ConsolidateGuideItem] = Field(min_length=1)


class ConsolidateResponse(ShipmentResponse):
    service_type: Literal[ServiceType.CONSOLIDATED] = ServiceType.CONSOLIDATED
    consolidate_guide: list[ConsolidateGuideItemResponse] = Field(min_length=1)
    id: int
    assignation: AssignationDate


class TrailerResponse(ShipmentResponse):
    id: int
    assignation: AssignationDate
    service_type: Literal[ServiceType.TRAILER] = ServiceType.TRAILER
    trailer_number: str = Field(min_length=2, max_length=50)
    plates: str = Field(min_length=2, max_length=30)
    state: str = Field(min_length=1, max_length=10, default="N/A")
    seal: str = Field(min_length=2, max_length=50)


class EventPayload(BaseModel):
    tracking_number: toUppercase | None
    customer_tracking: toUppercase | None
    cliente: toUppercase | None
    truck: toUppercase | None
    vehicle_type: toUppercase | None
    trailer: toUppercase | None
    origen: toUppercase | None
    scac_code: toCapitalCase
    destination: toUppercase | None
    type_operation: toUppercase | None
    event: EventCategory
    dateTime: datetime
    notes: str | None

    @classmethod
    def from_shipment_update(cls, shipment_data: ShipmentUpdate) -> list[Self]:
        events_list = (
            shipment_data.events
            if isinstance(shipment_data.events, list)
            else [shipment_data.events]
        )

        shipment_meta = shipment_data.model_dump(exclude={"events"})

        return [
            cls(
                **shipment_meta,
                event=e.category,
                dateTime=e.dateTime,
                notes=e.notes,
            )
            for e in events_list
            if e is not None
        ]


<<<<<<< HEAD
=======
class CancelShipmentRequest(BaseModel):
    reason: str = Field(min_length=5, max_length=255)

    @field_validator("reason", mode="before")
    @classmethod
    def _strip(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


>>>>>>> feature/migrate-types-to-fastapi
class UpdateShipment(BaseModel):
    id: int
    tracking_number: str
    events_total: int | None


class ShipmentUpdateResponse(BaseModel):
    status: str
    data: UpdateShipment


ServiceTypeUnionRequest = Annotated[
    ConsolidateRequest | TrailerRequest, Field(discriminator="service_type")
]
ServiceTypeUnionResponse = Annotated[
    ConsolidateResponse | TrailerResponse, Field(discriminator="service_type")
]


ServiceTypeUnionRequestUpdate = Annotated[
    ConsolidateResponse | TrailerResponse, Field(discriminator="service_type")
]


class PaginatedShipmentResponse(BaseModel):
    data: list[ServiceTypeUnionResponse]
    totalRecords: int
    hasNextPage: bool
    page: int
    limit: int
