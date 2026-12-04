
from collections import deque


class TaskQueue:
    """Manage pending tasks in the MeshWeaver system."""

    def __init__(self):
        self.pending_tasks = deque()
        self.completed_tasks = []

    def add_task(self, task):
        self.pending_tasks.append(task)

    def get_next_task(self):
        if not self.pending_tasks:
            return None
        return self.pending_tasks.popleft()

    def mark_completed(self, task):
        self.completed_tasks.append(task)

    def get_pending_count(self):
        return len(self.pending_tasks)

    def get_completed_count(self):
        return len(self.completed_tasks)

    def clear_queue(self):
        self.pending_tasks.clear()
