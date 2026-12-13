from cryptography.exceptions import InvalidSignature


def sign_message(message, private_key):
    """Create a digital signature for a message."""
    message_bytes = message.encode("utf-8")
    signature = private_key.sign(message_bytes)
    return signature


def verify_signature(message, signature, public_key):
    """Check whether a message's signature is valid."""
    message_bytes = message.encode("utf-8")

    try:
        public_key.verify(signature, message_bytes)
        return True
    except InvalidSignature:
        return False