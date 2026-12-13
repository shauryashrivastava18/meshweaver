
import asyncio

from peer_network import PeerNetwork
from tls_manager import (
    generate_certificates,
    create_server_context,
    create_client_context,
)


def test_tls_encrypted_peer_connection():

    async def run():
        ca_cert, server_cert, server_key = generate_certificates()

        server_context = create_server_context(
            server_cert,
            server_key
        )

        client_context = create_client_context(ca_cert)

        peer_a = PeerNetwork(
            "tls-peer-A",
            port=0,
            server_ssl_context=server_context,
            client_ssl_context=client_context
        )

        peer_b = PeerNetwork(
            "tls-peer-B",
            port=0,
            server_ssl_context=server_context,
            client_ssl_context=client_context
        )

        received = asyncio.Event()

        async def handle_ping(message):
            received.set()

        peer_b.register_handler("PING", handle_ping)

        try:
            await peer_a.start()
            await peer_b.start()

            await peer_a.connect(
                "tls-peer-B",
                "127.0.0.1",
                peer_b.port
            )

            await peer_a.send(
                "tls-peer-B",
                "PING",
                {"message": "Secure TLS connection"}
            )

            await asyncio.wait_for(
                received.wait(),
                timeout=5
            )

            assert received.is_set()

            print("TLS encrypted connection successful!")

        finally:
            await asyncio.gather(
                peer_a.close(),
                peer_b.close(),
                return_exceptions=True
            )

    asyncio.run(run())
