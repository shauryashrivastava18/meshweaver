
import asyncio
import uuid

try:
    import psutil
except ImportError:
    psutil = None

from protocol import create_message, decode_message
from mesh_node import MeshNode
from peer_registry import PeerRegistry
from bootstrap import Bootstrap
from message_handler import MessageHandler
from peer_network import PeerNetwork
from kademlia_network import KademliaNetwork
from gossip import GossipProtocol
from task_handler import TaskHandler
from secure_task import create_signed_task
from recovery_manager import RecoveryManager

from tls_manager import (
    generate_certificates,
    create_server_context,
    create_client_context,
)


class MeshIntegration:

    def __init__(
        self,
        host="127.0.0.1",
        port=5000,
        trusted_public_keys=None,
        tls_enabled=False
    ):
        self.node = MeshNode(host, port)
        self.peer_registry = PeerRegistry()

        self.kademlia_node_id = uuid.UUID(
            self.node.node_id
        ).int

        self.tls_enabled = tls_enabled

        server_ssl_context = None
        client_ssl_context = None

        if self.tls_enabled:
            ca_cert, server_cert, server_key = (
                generate_certificates()
            )

            server_ssl_context = create_server_context(
                server_cert,
                server_key
            )

            client_ssl_context = create_client_context(
                ca_cert
            )

        self.peer_network = PeerNetwork(
            peer_id=str(self.kademlia_node_id),
            host=host,
            port=port,
            server_ssl_context=server_ssl_context,
            client_ssl_context=client_ssl_context
        )

        self.kademlia = KademliaNetwork(
            network=self.peer_network,
            node_id=self.kademlia_node_id,
            host=host,
            port=port
        )

        self.bootstrap = Bootstrap(
            self.node,
            self.peer_registry,
            self.kademlia
        )

        self.message_handler = MessageHandler(
            self.peer_registry
        )

        self.gossip = GossipProtocol(
            node_id=str(self.kademlia_node_id),
            update_interval=5
        )

        self.gossip.attach_network(self.peer_network)

        self.trusted_public_keys = trusted_public_keys or {}

        self.task_handler = TaskHandler(
            self.peer_network,
            self.trusted_public_keys
        )

        self.task_handler.register()

        self.recovery = RecoveryManager(
            heartbeat_timeout=10,
            max_retries=2
        )

        self.pending_tasks = {}
        self.task_results = {}
        self.processed_recovery_events = set()

        self.peer_network.register_handler(
            "PING", self.handle_ping
        )

        self.peer_network.register_handler(
            "PONG", self.handle_pong
        )

        self.peer_network.register_handler(
            "TASK_RESULT", self.handle_task_result
        )

        self.heartbeat_task = None
        self.started = False

    def get_cpu_usage(self):
        if psutil is None:
            return 0.0

        return float(psutil.cpu_percent(interval=None))

    def update_peer_cpu(self, peer_id, cpu):
        """Update CPU load used by the task router."""

        cpu = float(cpu)

        if not 0 <= cpu <= 100:
            return

        if peer_id not in self.recovery.router.peers:
            self.recovery.register_peer(peer_id, cpu)

        self.recovery.router.update_peer(
            peer_id,
            cpu,
            available=True
        )

    async def handle_ping(self, message):
        sender = message.get("sender")
        payload = message.get("payload", {})

        if not sender:
            return

        cpu = payload.get("cpu_usage", 0.0)

        self.update_peer_cpu(sender, cpu)
        self.recovery.receive_heartbeat(sender, cpu)

        await self.peer_network.send(
            sender,
            "PONG",
            {"cpu_usage": self.get_cpu_usage()}
        )

    async def handle_pong(self, message):
        sender = message.get("sender")
        payload = message.get("payload", {})

        if not sender:
            return

        cpu = payload.get("cpu_usage", 0.0)

        self.update_peer_cpu(sender, cpu)
        self.recovery.receive_heartbeat(sender, cpu)

    async def handle_task_result(self, message):
        payload = message.get("payload", {})
        task_id = payload.get("task_id")

        if not task_id:
            return

        self.task_results[task_id] = payload

        status = payload.get("status", "completed")

        if task_id in self.pending_tasks:
            self.pending_tasks[task_id]["status"] = status

        for task in self.recovery.tasks:
            if task["task_id"] == task_id:
                task["status"] = (
                    "completed" if status == "success" else "failed"
                )
                break

        print(f"Task result received: {task_id}")

    async def resend_recovered_tasks(self):
        for event in self.recovery.get_recovery_events():

            if event["status"] != "rerouted":
                continue

            event_key = (
                event["task_id"],
                event["failed_peer"],
                event["new_peer"]
            )

            if event_key in self.processed_recovery_events:
                continue

            task_id = event["task_id"]
            record = self.pending_tasks.get(task_id)

            if record is None:
                continue

            try:
                await self.peer_network.send(
                    event["new_peer"],
                    "TASK",
                    {"envelope": record["envelope"]}
                )

                record["peer_id"] = event["new_peer"]
                record["status"] = "pending"

                for task in self.recovery.tasks:
                    if task["task_id"] == task_id:
                        task["peer_id"] = event["new_peer"]
                        task["status"] = "pending"
                        break

                self.processed_recovery_events.add(event_key)

                print(
                    f"Task {task_id} successfully resent to "
                    f"{event['new_peer']}"
                )

            except (ConnectionError, OSError) as error:
                record["status"] = "recovery_failed"
                print(f"Task resend failed: {error}")

    async def heartbeat_loop(self):
        while self.started:
            connected_peers = list(
                self.peer_network.connections.keys()
            )

            for peer_id in connected_peers:
                if peer_id not in self.recovery.router.peers:
                    self.recovery.register_peer(peer_id, 0)

            await self.peer_network.broadcast(
                "PING",
                {"cpu_usage": self.get_cpu_usage()}
            )

            await asyncio.sleep(0.1)

            failed_peers = self.recovery.check_failures()

            for peer_id in failed_peers:
                print(f"Peer failure detected: {peer_id}")

            await self.resend_recovered_tasks()

            await asyncio.sleep(2)

    async def start_async(self, bootstrap_peer=None):
        if self.started:
            return

        self.node.start()

        try:
            await self.kademlia.start()
            self.node.port = self.peer_network.port

            if bootstrap_peer is not None:
                await self.bootstrap.join_network_async(
                    bootstrap_peer
                )
            else:
                await self.bootstrap.join_network_async()

            self.started = True
            self.gossip.start_background()

            self.heartbeat_task = asyncio.create_task(
                self.heartbeat_loop()
            )

            print("\nMeshWeaver Node Started")
            print(self.node.get_node_info())
            print("Kademlia Node ID:", self.kademlia_node_id)
            print("Listening Port:", self.peer_network.port)
            print("Task Handler: Registered")
            print("Heartbeat Monitoring: Enabled")
            print("Automatic Recovery: Enabled")
            print(
                "TLS/SSL:",
                "Enabled" if self.tls_enabled else "Disabled"
            )

        except Exception:
            self.started = False
            await self.gossip.stop()
            await self.peer_network.close()
            self.node.stop()
            raise

    async def stop_async(self):
        self.started = False

        if self.heartbeat_task:
            self.heartbeat_task.cancel()

            await asyncio.gather(
                self.heartbeat_task,
                return_exceptions=True
            )

            self.heartbeat_task = None

        await self.gossip.stop()

        if self.peer_network.server is not None:
            await self.peer_network.close()

        self.node.stop()

    def start(self):
        self.node.start()
        self.bootstrap.join_network()

    def stop(self):
        self.node.stop()

    def prepare_ping(self):
        return create_message(
            "PING",
            {
                "node_id": self.node.node_id,
                "host": self.node.host,
                "port": self.node.port
            }
        )

    def process_response(self, response):
        decoded = decode_message(response)
        return self.message_handler.handle_message(decoded)

    def get_known_peers(self):
        return self.kademlia.routing_table.find_closest_peers(
            self.kademlia_node_id,
            count=20
        )

    async def send_signed_task(
        self,
        peer_id,
        task_id,
        function,
        args,
        kwargs,
        signer
    ):
        """Send a signed task to a specified connected peer."""

        if peer_id not in self.peer_network.connections:
            raise ConnectionError(
                f"Peer {peer_id} is not connected"
            )

        envelope = create_signed_task(
            task_id,
            function,
            args,
            kwargs,
            signer
        )

        if peer_id not in self.recovery.router.peers:
            self.recovery.register_peer(peer_id, 0)

        task = self.recovery.submit_task(
            task_id,
            peer_id
        )

        self.pending_tasks[task_id] = {
            "peer_id": peer_id,
            "envelope": envelope,
            "status": "pending"
        }

        try:
            return await self.peer_network.send(
                peer_id,
                "TASK",
                {"envelope": envelope}
            )

        except Exception:
            task["status"] = "failed"
            self.pending_tasks[task_id]["status"] = "failed"
            raise

    async def send_signed_task_auto(
        self,
        task_id,
        function,
        args,
        kwargs,
        signer
    ):
        """Automatically route a signed task to the lowest-CPU peer."""

        connected_peers = set(
            self.peer_network.connections.keys()
        )

        available_peers = [
            peer_id
            for peer_id in self.recovery.router.get_available_peers()
            if peer_id in connected_peers
        ]

        if not available_peers:
            raise RuntimeError(
                "No connected available peers found"
            )

        peer_id = min(
            available_peers,
            key=self.recovery.router.get_peer_load
        )

        print(
            f"Task {task_id} routed to lowest CPU peer: {peer_id}"
        )

        return await self.send_signed_task(
            peer_id,
            task_id,
            function,
            args,
            kwargs,
            signer
        )


async def run_node(
    host="127.0.0.1",
    port=5000,
    bootstrap_peer=None
):
    integration = MeshIntegration(
        host,
        port,
        tls_enabled=True
    )

    try:
        await integration.start_async(bootstrap_peer)

        print("\nKnown Kademlia Peers:")
        print(integration.get_known_peers())

        await asyncio.Event().wait()

    finally:
        await integration.stop_async()


if __name__ == "__main__":
    try:
        asyncio.run(run_node())
    except KeyboardInterrupt:
        print("\nMeshWeaver stopped.")
