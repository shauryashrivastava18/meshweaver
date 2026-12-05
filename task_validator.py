
class TaskValidator:
    """Validate incoming tasks before execution."""

    REQUIRED_FIELDS = ("task_id", "function", "args")

    def validate(self, task):
        if not isinstance(task, dict):
            return False

        for field in self.REQUIRED_FIELDS:
            if field not in task:
                return False

        if not isinstance(task["task_id"], str) or not task["task_id"].strip():
            return False

        if not callable(task["function"]):
            return False

        if not isinstance(task["args"], (tuple, list)):
            return False

        return True
