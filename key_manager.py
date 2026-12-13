
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def generate_key_pair():
    # Generate private key
    private_key = Ed25519PrivateKey.generate()

    # Generate public key
    public_key = private_key.public_key()

    return private_key, public_key

