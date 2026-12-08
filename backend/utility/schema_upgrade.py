"""
Ajustes de esquema que `Base.metadata.create_all` no hace sobre tablas existentes.

`create_all` crea tablas nuevas (por ejemplo unit_assignment), pero no agrega columnas
ni índices a tablas que ya existen. Esta función se ejecuta al arrancar el backend y es
idempotente: en una base nueva o ya actualizada no cambia nada.

1. Agrega `unit_truck.unit_number` si no existe.
2. Crea el índice único `uq_unit_truck_unit_number`.
3. Normaliza `unit_truck.state` a ACTIVA / MANTENIMIENTO / BAJA.
"""

import logging

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)

UNIT_NUMBER_INDEX = "uq_unit_truck_unit_number"


def _normalize_state(raw: str | None) -> str:
    value = (raw or "").strip().lower()
    if "mant" in value:
        return "MANTENIMIENTO"
    if "baja" in value:
        return "BAJA"
    return "ACTIVA"


SFTP_WIDE_COLUMNS = ("host", "username", "encrypted_password")


def _is_encrypted(value: str | None) -> bool:
    from cryptography.fernet import InvalidToken

    from utility.encryption import decrypt_password

    if not value:
        return False
    try:
        decrypt_password(value)
        return True
    except (InvalidToken, ValueError):
        return False


def upgrade_sftp_schema(engine: Engine) -> None:
    """Columnas nuevas de SFTP y cifrado de host/username guardados en texto plano.

    Idempotente: un valor que ya descifra con FERNET_KEY no se vuelve a cifrar.
    """
    from utility.encryption import encrypt_password

    inspector = inspect(engine)
    tables = inspector.get_table_names()
    dialect = engine.dialect.name

    if "sftp_send" in tables:
        send_columns = {c["name"] for c in inspector.get_columns("sftp_send")}
        if "last_attempt_at" not in send_columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE sftp_send ADD COLUMN last_attempt_at TIMESTAMP NULL"))
            logger.info("Esquema: columna sftp_send.last_attempt_at agregada")

    if "sftp_service" not in tables:
        return

    columns = {c["name"]: c for c in inspector.get_columns("sftp_service")}
    with engine.begin() as conn:
        if "host_key" not in columns:
            conn.execute(text("ALTER TABLE sftp_service ADD COLUMN host_key VARCHAR(1024) NULL"))
            logger.info("Esquema: columna sftp_service.host_key agregada")

        # Los valores cifrados ocupan ~2x; SQLite no limita el largo de VARCHAR.
        for name in SFTP_WIDE_COLUMNS:
            length = getattr(columns.get(name, {}).get("type"), "length", None)
            if length is not None and length < 512:
                if dialect == "mysql":
                    conn.execute(text(f"ALTER TABLE sftp_service MODIFY {name} VARCHAR(512) NOT NULL"))
                elif dialect == "postgresql":
                    conn.execute(text(f"ALTER TABLE sftp_service ALTER COLUMN {name} TYPE VARCHAR(512)"))
                logger.info("Esquema: columna sftp_service.%s ampliada a 512", name)

        rows = conn.execute(text("SELECT id, host, username FROM sftp_service")).fetchall()
        for row_id, host, username in rows:
            changes = {}
            if host and not _is_encrypted(host):
                changes["host"] = encrypt_password(host)
            if username and not _is_encrypted(username):
                changes["username"] = encrypt_password(username)
            if changes:
                sets = ", ".join(f"{k} = :{k}" for k in changes)
                conn.execute(
                    text(f"UPDATE sftp_service SET {sets} WHERE id = :id"),
                    {**changes, "id": row_id},
                )
                logger.info("Esquema: sftp_service %s cifrado (%s)", row_id, ", ".join(changes))


