# PyInstaller: XBorder Desktop en un solo .exe. Lo usa deploy/build-desktop.ps1:
#   pyinstaller desktop/xborder.spec --distpath <salida> --workpath <temporal>
# Antes: Frontend/dist construido con `vite build --mode desktop` y desktop/build_info.py escrito.
# ruff: noqa
import os

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
BACKEND = os.path.join(ROOT, "backend")
DIST = os.path.join(ROOT, "Frontend", "dist")
ICON = os.path.join(SPECPATH, "build", "xborder.ico")

if not os.path.isfile(os.path.join(DIST, "index.html")):
    raise SystemExit("Falta Frontend/dist: ejecuta deploy/build-desktop.ps1")

hidden = (
    collect_submodules("uvicorn")
    + collect_submodules("limits.storage")
    + ["_build_info", "sqlalchemy.dialects.sqlite", "pystray._win32", "bcrypt", "nacl", "qrcode.image.svg", "_cffi_backend"]
)

datas = [
    (os.path.join(BACKEND, "templates"), "templates"),
    (DIST, "frontend"),
    (os.path.join(SPECPATH, "..", "LICENSE"), "."),
    (os.path.join(SPECPATH, "..", "NOTICE"), "."),
]
datas += collect_data_files("stdnum")
datas += collect_data_files("webview")

a = Analysis(
    [os.path.join(SPECPATH, "launcher.py")],
    # build/ tiene _build_info.py (versión, URLs) que escribe build-desktop.ps1.
    pathex=[SPECPATH, os.path.join(SPECPATH, "build"), BACKEND],
    datas=datas,
    hiddenimports=hidden,
    excludes=[
        "pymysql", "psycopg2", "alembic", "boto3", "botocore", "s3transfer",
        "tkinter", "matplotlib", "numpy", "pytest", "IPython",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="XBorder",
    console=False,
    icon=ICON if os.path.isfile(ICON) else None,
    upx=False,
    version=os.path.join(SPECPATH, "build", "version.txt") if os.path.isfile(os.path.join(SPECPATH, "build", "version.txt")) else None,
)
