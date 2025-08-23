![P2P Blockchain Network Analysis Tab](image.png)
![P2P Blockchain Network Network Tab](image2.png)
# P2P Blockchain Network Simulation

A comprehensive peer-to-peer blockchain implementation with a Streamlit dashboard for educational purposes. This project demonstrates core blockchain concepts including mining, consensus algorithms, and distributed networking.

## 🎯 Features

### Core Blockchain Features
- ✅ Complete blockchain implementation with transactions, blocks, and chain validation
- ✅ Proof-of-Work mining with adjustable difficulty
- ✅ Transaction validation and balance checking
- ✅ Merkle tree-like transaction hashing

### P2P Network Features
- ✅ Multi-node simulation with Flask REST APIs
- ✅ Automatic peer discovery and registration
- ✅ Longest chain consensus algorithm
- ✅ Real-time blockchain synchronization
- ✅ Network resilience and conflict resolution

### Dashboard Features
- ✅ Real-time Streamlit dashboard
- ✅ Live blockchain monitoring
- ✅ Network topology visualization
- ✅ Interactive transaction creation
- ✅ Mining controls and balance checking
- ✅ Consensus status tracking

## 📁 Project Structure

```
p2p_blockchain/
├── blockchain/
│   ├── core.py              # Blockchain, Block, Transaction classes
│   └── node.py              # Flask P2P node implementation
├── dashboard.py             # Streamlit dashboard
├── start_network.py         # Network management script
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project files
cd p2p_blockchain

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the Network

**Option A: Automatic Network Setup (Recommended)**
```bash
# Start 3 nodes + dashboard
python start_network.py --nodes 3 --dashboard

# Start 4 nodes + dashboard + demo transactions
python start_network.py --nodes 4 --dashboard --demo
```

**Option B: Manual Node Setup**
```bash
# Terminal 1: Start first node
python start_network.py --port 5000

# Terminal 2: Start second node (connects to first)
python start_network.py --port 5001 --peers http://localhost:5000

# Terminal 3: Start third node
python start_network.py --port 5002 --peers http://localhost:5000

# Terminal 4: Start dashboard
streamlit run dashboard.py
```

### 3. Access the Dashboard

Open your browser and go to: **http://localhost:8501**

## 🎮 Using the System

### Dashboard Overview

The Streamlit dashboard provides four main tabs:

#### 🌐 Network Tab
- View all connected nodes and their status
- Monitor network health and connectivity
- See real-time node statistics
![Description](assets/image2.png)

#### ⛓️ Blockchain Tab
- Examine the complete blockchain
- View recent blocks and transactions
- Monitor mining activity and chain metrics

#### 💸 Transactions Tab
- Create and send new transactions
- Check account balances
- View pending transaction pool

#### 🔍 Analysis Tab
- Compare chain lengths across nodes
- Monitor consensus status
- Analyze network topology
![Description](assets/image.png)

### API Endpoints

Each node exposes REST API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/info` | GET | Node information and status |
| `/blockchain` | GET | Complete blockchain data |
| `/chain` | GET | Just the chain blocks |
| `/transactions/new` | POST | Add new transaction |
| `/mine` | POST | Start mining process |
| `/balance/<address>` | GET | Get balance for address |
| `/peers/register` | POST | Register new peer |
| `/consensus` | POST | Trigger consensus check |
| `/sync` | POST | Sync with peer nodes |

### Example API Usage

```bash
# Check node info
curl http://localhost:5000/info

# Create transaction
curl -X POST http://localhost:5000/transactions/new \
  -H "Content-Type: application/json" \
  -d '{"sender":"Alice","recipient":"Bob","amount":50}'

# Start mining
curl -X POST http://localhost:5000/mine \
  -H "Content-Type: application/json" \
  -d '{"mining_address":"Miner1"}'

# Check balance
curl http://localhost:5000/balance/Alice
```

## 🧪 Testing Blockchain Features

### 1. Basic Transaction Flow
1. Start the network with dashboard
2. Create transactions in the dashboard
3. Mine blocks to confirm transactions
4. Check balances to verify transfers

### 2. Mining Competition
1. Start multiple nodes
2. Create several transactions
3. Start mining on different nodes simultaneously
4. Observe which node mines the block first

### 3. Network Consensus
1. Start 3+ nodes
2. Temporarily disconnect one node
3. Mine blocks on the connected nodes
4. Reconnect the isolated node
5. Watch consensus resolution (longest chain wins)

### 4. Network Resilience
1. Start network with 4 nodes
2. Stop 1-2 nodes during operation
3. Continue creating transactions and mining
4. Restart stopped nodes and observe sync

## 🔧 Advanced Configuration

### Custom Network Setup

```bash
# Start nodes on custom ports
python start_network.py --base-port 6000 --nodes 5

# Connect to existing network
python start_network.py --port 7000 --peers http://localhost:5000 http://localhost:5001
```

### Mining Difficulty

Edit `blockchain/core.py` to adjust mining difficulty:
```python
class Blockchain:
    def __init__(self, difficulty: int = 4):  # Change this value
```

- `difficulty=2`: Very fast mining (~seconds)
- `difficulty=4`: Moderate mining (~10-30 seconds)  
- `difficulty=6`: Slow mining (~minutes)

### Network Auto-Sync

Nodes automatically sync every 30 seconds. To change this:
```python
# In blockchain/node.py
node.start_auto_sync(interval=60)  # Sync every 60 seconds
```

### Console Output
```
🚀 Node abc12345 initialized on port 5000
🎯 Genesis block created!
⛏️ Mining block 1...
   Trying nonce: 10000, hash: 0001a2b3c4d5e6f7g8h9...
✅ Block 1 mined! Hash: 0000a1b2c3d4e5f6g7h8i9j0
   Nonce: 15847, Time: 12.34s
🤝 New peer registered: http://localhost:5001
```

### Dashboard Metrics
- **Chain Length**: Number of blocks in the blockchain
- **Difficulty**: Current mining difficulty level
- **Pending Transactions**: Unconfirmed transactions waiting to be mined
- **Mining Status**: Whether the node is currently mining
- **Consensus %**: Percentage of nodes agreeing on the longest chain

## 🚨 Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# Find and kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

**Node Connection Issues**
- Ensure nodes are started in correct order
- Check firewall settings
- Verify port numbers in peer URLs

**Dashboard Not Loading**
- Check if Streamlit is installed: `pip install streamlit`
- Ensure port 8501 is available
- Try accessing http://localhost:8501 directly

**Mining Too Slow/Fast**
- Adjust difficulty in `blockchain/core.py`
- Lower difficulty (2-3) for demos
- Higher difficulty (5-6) for realistic simulation

### Debug Mode

Start nodes with debug output:
```bash
python blockchain/node.py --port 5000 --debug
```

### Key Blockchain Concepts Used

1. **Cryptographic Hashing**: Each block and transaction uses SHA-256
2. **Proof of Work**: Mining requires finding hash with specific prefix
3. **Chain Integrity**: Each block references previous block's hash
4. **Distributed Consensus**: Longest valid chain wins conflicts
5. **Peer-to-Peer Network**: Nodes communicate without central authority
6. **Transaction Validation**: Balance checking and signature verification