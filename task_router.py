
class TaskRouter:
    """Route tasks to the available peer with the lowest CPU load."""

    def __init__(self):
        self.peers = {}

    def update_peer(self, peer_id, cpu_usage, available=True):
        cpu_usage = float(cpu_usage)

        if not 0 <= cpu_usage <= 100:
            raise ValueError("CPU usage must be between 0 and 100")

        self.peers[peer_id] = {
            "cpu_usage": cpu_usage,
            "available": bool(available)
        }

    def remove_peer(self, peer_id):
        self.peers.pop(peer_id, None)

    def mark_unavailable(self, peer_id):
        if peer_id in self.peers:
            self.peers[peer_id]["available"] = False

    def select_peer(self):
        available = {
            peer_id: details
            for peer_id, details in self.peers.items()
            if details["available"]
        }

        if not available:
            raise RuntimeError("No available peers found")

        return min(
            available,
            key=lambda peer: available[peer]["cpu_usage"]
        )

    def get_peer_load(self, peer_id):
        if peer_id not in self.peers:
            raise KeyError(f"Unknown peer: {peer_id}")

        return self.peers[peer_id]["cpu_usage"]

    def get_available_peers(self):
        return [
            peer_id
            for peer_id, details in self.peers.items()
            if details["available"]
        ]
