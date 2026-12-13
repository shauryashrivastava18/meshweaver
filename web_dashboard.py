import os
import asyncio
import json
import math
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psutil

from integration import MeshIntegration
from digital_signature import DigitalSignature


HOST = "127.0.0.1"
NODE_COUNT = 10
BASE_PORT = 5000
WEB_HOST = "0.0.0.0"
WEB_PORT = int(os.environ.get("PORT", "8000"))

nodes = []
signer = None
main_loop = None

task_history = []
history_lock = threading.Lock()


# ---------------- TASK FUNCTIONS ----------------

def add(a, b):
    return a + b


def multiply(a, b):
    return a * b


def power(a, b):
    if abs(b) > 10000:
        raise ValueError("Exponent is too large")
    return a ** b


def factorial(n):
    n = int(n)
    if n < 0 or n > 500:
        raise ValueError("Enter a number between 0 and 500")
    return math.factorial(n)


def fibonacci(n):
    n = int(n)
    if n < 0 or n > 10000:
        raise ValueError("Enter a number between 0 and 10000")

    a, b = 0, 1

    for _ in range(n):
        a, b = b, a + b

    return a


def is_prime(n):
    n = int(n)

    if n < 2:
        return False

    for i in range(2, math.isqrt(n) + 1):
        if n % i == 0:
            return False

    return True


def gcd(a, b):
    return math.gcd(int(a), int(b))


def lcm(a, b):
    return math.lcm(int(a), int(b))


def sort_numbers(a, b):
    return sorted([a, b])


FUNCTIONS = {
    "add": add,
    "multiply": multiply,
    "power": power,
    "factorial": factorial,
    "fibonacci": fibonacci,
    "prime": is_prime,
    "gcd": gcd,
    "lcm": lcm,
    "sort": sort_numbers,
}


# ---------------- WEB FRONTEND ----------------

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MeshWeaver Control Center</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: #0b1120;
    color: #e5e7eb;
    font-family: Arial, sans-serif;
}

header {
    background: #111c31;
    padding: 25px 5%;
    border-bottom: 1px solid #263650;
}

h1 {
    color: #38bdf8;
    margin: 0;
}

header p {
    color: #94a3b8;
}

main {
    padding: 25px 5%;
}

.cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 15px;
}

.card, .panel {
    background: #142139;
    padding: 20px;
    border: 1px solid #263650;
    border-radius: 12px;
}

.card h3 {
    font-size: 13px;
    color: #94a3b8;
}

.value {
    font-size: 29px;
    color: #38bdf8;
    font-weight: bold;
}

.panel {
    margin-top: 22px;
}

h2 {
    font-size: 19px;
}

input, select {
    background: #0b1120;
    color: white;
    border: 1px solid #334155;
    border-radius: 7px;
    padding: 12px;
    width: 100%;
    margin: 7px 0;
}

button {
    background: #0284c7;
    color: white;
    border: 0;
    padding: 12px 20px;
    border-radius: 7px;
    cursor: pointer;
}

button:disabled {
    opacity: .5;
    cursor: wait;
}

table {
    width: 100%;
    border-collapse: collapse;
}

td, th {
    text-align: left;
    padding: 12px;
    border-bottom: 1px solid #263650;
}

th {
    color: #94a3b8;
}

.online {
    color: #4ade80;
}

#result {
    margin-top: 15px;
    padding: 14px;
    background: #0b1120;
    border-radius: 8px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.small {
    color: #94a3b8;
    font-size: 12px;
}

footer {
    text-align: center;
    color: #64748b;
    padding: 25px;
}
</style>
</head>

<body>

<header>
    <h1>MESHWEAVER</h1>
    <p>10-Node Decentralized P2P Async Task Broker</p>
    <p>Distributed Task Execution Control Center</p>
</header>

<main>

<div class="cards">

    <div class="card">
        <h3>NETWORK NODES</h3>
        <div class="value" id="nodes">0</div>
    </div>

    <div class="card">
        <h3>CONNECTED PEERS</h3>
        <div class="value" id="peers">0</div>
    </div>

    <div class="card">
        <h3>LOCAL CPU</h3>
        <div class="value" id="cpu">0%</div>
    </div>

    <div class="card">
        <h3>LOCAL RAM</h3>
        <div class="value" id="ram">0%</div>
    </div>

    <div class="card">
        <h3>TOTAL TASKS</h3>
        <div class="value" id="tasks">0</div>
    </div>

</div>


<div class="panel">

    <h2>Submit New Task</h2>

    <p class="small">
        Select an operation and provide its arguments.
        Tasks are signed and sent to an available worker.
    </p>

    <label>Choose Operation</label>

    <select id="operation" onchange="updateInputs()">
        <option value="add">Addition</option>
        <option value="multiply">Multiplication</option>
        <option value="power">Power</option>
        <option value="factorial">Factorial</option>
        <option value="fibonacci">Fibonacci</option>
        <option value="prime">Prime Number Check</option>
        <option value="gcd">GCD</option>
        <option value="lcm">LCM</option>
        <option value="sort">Sort Two Numbers</option>
    </select>

    <label id="labelA">Argument A</label>
    <input id="argA" type="number" value="10">

    <div id="secondArgument">
        <label>Argument B</label>
        <input id="argB" type="number" value="20">
    </div>

    <button id="execute" onclick="executeTask()">
        Execute Task
    </button>

    <div id="result">Waiting for task...</div>

