
import base64
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


class DigitalSignature:
    """RSA-based signing and verification for MeshWeaver tasks."""

    def __init__(self, private_key=None, public_key=None):
        self.private_key = private_key
        self.public_key = public_key

    @staticmethod
    def generate_key_pair(private_path=None, public_path=None):
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        public_key = private_key.public_key()

        if private_path:
            Path(private_path).write_bytes(
                private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                )
            )

        if public_path:
            Path(public_path).write_bytes(
                public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                )
            )

        return private_key, public_key

    @staticmethod
    def load_private_key(path):
        return serialization.load_pem_private_key(
            Path(path).read_bytes(),
            password=None
        )

    @staticmethod
    def load_public_key(path):
        return serialization.load_pem_public_key(
            Path(path).read_bytes()
        )

    def sign(self, data):
        if self.private_key is None:
            raise ValueError("Private key is required")

        if not isinstance(data, bytes):
            raise TypeError("Data must be bytes")

        signature = self.private_key.sign(
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return base64.b64encode(signature).decode("ascii")

    def verify(self, data, signature):
        if self.public_key is None:
            raise ValueError("Public key is required")

        try:
            raw_signature = base64.b64decode(
                signature,
                validate=True
            )

            self.public_key.verify(
                raw_signature,
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True

        except Exception:
            return False
