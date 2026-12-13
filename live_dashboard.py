
import asyncio
import psutil

from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.console import Console
from rich.layout import Layout

from integration import MeshIntegration


class LiveMeshDashboard:
    def __init__(self, integration):
        self.integration = integration
        self.console = Console()

    def build_view(self):
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=4),
            Layout(name="nodes"),
            Layout(name="tasks")
        )

        layout["header"].update(
            Panel(
                "[bold cyan]MESHWEAVER LIVE MONITOR[/bold cyan]\n"
                "Decentralized P2P Async Task Broker",
                border_style="cyan"
            )
        )

        node_table = Table(
            title="LIVE NETWORK TOPOLOGY",
            expand=True
        )
        node_table.add_column("Node ID", style="cyan")
        node_table.add_column("CPU Usage")
        node_table.add_column("Status")

        local_cpu = psutil.cpu_percent(interval=None)

        node_table.add_row(
            str(self.integration.peer_network.peer_id),
            f"{local_cpu}%",
            "[green]ONLINE[/green]"
        )

        peers = self.integration.peer_network.get_peers()

        if isinstance(peers, dict):
            peers = list(peers.values())

        for peer in peers:
            if isinstance(peer, dict):
                peer_id = peer.get(
                    "peer_id",
                    peer.get("node_id", "Unknown")
                )
            else:
                peer_id = str(peer)

            node_table.add_row(
                str(peer_id),
                "Unknown",
                "[green]CONNECTED[/green]"
            )

        task_table = Table(
            title="LIVE TASK EXECUTION",
            expand=True
        )
        task_table.add_column("Task ID", style="cyan")
        task_table.add_column("Status")

        states = self.integration.task_handler.task_states

        if states:
            for task_id, status in states.items():
                task_table.add_row(str(task_id), str(status).upper())
        else:
            task_table.add_row("No tasks yet", "IDLE")

        layout["nodes"].update(Panel(node_table))
        layout["tasks"].update(Panel(task_table))

        return layout

    async def run(self):
        with Live(
            self.build_view(),
            console=self.console,
            screen=True,
            refresh_per_second=2
        ) as live:
            try:
                while True:
                    live.update(self.build_view())
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                pass


async def main():
    integration = MeshIntegration(
        host="127.0.0.1",
        port=5000
    )

    try:
        await integration.start_async()

        dashboard = LiveMeshDashboard(integration)
        await dashboard.run()

    finally:
        await integration.stop_async()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("MeshWeaver dashboard stopped.")
