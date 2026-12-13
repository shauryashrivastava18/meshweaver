
from signature_handler import check_signed_message


def handle_message(signed_message, public_key):
    """
    Receive a signed message and verify its signature.
    Accept valid messages and reject invalid messages.
    """

    if not isinstance(signed_message, dict):
        return False, "Invalid message format"

    is_valid = check_signed_message(
        signed_message,
        public_key
    )

    if is_valid:
        return True, signed_message["message"]

    return False, "Message rejected: Invalid signature"


def receive_message(signed_message, public_key):
    """Process an incoming signed message."""
    accepted, result = handle_message(
        signed_message,
        public_key
    )

    if accepted:
        print("Message accepted:", result)
    else:
        print(result)

    return accepted


if __name__ == "__main__":
    from key_manager import generate_key_pair
    from signature_handler import create_signed_message

    private_key, public_key = generate_key_pair()

    # Create a signed message
    message = create_signed_message(
        "Hello MeshWeaver!",
        private_key
    )

    # Verify the message
    receive_message(message, public_key)

    # Test a modified message
    message["message"] = "Modified message"
    receive_message(message, public_key)
