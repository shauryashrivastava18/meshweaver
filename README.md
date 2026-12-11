# MeshWeaver – Decentralized P2P Async Task Broker

## Overview

MeshWeaver is a Python-based distributed computing project designed to enable communication and coordination between multiple peer nodes without depending on a centralized message broker.

It uses asynchronous networking and peer-to-peer communication concepts to support peer discovery, resource information sharing, CPU-based task routing, and secure communication. The project explores how distributed systems can coordinate resources and distribute workloads efficiently in networked and edge-computing environments.

## Project Overview

Traditional task-processing systems often rely on centralized infrastructure such as Redis or RabbitMQ. Although effective, centralized systems can introduce a single point of failure and additional infrastructure requirements.

MeshWeaver explores a decentralized approach where multiple nodes communicate directly with one another, discover available peers, exchange resource information, and identify suitable nodes for task routing.

The project combines networking, distributed hash tables, Gossip-based information sharing, resource-aware routing, and TLS/SSL-based secure communication.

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
- Implement secure communication using TLS/SSL.
- Handle certificate verification and connection errors.
- Explore fault handling and workload distribution.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core development |
| asyncio | Asynchronous programming |
| UDP / TCP | Network communication |
| SSL / TLS | Secure communication |
| cryptography | Certificate generation |
| Kademlia DHT | Peer discovery and node lookup |
| XOR Distance | Measuring logical distance between nodes |
| Gossip Protocol | Sharing peer resource information |
| Pytest | Testing and validation |
| cloudpickle | Python object serialization |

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

### 5. TLS/SSL Secure Communication

- Implemented TLS/SSL-based secure communication between a client and server.
- Developed `tls_manager.py` to generate certificates and configure server and client SSL contexts.
- Generated a local Certificate Authority (CA) certificate and server certificate.
- Configured TLS 1.2 as the minimum supported protocol version.
- Developed `tls_server.py` to handle secure incoming connections.
- Developed `tls_client.py` to establish verified TLS connections.
- Enabled certificate verification and hostname checking on the client side.
- Implemented handling for invalid certificates and connection errors.
- Protected private keys using `.gitignore`.
- Added automated tests for successful and unsuccessful TLS connections.

## How It Works

1. Multiple peer nodes participate in the distributed network.
2. Nodes communicate using networking protocols.
3. Peer discovery and lookup use Kademlia DHT concepts.
4. Nodes exchange resource information through Gossip-based communication.
5. CPU utilization information is collected for available peers.
6. The TaskRouter compares the reported CPU usage.
7. The peer with the lowest CPU usage is selected.
8. TLS/SSL provides certificate-verified, encrypted communication between the implemented client and server.
9. The system can use peer selection as a basis for distributing workloads.

**Note:** Full remote task execution, automatic task reassignment, and complete integration of all modules remain ongoing development areas.

## Project Structure

```text
MeshWeaver/
│
├── udp_server.py
├── udp_client.py
├── kademlia.py
├── test_kademlia.py
├── task_router.py
├── test_task_router.py
├── demo_task_router.py
├── test_task_router_performance.py
├── test_task_router_availability.py
│
├── tls_manager.py
├── tls_server.py
├── tls_client.py
│
├── certificates/
│   ├── ca.crt
│   └── server.crt
│
├── integration_test/
│   └── test_gossip_task_router.py
│
├── tests/
│   └── test_tls.py
│
└── README.md
```

**Note:** Private keys are excluded from the repository using `.gitignore`.

## Testing and Validation

The project uses Pytest for automated testing.

Testing covers:

- UDP client-server communication.
- XOR distance calculation and peer lookup.
- CPU-based peer selection.
- Equal CPU usage and tie-breaking.
- Missing and invalid CPU information.
- Peer availability and removal.
- Handling multiple peers.
- Zero CPU usage.
- Gossip data integration.
- Successful TLS client-server communication.
- Rejection of invalid certificates.
- Connection refusal handling.
- Client certificate verification.

**Testing Results:**

- 13 CPU task router unit tests passed.
- 3 CPU task router performance tests passed.
- 3 peer availability tests passed.
- 15 Kademlia tests passed.
- 1 Gossip and task router integration test passed.
- 4 TLS tests passed.

**Total: 39 automated tests passed successfully.**

Full test execution completed in 3.47 seconds using:

`python -m pytest -v`

## Current Progress

- [x] UDP server and client communication.
- [x] Basic Kademlia DHT implementation.
- [x] XOR distance calculation.
- [x] Basic peer routing table and lookup.
- [x] CPU-based task routing.
- [x] Gossip data integration testing.
- [x] CPU task router unit tests.
- [x] Performance testing.
- [x] Peer availability testing.
- [x] TLS/SSL secure communication implementation.
- [x] SSL context configuration.
- [x] Certificate generation and verification.
- [x] TLS client and server implementation.
- [x] Invalid certificate and connection error testing.
- [x] Project documentation.

## Future Enhancements

- Complete integration of all networking and routing modules.
- Integrate TLS security into actual peer-to-peer node communication.
- Implement remote task execution between peer nodes.
- Add automatic task reassignment when a peer becomes unavailable.
- Improve fault tolerance and recovery.
- Expand resource monitoring beyond CPU utilization.
- Perform larger-scale distributed network testing.

## Expected Applications

- Distributed computing systems.
- Edge computing environments.
- Peer-to-peer resource sharing.
- Decentralized task processing.
- Resource-aware workload distribution.

## Project Information

**Project Name:** MeshWeaver

**Project Type:** Distributed Computing / Peer-to-Peer System

**Programming Language:** Python

**Testing Framework:** Pytest