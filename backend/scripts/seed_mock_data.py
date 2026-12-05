#!/usr/bin/env python
"""
Datos ficticios para pruebas de volumen (NUNCA en producción).

Crea clientes, usuarios, operadores, unidades, tráileres y ~2,000 embarques con
eventos, guías consolidadas, cancelados y UUID de Carta Porte, repartidos en los
últimos meses, para medir cuánto tardan las pantallas y consultas.

Todo lo que crea se reconoce para poder borrarlo:
  clientes "MOCK ...", usuarios "mock.*", empleados con apellido "Mock",
  unidades "MK-###" y embarques "MOCK-#####".

Uso (desde backend/, o dentro del contenedor del backend):
  python -m scripts.seed_mock_data --yes                 # crea 2,000 embarques
  python -m scripts.seed_mock_data --yes --shipments 5000
  python -m scripts.seed_mock_data --purge --yes         # borra solo lo ficticio

Se niega a correr con ENVIRONMENT=production, y también si ENVIRONMENT no está
definido (para no tocar por accidente una base apuntada desde un .env).
Contraseña de los usuarios ficticios: Mock1234!
"""

import argparse
import os
import random
import sys
import time
import uuid
from datetime import UTC, date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import environment  # noqa: E402

ALLOWED_ENVIRONMENTS = {environment.DEVELOPMENT, environment.TESTING}
MOCK_PASSWORD = "Mock1234!"
MOCK_LAST_NAME = "Mock"
BATCH = 250


def _guard() -> None:
    declared = (os.getenv("ENVIRONMENT") or "").strip().strip("\"'").lower()
    if environment.is_production() or declared not in ALLOWED_ENVIRONMENTS:
        raise SystemExit(
            "Datos ficticios rechazados: define ENVIRONMENT=testing o development "
            f"(actual: {declared or 'sin definir'}). Nunca se ejecuta en producción."
        )
    environment.check()


_guard()

import bcrypt  # noqa: E402
from sqlalchemy import delete, func, or_, select, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from database import engine  # noqa: E402
from model.db_model import (  # noqa: E402
    Base,
    Client,
    ClientEmailRecipient,
    ClientReferenceRule,
    Consolidate,
    DriverDetails,
    EmailService,
    Employee,
    SftpSend,
    ShipmentAssign,
    ShipmentEventModel,
    Trailer,
    UnitAssignment,
    UnitTruck,
    User,
)
from utility.schema_upgrade import (  # noqa: E402
    encrypt_personal_data,
    upgrade_shipment_schema,
    upgrade_unit_schema,
)

CLIENTS = [
    ("MOCK Logística del Norte", "92B", "12B"),
    ("MOCK Aduanas Laredo", "82B", "13B"),
    ("MOCK Transfer Express", "92B", "14B"),
    ("MOCK Carga Fronteriza", "82B", "15B"),
    ("MOCK Importadora Tamaulipas", "92B", "16B"),
    ("MOCK Electrónicos del Bajío", "82B", "17B"),
]
CITIES_MX = ["Nuevo Laredo", "Monterrey", "Saltillo", "Querétaro", "San Luis Potosí", "Guadalajara"]
CITIES_US = ["Laredo TX", "San Antonio TX", "Dallas TX", "Houston TX", "Chicago IL", "Memphis TN"]
STATES = ["TX", "TAMPS", "NL", "COAH", "IL"]
FIRST_NAMES = ["Juan", "Pedro", "Luis", "Carlos", "José", "Miguel", "Jorge", "Raúl", "Mario", "Héctor",
               "Ana", "Laura", "Sofía", "Rosa", "Diana"]
RECEIVERS = ["J. Pérez", "M. García", "L. Hernández", "R. Martínez", "Almacén", "Recepción"]
CANCEL_REASONS = [
    "El cliente canceló el servicio",
    "Unidad en mantenimiento, se reasignó en otro embarque",
    "Mercancía no lista en origen",
    "Error de captura: embarque duplicado",
    "Documentación aduanal incompleta",
]


def _mock_filters():
    mock_clients = select(Client.id).where(Client.name.like("MOCK %"))
    mock_drivers = select(Employee.id).where(Employee.last_name == MOCK_LAST_NAME)
    mock_units = select(UnitTruck.id).where(UnitTruck.unit_number.like("MK-%"))
    mock_shipments = select(ShipmentAssign.id).where(
        or_(
            ShipmentAssign.tracking_number.like("MOCK-%"),
            ShipmentAssign.client_id.in_(mock_clients),
            ShipmentAssign.driver_id.in_(mock_drivers),
            ShipmentAssign.unit_truck_id.in_(mock_units),
        )
    )
    return mock_clients, mock_drivers, mock_units, mock_shipments


