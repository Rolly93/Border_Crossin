"""Direcciones con las que otros equipos de la misma red abren XBorder Desktop."""

import io
import os
import re
import socket


def _local_ipv4() -> str | None:
    # UDP sin enviar nada: el sistema elige la interfaz de salida y con ella la IP local.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("10.255.255.255", 1))
            ip = sock.getsockname()[0]
        except OSError:
            return None
    return None if ip.startswith("127.") else ip


def port() -> int:
    return int(os.getenv("XB_PORT", "8765"))


def urls() -> dict[str, str | None]:
    """{"ip": "http://192.168.1.20:8765", "name": "http://OFICINA-PC:8765"}; ip None sin red."""
    ip = _local_ipv4()
    name = socket.gethostname()
    return {
        "ip": f"http://{ip}:{port()}" if ip else None,
        "name": f"http://{name}:{port()}" if name else None,
    }


def qr_svg(text: str) -> str:
    import qrcode
    import qrcode.image.svg

    image = qrcode.make(text, image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=2)
    buffer = io.BytesIO()
    image.save(buffer)
    svg = buffer.getvalue().decode("utf-8")
    # Sin medidas fijas (vienen en mm): ocupa el tamaño de su contenedor.
    head, rest = svg.split("<svg", 1)
    tag, body = rest.split(">", 1)
    tag = re.sub(r'\s(?:width|height)="[^"]*"', "", tag)
    return f'{head}<svg width="100%" height="100%"{tag}>{body}'
