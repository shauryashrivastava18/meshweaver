
import pytest
from task_router import TaskRouter


def test_select_peer_with_lowest_cpu():
    router = TaskRouter()

    router.update_peer("peer1", 70)
    router.update_peer("peer2", 25)
    router.update_peer("peer3", 50)

    assert router.select_peer() == "peer2"


def test_ignore_unavailable_peers():
    router = TaskRouter()

    router.update_peer("peer1", 10, available=False)
    router.update_peer("peer2", 40, available=True)

    assert router.select_peer() == "peer2"


def test_no_available_peers():
    router = TaskRouter()

    with pytest.raises(RuntimeError):
        router.select_peer()


def test_remove_peer():
    router = TaskRouter()
    router.update_peer("peer1", 20)

    router.remove_peer("peer1")

    assert "peer1" not in router.peers
