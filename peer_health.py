
class PeerHealth:
    """Track health and availability of network peers."""

    def __init__(self):
        self.peer_status = {}

    def register_peer(self, peer_id):
        self.peer_status[peer_id] = {
            "status": "healthy",
            "failure_count": 0
        }

    def mark_healthy(self, peer_id):
        if peer_id not in self.peer_status:
            self.register_peer(peer_id)
        else:
            self.peer_status[peer_id]["status"] = "healthy"

    def mark_unhealthy(self, peer_id):
        if peer_id not in self.peer_status:
            self.register_peer(peer_id)

        self.peer_status[peer_id]["failure_count"] += 1
        self.peer_status[peer_id]["status"] = "unhealthy"

    def get_status(self, peer_id):
        if peer_id not in self.peer_status:
            return "unknown"
        return self.peer_status[peer_id]["status"]

    def remove_peer(self, peer_id):
        self.peer_status.pop(peer_id, None)
