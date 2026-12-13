
import ssl
import socket

import pytest

from tls_manager import (
    generate_certificates,
    create_client_context
)
from tls_server import TLSServer
from tls_client import send_secure_message


@pytest.fixture
def certificates(tmp_path):
    return generate_certificates(tmp_path / "certificates")


@pytest.fixture
def tls_server(certificates):
    _, server_cert, server_key = certificates

    server = TLSServer(
        host="127.0.0.1",
        port=0,
        cert_file=server_cert,
        key_file=server_key
    )

    server.start()

    yield server

    server.stop()


def test_valid_tls_connection(tls_server, certificates):
    ca_cert, _, _ = certificates

    response = send_secure_message(
        "127.0.0.1",
        tls_server.port,
        "Hello MeshWeaver",
        ca_file=ca_cert
    )

    assert response == "Secure response: Hello MeshWeaver"


def test_invalid_certificate_rejected(
    tls_server,
    tmp_path
):
    # Generate a different CA that the server does not trust.
    wrong_ca, _, _ = generate_certificates(
        tmp_path / "wrong_certificates"
    )

    with pytest.raises(ssl.SSLCertVerificationError):
        send_secure_message(
            "127.0.0.1",
            tls_server.port,
            "Invalid certificate test",
            ca_file=wrong_ca
        )


def test_connection_refused(tmp_path):
    # Find an unused local port.
    temporary_socket = socket.socket()
    temporary_socket.bind(("127.0.0.1", 0))
    unused_port = temporary_socket.getsockname()[1]
    temporary_socket.close()

    ca_cert, _, _ = generate_certificates(
        tmp_path / "certificates"
    )

    with pytest.raises(OSError):
        send_secure_message(
            "127.0.0.1",
            unused_port,
            "Connection test",
            ca_file=ca_cert
        )


def test_client_context_verifies_certificates(certificates):
    ca_cert, _, _ = certificates

    context = create_client_context(ca_cert)

    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True
    assert context.minimum_version >= ssl.TLSVersion.TLSv1_2
