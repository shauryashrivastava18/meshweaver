
import asyncio
import pytest

from peer_network import PeerNetwork
from digital_signature import DigitalSignature
from secure_task import create_signed_task
from task_handler import TaskHandler


def multiply(a, b):
    return a * b


def test_two_nodes_execute_signed_task():
    async def run():
        private_key, public_key = DigitalSignature.generate_key_pair()

        signer = DigitalSignature(
            private_key=private_key,
            public_key=public_key
        )

        node_a = PeerNetwork("node-A", port=0)
        node_b = PeerNetwork("node-B", port=0)

        handler_b = TaskHandler(
            node_b,
            trusted_public_keys={"node-A": public_key}
        )
        handler_b.register()

        result_received = asyncio.Event()
        received_result = {}

        async def handle_result(message):
            received_result.update(message["payload"])
            result_received.set()

        node_a.register_handler("TASK_RESULT", handle_result)

        try:
            await node_a.start()
            await node_b.start()

            await node_a.connect(
                "node-B",
                "127.0.0.1",
                node_b.port
            )

            envelope = create_signed_task(
                "task-001",
                multiply,
                (10, 20),
                {},
                signer
            )

            await node_a.send(
                "node-B",
                "TASK",
                {"envelope": envelope}
            )

            await asyncio.wait_for(
                result_received.wait(),
                timeout=5
            )

            assert received_result["task_id"] == "task-001"
            assert received_result["status"] == "success"
            assert received_result["result"] == 200
            assert handler_b.task_states["task-001"] == "completed"

        finally:
            await node_a.close()
            await node_b.close()

    asyncio.run(run())
