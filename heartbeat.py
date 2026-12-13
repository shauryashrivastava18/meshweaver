
import asyncio
import argparse
import time

from peer_registry import PeerRegistry


HEARTBEAT_INTERVAL = 3
TIMEOUT = 10


class HeartbeatProtocol(asyncio.DatagramProtocol):

    def __init__(self, node_id, registry, peers):
        self.node_id = node_id
        self.registry = registry
        self.peers = peers
        self.transport = None

    def connection_made(self, transport):
        self.transport = transport
        print(f"{self.node_id} started.", flush=True)

    def datagram_received(self, data, addr):
        message = data.decode().strip()

        if message.startswith("HEARTBEAT:"):
            peer_id = message.split(":", 1)[1]

            if peer_id in self.registry.peers:
                self.registry.update_heartbeat(peer_id)

            print(
                f"Heartbeat received from {peer_id}",
                flush=True
            )

    def error_received(self, exc):
        print(f"UDP error: {exc}", flush=True)


async def send_heartbeats(protocol):
    while True:
        for peer_id, address in protocol.peers.items():
            message = f"HEARTBEAT:{protocol.node_id}"

            protocol.transport.sendto(
                message.encode(),
                address
            )

        await asyncio.sleep(HEARTBEAT_INTERVAL)


async def monitor_peers(registry):
    previous_status = {}

    while True:
        registry.check_timeouts()

        for peer_id, info in registry.peers.items():
            current_status = info["status"]

            if previous_status.get(peer_id) != current_status:
                print(
                    f"{peer_id} status: {current_status}",
                    flush=True
                )

                previous_status[peer_id] = current_status

        await asyncio.sleep(1)


async def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--id", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--peers", default="")

    args = parser.parse_args()

    peers = {}

    if args.peers:
        for item in args.peers.split(","):
            peer_id, port = item.split(":")
            peers[peer_id] = ("127.0.0.1", int(port))

    registry = PeerRegistry(timeout=TIMEOUT)

    for peer_id in peers:
        registry.register_peer(peer_id)

    loop = asyncio.get_running_loop()

    transport, protocol = await loop.create_datagram_endpoint(
        lambda: HeartbeatProtocol(
            args.id, registry, peers
        ),
        local_addr=("127.0.0.1", args.port)
    )

    asyncio.create_task(send_heartbeats(protocol))
    asyncio.create_task(monitor_peers(registry))

    try:
        while True:
            await asyncio.sleep(1)

    finally:
        transport.close()


if __name__ == "__main__":
    asyncio.run(main())
