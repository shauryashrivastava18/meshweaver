# MeshWeaver – Decentralized P2P Async Task Broker

< PROJECT STATUS: LIVE DEPLOYMENT >

**Live Demo:** https://meshweaver.onrender.com

MeshWeaver is a decentralized Peer-to-Peer asynchronous task broker built using Python. It enables multiple logical nodes to communicate, distribute computational tasks, and execute them across available workers.

## Live Demo
🌐 https://meshweaver.onrender.com

The live dashboard demonstrates:
- 10 logical network nodes
- Peer connectivity
- CPU and RAM monitoring
- CPU-based worker selection
- Signed task execution
- Task execution history
## Live Dashboard

![MeshWeaver Live Dashboard](screenshots/live-dashboard.png)
## Technology Stack
- Python
- Asyncio
- Cloudpickle
- Kademlia DHT
- Cryptography
- Rich
- PSUtil

## Deployment
Hosted on Render.

**Note:** The live demo runs 10 logical nodes within a single Render service. It demonstrates multi-node communication and task execution, not deployment across 10 separate physical machines.
# MeshWeaver – Decentralized P2P Async Task Broker

## 1. Project Overview

MeshWeaver is a decentralized Peer-to-Peer (P2P) asynchronous task broker built using Python.

It enables multiple nodes to discover each other, exchange system resource information, distribute tasks, and execute Python functions remotely without depending on a central task broker.

The system includes resource-aware task routing, heartbeat monitoring, automatic task recovery, TLS/SSL communication, and cryptographic task signatures.

## 2. Key Features

- Asynchronous peer-to-peer communication.
- PING/PONG messaging and peer connectivity.
- Python task serialization using Cloudpickle.
- Remote task execution.
- Kademlia-based peer discovery.
- Gossip-based CPU and RAM resource sharing.
- Resource-aware task routing based on CPU load.
- Heartbeat monitoring and failure detection.
- Automatic task rerouting after peer failure.
- TLS/SSL encrypted communication.
- Digital signatures for task verification.
- Rich CLI dashboard for node and task monitoring.
- Web dashboard for mathematical task demonstrations.

## 3. Technologies Used

- Python 3.10+
- Asyncio
- Socket Programming
- Cloudpickle
- Kademlia DHT
- Cryptography
- TLS/SSL
- Psutil
- Rich
- Pytest

## 4. Project Architecture

MeshWeaver follows a modular architecture.

### Core Modules

| Module | Responsibility |
|---|---|
| `integration.py` | Integrates the network, task execution, and recovery components. |
| `peer_network.py` | Handles asynchronous peer communication. |
| `peer_registry.py` | Maintains peer information. |
| `bootstrap.py` | Handles joining an existing network. |
| `kademlia_network.py` | Implements distributed peer discovery. |
| `gossip.py` | Shares CPU and RAM information. |
| `resource_monitor.py` | Monitors system resources. |
| `task_router.py` | Selects peers based on resource availability. |
| `task_handler.py` | Handles remote task execution. |
| `serializer.py` | Serializes and deserializes Python tasks. |
| `heartbeat.py` | Supports heartbeat monitoring. |
| `recovery_manager.py` | Manages failed-task recovery and rerouting. |
| `digital_signature.py` | Provides cryptographic signing and verification. |
| `tls_manager.py` | Manages TLS/SSL configuration. |
| `live_dashboard.py` | Provides the Rich CLI monitoring dashboard. |
| `web_dashboard.py` | Provides the web-based task demonstration interface. |

## 5. Week-wise Implementation

### Week 1 – Basic Communication and Remote Execution

- Asynchronous networking foundations.
- PING/PONG messaging.
- Message serialization and deserialization.
- Python function serialization using Cloudpickle.
- Remote task execution foundations.

### Week 2 – Peer Discovery and Resource Monitoring

- Kademlia Distributed Hash Table.
- Peer discovery and network joining.
- Gossip-based resource sharing.
- CPU and RAM monitoring.
- Periodic resource updates configured at five-second intervals.
- Multi-node network testing.

### Week 3 – Intelligent Task Routing and Fault Tolerance

- CPU-load-based task routing.
- Selection of available peers with lower CPU utilization.
- Heartbeat monitoring.
- Peer failure detection.
- Automatic task recovery and rerouting.

