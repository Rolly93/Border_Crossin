"""settings.env: llaves y ajustes de esta instalación.

Las llaves (JWT_SECRET_KEY, FERNET_KEY) se crean UNA sola vez. Si se pierde FERNET_KEY, el RFC,
la licencia, el gafete, el tag y las contraseñas SFTP ya no se pueden leer: nunca se regeneran.
"""

import base64
import os
import secrets
import subprocess

import paths

CREATE_NO_WINDOW = 0x08000000


def read() -> dict[str, str]:
    values: dict[str, str] = {}
    if not paths.SETTINGS.exists():
        return values
    for line in paths.SETTINGS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def write(values: dict[str, str]) -> None:
    lines = [
        "# XBorder Desktop. NO borres este archivo ni lo compartas: sin FERNET_KEY los datos",
        "# cifrados (RFC, licencia, gafete, tag, contrasenas SFTP) ya no se pueden leer.",
    ]
    lines += [f"{key}={value}" for key, value in values.items()]
    temp = paths.SETTINGS.with_suffix(".tmp")
    temp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(temp, paths.SETTINGS)
    _protect(paths.SETTINGS)


def update(**changes: str) -> dict[str, str]:
    values = read()
    values.update(changes)
    write(values)
    return values


def load_or_create() -> dict[str, str]:
    values = read()
    created = False
    if not values.get("JWT_SECRET_KEY"):
        values["JWT_SECRET_KEY"] = secrets.token_urlsafe(48)
        created = True
    if not values.get("FERNET_KEY"):
        if paths.DB_FILE.exists():
            # Hay datos pero no llave: crear otra los dejaría ilegibles. Mejor no arrancar.
            raise SystemExit(
                f"Falta FERNET_KEY en {paths.SETTINGS} y ya existe una base de datos. "
                "Restaura settings.env de un respaldo; no se crea una llave nueva."
            )
        values["FERNET_KEY"] = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
        created = True
    values.setdefault("PORT", "8765")
    if created or not paths.SETTINGS.exists():
        write(values)
    return values


def _protect(path) -> None:
    """Solo administradores, SYSTEM y el usuario que instaló pueden leerlo."""
    if os.name != "nt":
        return
    user = os.getenv("USERNAME", "")
    args = ["icacls", str(path), "/inheritance:r", "/grant:r", "*S-1-5-32-544:F", "*S-1-5-18:F"]
    if user:
        args.append(f"{user}:F")
    subprocess.run(args, capture_output=True, creationflags=CREATE_NO_WINDOW, check=False)
