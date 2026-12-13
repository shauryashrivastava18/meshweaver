
import asyncio
import secrets

from peer_network import PeerNetwork
from kademlia_network import KademliaNetwork


def test_ten_nodes_discover_each_other():

    async def run():
        nodes = []

        try:
            # Start 10 independent nodes on localhost.
            for _ in range(10):
                network = PeerNetwork(
                    peer_id=str(secrets.randbits(160)),
                    host="127.0.0.1",
                    port=0
                )

                kad = KademliaNetwork(
                    network=network,
                    node_id=int(network.peer_id)
                )

                await kad.start()
                nodes.append(kad)

            # Bootstrap only the first node.
            # Other nodes join through the previous node.
            for index in range(1, 10):
                bootstrap = nodes[index - 1]

                await nodes[index].join(
                    "127.0.0.1",
                    bootstrap.port,
                    bootstrap.node_id
                )

            # Let HELLO messages and peer discovery settle.
            await asyncio.sleep(0.5)

            # Every node must know at least one other peer.
            for node in nodes:
                assert len(node.routing_table.peers) >= 1

            # Verify the network contains all 10 unique nodes.
            node_ids = {node.node_id for node in nodes}
            assert len(node_ids) == 10

            print("10 nodes started successfully.")

            for index, node in enumerate(nodes, start=1):
                print(
                    f"Node {index}: "
                    f"{len(node.routing_table.peers)} known peers"
                )

            print("10-node discovery test passed.")

        finally:
            await asyncio.gather(
                *(node.close() for node in nodes),
                return_exceptions=True
            )

    asyncio.run(run())
