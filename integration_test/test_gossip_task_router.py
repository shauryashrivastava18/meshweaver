
import asyncio
import sys
from pathlib import Path

# Make the project and integration test files accessible
ROOT = Path(__file__).resolve().parents[1]
TEST_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(TEST_DIR))

from gossip import GossipProtocol
from peer_network import PeerNetwork
from task_router import TaskRouter


async def run_integration_test():

    # Create three network nodes
    network_a = PeerNetwork("node-A", port=0)
    network_b = PeerNetwork("node-B", port=0)
    network_c = PeerNetwork("node-C", port=0)

    # Create Gossip protocols
    gossip_a = GossipProtocol("node-A")
    gossip_b = GossipProtocol("node-B")
    gossip_c = GossipProtocol("node-C")

    # Attach Gossip to each network
    gossip_a.attach_network(network_a)
    gossip_b.attach_network(network_b)
    gossip_c.attach_network(network_c)

    try:
        # Start all three networks
        await network_a.start()
        await network_b.start()
        await network_c.start()

        # Connect nodes A and C to node B
        await network_a.connect(
            "node-B", "127.0.0.1", network_b.port
        )

        await network_c.connect(
            "node-B", "127.0.0.1", network_b.port
        )

        # Prepare CPU information for node A
        resource_a = {
            "cpu_percent": 45.0,
            "ram_percent": 40.0,
            "ram_used_mb": 4000,
            "ram_total_mb": 8000
        }

        # Prepare CPU information for node C
        resource_c = {
            "cpu_percent": 12.5,
            "ram_percent": 30.0,
            "ram_used_mb": 3000,
            "ram_total_mb": 10000
        }

        # Send actual Gossip messages over the network
        await network_a.send(
            "node-B",
            "GOSSIP",
            gossip_a.create_gossip_message(resource_a)
        )

        await network_c.send(
            "node-B",
            "GOSSIP",
            gossip_c.create_gossip_message(resource_c)
        )

        # Wait until node B receives both messages
        for _ in range(50):
            if (
                "node-A" in gossip_b.peer_resources
                and "node-C" in gossip_b.peer_resources
            ):
                break

            await asyncio.sleep(0.1)

        # Verify that both peers were received
        assert "node-A" in gossip_b.peer_resources
        assert "node-C" in gossip_b.peer_resources

        # Pass received Gossip data to TaskRouter
        router = TaskRouter()
        router.update_from_gossip_protocol(gossip_b)

        # Select the peer with the lowest CPU usage
        selected_peer = router.select_peer()

        assert selected_peer == "node-C"
        assert router.get_peer_load("node-C") == 12.5

        print("\nIntegration test passed!")
        print("Node A CPU: 45.0%")
        print("Node C CPU: 12.5%")
        print("Selected peer:", selected_peer)

    finally:
        await network_a.close()
        await network_b.close()
        await network_c.close()


def test_gossip_to_cpu_task_router():
    asyncio.run(run_integration_test())
