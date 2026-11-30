
class FaultTolerance:
    """Handle failed tasks and retry them on another available peer."""

    def __init__(self, max_retries=2):
        self.max_retries = max_retries
        self.failed_tasks = {}
        self.recovery_queue = []

    def handle_node_failure(self, peer_id, tasks):
        """Mark tasks assigned to a failed peer for recovery."""
        recovered = []

        for task in tasks:
            if task.get("peer_id") == peer_id:
                task["status"] = "failed"
                task["failure_reason"] = "Peer unavailable"
                self.failed_tasks[task["task_id"]] = task
                self.recovery_queue.append(task["task_id"])
                recovered.append(task["task_id"])

        return recovered

    def retry_task(self, task_id, available_peer):
        """Assign a failed task to another available peer."""
        task = self.failed_tasks.get(task_id)

        if task is None:
            raise KeyError(f"Task {task_id} not found")

        retries = task.get("retries", 0)

        if retries >= self.max_retries:
            task["status"] = "permanently_failed"
            return False

        if not available_peer:
            return False

        task["peer_id"] = available_peer
        task["retries"] = retries + 1
        task["status"] = "pending"

        if task_id in self.recovery_queue:
            self.recovery_queue.remove(task_id)

        return True
