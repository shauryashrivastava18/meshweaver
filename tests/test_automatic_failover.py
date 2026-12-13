
import asyncio

from peer_network import PeerNetwork
from digital_signature import DigitalSignature
from secure_task import create_signed_task
from task_handler import TaskHandler
from recovery_manager import RecoveryManager


def multiply(a, b):
    return a * b


def test_automatic_task_failover_to_another_worker():

    async def run():
        private_key, public_key = (
            DigitalSignature.generate_key_pair()
        )

        signer = DigitalSignature(
            private_key=private_key,
            public_key=public_key
        )

        coordinator = PeerNetwork("coordinator", port=0)
        worker_a = PeerNetwork("worker-A", port=0)
        worker_b = PeerNetwork("worker-B", port=0)

        recovery = RecoveryManager(
            heartbeat_timeout=0.1,
            max_retries=2
        )

        handler_b = TaskHandler(
            worker_b,
            trusted_public_keys={
                "coordinator": public_key
            }
        )
        handler_b.register()

        result_event = asyncio.Event()
        received_result = {}

        async def handle_result(message):
            received_result.update(message["payload"])
            result_event.set()

        coordinator.register_handler(
            "TASK_RESULT",
            handle_result
        )

        try:
            print("Starting three nodes...")

            await coordinator.start()
            await worker_a.start()
            await worker_b.start()

            print("Connecting workers...")

            await coordinator.connect(
                "worker-A",
                "127.0.0.1",
                worker_a.port
            )

            await coordinator.connect(
                "worker-B",
                "127.0.0.1",
                worker_b.port
            )

            recovery.register_peer("worker-A", 20)
            recovery.register_peer("worker-B", 40)

            envelope = create_signed_task(
                "failover-task-001",
                multiply,
                (10, 20),
                {},
                signer
            )

            task = recovery.submit_task(
                "failover-task-001",
                "worker-A"
            )

            print("Simulating Worker A failure...")

            # Disconnect coordinator from Worker A.
            await coordinator.disconnect("worker-A")

            await asyncio.sleep(0.15)

            # Keep Worker B alive.
            recovery.receive_heartbeat("worker-B", 40)

            failed = recovery.check_failures()

            assert "worker-A" in failed

            print("Worker A failure detected.")
            print("Rerouting task to Worker B...")

            assert task["peer_id"] == "worker-B"
            assert task["status"] == "pending"

            await coordinator.send(
                "worker-B",
                "TASK",
                {"envelope": envelope}
            )

            print("Task sent to Worker B.")

            await asyncio.wait_for(
                result_event.wait(),
                timeout=5
            )

            assert received_result["task_id"] == (
                "failover-task-001"
            )
            assert received_result["status"] == "success"
            assert received_result["result"] == 200

            assert (
                handler_b.task_states["failover-task-001"]
                == "completed"
            )

            print("Automatic failover test successful.")

        finally:
            # Prevent network cleanup from hanging indefinitely.
            cleanup = asyncio.gather(
                coordinator.close(),
                worker_a.close(),
                worker_b.close(),
                return_exceptions=True
            )

            try:
                await asyncio.wait_for(cleanup, timeout=5)
            except asyncio.TimeoutError:
                print("Network cleanup timed out.")

    asyncio.run(
        asyncio.wait_for(run(), timeout=20)
    )
