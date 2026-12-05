
from task_router import TaskRouter


def test_router_with_many_peers():
    router = TaskRouter()

    for i in range(100):
        router.update_peer(f"Node_{i}", (i * 7) % 101)

    selected_peer = router.select_peer()

    assert selected_peer in router.peers
    assert router.get_peer_load(selected_peer) == min(
        router.get_peer_load(peer) for peer in router.peers
    )


def test_router_ignores_unavailable_peers():
    router = TaskRouter()

    router.update_peer("Node_A", 5, available=False)
    router.update_peer("Node_B", 40, available=True)
    router.update_peer("Node_C", 20, available=True)

    assert router.select_peer() == "Node_C"


def test_router_selects_peer_with_zero_cpu():
    router = TaskRouter()

    router.update_peer("Node_A", 50)
    router.update_peer("Node_B", 0)
    router.update_peer("Node_C", 30)

    assert router.select_peer() == "Node_B"
