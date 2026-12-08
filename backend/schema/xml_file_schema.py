from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from typing import Any

from exeption import *

<<<<<<< HEAD
from schema.shipment_shcema import EventCategory, EventPayload
=======
from schema.shipment_shcema import EventCategory, EventPayload, TypeOperation
>>>>>>> feature/migrate-types-to-fastapi


class XmlRequest:
    customer_tracking: str
    type_operation: str
    scac_code: str
    tracking_number: str
    dateTime: str
    event_code: str
    notes: str | None


class EventCode(str, Enum):
    AFS = "pick_up"
    DPU = "departure"
    EXR = "mex_inspeccion"
    ECC = "clear_mex"
    ILR = "usa_inspeccion"
    CLR = "clear_usa"
    ST1 = "safety_yard"
    TSC = "deliver"


class BaseXMLTransformer(ABC):
    @abstractmethod
    def transform_event(self, data: EventPayload) -> dict[str, Any]:
        """Converts internal event data to the client's expected XML dictionary structure."""
        pass

    def format_filename(self, data: EventPayload, scac: str) -> str:
        """Converts internal filename format."""
        return ""


class ExpeditorsXMLService(BaseXMLTransformer):

    def validate_reference(self, reference: str | None) -> str:
<<<<<<< HEAD
        if not reference :
=======
        if not reference:
>>>>>>> feature/migrate-types-to-fastapi
            raise InvalidReferenceError(
                "Customer tracking reference is required and cannot be empty or None."
            )
        if len(reference) != 10:
            raise InvalidReferenceLengthError(
                f"The Reference {reference} should be 10 charactes lenght"
            )

        if not reference.startswith(("82B", "92B")):
            raise InvalidReferenceError(
                f"The Reference {reference} should start with 92B or 82B"
            )

        sufix = reference[3:]
        if not sufix.isdigit():
            raise InvalidReferenceError(
                f"The reference {reference} should just contain only one 'B'"
            )

        return reference.upper()

    def _format_datetime(self, dt: datetime | None) -> str:

        if not dt:
            raise InvalidEventDateTimeError("Event dateTime is required but was None.")

        return dt.strftime("%Y-%m-%dT%H:%M:%S")

    def _event_code(self, event: EventCategory) -> str:
        raw_event = event.value
        match raw_event:
            case "pick_up":
                return EventCode.AFS.name
            case "departure":
                return EventCode.DPU.name
            case "mex_inspeccion":
                return EventCode.EXR.name
            case "clear_mex":
                return EventCode.ECC.name
            case "usa_inspeccion":
                return EventCode.ILR.name
            case "clear_usa":
                return EventCode.CLR.name
            case "safety_yard":
                return EventCode.ST1.name
            case "deliver":
                return EventCode.TSC.name
            case _:
                raise InvalidEventCodeError(
                    "Status Event Invalid according to Expeditors Standarts"
                )

    def format_filename(self, data: EventPayload, scac: str) -> str:
        now_str = datetime.now().strftime("%Y%m%d%H%M%S")
        reference = self.validate_reference(data.customer_tracking)
        eventcode = self._event_code(data.event)
        return f"{scac.upper()}_{reference}_{eventcode}_{now_str}.xml"

<<<<<<< HEAD
    def transform_event(self, data: EventPayload) -> dict[str, Any]:
        valid_ref = self.validate_reference(data.customer_tracking)
        return {
            "AvisoEventos": {
                "ReferenciaExpd": valid_ref,
                "TipoOperacion": data.type_operation,
=======
    def operation_type_transfor_to_number(self, type_operation: str | None) -> int:
        """1 = southbound, 2 = northbound. EventPayload lo trae como texto en mayúsculas."""
        match (type_operation or "").strip().lower():
            case TypeOperation.SOUTHBOUND:
                return 1
            case TypeOperation.NORTHBOUND:
                return 2
            case _:
                raise ValueError(f"Tipo de operación no válido para el XML: {type_operation}")

    def transform_event(self, data: EventPayload) -> dict[str, Any]:
        valid_ref = self.validate_reference(data.customer_tracking)

        return {
            "AvisoEventos": {
                "ReferenciaExpd": valid_ref,
                "TipoOperacion": self.operation_type_transfor_to_number(
                    data.type_operation
                ),
>>>>>>> feature/migrate-types-to-fastapi
                "CodigoTransportista": data.scac_code,
                "ReferenciaTransportista": data.tracking_number,
                "CodigoEvento": self._event_code(data.event),
                "FechaHoraEvento": self._format_datetime(data.dateTime),
                "Comentarios": data.notes if data.notes else "",
            }
        }
