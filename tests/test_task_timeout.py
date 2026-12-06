import time
from task_timeout import TaskTimeout


def test_task_starts_successfully():
    tracker = TaskTimeout(timeout=10)
    tracker.start_task("T1")

    assert tracker.is_expired("T1") is False
    assert tracker.get_elapsed_time("T1") is not None


def test_task_timeout_detection():
    tracker = TaskTimeout(timeout=0)
    tracker.start_task("T2")

    time.sleep(0.01)
    assert tracker.is_expired("T2") is True


def test_task_removal():
    tracker = TaskTimeout()
    tracker.start_task("T3")
    tracker.remove_task("T3")

    assert tracker.get_elapsed_time("T3") is None