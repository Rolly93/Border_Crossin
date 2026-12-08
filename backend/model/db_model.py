from __future__ import annotations

from datetime import UTC, date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
<<<<<<< HEAD
)

=======
    validates,
)

from utility.encryption import EncryptedString, blind_index
>>>>>>> feature/migrate-types-to-fastapi
from schema.cargo_schema import CargoTypeEnum
from schema.employee_schema import TypeUnit
from schema.shipment_shcema import ServiceType, TypeOperation
from schema.unit_schema import UnitState

hire_date: date = date.today()


class Base(DeclarativeBase):
    pass


# ==============================================================================
# 1. PERSONAL Y USUARIOS
# ==============================================================================
class Employee(Base):
    __tablename__ = "employee"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    last_name: Mapped[str] = mapped_column(String(200), nullable=False)
    role: Mapped[str] = mapped_column(
        String(50), nullable=False, default=CargoTypeEnum.CSR
    )
    date_birth: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    hire_date: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
<<<<<<< HEAD
    rfc: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
=======
    rfc: Mapped[str] = mapped_column(EncryptedString, nullable=False)
    rfc_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
>>>>>>> feature/migrate-types-to-fastapi
    still_employee: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relaciones
    user: Mapped[User | None] = relationship(
        "User", back_populates="employee", uselist=False
    )
    driver_details: Mapped[DriverDetails | None] = relationship(
        "DriverDetails", back_populates="employee", uselist=False
    )

<<<<<<< HEAD
=======
    @validates("rfc")
    def _index_rfc(self, _: str, value: str) -> str:
        self.rfc_hash = blind_index("rfc", value)
        return value

>>>>>>> feature/migrate-types-to-fastapi

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    hashed_password: Mapped[str] = mapped_column(String(250), nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    employee_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("employee.id"), nullable=True
    )

    # Relaciones
    employee: Mapped[Employee | None] = relationship("Employee", back_populates="user")
    shipment_assigns: Mapped[list[ShipmentAssign]] = relationship(
        "ShipmentAssign", back_populates="assigned_by_user"
    )
    trip_events: Mapped[list[ShipmentEventModel]] = relationship(
        "ShipmentEventModel", back_populates="capturer"
    )


class DriverDetails(Base):
    __tablename__ = "driver_details"

    employee_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employee.id"), primary_key=True
    )
<<<<<<< HEAD
    license_number: Mapped[str] = mapped_column(String(50), unique=True)
    expiration_date: Mapped[date] = mapped_column(Date, nullable=False)
    hire_by: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"))
    gafet_id: Mapped[str] = mapped_column(
        String(24), nullable=True, unique=True, default="N/A"
    )
=======
    license_number: Mapped[str] = mapped_column(EncryptedString)
    license_number_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    expiration_date: Mapped[date] = mapped_column(Date, nullable=False)
    hire_by: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"))
    gafet_id: Mapped[str | None] = mapped_column(EncryptedString, nullable=True)
    gafet_id_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
>>>>>>> feature/migrate-types-to-fastapi

    # Relaciones
    employee: Mapped[Employee] = relationship(
        "Employee", back_populates="driver_details"
    )
    shipment_assigns: Mapped[list[ShipmentAssign]] = relationship(
        "ShipmentAssign", back_populates="driver"
    )

<<<<<<< HEAD
=======
    @validates("license_number", "gafet_id")
    def _index_fields(self, name: str, value: str | None) -> str | None:
        setattr(self, f"{name}_hash", blind_index(name, value))
        return value

>>>>>>> feature/migrate-types-to-fastapi
    @property
    def id(self) -> int:
        return self.employee_id


# ==============================================================================
# 2. CLIENTES Y SERVICIOS
# ==============================================================================
class Client(Base):
    __tablename__ = "client"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    still_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    phonenumber: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Relaciones
    sftp_services: Mapped[list[SftpService]] = relationship(
        "SftpService", back_populates="client"
    )
    shipment_assigns: Mapped[list[ShipmentAssign]] = relationship(
        "ShipmentAssign", back_populates="client"
    )
    email_recipients: Mapped[list[ClientEmailRecipient]] = relationship(
        "ClientEmailRecipient", back_populates="client"
    )
    consolidates: Mapped[list[Consolidate]] = relationship(
        "Consolidate", back_populates="client"
    )


class ClientReferenceRule(Base):
    """Prefijos de referencia permitidos por cliente y tipo de operación."""

    __tablename__ = "client_reference_rule"
    __table_args__ = (
        UniqueConstraint(
            "client_id", "operation_type", "prefix", name="uq_client_reference_rule"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.id", ondelete="CASCADE"), nullable=False
    )
    operation_type: Mapped[str] = mapped_column(String(20), nullable=False)
    prefix: Mapped[str] = mapped_column(String(10), nullable=False)
    reference_length: Mapped[int | None] = mapped_column(Integer, nullable=True)


class ClientEmailRecipient(Base):
    __tablename__ = "client_email_recipient"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.id", ondelete="CASCADE"), nullable=False
    )
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relaciones
    client: Mapped[Client] = relationship("Client", back_populates="email_recipients")


