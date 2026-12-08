"""Aviso de versión nueva y actualización programada.

El backend corre en Docker y no ejecuta nada en el servidor. Se comunica con el agente de
actualizaciones (deploy/update-agent.ps1, tarea programada de Windows) por archivos en
UPDATES_DIR (C:\\XBorder\\updates en el servidor, /data/updates en el contenedor):

    available.json  lo escribe el agente: versión publicada más nueva que la instalada
    request.json    lo escribe el backend: un administrador confirmó (ahora o una fecha)
    status.json     lo escribe el agente: actualizando, terminada o fallida

El agente solo instala la versión que él mismo encontró publicada: request.json no puede
pedir otra cosa.
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import HTTPException, status

MAX_AHEAD = timedelta(days=30)
RESULT_VISIBLE = timedelta(hours=24)


def _dir() -> Path | None:
    raw = os.getenv("UPDATES_DIR", "").strip()
    return Path(raw) if raw else None


def _read(name: str) -> dict | None:
    folder = _dir()
    if folder is None:
        return None
    try:
        data = json.loads((folder / name).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, TypeError):
        return None
    return data if isinstance(data, dict) else None


def _write(name: str, data: dict) -> None:
    folder = _dir()
    if folder is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Esta instalación no tiene el agente de actualizaciones")
    temp = folder / f".{name}.tmp"
    temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    temp.replace(folder / name)  # reemplazo atómico: el agente nunca lee medio archivo


def _parse(value: object) -> datetime | None:
    try:
        moment = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return moment if moment.tzinfo else moment.astimezone()


def current_version() -> str:
    return os.getenv("APP_VERSION", "dev")


def view(is_admin: bool) -> dict:
    """Lo que la aplicación muestra. Los no administradores solo ven la ventana programada."""
    if _dir() is None:
        return {"enabled": False}
    available, request, result = _read("available.json"), _read("request.json"), _read("status.json")
    now = datetime.now().astimezone()

    out: dict = {"enabled": True, "current": current_version()}
    if result and result.get("state") == "running":
        out["running"] = {"version": result.get("version"), "startedAt": result.get("started_at")}
    elif result:
        finished = _parse(result.get("finished_at"))
        if finished and now - finished <= RESULT_VISIBLE:
            out["result"] = {
                "state": result.get("state"),
                "version": result.get("version"),
                "from": result.get("from"),
                "finishedAt": result.get("finished_at"),
            }
    if request and _parse(request.get("at")):
        out["scheduled"] = {"version": request.get("version"), "at": request.get("at")}
    if is_admin and available and available.get("version") != current_version():
        out["available"] = {"version": available.get("version"), "checkedAt": available.get("checked_at")}
    return out


def schedule(at: datetime | None, requested_by: str) -> dict:
    """Pide la actualización a la versión disponible: ahora (at=None) o en una fecha."""
    if _dir() is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Esta instalación no tiene el agente de actualizaciones")
    available = _read("available.json")
    if not available or not available.get("version") or available.get("version") == current_version():
        raise HTTPException(status.HTTP_409_CONFLICT, "No hay una versión nueva para instalar")
    running = _read("status.json")
    if running and running.get("state") == "running":
        raise HTTPException(status.HTTP_409_CONFLICT, "Ya se está actualizando")

    now = datetime.now().astimezone()
    when = now if at is None else (at if at.tzinfo else at.astimezone())
    if when < now - timedelta(minutes=1):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "La fecha programada ya pasó")
    if when > now + MAX_AHEAD:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Se puede programar hasta 30 días adelante")

    _write(
        "request.json",
        {
            "version": available["version"],
            "at": when.isoformat(timespec="seconds"),
            "requested_by": requested_by,
            "requested_at": now.isoformat(timespec="seconds"),
        },
    )
    return view(is_admin=True)


def cancel() -> dict:
    if _dir() is None or _read("request.json") is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No hay una actualización programada")
    running = _read("status.json")
    if running and running.get("state") == "running":
        raise HTTPException(status.HTTP_409_CONFLICT, "La actualización ya empezó")
    (_dir() / "request.json").unlink(missing_ok=True)
    return view(is_admin=True)
