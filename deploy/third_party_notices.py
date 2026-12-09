"""Genera Frontend/public/THIRD_PARTY_NOTICES.txt (librerias de terceros y sus licencias).

Correr con el Python que tiene TODAS las dependencias instaladas (backend + desktop),
por ejemplo:  desktop/.venv/Scripts/python deploy/third_party_notices.py
Necesita Frontend/node_modules (npm install). El archivo va dentro de Frontend/dist,
asi que se incluye en la imagen web y en el exe, y se sirve en /THIRD_PARTY_NOTICES.txt.
"""

from __future__ import annotations

import json
import re
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONT = ROOT / "Frontend"
OUT = FRONT / "public" / "THIRD_PARTY_NOTICES.txt"
REQUIREMENTS = [ROOT / "backend" / "requirements.txt", ROOT / "desktop" / "requirements.txt"]

# Herramientas de build que no se distribuyen dentro del producto.
SKIP_PY = {"pyinstaller", "pyinstaller-hooks-contrib", "altgraph", "pefile", "pywin32-ctypes", "setuptools", "pip", "wheel"}

LGPL_NOTE = (
    "Las librerias marcadas LGPL se usan sin modificar y pueden reemplazarse por otra version\n"
    "compatible. Su codigo fuente esta disponible en PyPI (https://pypi.org/project/<nombre>/)\n"
    "o se entrega a solicitud del usuario."
)


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


# Paquetes que no declaran licencia en sus metadatos (verificada a mano en su repositorio).
KNOWN_PY = {"clr-loader": "MIT"}


def _py_license(dist: metadata.Distribution) -> str:
    meta = dist.metadata
    if _norm(meta["Name"]) in KNOWN_PY:
        return KNOWN_PY[_norm(meta["Name"])]
    expr = meta.get("License-Expression")
    if expr:
        return expr
    classifiers = [c.split("::")[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License ::")]
    if classifiers:
        return ", ".join(classifiers)
    raw = (meta.get("License") or "").strip()
    return raw.splitlines()[0][:80] if raw else "ver paquete"


def python_packages() -> list[tuple[str, str, str]]:
    wanted: set[str] = set()
    for req in REQUIREMENTS:
        for line in req.read_text(encoding="utf-8").splitlines():
            line = line.split("#")[0].strip()
            if line and not line.startswith("-"):
                wanted.add(_norm(re.split(r"[<>=!~\[; ]", line)[0]))
    # Cierre transitivo sobre lo instalado.
    seen: dict[str, metadata.Distribution] = {}
    stack = list(wanted)
    while stack:
        name = stack.pop()
        if name in seen or name in SKIP_PY:
            continue
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            continue
        seen[name] = dist
        for dep in dist.requires or []:
            if "extra ==" in dep:
                continue
            stack.append(_norm(re.split(r"[<>=!~\[; (]", dep)[0]))
    return sorted((d.metadata["Name"], d.version, _py_license(d)) for d in seen.values())


def npm_packages() -> list[tuple[str, str, str]]:
    pkg = json.loads((FRONT / "package.json").read_text(encoding="utf-8"))
    seen: dict[str, tuple[str, str, str]] = {}
    stack = list(pkg.get("dependencies", {}))
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        path = FRONT / "node_modules" / name / "package.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        lic = data.get("license") or "ver paquete"
        if isinstance(lic, dict):
            lic = lic.get("type", "ver paquete")
        seen[name] = (name, data.get("version", "?"), lic)
        stack += list(data.get("dependencies", {})) + list(data.get("peerDependencies", {}))
    return sorted(seen.values())


def table(rows: list[tuple[str, str, str]]) -> str:
    w = max(len(r[0]) for r in rows) + 2
    v = max(len(r[1]) for r in rows) + 2
    return "\n".join(f"{n:<{w}}{ver:<{v}}{lic}" for n, ver, lic in rows)


def main() -> None:
    py, js = python_packages(), npm_packages()
    text = f"""XBorder - Avisos de terceros / Third-party notices

XBorder es software de Rolando Guadalupe Rios Lopez (abxidev) bajo la Elastic License 2.0
(ver LICENSE y NOTICE). Incluye las siguientes librerias de codigo abierto, cada una
bajo su propia licencia. Los textos completos de cada licencia vienen con cada paquete
y estan publicados en PyPI (https://pypi.org) y npm (https://www.npmjs.com).

{LGPL_NOTE}

== Backend / escritorio (Python) ==

{table(py)}

== Interfaz web (JavaScript) ==

{table(js)}
"""
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {len(py)} Python, {len(js)} npm")
    for n, _, lic in py + js:
        if "GPL" in lic.upper() and "LGPL" not in lic.upper():
            print(f"  REVISAR licencia GPL: {n} ({lic})")


if __name__ == "__main__":
    main()
