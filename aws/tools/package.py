"""Arma los paquetes de las dos Lambdas en aws/build/ (no se suben a git).

    python aws/tools/package.py

    build/notifier/  + notifier.zip  Lambda de avisos (xborder_email_notifier). handler.py va como
                                     lambda_function.py: Handler = lambda_function.lambda_handler.
                                     Se sube a mano: Lambda > Code > Upload from > .zip file.
    build/admin/     + admin.zip     Lambda de administración: Handler = app.lambda_handler.
                                     La publica sam deploy (infra/template.yaml usa build/admin).
                                     Lleva sus dependencias (admin_api/requirements.txt) en la
                                     versión de Linux y Python de la Lambda, aunque se arme en Windows.
"""

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

AWS_DIR = Path(__file__).resolve().parent.parent
NOTIFIER = AWS_DIR / "assignation_notifier"
TENANTS = AWS_DIR / "tenants"
BUILD = AWS_DIR / "build"

# Deben coincidir con infra/template.yaml (Runtime y Architectures).
LAMBDA_PYTHON = "3.12"
LAMBDA_PLATFORM = "manylinux2014_x86_64"
DEPENDENCIES = {"admin": AWS_DIR / "admin_api" / "requirements.txt"}

SHARED = ("common.py", "store.py", "email_sender.py")
PACKAGES = {
    "notifier": {
        **{name: NOTIFIER / name for name in SHARED},
        "auth.py": NOTIFIER / "auth.py",
        "quota.py": NOTIFIER / "quota.py",
        "whatsapp_sender.py": NOTIFIER / "whatsapp_sender.py",
        "lambda_function.py": NOTIFIER / "handler.py",
    },
    "admin": {
        **{name: NOTIFIER / name for name in SHARED},
        "registry.py": TENANTS / "registry.py",
        "schemas.py": TENANTS / "schemas.py",
        "mailer.py": TENANTS / "mailer.py",
        "app.py": AWS_DIR / "admin_api" / "handler.py",
    },
}


def _install(requirements: Path, folder: Path) -> None:
    """Paquetes ya compilados para Lambda (pydantic-core es código nativo: el de Windows no sirve)."""
    subprocess.run(
        [
            sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
            "--requirement", str(requirements), "--target", str(folder),
            "--platform", LAMBDA_PLATFORM, "--implementation", "cp",
            "--python-version", LAMBDA_PYTHON, "--only-binary=:all:", "--upgrade", "--no-compile",
        ],
        check=True,
    )


def build() -> dict[str, Path]:
    zips = {}
    for package, files in PACKAGES.items():
        folder = BUILD / package
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        archive = BUILD / f"{package}.zip"
        for target, source in files.items():
            shutil.copyfile(source, folder / target)
        if requirements := DEPENDENCIES.get(package):
            _install(requirements, folder)
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(folder.rglob("*")):
                if path.is_file() and "__pycache__" not in path.parts:
                    bundle.write(path, path.relative_to(folder).as_posix())
        zips[package] = archive
    return zips


if __name__ == "__main__":
    for package, archive in build().items():
        print(f"{package}: {archive.relative_to(AWS_DIR.parent)}")
