
class TaskMetrics:
    """Track execution statistics for distributed tasks."""

    def __init__(self):
        self.total_tasks = 0
        self.completed_tasks = 0
        self.failed_tasks = 0

    def record_task(self, status):
        self.total_tasks += 1

        if status == "completed":
            self.completed_tasks += 1
        elif status == "failed":
            self.failed_tasks += 1
        else:
            raise ValueError("Status must be completed or failed")

    def get_success_rate(self):
        if self.total_tasks == 0:
            return 0.0

        return (self.completed_tasks / self.total_tasks) * 100

    def get_summary(self):
        return {
            "total": self.total_tasks,
            "completed": self.completed_tasks,
            "failed": self.failed_tasks,
            "success_rate": self.get_success_rate()
        }
