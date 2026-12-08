"""Respaldos de la base SQLite: copia consistente (API de respaldo de SQLite) y comprobada."""

import datetime as dt
import os
import shutil
import sqlite3
from pathlib import Path

import paths

KEEP = {"diario": 30, "actualizacion": 10, "antes-de-restaurar": 5}


def create(label: str = "diario") -> Path:
    """Copia la base mientras el sistema sigue funcionando y la comprueba. Devuelve el archivo."""
    paths.BACKUPS.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    target = paths.BACKUPS / f"xborder-{label}-{stamp}.db"
    temp = target.with_suffix(".part")
    source = sqlite3.connect(paths.DB_FILE)
    try:
        copy = sqlite3.connect(temp)
        try:
            source.backup(copy)
            result = copy.execute("PRAGMA integrity_check").fetchone()[0]
            tables = copy.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        finally:
            copy.close()
    finally:
        source.close()
    if result != "ok" or tables == 0:
        temp.unlink(missing_ok=True)
        raise RuntimeError(f"El respaldo no paso la comprobacion ({result}, {tables} tablas)")
    os.replace(temp, target)
    _prune(label)
    return target


def restore(backup_file: Path) -> None:
    """Reemplaza la base por un respaldo. Solo con el servidor detenido."""
    if paths.DB_FILE.exists():
        create("antes-de-restaurar")
    for suffix in ("-wal", "-shm"):
        Path(f"{paths.DB_FILE}{suffix}").unlink(missing_ok=True)
    shutil.copy2(backup_file, paths.DB_FILE)


def made_today() -> bool:
    today = dt.datetime.now().strftime("%Y%m%d")
    return any(paths.BACKUPS.glob(f"xborder-diario-{today}-*.db"))


def _prune(label: str) -> None:
    files = sorted(paths.BACKUPS.glob(f"xborder-{label}-*.db"))
    for old in files[: max(0, len(files) - KEEP.get(label, 10))]:
        old.unlink(missing_ok=True)
