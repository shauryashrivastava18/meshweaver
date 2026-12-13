
from heartbeat import HeartbeatMonitor
from task_router import TaskRouter
from fault_tolerance import FaultTolerance


class RecoveryManager:

    def __init__(self, heartbeat_timeout=10, max_retries=2):
        self.heartbeat = HeartbeatMonitor(timeout=heartbeat_timeout)
        self.router = TaskRouter()
        self.fault_tolerance = FaultTolerance(max_retries=max_retries)

        self.tasks = []
        self.recovery_events = []

    def register_peer(self, peer_id, cpu_usage=0):
        self.heartbeat.register_peer(peer_id)
        self.router.update_peer(
            peer_id,
            cpu_usage,
            available=True
        )

    def receive_heartbeat(self, peer_id, cpu_usage=None):
        self.heartbeat.receive_heartbeat(peer_id)

        if peer_id in self.router.peers:
            load = self.router.get_peer_load(peer_id)

            self.router.update_peer(
                peer_id,
                load if cpu_usage is None else cpu_usage,
                available=True
            )

    def update_cpu(self, peer_id, cpu_usage):
        self.router.update_peer(
            peer_id,
            cpu_usage,
            available=self.heartbeat.is_peer_alive(peer_id)
        )

    def submit_task(self, task_id, peer_id=None):
        if peer_id is None:
            peer_id = self.router.select_peer()

        if not self.heartbeat.is_peer_alive(peer_id):
            raise RuntimeError("Peer is unavailable")

        task = {
            "task_id": task_id,
            "peer_id": peer_id,
            "status": "pending",
            "attempts": 0
        }

        self.tasks.append(task)
        return task

    def check_failures(self):
        failed_peers = self.heartbeat.check_timeouts()

        for peer_id in failed_peers:
            self.router.mark_unavailable(peer_id)

            affected_tasks = self.fault_tolerance.handle_node_failure(
                peer_id,
                self.tasks
            )

            for task in affected_tasks:

                if task["attempts"] >= self.fault_tolerance.max_retries:
                    continue

                try:
                    new_peer = self.router.select_peer()

                    # Update the original task directly.
                    task["attempts"] += 1
                    task["peer_id"] = new_peer
                    task["status"] = "pending"

                    # Remove it from the recovery queue.
                    queue = self.fault_tolerance.recovery_queue

                    if task in queue:
                        queue.remove(task)

                    self.recovery_events.append({
                        "task_id": task["task_id"],
                        "failed_peer": peer_id,
                        "new_peer": new_peer,
                        "status": "rerouted"
                    })

                except RuntimeError:
                    self.recovery_events.append({
                        "task_id": task["task_id"],
                        "failed_peer": peer_id,
                        "new_peer": None,
                        "status": "waiting_for_peer"
                    })

        return failed_peers

    def get_task_status(self, task_id):
        for task in self.tasks:
            if task["task_id"] == task_id:
                return task["status"]

        return None

    def get_recovery_events(self):
        return list(self.recovery_events)