### Week 4 – Security and Monitoring

- TLS/SSL communication support.
- Cryptographic signatures for task execution requests.
- Signature verification before task deserialization.
- Rich CLI dashboard.
- Web-based task demonstration interface.

## 6. Security

MeshWeaver includes security mechanisms to protect communication and task execution.

### TLS/SSL

TLS/SSL support provides encrypted communication between connected peers when enabled.

### Digital Signatures

Task requests can be digitally signed.

The receiving node verifies the signature before deserializing and executing the task.

This helps reject modified or untrusted task requests.

**Important:** Private keys and other sensitive credentials must never be committed to GitHub.

## 7. Task Routing and Fault Tolerance

MeshWeaver uses resource information to select an available peer for task execution.

The task router considers CPU load when selecting a suitable peer.

Heartbeat monitoring helps detect unavailable nodes.

When a task's assigned peer fails, the recovery manager can attempt to reroute the task to another available peer.

## 8. Dashboards

### Rich CLI Dashboard

`live_dashboard.py` provides a terminal-based monitoring interface for node information, network status, and task execution information.

Run:

```powershell
py live_dashboard.py
```

### Web Dashboard

`web_dashboard.py` provides a browser-based interface for demonstrating mathematical tasks, including:

- Addition
- Multiplication
- Power
- Factorial
- Fibonacci
- Prime number checking
- GCD and LCM
- Sorting
- Matrix multiplication

The web dashboard is a demonstration interface for task execution.

## 9. Installation

### Requirements

- Python 3.10 or newer
- pip

Clone the repository:

```bash
git clone https://github.com/shauryashrivastava18/meshweaver.git
cd meshweaver
```

Install dependencies:

```bash
py -m pip install -r requirements.txt
```

Alternatively, install MeshWeaver as a package:

```bash
py -m pip install .
```

## 10. Running Tests

Run the complete test suite:

```bash
py -m pytest -q
```

Run tests with detailed output:

```bash
py -m pytest -v
```

### Previously Recorded Test Results

The project previously completed a full test run with:

**89 passed in 13.71 seconds.**

Additional tests covered:

- Peer discovery and multi-node networking.
- Gossip propagation.
- CPU-based task routing.
- Automatic task failover.
- TLS/SSL connections.
- Digital signature verification.
- Rejection of invalid or modified task signatures.
- Signed task execution.

Test results should be rechecked after subsequent code changes.

## 11. Package Building

Build the distribution packages:

```bash
py -m build
```

This generates:

- Source distribution (`.tar.gz`)
- Wheel distribution (`.whl`)

Install the generated wheel:

```bash
py -m pip install dist/meshweaver-1.0.0-py3-none-any.whl
```

## 12. Repository Structure

The repository contains the following major components:

```text
meshweaver/
│
├── certificates/
│   ├── ca.crt
│   └── server.crt
│
├── tests/
│
├── bootstrap.py
├── digital_signature.py
├── fault_tolerance.py
├── gossip.py
├── heartbeat.py
├── integration.py
├── kademlia.py
├── kademlia_network.py
├── live_dashboard.py
├── message.py
├── peer_network.py
├── peer_registry.py
├── peer_validation.py
├── recovery_manager.py
├── resource_monitor.py
├── secure_task.py
├── serializer.py
├── task_handler.py
├── task_router.py
├── tls_client.py
├── tls_manager.py
├── tls_server.py
├── web_dashboard.py
├── dashboard.py
│
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 13. Final Project Objectives

MeshWeaver aims to provide:

1. Decentralized asynchronous task execution.
2. Peer discovery without a central task broker.
3. Resource-aware task distribution.
4. Fault detection and task recovery.
5. Secure communication between nodes.
6. Cryptographically verified task requests.
7. Real-time monitoring interfaces.
8. A distributable Python package.

## 14. Future Scope

Potential future improvements include:

- More extensive distributed-network testing.
- Improved security and key management.
- Enhanced task scheduling strategies.
- Deployment testing on edge devices.
- Improved monitoring and operational tooling.

---

**Project:** MeshWeaver
**Version:** 1.0.0
**Language:** Python
**Architecture:** Decentralized Peer-to-Peer
**License:** MIT
