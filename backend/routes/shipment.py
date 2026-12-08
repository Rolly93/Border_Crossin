<<<<<<< HEAD
from fastapi import APIRouter, BackgroundTasks, status
=======
from datetime import date

from fastapi import APIRouter, BackgroundTasks, Query, status
>>>>>>> feature/migrate-types-to-fastapi

from deps.auth import CurrentUser, get_user_id
from deps.service import ShipmentSvc
from schema.shipment_shcema import (
<<<<<<< HEAD
=======
    CancelShipmentRequest,
    HistorySortField,
    HistoryStatus,
>>>>>>> feature/migrate-types-to-fastapi
    PaginatedShipmentResponse,
    ServiceTypeUnionRequest,
    ServiceTypeUnionRequestUpdate,
    ShipmentUpdateResponse,
<<<<<<< HEAD
=======
    SortDirection,
    TypeOperation,
>>>>>>> feature/migrate-types-to-fastapi
    UpdateShipment,
)
from service.sftp_dispatcher import process_sends

router = APIRouter(
    prefix="/shipment",
    tags=["Shipments"],
)


@router.get("/", response_model=PaginatedShipmentResponse)
async def shipment_dashboard(
    service: ShipmentSvc,
    current_user: CurrentUser,
    page: int = 1,
    limit: int = 10,
):
    return service.get_all_shipments(page=page, limit=limit)


<<<<<<< HEAD
=======
@router.get("/history", response_model=PaginatedShipmentResponse)
async def shipment_history(
    service: ShipmentSvc,
    current_user: CurrentUser,
    status: HistoryStatus = HistoryStatus.DELIVERED,
    date_from: date | None = None,
    date_to: date | None = None,
    client_id: int | None = None,
    type_operation: TypeOperation | None = None,
    q: str | None = Query(None, max_length=100, description="Texto a buscar"),
    sort_by: HistorySortField | None = None,
    sort_dir: SortDirection = SortDirection.DESC,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    """Embarques entregados (por defecto), pendientes de entrega o cancelados.

    La búsqueda (`q`) y el orden (`sort_by`, `sort_dir`) abarcan todo el
    historial filtrado, no solo la página.
    """
    return service.get_shipment_history(
        status=status,
        date_from=date_from,
        date_to=date_to,
        client_id=client_id,
        type_operation=type_operation,
        q=q,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        limit=limit,
    )


>>>>>>> feature/migrate-types-to-fastapi
@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
)
async def create_shipment(
    shipment: ServiceTypeUnionRequest,
    current_user: CurrentUser,
    service: ShipmentSvc,
):
    service.create_shipment(shipment, get_user_id(current_user))


@router.put("/{id}/update")
async def update_trip(
    id: int,
    shipment_data: ServiceTypeUnionRequestUpdate,
    current_user: CurrentUser,
    service: ShipmentSvc,
    background: BackgroundTasks,
) -> ShipmentUpdateResponse:
    updated, pending_send_ids = service.update_shipment(
        id, shipment_data, int(current_user.sub)
    )
    if pending_send_ids:
        # Los XML se suben después de responder (4 intentos con espera).
        background.add_task(process_sends, pending_send_ids)

    return ShipmentUpdateResponse(
        status="success",
        data=UpdateShipment(
            id=updated.id,
            tracking_number=updated.tracking_number,
            events_total=len(list(updated.events)),
        ),
    )


@router.patch("/{id}/delete", status_code=status.HTTP_202_ACCEPTED)
async def delete_shipment(
    id: int,
<<<<<<< HEAD
    current_user: CurrentUser,
    service: ShipmentSvc,
):
    service.delete_shipmnet(id, int(current_user.sub))
=======
    body: CancelShipmentRequest,
    current_user: CurrentUser,
    service: ShipmentSvc,
):
    """Cancela el embarque (no lo borra); el motivo es obligatorio."""
    service.delete_shipmnet(id, get_user_id(current_user), body.reason)
>>>>>>> feature/migrate-types-to-fastapi
