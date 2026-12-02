
import time


class PeerRegistry:
    def __init__(self, timeout=10):
        self.timeout = timeout
        self.peers = {}

    def register_peer(self, peer_id):
        self.peers[peer_id] = {
            "last_seen": None,
            "status": "OFFLINE"
        }

    def update_heartbeat(self, peer_id):
        if peer_id not in self.peers:
            self.register_peer(peer_id)

        self.peers[peer_id]["last_seen"] = time.time()
        self.peers[peer_id]["status"] = "ONLINE"

    def check_timeouts(self):
        current_time = time.time()

        for peer_id, info in self.peers.items():
            last_seen = info["last_seen"]

            if last_seen is not None:
                if current_time - last_seen > self.timeout:
                    info["status"] = "OFFLINE"

    def get_status(self, peer_id):
        if peer_id in self.peers:
            return self.peers[peer_id]["status"]

        return "UNKNOWN"

    def show_peers(self):
        for peer_id, info in self.peers.items():
            print(
                f"{peer_id}: {info['status']}",
                flush=True
            )
