from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from model.db_model import Client
from repository.cliente_repository import ClienteRepository, ClientServiceType
from repository.email_repository import EmailRepository
from repository.sftp_repository import SftpRepository
from schema import (
    ClienteServiceResponse,
    ClientRequest,
    EmailConfigurationRequest,
    SftpConfigurationRequest,
)
from schema.client_schema import MetricsClientResponse
from schema.shipment_shcema import ShipmentCreateRequest




class ClienteService:

    def __init__(self, db: Session):
        self._db = ClienteRepository(db)
        self._sftp_service = SftpRepository(db)
        self._email_repo = EmailRepository(db)

    def get_client(self, data: ShipmentCreateRequest) -> Client:
        if (
            not (client := self._db.get_data_of_client(data.cliente))
            or not client.still_active
        ):
            raise HTTPException(
                status.HTTP_404_NOT_FOUND, "Cliente no encontrado o inactivo"
            )
        return client

<<<<<<< HEAD
    def create_client(self, data: ClientRequest) -> Client:
=======
    def _validate_name(self, name: str, client_id: int | None = None) -> None:
        if not (other := self._db.find_by_name(name, exclude_id=client_id)):
            return
        detail = "Ya existe un cliente con ese nombre"
        if not other.still_active:
            detail += " (está dado de baja: puedes reactivarlo)"
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)

    def create_client(self, data: ClientRequest) -> Client:
        self._validate_name(data.name)
>>>>>>> feature/migrate-types-to-fastapi
        new_client = self._db.create_new_client(data)

        emails_to_add = data.email if data.email else []
        if emails_to_add:
            self._db.add_emails_to_client(new_client.id, emails_to_add)
            self._email_repo.toggle_client_emails(new_client.id, data.emailService)
        return new_client

    def update_client_info(self, client_id: int, data: ClientRequest) -> Client:
        client = self._db.get_client_by_id(client_id)
        if not client:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Client not found",
            )

<<<<<<< HEAD
=======
        self._validate_name(data.name, client_id)
>>>>>>> feature/migrate-types-to-fastapi
        client.name = data.name
        client.phonenumber = data.phonenumber
        if data.email:
            self._db.add_emails_to_client(client_id, data.email)
        # Solo enciende/apaga los correos; el cliente sigue activo y las direcciones se conservan.
        self._email_repo.toggle_client_emails(client_id, data.emailService)

        return self._db.save(client)

    def get_client_service(
        self, client_id: int, service_type: ClientServiceType
    ) -> ClienteServiceResponse:

        client = self._db.get_client_by_id(client_id)
        if not client:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Client with id {client_id} not found",
            )

        sftp_service: SftpConfigurationRequest | None = None
        email_service: EmailConfigurationRequest | None = None

        if service_type == ClientServiceType.SFTP:
            # Ya viene descifrada; puede lanzar SftpConfigUnreadable (lo maneja quien despacha).
            sftp_service = self._sftp_service.get_sftp_data(client.id)

        if service_type == ClientServiceType.EMAIL:
            active_emails = self._db.get_active_emails(client.id)
            # Sin correos activos no hay servicio: no se intenta ningún envío.
            if active_emails:
                email_service = EmailConfigurationRequest(email=active_emails)

        return ClienteServiceResponse(
            id=client.id,
            name=client.name,
            sftService=sftp_service,
            emailService=email_service,
        )

    def get_all_clients(self, page: int = 1, limit: int = 10):
        return self._db.get_all_clients(page, limit)

    def get_client_dropdown_options(self) -> list[dict[str, str | int]]:
        return self._db.get_clients_names()

    def delete_client(self, client_id: int) -> None:
        client_to_inactive = self._db.get_client_by_id(client_id)
        if client_to_inactive is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Client not found",
            )

        self._db.toggle_client_status(client_to_inactive.id, False)
        self._email_repo.toggle_client_emails(client_to_inactive.id, False)
        self._db.save(client_to_inactive)

    def reactive_client(self, client_id: int) -> None:
        client_to_reactive = self._db.get_client_by_id(client_id)
        if client_to_reactive is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Client with id {client_id} not found",
            )

        self._db.toggle_client_status(client_to_reactive.id, True)
        self._email_repo.toggle_client_emails(client_to_reactive.id, True)
        self._db.save(client_to_reactive)

    def get_metrics(self) -> MetricsClientResponse:
        sftp_data = self._sftp_service.get_all_sftp_data()
        all_clients = self._db.get_clients_names()

        return MetricsClientResponse(
            totalClients=len(all_clients),
            emailService=self._email_repo.count_clients_with_active_email(),
            sftpService=len(sftp_data),
        )
