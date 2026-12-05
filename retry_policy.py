
class RetryPolicy:
    """Manage retry attempts for failed distributed tasks."""

    def __init__(self, max_retries=3):
        self.max_retries = max_retries
        self.retry_counts = {}

    def should_retry(self, task_id):
        attempts = self.retry_counts.get(task_id, 0)
        return attempts < self.max_retries

    def record_retry(self, task_id):
        if not self.should_retry(task_id):
            return False

        self.retry_counts[task_id] = (
            self.retry_counts.get(task_id, 0) + 1
        )
        return True

    def get_retry_count(self, task_id):
        return self.retry_counts.get(task_id, 0)

    def reset(self, task_id):
        self.retry_counts.pop(task_id, None)
