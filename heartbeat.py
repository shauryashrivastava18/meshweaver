
import time


class HeartbeatMonitor:
    """Detect unavailable peers using heartbeat timeouts."""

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
        now = time.monotonic()
        newly_offline = []

        for peer_id, last_seen in list(self.last_heartbeat.items()):
            if now - last_seen > self.timeout:
                if peer_id not in self.offline_peers:
                    newly_offline.append(peer_id)

                self.offline_peers.add(peer_id)

        return newly_offline

    def is_peer_alive(self, peer_id):
        return (
            peer_id in self.last_heartbeat
            and peer_id not in self.offline_peers
            and time.monotonic() - self.last_heartbeat[peer_id]
            <= self.timeout
        )

    def remove_peer(self, peer_id):
        self.last_heartbeat.pop(peer_id, None)
        self.offline_peers.discard(peer_id)
