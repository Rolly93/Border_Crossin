"""Accesos directos de XBorder (menú Inicio y escritorio) para el usuario actual, sin administrador.

Apuntan al .exe donde está. Las actualizaciones cambian el programa en el mismo lugar y con el
mismo nombre, así que el acceso sigue sirviendo; si el usuario mueve el .exe, refresh_if_moved()
los corrige al abrirlo desde el lugar nuevo.
"""

import ctypes
import os
import subprocess
import uuid
from pathlib import Path

import paths

CREATE_NO_WINDOW = 0x08000000
NAME = "XBorder.lnk"
PLACES = ("start_menu", "desktop")
_FOLDER_IDS = {
    "start_menu": "A77F5D77-2E2B-44C3-A6A2-ABA601054A51",  # FOLDERID_Programs (menú Inicio del usuario)
    "desktop": "B4BFCC3A-DB2C-424C-B029-7FE99A87C641",  # FOLDERID_Desktop (también si OneDrive lo movió)
    "downloads": "374DE290-123F-4565-9164-39C4925E467B",  # FOLDERID_Downloads
}

# Las rutas van en variables de entorno, no dentro del comando: así ninguna comilla lo rompe.
_SCRIPT = r"""
$ErrorActionPreference = 'Stop'
$ws = New-Object -ComObject WScript.Shell
foreach ($p in ($env:XB_LNKS -split '\|')) {
  $l = $ws.CreateShortcut($p)
  $l.TargetPath = $env:XB_EXE
  $l.WorkingDirectory = Split-Path -Parent $env:XB_EXE
  $l.IconLocation = "$($env:XB_EXE),0"
  $l.Description = 'XBorder Desktop'
  $l.Save()
}
"""


def available() -> bool:
    return os.name == "nt" and paths.EXE is not None


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", ctypes.c_ulong), ("Data2", ctypes.c_ushort), ("Data3", ctypes.c_ushort),
        ("Data4", ctypes.c_ubyte * 8),
    ]


def _known_folder(name: str) -> Path | None:
    if os.name != "nt":
        return None
    guid = _GUID.from_buffer_copy(uuid.UUID(_FOLDER_IDS[name]).bytes_le)
    result = ctypes.c_wchar_p()
    shell32 = ctypes.windll.shell32
    if shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(result)) != 0:
        return None
    try:
        return Path(result.value)
    finally:
        ctypes.windll.ole32.CoTaskMemFree(result)


def link_path(place: str) -> Path | None:
    folder = _known_folder(place)
    return folder / NAME if folder else None


def existing() -> list[str]:
    """Lugares (start_menu / desktop) donde ya hay un acceso de XBorder."""
    if os.name != "nt":
        return []
    return [place for place in PLACES if (link := link_path(place)) and link.exists()]


def risky_location() -> str | None:
    """Carpeta "de paso" donde está el .exe (Descargas, temporales), o None si está en un lugar fijo."""
    if not available():
        return None
    exe = os.path.normcase(str(paths.EXE))
    candidates = [_known_folder("downloads"), Path(os.path.expanduser("~")) / "Downloads"]
    candidates += [Path(p) for p in (os.getenv("TEMP"), os.getenv("TMP")) if p]
    for folder in candidates:
        if folder and exe.startswith(os.path.normcase(str(folder)).rstrip("\\") + "\\"):
            return str(folder)
    return None


def create(places: list[str]) -> list[str]:
    """Crea (o reemplaza) los accesos pedidos. Devuelve los lugares creados; lanza RuntimeError si falla."""
    import settings

    places = [p for p in places if p in PLACES]
    if not places or not available():
        return []
    links = []
    for place in places:
        link = link_path(place)
        if not link:
            raise RuntimeError(f"no se encontro la carpeta {place}")
        link.parent.mkdir(parents=True, exist_ok=True)
        links.append(str(link))
    env = dict(os.environ, XB_EXE=str(paths.EXE), XB_LNKS="|".join(links))
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", _SCRIPT],
        env=env, capture_output=True, text=True, creationflags=CREATE_NO_WINDOW, timeout=60, check=False,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip().splitlines()
        raise RuntimeError(detail[0] if detail else f"powershell {result.returncode}")
    settings.update(SHORTCUT_EXE=str(paths.EXE))
    print(f"[shortcuts] creados: {', '.join(places)} -> {paths.EXE}")
    return places


def refresh_if_moved(values: dict[str, str]) -> None:
    """Si el .exe cambió de lugar desde que se crearon los accesos, los vuelve a apuntar aquí."""
    if not available():
        return
    saved = values.get("SHORTCUT_EXE", "")
    if not saved or os.path.normcase(saved) == os.path.normcase(str(paths.EXE)):
        return
    places = existing()
    if places:
        create(places)
