"""Actualizaciones de XBorder Desktop. Hace lo mismo que deploy/update-agent.ps1 en Docker y
usa los mismos archivos (backend/service/update_service.py), así que el aviso de la aplicación
("Actualizar ahora" / "Programar") no cambia:

    available.json  versión publicada más nueva (la escribe este módulo)
    request.json    un administrador confirmó (la escribe el backend)
    status.json     actualizando / terminada / fallida (la escribe este módulo)

Solo descarga lo que dice latest.json del release publicado en GitHub, solo de las descargas
de ese repositorio, y comprueba el SHA-256 antes de usarlo.
"""

import datetime as dt
import hashlib
import json
import os
import urllib.request
from pathlib import Path

import build_info
import paths

CHECK_EVERY = dt.timedelta(hours=6)
FIRST_CHECK_AFTER = dt.timedelta(minutes=2)
TIMEOUT = 30


def stamp() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def read_json(name: str) -> dict | None:
    try:
        data = json.loads((paths.UPDATES / name).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def write_json(name: str, data: dict) -> None:
    target = paths.UPDATES / name
    temp = target.with_name(f".{name}.tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, target)


def remove(name: str) -> None:
    (paths.UPDATES / name).unlink(missing_ok=True)


def log(text: str) -> None:
    with open(paths.UPDATES / "agent.log", "a", encoding="utf-8") as fh:
        fh.write(f"{stamp()} {text}\n")


def parse_version(value: str) -> tuple[int, ...] | None:
    try:
        parts = tuple(int(p) for p in str(value).strip().lstrip("v").split("."))
    except ValueError:
        return None
    return parts if len(parts) == 3 else None


def _update_url() -> str:
    # XB_UPDATE_URL / XB_DOWNLOAD_PREFIX: solo para probar con un servidor local.
    return os.getenv("XB_UPDATE_URL") or build_info.UPDATE_URL


def _download_prefix() -> str:
    return os.getenv("XB_DOWNLOAD_PREFIX") or build_info.DOWNLOAD_PREFIX


def enabled() -> bool:
    return paths.FROZEN and parse_version(build_info.VERSION) is not None and bool(_update_url())


def fetch_latest() -> dict | None:
    """latest.json del release publicado: {version, url, sha256}. None si no es válido."""
    request = urllib.request.Request(_update_url(), headers={"User-Agent": "XBorder-Desktop"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        data = json.loads(response.read().decode("utf-8"))
    version, url, digest = data.get("version"), data.get("url", ""), data.get("sha256", "")
    if not parse_version(version) or len(digest) != 64:
        return None
    if not _download_prefix() or not url.startswith(_download_prefix()):
        return None  # solo descargas del repositorio oficial
    return {"version": version, "url": url, "sha256": digest.lower()}


def check(force: bool = False) -> None:
    """Cada 6 h: anuncia a la aplicación si hay una versión nueva."""
    state = read_json("agent.json") or {}
    last = state.get("last_check")
    started = state.get("started") or stamp()
    now = dt.datetime.now().astimezone()
    if not force:
        if last and now - dt.datetime.fromisoformat(last) < CHECK_EVERY:
            return
        if not last and now - dt.datetime.fromisoformat(started) < FIRST_CHECK_AFTER:
            write_json("agent.json", {"started": started})
            return
    try:
        latest = fetch_latest()
    except Exception as exc:  # sin internet o GitHub no responde: se intenta en 6 h
        write_json("agent.json", {"last_check": stamp(), "error": type(exc).__name__})
        return
    write_json("agent.json", {"last_check": stamp(), "newest": (latest or {}).get("version")})
    current = parse_version(build_info.VERSION)
    if latest and parse_version(latest["version"]) > current:
        known = read_json("available.json")
        if not known or known.get("version") != latest["version"]:
            log(f"Version nueva publicada: {latest['version']} (instalada {build_info.VERSION})")
        write_json("available.json", {**latest, "current": build_info.VERSION, "checked_at": stamp()})
    elif latest:
        remove("available.json")


def due_request() -> dict | None:
    """La versión que un administrador pidió instalar, si ya es la hora. Descarta pedidos inválidos."""
    request = read_json("request.json")
    if not request:
        return None
    available = read_json("available.json")
    current = parse_version(build_info.VERSION)
    wanted = parse_version(request.get("version", ""))
    if not available or not wanted or request.get("version") != available.get("version") or wanted <= current:
        log(f"Solicitud descartada: la version pedida no es la disponible ({request.get('version')})")
        remove("request.json")
        return None
    try:
        at = dt.datetime.fromisoformat(request["at"])
    except (KeyError, ValueError):
        remove("request.json")
        return None
    if at.tzinfo is None:
        at = at.astimezone()
    if at > dt.datetime.now().astimezone():
        return None
    remove("request.json")
    log(f"Instalando {available['version']} (pedido por {request.get('requested_by')})")
    return available


def download(available: dict) -> Path:
    """Descarga el .exe nuevo a updates\\ y comprueba su SHA-256."""
    if not _download_prefix() or not available.get("url", "").startswith(_download_prefix()):
        raise RuntimeError("La descarga no viene del repositorio oficial")
    if not parse_version(available.get("version", "")) or len(available.get("sha256", "")) != 64:
        raise RuntimeError("Datos de la version incompletos")
    target = paths.UPDATES / f"XBorder-{available['version']}.exe"
    part = target.with_suffix(".part")
    request = urllib.request.Request(available["url"], headers={"User-Agent": "XBorder-Desktop"})
    digest = hashlib.sha256()
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response, open(part, "wb") as fh:
        while chunk := response.read(1024 * 256):
            digest.update(chunk)
            fh.write(chunk)
    if digest.hexdigest() != available["sha256"]:
        part.unlink(missing_ok=True)
        raise RuntimeError("El archivo descargado no coincide con el publicado (SHA-256)")
    os.replace(part, target)
    return target


def set_status(state: str, version: str, started: str, message: str = "", pid: int | None = None) -> None:
    data = {"state": state, "version": version, "from": build_info.VERSION, "started_at": started}
    if state == "running":
        data["pid"] = pid or os.getpid()
    else:
        data["finished_at"] = stamp()
        data["message"] = message
    write_json("status.json", data)


def settle_interrupted() -> None:
    """Al arrancar: una actualización que quedó "en curso" (apagón) se cierra con su resultado."""
    status = read_json("status.json")
    if not status or status.get("state") != "running":
        return
    ok = status.get("version") == build_info.VERSION
    write_json(
        "status.json",
        {
            **{k: status.get(k) for k in ("version", "from", "started_at")},
            "state": "ok" if ok else "failed",
            "finished_at": stamp(),
            "message": "" if ok else f"Se interrumpio; el sistema sigue en la version {build_info.VERSION}.",
        },
    )
    if ok:
        remove("available.json")
