"""Carpeta local donde se guardan los XML generados.

En Docker, XML_ROOT (/data/xml) es la única carpeta que se conserva y en la que el
programa puede escribir; en Windows se ve como la carpeta `xml` de la instalación.
En XBorder Desktop, XML_ROOT es una carpeta de Windows (la carpeta xml de sus datos).
Sin XML_ROOT (desarrollo) se usa la ruta tal cual.
"""

import os
import posixpath
import re
import tempfile

from exeption.sftp_exception import SftpFolderError

_WINDOWS_PATH = re.compile(r"^[A-Za-z]:|\\")


def resolve(folder: str) -> str:
    """Ruta real. Una relativa ("expeditors") queda dentro de XML_ROOT."""
    root = os.getenv("XML_ROOT", "").strip().rstrip("/")
    if not root:
        return folder
    if _WINDOWS_PATH.search(root):
        return _resolve_windows(root.rstrip("\\"), folder)
    if _WINDOWS_PATH.search(folder):
        raise SftpFolderError(
            f"La carpeta local '{folder}' es de Windows y el sistema corre en Docker: "
            "escribe solo un nombre (ej. expeditors)"
        )
    path = posixpath.normpath(posixpath.join(root, folder))
    if path != root and not path.startswith(f"{root}/"):
        raise SftpFolderError(
            f"La carpeta local '{folder}' debe estar dentro de {root}: "
            "escribe solo un nombre (ej. expeditors)"
        )
    return path


def _resolve_windows(root: str, folder: str) -> str:
    path = os.path.normpath(os.path.join(root, folder))
    if os.path.normcase(path) != os.path.normcase(root) and not os.path.normcase(path).startswith(
        os.path.normcase(root) + os.sep
    ):
        raise SftpFolderError(
            f"La carpeta local '{folder}' debe estar dentro de {root}: "
            "escribe solo un nombre (ej. expeditors)"
        )
    return path


def prepare(folder: str) -> str:
    """Crea la carpeta y comprueba que se puede escribir. Devuelve la ruta real."""
    path = resolve(folder)
    try:
        os.makedirs(path, exist_ok=True)
        with tempfile.TemporaryFile(dir=path):
            pass
    except (PermissionError, FileExistsError, NotADirectoryError) as err:
        raise SftpFolderError(
            f"El sistema no puede escribir en la carpeta local '{folder}'"
        ) from err
    return path