def upgrade_unit_schema(engine: Engine) -> None:
    inspector = inspect(engine)
    if "unit_truck" not in inspector.get_table_names():
        return  # create_all acaba de crearla con el esquema completo

    columns = {c["name"] for c in inspector.get_columns("unit_truck")}
    with engine.begin() as conn:
        if "unit_number" not in columns:
            conn.execute(text("ALTER TABLE unit_truck ADD COLUMN unit_number VARCHAR(20) NULL"))
            logger.info("Esquema: columna unit_truck.unit_number agregada")

        if "tag_id" not in columns:
            conn.execute(text("ALTER TABLE unit_truck ADD COLUMN tag_id VARCHAR(24) NULL"))
            logger.info("Esquema: columna unit_truck.tag_id agregada")

        if "assigned_to" in columns:
            # Hacer nullable para permitir crear unidades sin asignar
            conn.execute(text("ALTER TABLE unit_truck MODIFY assigned_to INT NULL"))
            logger.info("Esquema: columna unit_truck.assigned_to ahora nullable")

        rows = conn.execute(text("SELECT id, state FROM unit_truck")).fetchall()
        for row_id, state in rows:
            normalized = _normalize_state(state)
            if normalized != state:
                conn.execute(
                    text("UPDATE unit_truck SET state = :s WHERE id = :id"),
                    {"s": normalized, "id": row_id},
                )

    # --- SFTP Service table migrations ---
    if "sftp_service" in inspector.get_table_names():
        sftp_columns = {c["name"] for c in inspector.get_columns("sftp_service")}
        with engine.begin() as conn:
            if "is_active" not in sftp_columns:
                conn.execute(text("ALTER TABLE sftp_service ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE"))
                logger.info("Esquema: columna sftp_service.is_active agregada")

    existing_indexes = {idx["name"] for idx in inspect(engine).get_indexes("unit_truck")}
    if UNIT_NUMBER_INDEX not in existing_indexes:
        # Los NULL no chocan entre sí en un índice único, así que las unidades sin número no bloquean.
        with engine.begin() as conn:
            conn.execute(text(f"CREATE UNIQUE INDEX {UNIT_NUMBER_INDEX} ON unit_truck (unit_number)"))
        logger.info("Esquema: índice %s creado", UNIT_NUMBER_INDEX)
<<<<<<< HEAD
=======


def upgrade_shipment_schema(engine: Engine) -> None:
    """Agrega trip_assigned.cancel_reason / canceled_at / cfdi_uuid (idempotente, solo agrega)."""
    inspector = inspect(engine)
    if "trip_assigned" not in inspector.get_table_names():
        return  # create_all acaba de crearla con el esquema completo

    columns = {c["name"] for c in inspector.get_columns("trip_assigned")}
    with engine.begin() as conn:
        if "cancel_reason" not in columns:
            conn.execute(text("ALTER TABLE trip_assigned ADD COLUMN cancel_reason VARCHAR(255) NULL"))
            logger.info("Esquema: columna trip_assigned.cancel_reason agregada")
        if "canceled_at" not in columns:
            conn.execute(text("ALTER TABLE trip_assigned ADD COLUMN canceled_at TIMESTAMP NULL"))
            logger.info("Esquema: columna trip_assigned.canceled_at agregada")
        if "cfdi_uuid" not in columns:
            conn.execute(text("ALTER TABLE trip_assigned ADD COLUMN cfdi_uuid VARCHAR(36) NULL"))
            logger.info("Esquema: columna trip_assigned.cfdi_uuid agregada")


# tabla, llave primaria, columnas cifradas
PERSONAL_DATA = (
    ("employee", "id", ("rfc",)),
    ("driver_details", "employee_id", ("license_number", "gafet_id")),
    ("unit_truck", "id", ("tag_id",)),
)


