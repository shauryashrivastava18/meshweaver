import base64
from crypto_signer import sign_message, verify_signature


def create_signed_message(message, private_key):
    """Create a message with its digital signature."""
    signature = sign_message(message, private_key)

    return {
        "message": message,
        "signature": base64.b64encode(signature).decode("utf-8")
    }


def check_signed_message(signed_message, public_key):
    """Verify a received message before accepting it."""
    try:
        message = signed_message["message"]
        signature_text = signed_message["signature"]

        signature = base64.b64decode(signature_text, validate=True)

        return verify_signature(message, signature, public_key)

    except (KeyError, TypeError, ValueError):
        return False