
import uuid
import json
import base64

from datetime import datetime, timezone


SUPPORTED_TYPES = {
    "HELLO",
    "PING",
    "PONG",
    "KAD",
    "GOSSIP",
    "TASK",
    "TASK_RESULT"
}


def _encode_value(value):
    """Convert supported values into safe JSON-compatible data."""

    if isinstance(value, bytes):
        return {
            "__meshweaver_bytes__": base64.b64encode(value).decode("ascii")
        }

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, list):
        return [_encode_value(item) for item in value]

    if isinstance(value, tuple):
        return [_encode_value(item) for item in value]

    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise TypeError("Message dictionary keys must be strings")

        return {
            key: _encode_value(item)
            for key, item in value.items()
        }

    raise TypeError(
        f"Unsupported network data type: {type(value).__name__}"
    )


def _decode_value(value):
    """Decode supported JSON values without executing Python objects."""

    if isinstance(value, list):
        return [_decode_value(item) for item in value]

    if isinstance(value, dict):
        if set(value) == {"__meshweaver_bytes__"}:
            encoded = value["__meshweaver_bytes__"]

            if not isinstance(encoded, str):
                raise ValueError("Invalid binary message")

            try:
                return base64.b64decode(encoded, validate=True)
            except Exception as error:
                raise ValueError("Invalid binary message") from error

        return {
            key: _decode_value(item)
            for key, item in value.items()
        }

    return value


class Message:
    """Safe JSON-based message format for peer communication."""

    def __init__(
        self,
        sender,
        receiver,
        message_type,
        payload
    ):
        if not isinstance(sender, str) or not sender:
            raise ValueError("Sender must be a non-empty string")

        if not isinstance(receiver, str) or not receiver:
            raise ValueError("Receiver must be a non-empty string")

        if message_type not in SUPPORTED_TYPES:
            raise ValueError("Unsupported message type")

        self.message_id = str(uuid.uuid4())
        self.sender = sender
        self.receiver = receiver
        self.message_type = message_type
        self.payload = payload

        self.timestamp = datetime.now(
            timezone.utc
        ).isoformat()

    def to_dict(self):
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "receiver": self.receiver,
            "message_type": self.message_type,
            "payload": self.payload,
            "timestamp": self.timestamp
        }

    def serialize(self):
        safe_data = _encode_value(self.to_dict())

        return json.dumps(
            safe_data,
            separators=(",", ":"),
            allow_nan=False
        ).encode("utf-8")

    @staticmethod
    def deserialize(data):
        if not isinstance(data, bytes):
            raise TypeError("Message data must be bytes")

        try:
            message_data = json.loads(data.decode("utf-8"))
        except (UnicodeError, ValueError) as error:
            raise ValueError("Invalid JSON message") from error

        if not isinstance(message_data, dict):
            raise ValueError("Invalid message format")

        required = {
            "message_id",
            "sender",
            "receiver",
            "message_type",
            "payload",
            "timestamp"
        }

        if set(message_data) != required:
            raise ValueError("Invalid message fields")

        if not all(
            isinstance(message_data[key], str) and message_data[key]
            for key in (
                "message_id",
                "sender",
                "receiver",
                "message_type",
                "timestamp"
            )
        ):
            raise ValueError("Invalid message metadata")

        if message_data["message_type"] not in SUPPORTED_TYPES:
            raise ValueError("Unsupported message type")

        message_data["payload"] = _decode_value(
            message_data["payload"]
        )

        return message_data
