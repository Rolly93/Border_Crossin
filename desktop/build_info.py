"""Valores de esta compilación. deploy/build-desktop.ps1 escribe desktop/build/_build_info.py
(no va a git); sin él (desarrollo) no hay actualizaciones automáticas.

    VERSION          versión del .exe (x.y.z)
    UPDATE_URL       latest.json del último release publicado
    DOWNLOAD_PREFIX  único lugar desde donde se permite descargar el .exe nuevo
    ENDPOINT_AWS     URL de la Lambda de avisos (igual para todas; la llave la pone cada empresa)
"""

try:
    from _build_info import DOWNLOAD_PREFIX, ENDPOINT_AWS, UPDATE_URL, VERSION
except ImportError:
    VERSION = "dev"
    UPDATE_URL = ""
    DOWNLOAD_PREFIX = ""
    ENDPOINT_AWS = ""
