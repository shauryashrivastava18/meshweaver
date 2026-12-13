
import pytest

from digital_signature import DigitalSignature
from secure_task import (
    create_signed_task,
    verify_and_deserialize_task
)


def multiply(a, b):
    return a * b


def test_signed_task_verification():
    private_key, public_key = DigitalSignature.generate_key_pair()
    signer = DigitalSignature(private_key, public_key)

    envelope = create_signed_task(
        "task-001",
        multiply,
        (10, 20),
        {},
        signer
    )

    task = verify_and_deserialize_task(envelope, public_key)

    assert task["task_id"] == "task-001"
    assert task["function"](*task["args"]) == 200


def test_tampered_task_rejected():
    private_key, public_key = DigitalSignature.generate_key_pair()
    signer = DigitalSignature(private_key, public_key)

    envelope = create_signed_task(
        "task-002",
        multiply,
        (10, 20),
        {},
        signer
    )

    tampered = envelope.replace(b"task-002", b"task-999")

    with pytest.raises(ValueError):
        verify_and_deserialize_task(tampered, public_key)


def test_invalid_signature_rejected():
    private_key, public_key = DigitalSignature.generate_key_pair()
    signer = DigitalSignature(private_key, public_key)

    envelope = create_signed_task(
        "task-003",
        multiply,
        (2, 5),
        {},
        signer
    )

    _, wrong_public_key = DigitalSignature.generate_key_pair()

    with pytest.raises(ValueError):
        verify_and_deserialize_task(envelope, wrong_public_key)