class SftpService(Base):
    __tablename__ = "sftp_service"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # host, username y password se guardan cifrados (Fernet); ver SftpRepository.
    host: Mapped[str] = mapped_column(String(512), nullable=False)
    username: Mapped[str] = mapped_column(String(512), nullable=False)
    encrypted_password: Mapped[str] = mapped_column(String(512), nullable=False)
    # Llave pública del servidor ("<tipo> <base64>"), guardada en la primera prueba exitosa.
    host_key: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    port: Mapped[int] = mapped_column(Integer, nullable=False, default=22)
    root_folder: Mapped[str] = mapped_column(String(200), nullable=False)
    remote_folder: Mapped[str] = mapped_column(String(200), nullable=False)
    client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.id"), nullable=False
    )
    configure_by_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relaciones
    client: Mapped[Client] = relationship("Client", back_populates="sftp_services")
    sends: Mapped[list[SftpSend]] = relationship("SftpSend", back_populates="service")


# ==============================================================================
# 3. EQUIPO Y TRANSPORTE
# ==============================================================================
class UnitTruck(Base):
    __tablename__ = "unit_truck"
    __table_args__ = (Index("uq_unit_truck_unit_number", "unit_number", unique=True),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plates: Mapped[str] = mapped_column(String(50), nullable=False)
    unit_number: Mapped[str | None] = mapped_column(String(20), nullable=True)
    state: Mapped[str] = mapped_column(
        String(50), nullable=False, default=UnitState.ACTIVA
    )
<<<<<<< HEAD
    tag_id: Mapped[str | None] = mapped_column(
        String(24), nullable=True, unique=True, default="N/A"
    )
=======
    tag_id: Mapped[str | None] = mapped_column(EncryptedString, nullable=True)
    tag_id_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
>>>>>>> feature/migrate-types-to-fastapi
    type_unit: Mapped[str] = mapped_column(
        String(50), nullable=False, default=TypeUnit.TRAILER
    )
    assigned_day: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )

    # Relaciones
    shipment_assigns: Mapped[list[ShipmentAssign]] = relationship(
        "ShipmentAssign", back_populates="truck"
    )
    assignments: Mapped[list[UnitAssignment]] = relationship(
        "UnitAssignment",
        back_populates="unit",
        order_by="UnitAssignment.assigned_at.desc()",
    )

<<<<<<< HEAD
=======
    @validates("tag_id")
    def _index_tag(self, _: str, value: str | None) -> str | None:
        self.tag_id_hash = blind_index("tag_id", value)
        return value

>>>>>>> feature/migrate-types-to-fastapi

class UnitAssignment(Base):
    """Historial de asignación de una unidad a un operador."""

    __tablename__ = "unit_assignment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    unit_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("unit_truck.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    driver_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("driver_details.employee_id"), nullable=False, index=True
    )
    assigned_by: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp()
    )
    released_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relaciones
    unit: Mapped[UnitTruck] = relationship(UnitTruck, back_populates="assignments")
    driver: Mapped[DriverDetails] = relationship(DriverDetails)


class Trailer(Base):
    __tablename__ = "trailer"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trailer_number: Mapped[str] = mapped_column(String(length=50), nullable=False)
    plates: Mapped[str] = mapped_column(String(50), nullable=False)
    state: Mapped[str] = mapped_column(String(50), nullable=False, default="N/A")
    seal: Mapped[str] = mapped_column(String(50), nullable=False, default="N/A")
    assigned_day: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=lambda: datetime.now(UTC)
    )

    # Relaciones
    shipment_assigns: Mapped[list[ShipmentAssign]] = relationship(
        "ShipmentAssign", back_populates="trailer"
    )


# ==================================================
# #.- Consolidate Shipment
# ==================================================
class Consolidate(Base):
    __tablename__ = "consolidate"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.id"), nullable=False
    )
    trip_assigned_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("trip_assigned.id"), nullable=False
    )

    guide_number: Mapped[str] = mapped_column(String(100), nullable=False)
    pieces: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    request_day: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )

    client: Mapped[Client] = relationship("Client", back_populates="consolidates")
    trip_assigned: Mapped[ShipmentAssign] = relationship(
        "ShipmentAssign", back_populates="consolidate_guide"
    )


# ==============================================================================
# 4. OPERACIÓN CENTRAL (VIAJES)
# ==============================================================================
class ShipmentAssign(Base):
    __tablename__ = "trip_assigned"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tracking_number: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    customer_tracking: Mapped[str] = mapped_column(String(100), nullable=False)
    type_operation: Mapped[str] = mapped_column(
        String(50), nullable=False, default=TypeOperation.NORTHBOUND
    )
    service_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default=ServiceType.TRAILER
    )
    driver_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("driver_details.employee_id"), nullable=False
    )
    assigned_day: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP")
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    origen: Mapped[str] = mapped_column(String(200), nullable=False)
    destination: Mapped[str] = mapped_column(String(200), nullable=False)

    client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.id"), nullable=False
    )
    assigned_by: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False
    )

    trailer_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("trailer.id"), nullable=True
    )
    unit_truck_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("unit_truck.id"), nullable=True
    )
