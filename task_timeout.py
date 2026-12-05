
import time


class TaskTimeout:
    """Track execution timeouts for distributed tasks."""

    def __init__(self, timeout=30):
        self.timeout = timeout
        self.task_start_times = {}

    def start_task(self, task_id):
        self.task_start_times[task_id] = time.monotonic()

    def is_expired(self, task_id):
        if task_id not in self.task_start_times:
            return False

        elapsed = time.monotonic() - self.task_start_times[task_id]
        return elapsed > self.timeout

    def get_elapsed_time(self, task_id):
        if task_id not in self.task_start_times:
            return None

        return time.monotonic() - self.task_start_times[task_id]

    def remove_task(self, task_id):
        self.task_start_times.pop(task_id, None)