def purge(db: Session) -> None:
    """Borra solo lo ficticio (y los embarques capturados a mano sobre datos ficticios)."""
    mock_clients, mock_drivers, mock_units, mock_shipments = _mock_filters()
    shipment_ids = list(db.scalars(mock_shipments))
    trailer_ids = list(
        db.scalars(
            select(ShipmentAssign.trailer_id).where(
                ShipmentAssign.id.in_(shipment_ids), ShipmentAssign.trailer_id.is_not(None)
            )
        )
    )
    counts = {}

    def run(label, stmt):
        counts[label] = counts.get(label, 0) + db.execute(stmt).rowcount

    for chunk_start in range(0, len(shipment_ids), 1000):
        ids = shipment_ids[chunk_start : chunk_start + 1000]
        events = select(ShipmentEventModel.id).where(ShipmentEventModel.trip_assigned_id.in_(ids))
        run("sftp_send", delete(SftpSend).where(SftpSend.shipment_event_id.in_(events)))
        run("email_service", delete(EmailService).where(EmailService.trip_assigned_id.in_(ids)))
        run("shipment_events", delete(ShipmentEventModel).where(ShipmentEventModel.trip_assigned_id.in_(ids)))
        run("consolidate", delete(Consolidate).where(Consolidate.trip_assigned_id.in_(ids)))
        run("trip_assigned", delete(ShipmentAssign).where(ShipmentAssign.id.in_(ids)))
    for chunk_start in range(0, len(trailer_ids), 1000):
        ids = trailer_ids[chunk_start : chunk_start + 1000]
        run("trailer", delete(Trailer).where(Trailer.id.in_(ids)))
    run("unit_assignment", delete(UnitAssignment).where(
        or_(UnitAssignment.unit_id.in_(mock_units), UnitAssignment.driver_id.in_(mock_drivers))
    ))
    run("unit_truck", delete(UnitTruck).where(UnitTruck.unit_number.like("MK-%")))
    run("consolidate (otros)", delete(Consolidate).where(Consolidate.client_id.in_(mock_clients)))
    run("driver_details", delete(DriverDetails).where(DriverDetails.employee_id.in_(mock_drivers)))
    mock_employees = list(db.scalars(select(Employee.id).where(Employee.last_name == MOCK_LAST_NAME)))
    run("user", delete(User).where(User.username.like("mock.%")))
    run("employee", delete(Employee).where(Employee.id.in_(mock_employees)))
    run("client_reference_rule", delete(ClientReferenceRule).where(ClientReferenceRule.client_id.in_(mock_clients)))
    run("client_email_recipient", delete(ClientEmailRecipient).where(ClientEmailRecipient.client_id.in_(mock_clients)))
    run("client", delete(Client).where(Client.name.like("MOCK %")))
    db.commit()
    for label, n in counts.items():
        if n:
            print(f"  borrados {label}: {n}")


def _rfc(rng: random.Random, i: int) -> str:
    letters = "".join(rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(4))
    born = date(1970, 1, 1) + timedelta(days=rng.randint(0, 12000))
    return f"{letters}{born:%y%m%d}M{i:02d}"[:13]


def _event_plan(type_operation: str) -> list[str]:
    customs_mx = ["mex_inspeccion", "clear_mex"]
    customs_us = ["usa_inspeccion", "clear_usa"]
    customs = customs_mx + customs_us if type_operation == "northbound" else customs_us + customs_mx
    return ["pick_up", "departure", *customs, "deliver"]


