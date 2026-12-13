
import time
from datetime import datetime

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.progress import BarColumn, Progress, TextColumn
from rich import box


class MeshDashboard:
    def __init__(self, refresh_rate=1):
        self.console = Console()
        self.refresh_rate = refresh_rate
        self.nodes = {}
        self.tasks = {}

    def update_node(self, node_id, cpu_usage, status="online"):
        self.nodes[node_id] = {
            "cpu": float(cpu_usage),
            "status": status
        }

    def update_task(self, task_id, status, assigned_node="N/A"):
        self.tasks[task_id] = {
            "status": status,
            "node": assigned_node
        }

    def build_dashboard(self):
        node_table = Table(
            title="MESH TOPOLOGY",
            box=box.ROUNDED,
            expand=True
        )
        node_table.add_column("Node ID", style="cyan")
        node_table.add_column("CPU Usage")
        node_table.add_column("Status")

        for node_id, info in self.nodes.items():
            status = info["status"]
            color = "green" if status == "online" else "red"

            node_table.add_row(
                str(node_id),
                f"{info['cpu']:.1f}%",
                f"[{color}]{status.upper()}[/{color}]"
            )

        task_table = Table(
            title="TASK EXECUTION STATUS",
            box=box.ROUNDED,
            expand=True
        )
        task_table.add_column("Task ID", style="cyan")
        task_table.add_column("Assigned Node")
        task_table.add_column("Status")

        for task_id, info in self.tasks.items():
            status = info["status"]
            color = {
                "completed": "green",
                "running": "yellow",
                "failed": "red",
                "pending": "cyan"
            }.get(status.lower(), "white")

            task_table.add_row(
                str(task_id),
                str(info["node"]),
                f"[{color}]{status.upper()}[/{color}]"
            )

        header = Panel(
            "[bold cyan]MESHWEAVER[/bold cyan]\n"
            "[white]Decentralized P2P Async Task Broker[/white]\n"
            f"[dim]Last Updated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}[/dim]",
            border_style="cyan",
            expand=True
        )

        stats = Table.grid(expand=True)
        stats.add_column()
        stats.add_column()
        stats.add_column()
        stats.add_row(
            f"[green]Online Nodes: {sum(n['status'] == 'online' for n in self.nodes.values())}[/green]",
            f"[yellow]Running Tasks: {sum(t['status'] == 'running' for t in self.tasks.values())}[/yellow]",
            f"[red]Failed Tasks: {sum(t['status'] == 'failed' for t in self.tasks.values())}[/red]"
        )

        return (
            header,
            Panel(stats, title="NETWORK OVERVIEW", border_style="blue"),
            node_table,
            task_table
        )

    def run(self):
        try:
            from rich.live import Live

            with Live(
                console=self.console,
                refresh_per_second=2,
                screen=True
            ) as live:
                while True:
                    live.update(
                        Columns(
                            list(self.build_dashboard()),
                            equal=True,
                            expand=True
                        )
                    )
                    time.sleep(self.refresh_rate)

        except KeyboardInterrupt:
            self.console.print("\n[bold red]Dashboard stopped.[/bold red]")


if __name__ == "__main__":
    dashboard = MeshDashboard()

    dashboard.update_node("Node-A", 25, "online")
    dashboard.update_node("Node-B", 65, "online")
    dashboard.update_node("Node-C", 0, "offline")

    dashboard.update_task("TASK-001", "completed", "Node-A")
    dashboard.update_task("TASK-002", "running", "Node-B")
    dashboard.update_task("TASK-003", "failed", "Node-C")

    dashboard.run()
