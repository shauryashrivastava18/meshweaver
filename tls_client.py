
import socket

from tls_manager import create_client_context


def send_secure_message(
    host,
    port,
    message,
    ca_file="certificates/ca.crt",
    timeout=5
):
    """Connect to a TLS server and exchange an encrypted message."""

    context = create_client_context(ca_file)

    with socket.create_connection(
        (host, port),
        timeout=timeout
    ) as connection:

        with context.wrap_socket(
            connection,
            server_hostname=host
        ) as secure_connection:

            secure_connection.sendall(message.encode("utf-8"))

            response = secure_connection.recv(4096)

            return response.decode("utf-8")


if __name__ == "__main__":
    try:
        response = send_secure_message(
            "127.0.0.1",
            12346,
            "Hello MeshWeaver!"
        )

        print("Server response:", response)

    except Exception as error:
        print("Secure connection failed:", error)
