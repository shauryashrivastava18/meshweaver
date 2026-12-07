
import pytest
from task_router import TaskRouter


def test_all_peers_unavailable():
    router = TaskRouter()

    router.update_peer("Node_A", 10, available=False)
    router.update_peer("Node_B", 20, available=False)

    with pytest.raises(RuntimeError):
        router.select_peer()


def test_peer_becomes_available_again():
    router = TaskRouter()

    router.update_peer("Node_A", 10, available=False)
    router.update_peer("Node_B", 30, available=True)

    router.update_peer("Node_A", 10, available=True)

    assert router.select_peer() == "Node_A"


def test_next_peer_selected_when_best_peer_becomes_unavailable():
    router = TaskRouter()

    router.update_peer("Node_A", 5, available=True)
    router.update_peer("Node_B", 15, available=True)

    router.update_peer("Node_A", 5, available=False)

    assert router.select_peer() == "Node_B"
