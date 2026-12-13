
import asyncio

from peer_network import PeerNetwork
from gossip import GossipProtocol


def test_gossip_shares_cpu_and_ram():

    async def run():
        network_a = PeerNetwork("gossip-A", port=0)
        network_b = PeerNetwork("gossip-B", port=0)

        gossip_a = GossipProtocol(
            node_id="gossip-A",
            update_interval=5
        )

        gossip_b = GossipProtocol(
            node_id="gossip-B",
            update_interval=5
        )

        gossip_a.attach_network(network_a)
        gossip_b.attach_network(network_b)

        try:
            await network_a.start()
            await network_b.start()

            await network_a.connect(
                "gossip-B",
                "127.0.0.1",
                network_b.port
            )

            await gossip_a.broadcast_update()

            await asyncio.sleep(0.3)

            assert "gossip-A" in gossip_b.peer_resources

            resource = gossip_b.peer_resources["gossip-A"]

            assert "cpu_percent" in resource
            assert "ram_percent" in resource
            assert "ram_used_mb" in resource
            assert "ram_total_mb" in resource

            print("CPU and RAM gossip propagation passed.")

        finally:
            await asyncio.gather(
                network_a.close(),
                network_b.close(),
                return_exceptions=True
            )

    asyncio.run(run())
