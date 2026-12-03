
from datetime import datetime


class MessageLogger:
    """Log messages exchanged between network peers."""

    def __init__(self):
        self.logs = []

    def log_message(self, sender, receiver, message_type):
        entry = {
            "sender": sender,
            "receiver": receiver,
            "message_type": message_type,
            "timestamp": datetime.now().isoformat()
        }

        self.logs.append(entry)
        return entry

    def get_logs(self):
        return self.logs

    def clear_logs(self):
        self.logs.clear()

    def get_total_messages(self):
        return len(self.logs)
