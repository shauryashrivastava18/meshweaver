
import asyncio

from peer_network import PeerNetwork
from digital_signature import DigitalSignature
from task_handler import TaskHandler


def multiply(a, b):
    return a * b


def test_ten_nodes_execute_signed_task():
    async def run():
        private_key, public_key = (
            DigitalSignature.generate_key_pair()
        )

        signer = DigitalSignature(
            private_key=private_key,
            public_key=public_key
        )

        nodes = [
            PeerNetwork(f"node-{i}", port=0)
            for i in range(10)
        ]

        handler = TaskHandler(
            nodes[9],
            trusted_public_keys={"node-0": public_key}
        )
        handler.register()

        result_received = asyncio.Event()
        received_result = {}

        async def handle_result(message):
            received_result.update(message["payload"])
            result_received.set()

        nodes[0].register_handler(
            "TASK_RESULT",
            handle_result
        )

        try:
            for node in nodes:
                await node.start()

            # Create a connected ring of 10 nodes.
            for i in range(9):
                await nodes[i].connect(
                    f"node-{i + 1}",
                    "127.0.0.1",
                    nodes[i + 1].port
                )

            await nodes[0].connect(
                "node-9",
                "127.0.0.1",
                nodes[9].port
            )

            # Send signed task from node 0 to node 9.
            from secure_task import create_signed_task

            envelope = create_signed_task(
                "ten-node-task",
                multiply,
                (20, 10),
                {},
                signer
            )

            await nodes[0].send(
                "node-9",
                "TASK",
                {"envelope": envelope}
            )

            await asyncio.wait_for(
                result_received.wait(),
                timeout=5
            )

            assert received_result["status"] == "success"
            assert received_result["result"] == 200
            assert len(nodes) == 10

            print("10-node signed task execution passed!")

        finally:
            await asyncio.gather(
                *(node.close() for node in nodes),
                return_exceptions=True
            )

    asyncio.run(run())
