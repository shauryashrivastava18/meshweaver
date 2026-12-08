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
- Use reported CPU utilization for resource-aware peer selection.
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
- Includes performance and peer availability tests.

## How It Works

1. Multiple peer nodes participate in the distributed network.
2. Nodes communicate