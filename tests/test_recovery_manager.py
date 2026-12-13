
import time

from recovery_manager import RecoveryManager


def test_failed_node_task_is_rerouted():
    manager = RecoveryManager(
        heartbeat_timeout=0.1,
        max_retries=2
    )

    manager.register_peer("node-A", 20)
    manager.register_peer("node-B", 40)

    task = manager.submit_task("task-001", "node-A")

    # Simulate node-A failure while keeping node-B alive.
    time.sleep(0.15)
    manager.receive_heartbeat("node-B", 40)

    failed = manager.check_failures()

    assert "node-A" in failed
    assert task["status"] == "pending"
    assert task["peer_id"] == "node-B"
    assert task["attempts"] == 1


def test_healthy_node_remains_available():
    manager = RecoveryManager(heartbeat_timeout=5)

    manager.register_peer("node-A", 20)
    manager.receive_heartbeat("node-A")

    assert manager.check_failures() == []
    assert manager.heartbeat.is_peer_alive("node-A")
