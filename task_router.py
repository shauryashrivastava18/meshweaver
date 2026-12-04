
class TaskRouter:
    """
    Selects the available peer with the lowest CPU utilization.
    Uses CPU information received through Gossip.
    """

    def __init__(self):
        self.peers = {}

    def update_from_gossip(self, peer_resources):
        """Update routing information using Gossip peer data."""

        if not isinstance(peer_resources, dict):
            raise ValueError("Gossip data must be a dictionary")

        self.peers.clear()

        for peer_id, resource_info in peer_resources.items():
            if not isinstance(peer_id, str) or not peer_id:
                continue

            if not isinstance(resource_info, dict):
                continue

            cpu_usage = resource_info.get("cpu_percent")

            try:
                cpu_usage = float(cpu_usage)
            except (TypeError, ValueError):
                continue

            if not 0 <= cpu_usage <= 100:
                continue

            self.peers[peer_id] = {
                "cpu_usage": cpu_usage,
                "available": True
            }

    def update_from_gossip_protocol(self, gossip_protocol):
        """
        Read peer resource information directly
        from the GossipProtocol object.
        """

        if not hasattr(gossip_protocol, "peer_resources"):
            raise ValueError("Invalid GossipProtocol object")

        self.update_from_gossip(
            gossip_protocol.peer_resources
        )

    def update_peer(self, peer_id, cpu_usage, available=True):
        """Manually update an individual peer's information."""

        if not isinstance(peer_id, str) or not peer_id:
            raise ValueError("Invalid peer ID")

        try:
            cpu_usage = float(cpu_usage)
        except (TypeError, ValueError):
            raise ValueError("Invalid CPU usage")

        if not 0 <= cpu_usage <= 100:
            raise ValueError("CPU usage must be between 0 and 100")

        self.peers[peer_id] = {
            "cpu_usage": cpu_usage,
            "available": bool(available)
        }

    def remove_peer(self, peer_id):
        """Remove a peer from the routing list."""

        self.peers.pop(peer_id, None)

    def select_peer(self):
        """
        Select the available peer with the lowest CPU load.
        Equal CPU loads are resolved alphabetically by peer ID.
        """

        available_peers = {
            peer_id: details
            for peer_id, details in self.peers.items()
            if details["available"]
        }

        if not available_peers:
            raise RuntimeError(
                "No available peers with CPU information"
            )

        return min(
            available_peers,
            key=lambda peer_id: (
                available_peers[peer_id]["cpu_usage"],
                peer_id
            )
        )

    def get_peer_load(self, peer_id):
        """Return the CPU utilization of a particular peer."""

        if peer_id not in self.peers:
            raise KeyError(f"Peer {peer_id} not found")

        return self.peers[peer_id]["cpu_usage"]
