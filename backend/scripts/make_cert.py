"""Certificado HTTPS para el servidor de una empresa (lo llama deploy/lib.ps1).

Crea una autoridad local y, firmado por ella, el certificado del servidor. La autoridad
solo sirve para el nombre de ese equipo y direcciones de red privada: aunque alguien
obtuviera su llave no podría imitar sitios de internet.

    python -m scripts.make_cert --dir /certs --ca-dir /ca --host SERVIDOR --ip 192.168.1.10

Escribe "created" si hizo un certificado nuevo y "ok" si el actual sigue sirviendo.
"""

import argparse
import ipaddress
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

CA_DAYS = 3650
# iPhone no acepta más de 825 días.
SERVER_DAYS = 800
RENEW_DAYS = 30
PRIVATE_NETWORKS = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8")


def _write(path: Path, data: bytes, mode: int) -> None:
    """Reemplazo atómico: nunca queda un archivo a medias."""
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.unlink(missing_ok=True)
    with os.fdopen(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode), "wb") as f:
        f.write(data)
    temp.replace(path)


def _pem(key: ec.EllipticCurvePrivateKey) -> bytes:
    return key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )


def _key_usage(*allowed: str) -> x509.KeyUsage:
    names = (
        "digital_signature", "content_commitment", "key_encipherment",
        "data_encipherment", "key_agreement", "key_cert_sign", "crl_sign",
        "encipher_only", "decipher_only",
    )
    return x509.KeyUsage(**{n: n in allowed for n in names})


def _builder(subject: x509.Name, issuer: x509.Name, public_key, days: int):
    now = datetime.now(UTC)
    return (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(public_key)
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=days))
    )


def _load_ca(cert_path: Path, key_path: Path, host: str, ip):
    """La autoridad actual, si todavía sirve para este nombre y dirección."""
    if not cert_path.exists() or not key_path.exists():
        return None
    cert = x509.load_pem_x509_certificate(cert_path.read_bytes())
    key = serialization.load_pem_private_key(key_path.read_bytes(), None)
    permitted = cert.extensions.get_extension_for_class(x509.NameConstraints).value.permitted_subtrees
    names = [n.value for n in permitted if isinstance(n, x509.DNSName)]
    networks = [n.value for n in permitted if isinstance(n, x509.IPAddress)]
    fits = host in names and any(ip in n for n in networks)
    # Debe durar más que el certificado que va a firmar.
    fresh = cert.not_valid_after_utc > datetime.now(UTC) + timedelta(days=SERVER_DAYS)
    return (cert, key) if fits and fresh else None


def _new_ca(host: str, ip):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, f"XBorder {host}"[:64])])
    networks = [ipaddress.ip_network(n) for n in PRIVATE_NETWORKS]
    if not any(ip in n for n in networks):
        networks.append(ipaddress.ip_network(f"{ip}/32"))
    permitted: list[x509.GeneralName] = [x509.DNSName(host), x509.DNSName("localhost")]
    permitted += [x509.IPAddress(n) for n in networks]
    cert = (
        _builder(name, name, key.public_key(), CA_DAYS)
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(x509.NameConstraints(permitted, None), critical=True)
        .add_extension(_key_usage("key_cert_sign", "crl_sign"), critical=True)
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False
        )
        .sign(key, hashes.SHA256())
    )
    return cert, key


def _server_ok(cert_path: Path, key_path: Path, ca: x509.Certificate, host: str, ip) -> bool:
    if not cert_path.exists() or not key_path.exists():
        return False
    cert = x509.load_pem_x509_certificate(cert_path.read_bytes())
    key = serialization.load_pem_private_key(key_path.read_bytes(), None)
    try:
        cert.verify_directly_issued_by(ca)
    except (InvalidSignature, ValueError):
        return False
    san = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    return (
        key.public_key() == cert.public_key()
        and cert.not_valid_after_utc > datetime.now(UTC) + timedelta(days=RENEW_DAYS)
        and host in san.get_values_for_type(x509.DNSName)
        and ip in san.get_values_for_type(x509.IPAddress)
    )


def _new_server(ca: x509.Certificate, ca_key, host: str, ip):
    key = ec.generate_private_key(ec.SECP256R1())
    loopback = ipaddress.ip_address("127.0.0.1")
    san: list[x509.GeneralName] = [x509.DNSName(n) for n in dict.fromkeys((host, "localhost"))]
    san += [x509.IPAddress(a) for a in dict.fromkeys((ip, loopback))]
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, host[:64])])
    cert = (
        _builder(subject, ca.subject, key.public_key(), SERVER_DAYS)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.SubjectAlternativeName(san), critical=False)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .add_extension(_key_usage("digital_signature"), critical=True)
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(ca.public_key()), critical=False
        )
        .sign(ca_key, hashes.SHA256())
    )
    return cert, key


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--ca-dir", type=Path, required=True)
    parser.add_argument("--host", required=True)
    parser.add_argument("--ip", type=ipaddress.IPv4Address, required=True)
    args = parser.parse_args()
    host = args.host.strip().lower()

    ca_cert_path, ca_key_path = args.dir / "ca.crt", args.ca_dir / "ca.key"
    cert_path, key_path = args.dir / "server.crt", args.dir / "server.key"

    ca = _load_ca(ca_cert_path, ca_key_path, host, args.ip)
    if ca and _server_ok(cert_path, key_path, ca[0], host, args.ip):
        print("ok")
        return
    if ca is None:
        ca = _new_ca(host, args.ip)
        _write(ca_key_path, _pem(ca[1]), 0o600)
        _write(ca_cert_path, ca[0].public_bytes(serialization.Encoding.PEM), 0o644)
    cert, key = _new_server(*ca, host, args.ip)
    _write(key_path, _pem(key), 0o600)
    _write(cert_path, cert.public_bytes(serialization.Encoding.PEM), 0o644)
    print("created")


if __name__ == "__main__":
    main()
