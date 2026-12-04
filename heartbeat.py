
import time


class HeartbeatMonitor:
    """Monitor peer heartbeats and detect inactive nodes."""

    def __init__(self, timeout=10):
        self.timeout = timeout
        self.last_heartbeat = {}
        self.offline_peers = set()

    def register_peer(self, peer_id):
        self.last_heartbeat[peer_id] = time.monotonic()
        self.offline_peers.discard(peer_id)

    def receive_heartbeat(self, peer_id):
        self.last_heartbeat[peer_id] = time.monotonic()
        self.offline_peers.discard(peer_id)

    def check_timeouts(self):
        current_time = time.monotonic()
        newly_offline = []

        for peer_id, last_seen in self.last_heartbeat.items():
            if current_time - last_seen > self.timeout:
                if peer_id not in self.offline_peers:
                    newly_offline.append(peer_id)
                self.offline_peers.add(peer_id)

        return newly_offline

    def is_peer_alive(self, peer_id):
        return (
            peer_id in self.last_heartbeat
            and peer_id not in self.offline_peers
        )

    def remove_peer(self, peer_id):
        self.last_heartbeat.pop(peer_id, None)
        self.offline_peers.discard(peer_id)
