
class FaultTolerance:
    """Handle failed nodes and retry affected tasks."""

    def __init__(self, max_retries=2):
        self.max_retries = max_retries
        self.failed_tasks = []
        self.recovery_queue = []

    def handle_node_failure(self, peer_id, tasks):
        affected = []

        for task in tasks:
            if task.get("peer_id") == peer_id:
                task["status"] = "failed"
                affected.append(task)
                self.failed_tasks.append(task)

                if task.get("attempts", 0) < self.max_retries:
                    self.recovery_queue.append(task)

        return affected

    def retry_task(self, task_id, available_peer):
        for task in self.recovery_queue:
            if task.get("task_id") == task_id:
                task["attempts"] = task.get("attempts", 0) + 1
                task["peer_id"] = available_peer
                task["status"] = "pending"

                self.recovery_queue.remove(task)
                return task

        return None

    def get_recovery_queue(self):
        return list(self.recovery_queue)