</div>


<div class="panel">

    <h2>Live Network Topology</h2>

    <table>
        <thead>
            <tr>
                <th>Node ID</th>
                <th>CPU</th>
                <th>RAM</th>
                <th>Status</th>
            </tr>
        </thead>

        <tbody id="nodeRows"></tbody>
    </table>

</div>


<div class="panel">

    <h2>Task Execution History</h2>

    <table>
        <thead>
            <tr>
                <th>Task ID</th>
                <th>Worker</th>
                <th>Operation</th>
                <th>Status</th>
                <th>Result</th>
            </tr>
        </thead>

        <tbody id="taskRows"></tbody>
    </table>

</div>

</main>

<footer>
    MeshWeaver | Local Distributed Execution Network
</footer>


<script>

function updateInputs() {
    const operation = document.getElementById("operation").value;

    const singleInput = [
        "factorial",
        "fibonacci",
        "prime"
    ].includes(operation);

    document.getElementById("secondArgument").style.display =
        singleInput ? "none" : "block";

    document.getElementById("labelA").textContent =
        singleInput ? "Enter Number" : "Argument A";
}


async function refreshData() {
    try {
        const response = await fetch("/api/status");
        const data = await response.json();

        document.getElementById("nodes").textContent =
            data.nodes.length;

        document.getElementById("peers").textContent =
            data.peers;

        document.getElementById("cpu").textContent =
            data.cpu + "%";

        document.getElementById("ram").textContent =
            data.ram + "%";

        document.getElementById("tasks").textContent =
            data.tasks.length;


        const nodeRows = document.getElementById("nodeRows");
        nodeRows.innerHTML = "";

        data.nodes.forEach(node => {
            const row = document.createElement("tr");

            [
                node.id,
                node.cpu + "%",
                node.ram + "%",
                node.status
            ].forEach((value, index) => {
                const cell = document.createElement("td");
                cell.textContent = value;

                if (index === 3 && value === "ONLINE") {
                    cell.className = "online";
                }

                row.appendChild(cell);
            });

            nodeRows.appendChild(row);
        });


        const taskRows = document.getElementById("taskRows");
        taskRows.innerHTML = "";

        data.tasks.slice().reverse().forEach(task => {
            const row = document.createElement("tr");

            [
                task.id,
                task.worker,
                task.operation,
                task.status,
                String(task.result ?? "-")
            ].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            taskRows.appendChild(row);
        });

    } catch (error) {
        console.error("Dashboard update failed:", error);
    }
}


async function executeTask() {

    const button = document.getElementById("execute");
    const result = document.getElementById("result");

    const operation = document.getElementById("operation").value;
    const a = Number(document.getElementById("argA").value);
    const b = Number(document.getElementById("argB").value);

    if (!Number.isFinite(a) ||
        (!["factorial", "fibonacci", "prime"].includes(operation)
        && !Number.isFinite(b))) {
        result.textContent = "Please enter valid numbers.";
        return;
    }

    button.disabled = true;
    result.textContent = "Submitting signed task to the mesh...";

    try {
        const response = await fetch("/api/execute", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                operation: operation,
                a: a,
                b: b
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Task execution failed");
        }

        result.textContent =
            "Task ID: " + data.task_id +
            "\nWorker: " + data.worker +
            "\nStatus: " + data.status +
            "\nResult: " + JSON.stringify(data.result);

        await refreshData();

    } catch (error) {
        result.textContent = "Error: " + error.message;
    } finally {
        button.disabled = false;
    }
}


updateInputs();
refreshData();
setInterval(refreshData, 2000);

</script>

