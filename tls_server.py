
import socket
import ssl
import threading

from tls_manager import create_server_context


class TLSServer:

    def __init__(
        self,
        host="127.0.0.1",
        port=12346,
        cert_file=None,
        key_file=None
    ):
        self.host = host
        self.port = port

        self.context = create_server_context(
            cert_file=cert_file or "certificates/server.crt",
            key_file=key_file or "certificates/server.key"
        )

        self.running = False
        self.socket = None
        self.thread = None

    def start(self):
        """Start the TLS server in a background thread."""

        self.socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        self.socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        self.socket.bind((self.host, self.port))
        self.socket.listen(5)
        self.socket.settimeout(0.2)

        self.port = self.socket.getsockname()[1]
        self.running = True

        self.thread = threading.Thread(
            target=self._serve,
            daemon=True
        )
        self.thread.start()

        print(f"TLS Server listening on {self.host}:{self.port}")

    def _serve(self):
        while self.running:
            try:
                connection, address = self.socket.accept()

                try:
                    with self.context.wrap_socket(
                        connection,
                        server_side=True
                    ) as secure_connection:

                        print("Secure connection from:", address)

                        data = secure_connection.recv(4096)

                        if data:
                            response = b"Secure response: " + data
                            secure_connection.sendall(response)

                except (ssl.SSLError, OSError) as error:
                    print("TLS connection error:", error)

            except socket.timeout:
                continue

            except OSError:
                if self.running:
                    print("Server socket error")
                break

    def stop(self):
        """Stop the TLS server."""

        self.running = False

        if self.socket:
            self.socket.close()

        if self.thread:
            self.thread.join(timeout=2)

        print("TLS Server stopped")


if __name__ == "__main__":
    server = TLSServer()
    server.start()

    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.stop()
