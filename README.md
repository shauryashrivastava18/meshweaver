# MeshWeaver – Decentralized P2P Async Task Broker

MeshWeaver is a Python-based distributed computing project designed to enable communication and coordination between multiple peer nodes without depending on a centralized message broker.

It uses asynchronous networking and peer-to-peer communication concepts to support peer discovery, resource information sharing, and CPU-based task routing. The project explores how distributed systems can coordinate resources and distribute workloads efficiently in networked and edge-computing environments.

## Project Overview

Traditional task-processing systems often rely on centralized infrastructure such as Redis or RabbitMQ. Although effective, centralized systems can introduce a single point of failure and additional infrastructure requirements.

MeshWeaver explores a decentralized approach where multiple nodes communicate directly with one another, discover available peers, exchange resource information, and identify suitable nodes for task routing.

The project combines networking, distributed hash tables, Gossip-based information sharing, and resource-aware routing.

## Objectives

- Build a decentralized peer-to-peer network.
- Implement asynchronous communication using Python `asyncio`.
- Enable communication between peers using UDP and TCP.
- Support peer discovery using Kademlia Distributed Hash Table (DHT) concepts.
- Calculate XOR distance between peer IDs.
- Maintain peer information using routing tables.
- Share resource information between peers using the Gossip Protocol.
- Monitor CPU utilization across available peers.
- Implement CPU-based task routing.
- Explore fault handling and workload distribution.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| asyncio | Asynchronous programming |
| UDP / TCP | Network communication |
| Kademlia DHT | Peer discovery and node lookup |
| XOR Distance | Measuring logical distance between nodes |
| Gossip Protocol | Sharing peer resource information |
| Pytest | Testing and validation |
| cloudpickle | Python object serialization in networking components |

## Key Modules

### 1. Asynchronous Networking

- Developed UDP server and client communication.
- Implemented PING/PONG message handling.
- Added continuous message listening.
- Included basic error handling and client timeout/retry handling.

### 2. Kademlia Distributed Hash Table (DHT)

- Implemented XOR distance calculation between node IDs.
- Developed a basic routing table to store peer information.
- Implemented node lookup to identify the closest peers.
- Tested peer selection using different node IDs and XOR distances.

### 3. Gossip Protocol and Resource Sharing

- Uses Gossip-based communication to exchange peer information.
- Shares resource information such as CPU utilization.
- Maintains information about other peers in the network.
- Supports passing shared resource information to the task router.

### 4. CPU-Based Task Routing

- Developed a TaskRouter to manage peer CPU information.
- Compares CPU utilization among available peers.
- Selects an available peer with the lowest reported CPU usage.
- Handles unavailable peers and missing or invalid CPU information.
- Implements tie-breaking when multiple peers have equal CPU usage.
- Includes integration testing with Gossip protocol data.

## How It Works

1. Multiple peer nodes participate in the distributed network.
2. Nodes communicate with one another using network protocols.
3. Kademlia-based discovery helps identify and locate other peers.
4. Peers exchange information through the Gossip Protocol.
5. Resource information, including CPU utilization, is collected.
6. The TaskRouter compares the CPU usage of available peers.
7. The peer with the lowest CPU utilization is selected as a suitable candidate for task routing.
8. The selected peer can be used for task processing as the task-execution functionality is integrated.

*Note: Complete remote task execution, automatic task reassignment, and full system integration are ongoing development areas.*

## Project Structure

```text
MeshWeaver/
│
├── udp_server.py
├── udp_client.py
│
├── kademlia.py
│
├── task_router.py
├── test_task_router.py
│
├── integration_test/
│   └── test_gossip_task_router.py
│
└── README.md
```

*This structure highlights the main files in the current development branch. Other team components may be maintained in separate branches.*

## Current Development Progress

- [x] Asynchronous UDP server and client
- [x] PING/PONG communication
- [x] Basic communication error handling
- [x] XOR distance calculation
- [x] Basic Kademlia routing table
- [x] Node lookup based on XOR distance
- [x] CPU-based peer selection
- [x] Handling unavailable peers
- [x] Handling missing and invalid CPU information
- [x] Tie-breaking for equal CPU utilization
- [x] Gossip data integration testing
- [x] CPU task routing unit tests (8 tests passed)
- [ ] Complete remote task execution
- [ ] Full system-wide Gossip integration
- [ ] Heartbeat-based failure detection
- [ ] Automatic task reassignment
- [ ] Secure peer authentication and communication
- [ ] Real-time monitoring dashboard

## Future Enhancements

- Improve fault tolerance and peer recovery.
- Implement complete remote task execution.
- Add automatic task reassignment when a peer becomes unavailable.
- Improve task scheduling using CPU, RAM, and workload information.
- Implement secure peer authentication and encrypted communication.
- Develop a real-time monitoring dashboard.
- Improve scalability and network performance.

## Expected Applications

- Edge computing environments
- Distributed computing systems
- Peer-to-peer networks
- Decentralized task processing
- Resource-aware workload distribution

## Project Information

**Project Name:** MeshWeaver – Decentralized P2P Async Task Broker

**Domain:** Distributed Systems and Edge Computing

**Programming Language:** Python

**Project Type:** Distributed Systems / Peer-to-Peer Computing

**Development:** Collaborative Team Project

---

**MeshWeaver – Exploring decentralized communication and intelligent task distribution.**