</body>
</html>
"""


# ---------------- WEB SERVER ----------------

class DashboardHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        body = json.dumps(data, default=str).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        self.wfile.write(body)

    def do_GET(self):

        if self.path == "/":
            body = HTML.encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()

            self.wfile.write(body)

        elif self.path == "/api/status":
            self.send_json(self.get_status())

        else:
            self.send_error(404)

    def do_POST(self):

        if self.path != "/api/execute":
            self.send_error(404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))

            if length <= 0 or length > 10000:
                raise ValueError("Invalid request size")

            payload = json.loads(self.rfile.read(length))

            operation = payload.get("operation")
            a = payload.get("a")
            b = payload.get("b")

            if operation not in FUNCTIONS:
                raise ValueError("Unsupported operation")

            if isinstance(a, bool) or not isinstance(a, (int, float)):
                raise ValueError("Argument A must be numeric")

            if abs(a) > 10**9:
                raise ValueError("Argument A is too large")

            if operation not in ("factorial", "fibonacci", "prime"):

                if isinstance(b, bool) or not isinstance(b, (int, float)):
                    raise ValueError("Argument B must be numeric")

                if abs(b) > 10**9:
                    raise ValueError("Argument B is too large")

            future = asyncio.run_coroutine_threadsafe(
                execute_mesh_task(operation, a, b),
                main_loop
            )

            result = future.result(timeout=25)

            self.send_json(result)

        except Exception as error:
            self.send_json({"error": str(error)}, 400)

    def get_status(self):

        coordinator = nodes[0]

        peer_ids = list(
            coordinator.peer_network.connections.keys()
        )

        node_data = []

        for node in nodes:
            node_data.append({
                "id": str(node.peer_network.peer_id)[-10:],
                "cpu": round(node.get_cpu_usage(), 1),
                "ram": round(psutil.virtual_memory().percent, 1),
                "status": "ONLINE" if node.started else "OFFLINE"
            })

        with history_lock:
            tasks = list(task_history)

        return {
            "nodes": node_data,
            "peers": len(peer_ids),
            "cpu": round(psutil.cpu_percent(interval=None), 1),
            "ram": round(psutil.virtual_memory().percent, 1),
            "tasks": tasks
        }

    def log_message(self, format, *args):
        pass


# ---------------- TASK EXECUTION ----------------

async def execute_mesh_task(operation, a, b):

    coordinator = nodes[0]
    function = FUNCTIONS[operation]

    workers = nodes[1:]

    connected = coordinator.peer_network.connections

    candidates = [
        worker
        for worker in workers
        if worker.peer_network.peer_id in connected
    ]

    if not candidates:
        raise RuntimeError("No connected workers available")

    # Select worker with lowest reported CPU usage.
    worker = min(
        candidates,
        key=lambda node: node.get_cpu_usage()
    )

    peer_id = worker.peer_network.peer_id
    task_id = str(uuid.uuid4())

    if operation in ("factorial", "fibonacci", "prime"):
        args = (a,)
    else:
        args = (a, b)

    record = {
        "id": task_id[:8],
        "worker": str(peer_id)[-10:],
        "operation": operation,
        "status": "pending",
        "result": None
    }

    with history_lock:
        task_history.append(record)

    await coordinator.send_signed_task(
        peer_id=peer_id,
        task_id=task_id,
        function=function,
        args=args,
        kwargs={},
        signer=signer
    )

    # Wait for worker result.
    for _ in range(150):

        result = coordinator.task_results.get(task_id)

        if result is not None:

            record["status"] = result.get("status", "completed")
            record["result"] = result.get("result")

            return {
                "task_id": task_id,
                "worker": str(peer_id)[-10:],
                "status": record["status"],
                "result": record["result"]
            }

        await asyncio.sleep(0.1)

    record["status"] = "timeout"

    raise TimeoutError("Worker did not return a result")


# ---------------- START 10 NODES ----------------

async def main():

    global signer, main_loop

    main_loop = asyncio.get_running_loop()

    private_key, public_key = DigitalSignature.generate_key_pair()

    signer = DigitalSignature(
        private_key=private_key,
        public_key=public_key
    )

    server = None

    try:

        # Create ten MeshIntegration instances.
        for index in range(NODE_COUNT):

            node = MeshIntegration(
                host=HOST,
                port=BASE_PORT + index
            )

            nodes.append(node)

        coordinator_id = nodes[0].peer_network.peer_id

        # Provision coordinator public key to all workers.
        for worker in nodes[1:]:
            worker.task_handler.trusted_public_keys[
                coordinator_id
            ] = public_key

        # Start all nodes.
        for node in nodes:
            await node.start_async()

        # Connect coordinator to all workers.
        for worker in nodes[1:]:

            await nodes[0].peer_network.connect(
                worker.peer_network.peer_id,
                HOST,
                worker.peer_network.port
            )

        # Allow heartbeat and peer health updates.
        await asyncio.sleep(3)

        server = ThreadingHTTPServer(
            (WEB_HOST, WEB_PORT),
            DashboardHandler
        )

        threading.Thread(
            target=server.serve_forever,
            daemon=True
        ).start()

        print("\n" + "=" * 50)
        print("MESHWEAVER 10-NODE CONTROL CENTER")
        print("=" * 50)
        print(f"Nodes started: {len(nodes)}")
        print(f"Dashboard: http://{HOST}:{WEB_PORT}")
        print("Signed task execution: Enabled")
        print("CPU-based worker selection: Enabled")
        print("Press Ctrl+C to stop.")
        print("=" * 50)

        await asyncio.Event().wait()

    finally:

        if server:
            server.shutdown()
            server.server_close()

        for node in reversed(nodes):
            try:
                await node.stop_async()
            except Exception as error:
                print("Node shutdown warning:", error)


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nMeshWeaver stopped.")
