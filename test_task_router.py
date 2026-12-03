
import pytest
from types import SimpleNamespace

from task_router import TaskRouter


def test_lowest_cpu_peer_selection():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_A": {"cpu_percent": 80},
        "Node_B": {"cpu_percent": 20},
        "Node_C": {"cpu_percent": 50}
    })

    assert router.select_peer() == "Node_B"


def test_equal_cpu_tie_breaking():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_C": {"cpu_percent": 30},
        "Node_A": {"cpu_percent": 30},
        "Node_B": {"cpu_percent": 30}
    })

    assert router.select_peer() == "Node_A"


def test_missing_cpu_information():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_A": {"ram_percent": 50},
        "Node_B": {"cpu_percent": 25}
    })

    assert router.select_peer() == "Node_B"


def test_invalid_cpu_information():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_A": {"cpu_percent": 150},
        "Node_B": {"cpu_percent": -10},
        "Node_C": {"cpu_percent": 40}
    })

    assert router.select_peer() == "Node_C"


def test_no_available_cpu_information():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_A": {"ram_percent": 50}
    })

    with pytest.raises(RuntimeError):
        router.select_peer()


def test_unavailable_peer():
    router = TaskRouter()

    router.update_peer("Node_A", 10, available=False)
    router.update_peer("Node_B", 40)

    assert router.select_peer() == "Node_B"


# Day 15 integration tests

def test_gossip_protocol_integration():
    router = TaskRouter()

    fake_gossip = SimpleNamespace(
        peer_resources={
            "Node_A": {"cpu_percent": 75},
            "Node_B": {"cpu_percent": 20},
            "Node_C": {"cpu_percent": 45}
        }
    )

    router.update_from_gossip_protocol(fake_gossip)

    assert router.select_peer() == "Node_B"


def test_invalid_gossip_protocol():
    router = TaskRouter()

    fake_gossip = SimpleNamespace()

    with pytest.raises(ValueError):
        router.update_from_gossip_protocol(fake_gossip)

def test_cpu_boundary_values():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_A": {"cpu_percent": 0},
        "Node_B": {"cpu_percent": 100}
    })

    assert router.get_peer_load("Node_A") == 0
    assert router.get_peer_load("Node_B") == 100
    assert router.select_peer() == "Node_A"


def test_update_peer_cpu_usage():
    router = TaskRouter()

    router.update_peer("Node_A", 60)
    router.update_peer("Node_B", 40)

    # Update Node_A with lower CPU usage
    router.update_peer("Node_A", 10)

    assert router.select_peer() == "Node_A"


def test_remove_peer():
    router = TaskRouter()

    router.update_peer("Node_A", 10)
    router.update_peer("Node_B", 30)

    router.remove_peer("Node_A")

    assert router.select_peer() == "Node_B"


def test_gossip_update_removes_old_peer_information():
    router = TaskRouter()

    router.update_from_gossip({
        "Node_A": {"cpu_percent": 10},
        "Node_B": {"cpu_percent": 30}
    })

    # New Gossip update contains only Node_B
    router.update_from_gossip({
        "Node_B": {"cpu_percent": 20}
    })

    assert list(router.peers.keys()) == ["Node_B"]
    assert router.select_peer() == "Node_B"


def test_invalid_gossip_data():
    router = TaskRouter()

    with pytest.raises(ValueError):
        router.update_from_gossip("invalid data")
