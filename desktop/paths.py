"""Dónde vive cada cosa en XBorder Desktop.

Los datos NUNCA van dentro del .exe: reemplazar el programa (actualizar) no los toca.

    C:\\ProgramData\\XBorder Desktop\\
        data\\xborder.db     base de datos (SQLite)
        settings.env         llaves y ajustes (se crean una sola vez)
        xml\\ backups\\ updates\\ logs\\
"""

import os
import sys
from pathlib import Path

APP_NAME = "XBorder Desktop"
FROZEN = getattr(sys, "frozen", False)


def _data_root() -> Path:
    # XB_DATA_DIR: solo para pruebas (otra carpeta, sin tocar la real).
    if override := os.getenv("XB_DATA_DIR"):
        return Path(override)
    base = os.getenv("PROGRAMDATA") or os.path.expanduser("~")
    return Path(base) / APP_NAME


ROOT = _data_root()
DATA = ROOT / "data"
DB_FILE = DATA / "xborder.db"
SETTINGS = ROOT / "settings.env"
XML = ROOT / "xml"
BACKUPS = ROOT / "backups"
UPDATES = ROOT / "updates"
LOGS = ROOT / "logs"
SHOW_FLAG = ROOT / "show.flag"

# Código del programa: dentro del .exe (PyInstaller lo extrae a _MEIPASS) o el repositorio.
if FROZEN:
    BUNDLE = Path(getattr(sys, "_MEIPASS"))
    BACKEND = BUNDLE
    FRONTEND_DIST = BUNDLE / "frontend"
    EXE = Path(sys.executable)
else:
    REPO = Path(__file__).resolve().parent.parent
    BACKEND = REPO / "backend"
    FRONTEND_DIST = REPO / "Frontend" / "dist"
    EXE = None


def ensure() -> None:
    for folder in (DATA, XML, BACKUPS, UPDATES, LOGS):
        folder.mkdir(parents=True, exist_ok=True)