def seed(db: Session, total: int, rng: random.Random) -> None:
    started = time.perf_counter()
    now = datetime.now()

    # --- Clientes y reglas de referencia ---
    clients = []
    for name, north_prefix, south_prefix in CLIENTS:
        client = Client(name=name, still_active=True, phonenumber="8671234567")
        db.add(client)
        db.flush()
        db.add_all([
            ClientReferenceRule(client_id=client.id, operation_type="northbound", prefix=north_prefix, reference_length=10),
            ClientReferenceRule(client_id=client.id, operation_type="southbound", prefix=south_prefix, reference_length=10),
        ])
        # Solo ids: los objetos se sueltan de la sesión entre lotes (expunge_all).
        clients.append((client.id, north_prefix, south_prefix))
    print(f"  clientes: {len(clients)}")

    # --- Usuarios (CSR) ---
    password = bcrypt.hashpw(MOCK_PASSWORD.encode(), bcrypt.gensalt()).decode()
    users = []
    for i, (username, admin) in enumerate([("mock.admin", True), ("mock.csr1", False), ("mock.csr2", False)], 1):
        employee = Employee(
            name=f"Usuario{i}", last_name=MOCK_LAST_NAME, role="csr",
            date_birth=date(1990, 1, i), hire_date=date(2024, 1, i), rfc=_rfc(rng, 90 + i),
        )
        db.add(employee)
        db.flush()
        user = User(username=username, email=f"{username}@example.com",
                    hashed_password=password, is_admin=admin, employee_id=employee.id)
        db.add(user)
        users.append(user)
    db.flush()
    user_ids = [u.id for u in users]
    print(f"  usuarios: {len(users)} (contraseña {MOCK_PASSWORD})")

    # --- Operadores, unidades y asignaciones ---
    operators = []  # (driver_id, unit_id, type_unit)
    for i in range(1, 26):
        employee = Employee(
            name=rng.choice(FIRST_NAMES), last_name=MOCK_LAST_NAME, role="operador",
            date_birth=date(1975, 1, 1) + timedelta(days=rng.randint(0, 9000)),
            hire_date=date(2020, 1, 1) + timedelta(days=rng.randint(0, 1800)),
            rfc=_rfc(rng, i),
        )
        db.add(employee)
        db.flush()
        db.add(DriverDetails(
            employee_id=employee.id, license_number=f"MOCKLIC{i:05d}",
            expiration_date=date.today() + timedelta(days=rng.randint(60, 900)),
            hire_by=user_ids[0], gafet_id=f"MOCKGAF{i:04d}",
        ))
        type_unit = "trailer_53ft" if i <= 18 else "consolidated"
        state = "MANTENIMIENTO" if i in (7, 21) else "ACTIVA"
        unit = UnitTruck(
            plates=f"{rng.randint(10, 99)}AK{rng.randint(100, 999)}", unit_number=f"MK-{i:03d}",
            state=state, tag_id=f"ANAMMOCK{i:016d}", type_unit=type_unit,
            assigned_day=now - timedelta(days=400),
        )
        db.add(unit)
        db.flush()
        db.add(UnitAssignment(unit_id=unit.id, driver_id=employee.id, assigned_by=user_ids[0],
                              assigned_at=now - timedelta(days=400)))
        operators.append((employee.id, unit.id, type_unit))
    db.commit()
    print(f"  operadores y unidades: {len(operators)}  ({time.perf_counter() - started:.1f}s)")

    # --- Embarques ---
    created = events_total = guides_total = canceled = delivered = 0
    days_back = 180
    for start in range(0, total, BATCH):
        batch = []
        for n in range(start, min(start + BATCH, total)):
            driver_id, unit_id, type_unit = rng.choice(operators)
            client_id, north_prefix, south_prefix = rng.choice(clients)
            northbound = rng.random() < 0.6
            type_operation = "northbound" if northbound else "southbound"
            prefix = north_prefix if northbound else south_prefix
            # Más embarques recientes que viejos.
            age_hours = int((rng.random() ** 1.6) * days_back * 24)
            assigned = now - timedelta(hours=age_hours, minutes=rng.randint(0, 59))
            origen, destination = (
                (rng.choice(CITIES_MX), rng.choice(CITIES_US)) if northbound
                else (rng.choice(CITIES_US), rng.choice(CITIES_MX))
            )
            shipment = ShipmentAssign(
                tracking_number=f"MOCK-{n + 1:05d}",
                customer_tracking=f"{prefix}{rng.randint(0, 9_999_999):07d}",
                type_operation=type_operation, service_type=type_unit,
                driver_id=driver_id, client_id=client_id, assigned_by=rng.choice(user_ids),
                unit_truck_id=unit_id, assigned_day=assigned, origen=origen,
                destination=destination, is_active=True,
                cfdi_uuid=str(uuid.UUID(int=rng.getrandbits(128), version=4)).upper()
                if rng.random() < 0.7 else None,
            )
            if type_unit == "trailer_53ft":
                shipment.trailer = Trailer(
                    trailer_number=f"TRL{rng.randint(1000, 9999)}",
                    plates=f"{rng.randint(10, 99)}UK{rng.randint(1, 9)}V",
                    state=rng.choice(STATES), seal=f"S{rng.randint(100000, 999999)}",
                    assigned_day=assigned,
                )
            else:
                for g in range(rng.randint(1, 4)):
                    shipment.consolidate_guide.append(Consolidate(
                        client_id=client_id, guide_number=f"GMK{n + 1:05d}-{g + 1}",
                        pieces=rng.randint(1, 40), weight=round(rng.uniform(5, 900), 1),
                        request_day=assigned,
                    ))
                    guides_total += 1

            # Avance según la antigüedad: los viejos casi siempre entregados.
            plan = _event_plan(type_operation)
            if age_hours > 72:
                reached = len(plan) if rng.random() < 0.93 else rng.randint(1, len(plan) - 1)
            else:
                reached = min(len(plan), max(0, age_hours // 8 + rng.randint(-1, 1)))
            moment = assigned
            for category in plan[:reached]:
                moment += timedelta(minutes=rng.randint(30, 300))
                if moment > now:
                    break
                notes = None
                if category in ("mex_inspeccion", "usa_inspeccion"):
                    if rng.random() < 0.25:
                        notes = f"S{rng.randint(100000, 999999)}"
                    else:
                        continue  # sin inspección: pasa directo a verde
                if category == "deliver":
                    notes = rng.choice(RECEIVERS)
                    delivered += 1
                shipment.events.append(ShipmentEventModel(
                    category=category, event_time=moment, notes=notes,
                    capture_by_id=rng.choice(user_ids), captured_at=moment, last_modify=moment,
                ))
                events_total += 1
                if category == "departure" and rng.random() < 0.05:
                    moment += timedelta(minutes=rng.randint(60, 240))
                    shipment.events.append(ShipmentEventModel(
                        category="delay", event_time=moment, notes="Fila en el puente",
                        capture_by_id=rng.choice(user_ids), captured_at=moment, last_modify=moment,
                    ))
                    events_total += 1

            has_delivery = any(e.category == "deliver" for e in shipment.events)
            if not has_delivery and rng.random() < 0.3:
                shipment.is_active = False
                shipment.cancel_reason = rng.choice(CANCEL_REASONS)
                shipment.canceled_at = (assigned + timedelta(hours=rng.randint(1, 24))).astimezone(UTC).replace(tzinfo=None)
                for e in shipment.events:
                    e.is_active = False
                canceled += 1
            batch.append(shipment)
        db.add_all(batch)
        db.commit()
        db.expunge_all()
        created += len(batch)
        print(f"  embarques: {created}/{total}  ({time.perf_counter() - started:.1f}s)")

    # Tras una carga masiva MySQL puede quedarse con estadísticas viejas y elegir
    # un plan lento (visto: dashboard de 75 ms a 12 s). Se recalculan de una vez.
    if db.bind.dialect.name == "mysql":
        tables = "trip_assigned, shipment_events, consolidate, trailer, unit_truck, unit_assignment"
        db.execute(text(f"ANALYZE TABLE {tables}")).fetchall()

    print(
        f"Listo en {time.perf_counter() - started:.1f}s: {created} embarques "
        f"({delivered} entregados, {canceled} cancelados), {events_total} eventos, "
        f"{guides_total} guías consolidadas."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Datos ficticios para pruebas (no producción).")
    parser.add_argument("--shipments", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=2026, help="misma semilla = mismos datos")
    parser.add_argument("--purge", action="store_true", help="borra solo los datos ficticios")
    parser.add_argument("--yes", action="store_true", help="confirma que la base es de pruebas")
    args = parser.parse_args()

    target = engine.url.render_as_string(hide_password=True)
    print(f"ENVIRONMENT={environment.current()}  base: {target}")
    if not args.yes:
        raise SystemExit("Agrega --yes para confirmar que esta base es de pruebas.")

    Base.metadata.create_all(bind=engine)
    upgrade_unit_schema(engine)
    upgrade_shipment_schema(engine)
    encrypt_personal_data(engine)

    with Session(engine) as db:
        if args.purge:
            print("Borrando datos ficticios...")
            purge(db)
            return
        if db.scalar(select(func.count()).select_from(Client).where(Client.name.like("MOCK %"))):
            raise SystemExit("Ya hay datos ficticios. Bórralos primero con --purge --yes.")
        print(f"Creando datos ficticios ({args.shipments} embarques)...")
        seed(db, args.shipments, random.Random(args.seed))


if __name__ == "__main__":
    main()
