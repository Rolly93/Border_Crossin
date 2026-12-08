"""Utilidades de Windows: una sola instancia, firewall, portapapeles."""

import ctypes
import os
import socket
import subprocess

CREATE_NO_WINDOW = 0x08000000
ERROR_ALREADY_EXISTS = 183
RULE_NAME = "XBorder Desktop"

_mutex = None


def acquire_single_instance() -> bool:
    """True si esta es la única copia abierta."""
    global _mutex
    if os.name != "nt":
        return True
    kernel32 = ctypes.windll.kernel32
    _mutex = kernel32.CreateMutexW(None, False, "Local\\XBorderDesktop")
    return kernel32.GetLastError() != ERROR_ALREADY_EXISTS


def release_single_instance() -> None:
    global _mutex
    if _mutex and os.name == "nt":
        ctypes.windll.kernel32.CloseHandle(_mutex)
    _mutex = None


def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(("0.0.0.0", port))
        except OSError:
            return False
    return True


def firewall_rule_exists(port: int) -> bool:
    result = subprocess.run(
        ["netsh", "advfirewall", "firewall", "show", "rule", f"name={RULE_NAME}"],
        capture_output=True, text=True, creationflags=CREATE_NO_WINDOW, check=False,
    )
    return result.returncode == 0 and str(port) in result.stdout


def request_firewall_rule(port: int) -> bool:
    """Pide permiso de administrador (una vez) para abrir el puerto, solo en redes privadas."""
    params = (
        f'advfirewall firewall add rule name="{RULE_NAME}" dir=in action=allow protocol=TCP '
        f"localport={port} profile=private"
    )
    code = ctypes.windll.shell32.ShellExecuteW(None, "runas", "netsh.exe", params, None, 0)
    return code > 32


def copy_to_clipboard(text: str) -> None:
    subprocess.run(["clip"], input=text.encode("utf-16-le"), creationflags=CREATE_NO_WINDOW, check=False)


def open_folder(path) -> None:
    os.startfile(str(path))  # noqa: S606 - carpeta propia de datos
