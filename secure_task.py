
import base64
import json

from digital_signature import DigitalSignature
from serializer import serialize_task, deserialize_task


def _signed_data(task_id, payload):
    task_id_bytes = task_id.encode("utf-8")
    return (
        len(task_id_bytes).to_bytes(4, "big")
        + task_id_bytes
        + payload
    )


def create_signed_task(task_id, func, args, kwargs, signer):
    if not isinstance(task_id, str) or not task_id.strip():
        raise ValueError("Invalid task ID")

    payload = serialize_task(func, args, kwargs)

    signature = signer.sign(
        _signed_data(task_id, payload)
    )

    envelope = {
        "task_id": task_id,
        "payload": base64.b64encode(payload).decode("ascii"),
        "signature": signature
    }

    return json.dumps(envelope).encode("utf-8")


def verify_and_deserialize_task(envelope_bytes, public_key):
    try:
        envelope = json.loads(envelope_bytes.decode("utf-8"))

        if not isinstance(envelope, dict):
            raise ValueError("Invalid task envelope")

        task_id = envelope["task_id"]
        payload = base64.b64decode(
            envelope["payload"],
            validate=True
        )
        signature = envelope["signature"]

        verifier = DigitalSignature(public_key=public_key)

        if not verifier.verify(
            _signed_data(task_id, payload),
            signature
        ):
            raise ValueError("Signature verification failed")

        # Deserialize only after successful verification.
        function, args, kwargs = deserialize_task(payload)

        if not callable(function):
            raise ValueError("Invalid task function")

        if not isinstance(args, (tuple, list)):
            raise ValueError("Invalid task arguments")

        if not isinstance(kwargs, dict):
            raise ValueError("Invalid keyword arguments")

        return {
            "task_id": task_id,
            "function": function,
            "args": args,
            "kwargs": kwargs
        }

    except (KeyError, TypeError, ValueError, UnicodeError) as error:
        raise ValueError(f"Rejected task: {error}") from error
