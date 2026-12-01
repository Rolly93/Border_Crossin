"""Datos repetidos detectados por la base: son error del usuario, no del servidor.

Los servicios validan antes de guardar; esto cubre lo que se les escape (p. ej. dos
personas guardando lo mismo a la vez) para responder 409 sin alertar a soporte.
"""

from sqlalchemy.exc import IntegrityError

MYSQL_DUPLICATE = 1062
POSTGRES_UNIQUE = "23505"

# Restricción o columna -> mensaje. Se busca en orden.
_MESSAGES = (
    ("rfc_hash", "Ya existe un empleado con ese RFC"),
    ("license_number_hash", "Ese número de licencia ya está registrado"),
    ("gafet_id_hash", "Ese gafete ya está asignado a otro operador"),
    ("tag_id_hash", "Ese tag ya está asignado a otra unidad"),
    ("unit_number", "Ese número de unidad ya existe"),
    ("tracking_number", "Ese número de embarque ya existe"),
    ("username", "Ese nombre de usuario ya existe"),
    ("user.email", "Ese correo ya está registrado"),
    ("user_email", "Ese correo ya está registrado"),
    ("client.name", "Ya existe un cliente con ese nombre"),
    ("client_name", "Ya existe un cliente con ese nombre"),
)
_DEFAULT = "Ya existe un registro con esos datos"


def _constraint(err: IntegrityError) -> str | None:
    """Restricción única violada (sin los datos), o None si fue otro error."""
    orig = err.orig
    if getattr(orig, "pgcode", None) == POSTGRES_UNIQUE:
        return orig.diag.constraint_name or ""
    args = getattr(orig, "args", ())
    if args and args[0] == MYSQL_DUPLICATE:
        return str(args[1]).rpartition("for key ")[2]
    message = str(orig)
    if "UNIQUE constraint failed:" in message:
        return message.partition("UNIQUE constraint failed:")[2]
    return None


def duplicate_message(exc: BaseException) -> str | None:
    """Mensaje para el usuario si la causa fue un dato repetido; si no, None."""
    current: BaseException | None = exc
    for _ in range(10):
        if current is None:
            break
        if isinstance(current, IntegrityError):
            constraint = _constraint(current)
            if constraint is None:
                return None
            return next((m for k, m in _MESSAGES if k in constraint), _DEFAULT)
        current = current.__cause__
    return None
