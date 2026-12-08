"""Cifrado de datos sensibles (RFC, licencia, gafete, tag) entre el navegador y el backend.

- Backend -> navegador: cada pestaña crea un par de llaves en memoria y manda solo la
  pública (X-Client-Key). Los campos salen como "enc:v1:..."; solo esa pestaña los lee.
  Sin una llave válida salen enmascarados.
- Navegador -> backend: se cifran con la llave pública del servidor (GET /system/public-key).
  En producción no se aceptan sin cifrar.

NaCl box (X25519 + XSalsa20-Poly1305) con una llave efímera por valor. Complementa a HTTPS,
no lo reemplaza.
"""

import base64
import binascii
import hashlib
import hmac
from contextvars import ContextVar
from typing import Annotated

from fastapi import Request
from nacl.exceptions import CryptoError
from nacl.public import Box, PrivateKey, PublicKey
from pydantic import BeforeValidator, PlainSerializer

from config import environment
from utility.encryption import fernet_key

PREFIX = "enc:v1:"
MASK = "****"
KEY_BYTES = 32
MAX_TOKEN = 2048

_server_key = PrivateKey(
    hmac.new(
        fernet_key.encode(), b"xborder/field-transport/v1", hashlib.sha256
    ).digest()
)
_client_key: ContextVar[PublicKey | None] = ContextVar("client_key", default=None)


def server_public_key() -> str:
    return base64.b64encode(bytes(_server_key.public_key)).decode()


async def use_client_key(request: Request) -> None:
    """Dependencia global. Debe ser async: así el valor llega al endpoint y a la respuesta."""
    _client_key.set(_parse_key(request.headers.get("x-client-key")))


def _parse_key(raw: str | None) -> PublicKey | None:
    if not raw or len(raw) > 64:
        return None
    try:
        data = base64.b64decode(raw, validate=True)
        return PublicKey(data) if len(data) == KEY_BYTES else None
    except (binascii.Error, ValueError, CryptoError):
        return None


def mask(value: str) -> str:
    return MASK + value[-3:] if len(value) > 6 else MASK


def seal(value: str | None) -> str | None:
    """Cifra un valor para el navegador que hizo la petición."""
    # Idempotente: FastAPI puede serializar la respuesta más de una vez.
    if not value or value.startswith((PREFIX, MASK)):
        return value
    key = _client_key.get()
    if key is None:
        return mask(value)
    try:
        ephemeral = PrivateKey.generate()
        sealed = bytes(Box(ephemeral, key).encrypt(value.encode()))
    except (CryptoError, RuntimeError):  # llave pública degenerada
        return mask(value)
    return PREFIX + base64.b64encode(bytes(ephemeral.public_key) + sealed).decode()


def open_value(value: object) -> object:
    """Descifra un valor recibido. Los mensajes de error nunca incluyen el dato."""
    if not isinstance(value, str):
        return value
    if value.startswith(MASK):
        raise ValueError("Dato incompleto: recarga la página")
    if not value.startswith(PREFIX):
        if value.strip() and environment.is_production():
            raise ValueError("Este dato debe enviarse cifrado: recarga la página")
        return value.strip()
    if len(value) > MAX_TOKEN:
        raise ValueError("Dato demasiado largo")
    try:
        raw = base64.b64decode(value[len(PREFIX) :], validate=True)
        box = Box(_server_key, PublicKey(raw[:KEY_BYTES]))
        return box.decrypt(raw[KEY_BYTES:]).decode().strip()
    except (binascii.Error, ValueError, TypeError, RuntimeError, CryptoError) as err:
        raise ValueError("No se pudo descifrar el dato: recarga la página") from err


# Tipos para los esquemas: los de entrada descifran, los de salida cifran.
SensitiveIn = Annotated[str, BeforeValidator(open_value)]
SensitiveInOptional = Annotated[str | None, BeforeValidator(open_value)]
SensitiveOut = Annotated[str, PlainSerializer(seal, return_type=str)]
SensitiveOutOptional = Annotated[
    str | None, PlainSerializer(seal, return_type=str | None)
]
