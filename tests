
import unittest

from key_manager import generate_key_pair
from crypto_signer import sign_message, verify_signature
from signature_handler import (
    create_signed_message,
    check_signed_message
)
from message_handler import handle_message


class TestCrypto(unittest.TestCase):

    def setUp(self):
        self.private_key, self.public_key = generate_key_pair()
        self.message = "Hello MeshWeaver"

    def test_key_generation(self):
        self.assertIsNotNone(self.private_key)
        self.assertIsNotNone(self.public_key)

    def test_valid_signature(self):
        signature = sign_message(self.message, self.private_key)
        self.assertTrue(
            verify_signature(self.message, signature, self.public_key)
        )

    def test_modified_message(self):
        signature = sign_message(self.message, self.private_key)
        self.assertFalse(
            verify_signature("Modified message", signature, self.public_key)
        )

    def test_invalid_signature(self):
        self.assertFalse(
            verify_signature(self.message, b"invalid signature", self.public_key)
        )

    def test_signature_handler(self):
        signed_message = create_signed_message(
            self.message, self.private_key
        )
        self.assertTrue(
            check_signed_message(signed_message, self.public_key)
        )

    def test_tampered_signed_message(self):
        signed_message = create_signed_message(
            self.message, self.private_key
        )
        signed_message["message"] = "Changed message"

        self.assertFalse(
            check_signed_message(signed_message, self.public_key)
        )

    def test_message_handler_accepts_valid_message(self):
        signed_message = create_signed_message(
            self.message, self.private_key
        )
        accepted, result = handle_message(
            signed_message, self.public_key
        )

        self.assertTrue(accepted)
        self.assertEqual(result, self.message)

    def test_message_handler_rejects_tampered_message(self):
        signed_message = create_signed_message(
            self.message, self.private_key
        )
        signed_message["message"] = "Changed message"

        accepted, result = handle_message(
            signed_message, self.public_key
        )

        self.assertFalse(accepted)

    def test_message_handler_rejects_invalid_format(self):
        accepted, result = handle_message(
            "Invalid message", self.public_key
        )

        self.assertFalse(accepted)


if __name__ == "__main__":
    unittest.main()
