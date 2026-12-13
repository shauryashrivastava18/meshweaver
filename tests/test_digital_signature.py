
from digital_signature import DigitalSignature


def test_valid_signature():
    private_key, public_key = DigitalSignature.generate_key_pair()

    signer = DigitalSignature(private_key, public_key)
    data = b"MeshWeaver secure task"

    signature = signer.sign(data)

    assert signer.verify(data, signature) is True


def test_modified_data_rejected():
    private_key, public_key = DigitalSignature.generate_key_pair()

    signer = DigitalSignature(private_key, public_key)

    signature = signer.sign(b"original task")

    assert signer.verify(b"modified task", signature) is False


def test_invalid_signature_rejected():
    private_key, public_key = DigitalSignature.generate_key_pair()

    signer = DigitalSignature(private_key, public_key)

    assert signer.verify(b"task", "invalid-signature") is False
