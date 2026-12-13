
import ssl
import ipaddress
from pathlib import Path
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa


BASE_DIR = Path(__file__).resolve().parent
CERT_DIR = BASE_DIR / "certificates"

CA_CERT = CERT_DIR / "ca.crt"
SERVER_CERT = CERT_DIR / "server.crt"
SERVER_KEY = CERT_DIR / "server.key"


def generate_certificates(output_dir=CERT_DIR):
    """Generate a local CA certificate and a server certificate."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ca_cert_path = output_dir / "ca.crt"
    server_cert_path = output_dir / "server.crt"
    server_key_path = output_dir / "server.key"

    if all(path.exists() for path in (
        ca_cert_path, server_cert_path, server_key_path
    )):
        return ca_cert_path, server_cert_path, server_key_path

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # Generate CA private key
    ca_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    ca_name = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "MeshWeaver Local CA")
    ])

    # Generate CA certificate
    ca_certificate = (
        x509.CertificateBuilder()
        .subject_name(ca_name)
        .issuer_name(ca_name)
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=365))
        .add_extension(
            x509.BasicConstraints(ca=True, path_length=None),
            critical=True
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False
            ),
            critical=True
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(
                ca_key.public_key()
            ),
            critical=False
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(
                ca_key.public_key()
            ),
            critical=False
        )
        .sign(ca_key, hashes.SHA256())
    )

    # Generate server private key
    server_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    server_name = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost")
    ])

    # Generate server certificate
    server_certificate = (
        x509.CertificateBuilder()
        .subject_name(server_name)
        .issuer_name(ca_certificate.subject)
        .public_key(server_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=1))
        .not_valid_after(now + timedelta(days=365))
        .add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
                x509.IPAddress(
                    ipaddress.ip_address("127.0.0.1")
                )
            ]),
            critical=False
        )
        .add_extension(
            x509.BasicConstraints(ca=False, path_length=None),
            critical=True
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=True,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False
            ),
            critical=True
        )
        .add_extension(
            x509.ExtendedKeyUsage([
                ExtendedKeyUsageOID.SERVER_AUTH
            ]),
            critical=False
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(
                server_key.public_key()
            ),
            critical=False
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(
                ca_key.public_key()
            ),
            critical=False
        )
        .sign(ca_key, hashes.SHA256())
    )

    # Save CA certificate
    ca_cert_path.write_bytes(
        ca_certificate.public_bytes(serialization.Encoding.PEM)
    )

    # Save server certificate
    server_cert_path.write_bytes(
        server_certificate.public_bytes(serialization.Encoding.PEM)
    )

    # Save server private key
    server_key_path.write_bytes(
        server_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        )
    )

    return ca_cert_path, server_cert_path, server_key_path


def create_server_context(
    cert_file=SERVER_CERT,
    key_file=SERVER_KEY
):
    """Create a TLS context for the server."""

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2

    context.load_cert_chain(
        certfile=str(cert_file),
        keyfile=str(key_file)
    )

    return context


def create_client_context(ca_file=CA_CERT):
    """Create a TLS context that verifies the server certificate."""

    context = ssl.create_default_context(
        ssl.Purpose.SERVER_AUTH,
        cafile=str(ca_file)
    )

    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True

    return context
