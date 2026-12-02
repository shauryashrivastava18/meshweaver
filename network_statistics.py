
class NetworkStatistics:
    """Track basic statistics of a peer-to-peer network."""

    def __init__(self):
        self.total_messages_sent = 0
        self.total_messages_received = 0
        self.active_peers = set()

    def register_peer(self, peer_id):
        self.active_peers.add(peer_id)

    def remove_peer(self, peer_id):
        self.active_peers.discard(peer_id)

    def record_message_sent(self):
        self.total_messages_sent += 1

    def record_message_received(self):
        self.total_messages_received += 1

    def get_statistics(self):
        return {
            "active_peers": len(self.active_peers),
            "messages_sent": self.total_messages_sent,
            "messages_received": self.total_messages_received
        }
