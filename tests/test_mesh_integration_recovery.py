
import asyncio

from integration import MeshIntegration
from peer_network import PeerNetwork
from recovery_manager import RecoveryManager
from digital_signature import DigitalSignature
from secure_task import create_signed_task


def multiply(a, b):
    return a * b


def test_mesh_integration_automatic_recovery():

    async def run():
        private_key, public_key = (
            DigitalSignature.generate_key_pair()
        )

        signer = DigitalSignature(
            private_key=private_key,
            public_key=public_key
        )

        coordinator = MeshIntegration(port=0)

        worker_a = PeerNetwork(
            "worker-A",
            port=0
        )

        worker_b = MeshIntegration(
            port=0,
            trusted_public_keys={
                coordinator.peer_network.peer_id: public_key
            }
        )

        coordinator.recovery = RecoveryManager(
            heartbeat_timeout=0.2,
            max_retries=2
        )

        try:
            await coordinator.peer_network.start()
            await worker_a.start()
            await worker_b.peer_network.start()

            await coordinator.peer_network.connect(
                "worker-A",
                "127.0.0.1",
                worker_a.port
            )

            await coordinator.peer_network.connect(
                worker_b.peer_network.peer_id,
                "127.0.0.1",
                worker_b.peer_network.port
            )

            coordinator.recovery.register_peer(
                "worker-A", 20
            )

            coordinator.recovery.register_peer(
                worker_b.peer_network.peer_id, 40
            )

            task_id = "integration-recovery-001"

            envelope = create_signed_task(
                task_id,
                multiply,
                (10, 20),
                {},
                signer
            )

            task = coordinator.recovery.submit_task(
                task_id,
                "worker-A"
            )

            coordinator.pending_tasks[task_id] = {
                "peer_id": "worker-A",
                "envelope": envelope,
                "status": "pending"
            }

            print("Simulating Worker A failure...")

            await coordinator.peer_network.disconnect(
                "worker-A"
            )

            coordinator.started = True

            heartbeat_task = asyncio.create_task(
                coordinator.heartbeat_loop()
            )

            try:
                for _ in range(80):
                    if task_id in coordinator.task_results:
                        break

                    await asyncio.sleep(0.1)

                assert task_id in coordinator.task_results

                result = coordinator.task_results[task_id]

                assert result["status"] == "success"
                assert result["result"] == 200

                assert task["peer_id"] == (
                    worker_b.peer_network.peer_id
                )

                # Successful execution must finish as completed.
                assert task["status"] == "completed"

                assert (
                    coordinator.pending_tasks[task_id]["status"]
                    == "success"
                )

                assert (
                    worker_b.task_handler.task_states[task_id]
                    == "completed"
                )

                print("Automatic MeshIntegration recovery passed.")

            finally:
                coordinator.started = False
                heartbeat_task.cancel()

                await asyncio.gather(
                    heartbeat_task,
                    return_exceptions=True
                )

        finally:
            coordinator.started = False

            await asyncio.gather(
                coordinator.peer_network.close(),
                worker_a.close(),
                worker_b.peer_network.close(),
                return_exceptions=True
            )

    asyncio.run(
        asyncio.wait_for(run(), timeout=15)
    )