<<<<<<< HEAD
=======
    # UUID (folio fiscal) del CFDI con Carta Porte; lo pide el DODA. Opcional.
    cfdi_uuid: Mapped[str | None] = mapped_column(String(36), nullable=True)
    # Cancelación (PATCH /shipment/{id}/delete): motivo obligatorio y cuándo.
    cancel_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    canceled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
>>>>>>> feature/migrate-types-to-fastapi

    # Relaciones
    consolidate_guide: Mapped[list[Consolidate]] = relationship(
        Consolidate, back_populates="trip_assigned", cascade="all, delete-orphan"
    )

    events: Mapped[list[ShipmentEventModel]] = relationship(
        "ShipmentEventModel", back_populates="trip", cascade="all, delete-orphan"
    )
    email_services: Mapped[list[EmailService]] = relationship(
        "EmailService", back_populates="trip"
    )

    driver: Mapped[DriverDetails] = relationship(
        DriverDetails, back_populates="shipment_assigns"
    )
    client: Mapped[Client] = relationship("Client", back_populates="shipment_assigns")

    assigned_by_user: Mapped[User] = relationship(
        "User", back_populates="shipment_assigns"
    )

    trailer: Mapped[Trailer | None] = relationship(
        "Trailer", back_populates="shipment_assigns"
    )
    truck: Mapped[UnitTruck | None] = relationship(
        "UnitTruck", back_populates="shipment_assigns"
    )


# ==============================================================================
# 5. SEGUIMIENTO, EVENTOS Y TRANSMISIONES
# ==============================================================================
class ShipmentEventModel(Base):
    __tablename__ = "shipment_events"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True, autoincrement=True
    )
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    event_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    event_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    captured_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=text("CURRENT_TIMESTAMP")
    )
    notes: Mapped[str | None] = mapped_column(String(200), nullable=True)

    trip_assigned_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("trip_assigned.id", ondelete="CASCADE"), nullable=False
    )
    capture_by_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_modify: Mapped[datetime] = mapped_column(
        DateTime, server_default=text("CURRENT_TIMESTAMP")
    )
    new_seal: Mapped[str] = mapped_column(String(50), default="N/A")

    # Relaciones
    trip: Mapped[ShipmentAssign] = relationship(
        "ShipmentAssign", back_populates="events"
    )
    capturer: Mapped[User] = relationship("User", back_populates="trip_events")
    sftp_sends: Mapped[list[SftpSend]] = relationship(
        "SftpSend", back_populates="shipment_event"
    )


class EmailService(Base):
    __tablename__ = "email_service"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipient_email: Mapped[str] = mapped_column(String(254), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    trip_assigned_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("trip_assigned.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=text("CURRENT_TIMESTAMP")
    )
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relaciones
    trip: Mapped[ShipmentAssign] = relationship(
        "ShipmentAssign", back_populates="email_services"
    )


class SftpSend(Base):
    __tablename__ = "sftp_send"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    shipment_event_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("shipment_events.id"), nullable=False
    )
    filename: Mapped[str] = mapped_column(String(200), nullable=False)
    local_path: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    sent_to: Mapped[int] = mapped_column(
        Integer, ForeignKey("sftp_service.id"), nullable=False
    )
    sftp_log: Mapped[str | None] = mapped_column(Text, nullable=True)
    retries: Mapped[int] = mapped_column(Integer, default=0)
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relaciones
    service: Mapped[SftpService] = relationship("SftpService", back_populates="sends")
    shipment_event: Mapped[ShipmentEventModel] = relationship(
        "ShipmentEventModel", back_populates="sftp_sends"
    )


class AppError(Base):
    """Errores del servidor (no de usuario) registrados y notificados a soporte."""

    __tablename__ = "app_error"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kind: Mapped[str] = mapped_column(String(50), nullable=False)
    fingerprint: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    path: Mapped[str | None] = mapped_column(String(300), nullable=True)
    method: Mapped[str | None] = mapped_column(String(10), nullable=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    first_seen: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    last_seen: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    notified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


<<<<<<< HEAD
=======
class ServiceStatus(Base):
    """Estado de la licencia de AWS (correo/WhatsApp) que se muestra a los usuarios. Una fila."""

    __tablename__ = "service_status"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # None = sin problemas; si no: expired, suspended, invalid_key, email_quota, not_contracted.
    code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    expiration_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


>>>>>>> feature/migrate-types-to-fastapi
class SystemConfig(Base):
    """Configuración global del sistema. Guarda el SCAC pedido al iniciar."""

    __tablename__ = "system_config"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scac: Mapped[str] = mapped_column(String(4), nullable=False)