def encrypt_personal_data(engine: Engine) -> None:
    """Cifra RFC, licencia, gafete y tag guardados en texto plano, y llena sus *_hash.

    Idempotente. Un valor cifrado con otra FERNET_KEY o un repetido detienen el arranque
    antes de cambiar ningún dato (los mensajes nunca incluyen el valor).
    """
    from cryptography.fernet import InvalidToken

    from utility.encryption import (
        ENCRYPTED_LENGTH,
        FERNET_PREFIX,
        blind_index,
        decrypt_value,
        encrypt_value,
    )

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    targets = [t for t in PERSONAL_DATA if t[0] in tables]

    # 1. Primero se lee y valida todo; hasta aquí no se cambia nada.
    updates: list[tuple[str, str, int, dict[str, str | None]]] = []
    with engine.connect() as conn:
        for table, pk, names in targets:
            existing = {c["name"] for c in inspector.get_columns(table)}
            hashes = [f"{n}_hash" for n in names if f"{n}_hash" in existing]
            select_cols = ", ".join([pk, *names, *hashes])
            owners: dict[str, int] = {}
            for row in conn.execute(text(f"SELECT {select_cols} FROM {table}")).mappings():
                changes: dict[str, str | None] = {}
                for name in names:
                    stored = row[name]
                    plain = stored
                    if stored and stored.startswith(FERNET_PREFIX):
                        try:
                            plain = decrypt_value(stored)
                        except InvalidToken:
                            raise RuntimeError(
                                f"{table}.{name} (id {row[pk]}) se cifró con otra FERNET_KEY. "
                                "Usa la llave original; no se cambió nada."
                            ) from None
                    elif stored:
                        changes[name] = encrypt_value(stored)
                    digest = blind_index(name, plain)
                    if digest and digest in owners:
                        raise RuntimeError(
                            f"{table}.{name} está repetido en los registros {owners[digest]} y "
                            f"{row[pk]}. Corrige uno y vuelve a iniciar; no se cambió nada."
                        )
                    if digest:
                        owners[digest] = row[pk]
                    if row.get(f"{name}_hash") != digest:
                        changes[f"{name}_hash"] = digest
                if changes:
                    updates.append((table, pk, row[pk], changes))

    # 2. Columnas (solo se amplían o agregan).
    for table, _, names in targets:
        columns = {c["name"]: c for c in inspector.get_columns(table)}
        with engine.begin() as conn:
            for name in names:
                length = getattr(columns[name]["type"], "length", None)
                if length is not None and length < ENCRYPTED_LENGTH:
                    null = "NULL" if columns[name]["nullable"] else "NOT NULL"
                    wide = f"VARCHAR({ENCRYPTED_LENGTH})"
                    # SQLite no limita el largo de VARCHAR.
                    if engine.dialect.name == "mysql":
                        conn.execute(text(f"ALTER TABLE {table} MODIFY {name} {wide} {null}"))
                    elif engine.dialect.name == "postgresql":
                        conn.execute(text(f"ALTER TABLE {table} ALTER COLUMN {name} TYPE {wide}"))
                if f"{name}_hash" not in columns:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name}_hash VARCHAR(64) NULL"))

    # 3. Datos: todos o ninguno.
    if updates:
        with engine.begin() as conn:
            for table, pk, row_id, changes in updates:
                sets = ", ".join(f"{k} = :{k}" for k in changes)
                conn.execute(
                    text(f"UPDATE {table} SET {sets} WHERE {pk} = :row_id"),
                    {**changes, "row_id": row_id},
                )
        logger.info("Esquema: datos personales cifrados en %s registros", len(updates))

    # 4. La unicidad ahora la da la huella.
    for table, _, names in targets:
        fresh = inspect(engine)
        unique = {
            tuple(i["column_names"]) for i in fresh.get_indexes(table) if i["unique"]
        } | {tuple(u["column_names"]) for u in fresh.get_unique_constraints(table)}
        for name in names:
            if (f"{name}_hash",) not in unique:
                with engine.begin() as conn:
                    conn.execute(
                        text(f"CREATE UNIQUE INDEX uq_{table}_{name}_hash ON {table} ({name}_hash)")
                    )
>>>>>>> feature/migrate-types-to-fastapi
