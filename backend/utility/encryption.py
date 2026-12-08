<<<<<<< HEAD
from cryptography.fernet import Fernet
=======
import hashlib
import hmac

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import String
from sqlalchemy.types import TypeDecorator
>>>>>>> feature/migrate-types-to-fastapi

from config import Env

config = Env()

# Use dedicated FERNET_KEY for encryption (separate from JWT_SECRET_KEY)
fernet_key = config.FERNET_KEY or config.SECRET_KEY
fernet = Fernet(
    fernet_key.encode()
    if isinstance(fernet_key, str)
    else fernet_key
)


def encrypt_password(plain_password: str) -> str:
    encrypted_bytes = fernet.encrypt(plain_password.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")


def decrypt_password(encrypted_password: str) -> str:
    decrypted_bytes = fernet.decrypt(encrypted_password.encode("utf-8"))
    return decrypted_bytes.decode("utf-8")


# Nombres genéricos: también se cifran host y usuario SFTP, no solo contraseñas.
encrypt_value = encrypt_password
<<<<<<< HEAD
decrypt_value = decrypt_password
=======
decrypt_value = decrypt_password


# ----------------------------------------------------------------------
# Datos personales en la base (RFC, licencia, gafete, tag)
# ----------------------------------------------------------------------
FERNET_PREFIX = "gAAAA"
ENCRYPTED_LENGTH = 255

_index_key = hmac.new(
    fernet_key.encode(), b"xborder/blind-index/v1", hashlib.sha256
).digest()


def blind_index(field: str, value: str | None) -> str | None:
    """Huella para buscar y evitar repetidos: el texto cifrado cambia cada vez.

    Sin FERNET_KEY no se puede probar valor por valor. No distingue mayúsculas.
    """
    if not value or not (clean := value.strip().upper()):
        return None
    return hmac.new(_index_key, f"{field}:{clean}".encode(), hashlib.sha256).hexdigest()


class EncryptedString(TypeDecorator):
    """Columna cifrada con Fernet; el código usa el valor normal.

    No sirve para comparar en consultas: usar la columna *_hash con blind_index().
    """

    impl = String(ENCRYPTED_LENGTH)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return encrypt_value(value) if value else value

    def process_result_value(self, value, dialect):
        if not value or not value.startswith(FERNET_PREFIX):
            return value
        try:
            return decrypt_value(value)
        except InvalidToken as err:
            raise ValueError("Dato cifrado con otra FERNET_KEY") from err
>>>>>>> feature/migrate-types-to-fastapi
