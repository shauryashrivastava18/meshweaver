
import asyncio

from digital_signature import DigitalSignature
from peer_network import PeerNetwork
from task_handler import TaskHandler
from secure_task import create_signed_task


def multiply(a, b):
    return a * b


def test_wrong_signature_is_rejected():
    async def run():
        sender_private, sender_public = (
            DigitalSignature.generate_key_pair()
        )
        _, wrong_public = DigitalSignature.generate_key_pair()

        signer = DigitalSignature(sender_private, sender_public)

        node_a = PeerNetwork("node-A", port=0)
        node_b = PeerNetwork("node-B", port=0)

        handler = TaskHandler(
            node_b,
            {"node-A": wrong_public}
        )
        handler.register()

        try:
            await node_a.start()
            await node_b.start()

            await node_a.connect(
                "node-B",
                "127.0.0.1",
                node_b.port
            )

            envelope = create_signed_task(
                "invalid-task",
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

            await asyncio.sleep(0.5)

            assert "invalid-task" not in handler.task_states

            assert "last_failed_task" in handler.task_states

            assert "signature verification failed" in (
                handler.task_states["last_failed_task"].lower()
            )

        finally:
            await node_a.close()
            await node_b.close()

    asyncio.run(run())
