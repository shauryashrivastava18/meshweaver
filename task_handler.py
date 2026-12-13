
import asyncio
import inspect

from secure_task import verify_and_deserialize_task


class TaskHandler:

    def __init__(self, peer_network, trusted_public_keys=None):
        self.peer_network = peer_network
        self.trusted_public_keys = trusted_public_keys or {}
        self.task_states = {}

    async def handle_task(self, message):
        sender = message.get("sender")
        payload = message.get("payload")

        if not sender or not isinstance(payload, dict):
            return

        public_key = self.trusted_public_keys.get(sender)

        if public_key is None:
            self.task_states["rejected"] = "Untrusted sender"
            return

        envelope = payload.get("envelope")

        if not isinstance(envelope, bytes):
            self.task_states["rejected"] = "Invalid task envelope"
            return

        task_id = None

        try:
            task = verify_and_deserialize_task(
                envelope,
                public_key
            )

            task_id = task["task_id"]
            self.task_states[task_id] = "running"

            function = task["function"]
            args = task["args"]
            kwargs = task["kwargs"]

            if inspect.iscoroutinefunction(function):
                result = await function(*args, **kwargs)
            else:
                result = await asyncio.to_thread(
                    function, *args, **kwargs
                )

                if inspect.isawaitable(result):
                    result = await result

            self.task_states[task_id] = "completed"

            await self.peer_network.send(
                sender,
                "TASK_RESULT",
                {
                    "task_id": task_id,
                    "status": "success",
                    "result": result
                }
            )

        except Exception as error:
            if task_id:
                self.task_states[task_id] = "failed"
            else:
                self.task_states["last_error"] = str(error)

    def register(self):
        self.peer_network.register_handler(
            "TASK",
            self.handle_task
        )
