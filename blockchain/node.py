from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import threading
import time
import uuid
from typing import Set, Dict, Any
import sys
import os

# Add the blockchain module to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core import Blockchain, Transaction

class BlockchainNode:
    """A P2P blockchain node"""
    
    def __init__(self, port: int):
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for cross-origin requests
        
        self.port = port
        self.node_id = str(uuid.uuid4())
        self.blockchain = Blockchain()
        self.blockchain.node_id = self.node_id
        self.peers: Set[str] = set()
        self.is_mining = False
        
        # Setup routes
        self.setup_routes()
        
        print(f"🚀 Node {self.node_id[:8]} initialized on port {port}")
    
    def setup_routes(self):
        """Setup Flask routes for the node"""
        
        @self.app.route('/info', methods=['GET'])
        def get_node_info():
            """Get basic node information"""
            return jsonify({
                'node_id': self.node_id,
                'port': self.port,
                'peers': list(self.peers),
                'blockchain_info': self.blockchain.get_chain_info(),
                'is_mining': self.is_mining
            })
        
        @self.app.route('/blockchain', methods=['GET'])
        def get_blockchain():
            """Get the full blockchain"""
            return jsonify(self.blockchain.to_dict())
        
        @self.app.route('/chain', methods=['GET'])
        def get_chain():
            """Get just the chain without pending transactions"""
            return jsonify({
                'chain': [block.to_dict() for block in self.blockchain.chain],
                'length': len(self.blockchain.chain)
            })
        
        @self.app.route('/transactions/new', methods=['POST'])
        def new_transaction():
            """Add a new transaction"""
            data = request.get_json()
            
            if not data or not all(k in data for k in ('sender', 'recipient', 'amount')):
                return jsonify({'error': 'Missing transaction data'}), 400
            
            transaction = Transaction(
                data['sender'],
                data['recipient'],
                float(data['amount'])
            )
            
            if self.blockchain.add_transaction(transaction):
                # Broadcast transaction to peers
                self.broadcast_transaction(transaction)
                return jsonify({'message': 'Transaction added successfully'}), 201
            else:
                return jsonify({'error': 'Invalid transaction'}), 400
        
        @self.app.route('/mine', methods=['POST'])
        def mine():
            """Mine a new block"""
            if self.is_mining:
                return jsonify({'error': 'Node is already mining'}), 400
            
            # Extract mining address in the main thread
            data = request.get_json() or {}
            mining_address = data.get('mining_address', self.node_id)
            
            def mine_block():
                self.is_mining = True
                try:
                    new_block = self.blockchain.mine_pending_transactions(mining_address)
                    
                    if new_block:
                        # Broadcast the new block to peers
                        self.broadcast_block(new_block)
                        print(f"🎉 Block {new_block.index} mined and broadcasted!")
                    
                finally:
                    self.is_mining = False
            
            # Start mining in a separate thread
            threading.Thread(target=mine_block, daemon=True).start()
            return jsonify({'message': 'Mining started'}), 200
        
        @self.app.route('/balance/<address>', methods=['GET'])
        def get_balance(address):
            """Get balance for an address"""
            balance = self.blockchain.get_balance(address)
            return jsonify({'address': address, 'balance': balance})
        
        @self.app.route('/peers/register', methods=['POST'])
        def register_peer():
            """Register a new peer"""
            data = request.get_json()
            peer_url = data.get('peer_url')
            
            if peer_url and peer_url not in self.peers:
                self.peers.add(peer_url)
                print(f"🤝 New peer registered: {peer_url}")
                
                # Try to register back with the peer
                try:
                    response = requests.post(f"{peer_url}/peers/register", 
                                           json={'peer_url': f"http://localhost:{self.port}"},
                                           timeout=5)
                except:
                    pass  # Ignore registration failures
                
                return jsonify({'message': 'Peer registered successfully'}), 201
            
            return jsonify({'error': 'Invalid peer URL'}), 400
        
        @self.app.route('/peers', methods=['GET'])
        def get_peers():
            """Get list of registered peers"""
            return jsonify({'peers': list(self.peers)})
        
        @self.app.route('/consensus', methods=['POST'])
        def consensus():
            """Resolve conflicts using longest chain rule"""
            return jsonify(self.resolve_conflicts())
        
        @self.app.route('/sync', methods=['POST'])
        def sync_blockchain():
            """Manually trigger blockchain sync"""
            result = self.sync_with_peers()
            return jsonify(result)
        
        # Internal routes for P2P communication
        @self.app.route('/internal/transaction', methods=['POST'])
        def receive_transaction():
            """Receive transaction from peer"""
            data = request.get_json()
            transaction = Transaction(
                data['sender'],
                data['recipient'],
                data['amount'],
                data['timestamp']
            )
            
            if self.blockchain.add_transaction(transaction):
                return jsonify({'message': 'Transaction received'}), 200
            return jsonify({'error': 'Invalid transaction'}), 400
        
        @self.app.route('/internal/block', methods=['POST'])
        def receive_block():
            """Receive new block from peer"""
            block_data = request.get_json()
            
            # Simple validation - in real implementation, this would be more thorough
            if block_data['index'] == len(self.blockchain.chain):
                # This might be the next block, trigger a sync
                self.sync_with_peers()
                return jsonify({'message': 'Sync triggered'}), 200
            
            return jsonify({'message': 'Block received'}), 200
    
    def broadcast_transaction(self, transaction: Transaction):
        """Broadcast transaction to all peers"""
        transaction_data = transaction.to_dict()
        
        for peer in self.peers.copy():
            try:
                requests.post(f"{peer}/internal/transaction", 
                            json=transaction_data, timeout=5)
            except:
                # Remove unresponsive peers
                self.peers.discard(peer)
    
    def broadcast_block(self, block):
        """Broadcast new block to all peers"""
        block_data = block.to_dict()
        
        for peer in self.peers.copy():
            try:
                requests.post(f"{peer}/internal/block", 
                            json=block_data, timeout=5)
            except:
                # Remove unresponsive peers
                self.peers.discard(peer)
    
    def sync_with_peers(self) -> Dict[str, Any]:
        """Sync blockchain with peers"""
        max_length = len(self.blockchain.chain)
        best_chain = None
        
        for peer in self.peers.copy():
            try:
                response = requests.get(f"{peer}/chain", timeout=10)
                data = response.json()
                
                length = data['length']
                chain = data['chain']
                
                if length > max_length:
                    max_length = length
                    best_chain = chain
                    
            except Exception as e:
                print(f"❌ Failed to sync with {peer}: {e}")
                self.peers.discard(peer)
        
        if best_chain:
            if self.blockchain.replace_chain(best_chain):
                return {'message': f'Chain replaced with length {max_length}', 'replaced': True}
        
        return {'message': 'Chain is up to date', 'replaced': False}
    
    def resolve_conflicts(self) -> Dict[str, Any]:
        """Resolve conflicts by implementing longest chain consensus"""
        return self.sync_with_peers()
    
    def discover_and_register_peers(self, known_peers: list):
        """Discover and register with known peers"""
        for peer_url in known_peers:
            if peer_url != f"http://localhost:{self.port}":
                try:
                    # Register with peer
                    response = requests.post(f"{peer_url}/peers/register",
                                           json={'peer_url': f"http://localhost:{self.port}"},
                                           timeout=5)
                    
                    if response.status_code == 201:
                        self.peers.add(peer_url)
                        print(f"🔗 Connected to peer: {peer_url}")
                        
                        # Get peer's peers for network discovery
                        peers_response = requests.get(f"{peer_url}/peers", timeout=5)
                        if peers_response.status_code == 200:
                            peer_peers = peers_response.json()['peers']
                            for pp in peer_peers:
                                if pp not in self.peers and pp != f"http://localhost:{self.port}":
                                    self.discover_and_register_peers([pp])
                
                except Exception as e:
                    print(f"❌ Failed to connect to {peer_url}: {e}")
    
    def start_auto_sync(self, interval: int = 30):
        """Start automatic blockchain synchronization"""
        def auto_sync():
            while True:
                time.sleep(interval)
                if self.peers:
                    print("🔄 Auto-syncing with peers...")
                    self.sync_with_peers()
        
        threading.Thread(target=auto_sync, daemon=True).start()
        print(f"⏰ Auto-sync enabled (every {interval}s)")
    
    def run(self, debug=False):
        """Start the Flask node"""
        print(f"🌟 Starting blockchain node on port {self.port}")
        self.app.run(host='0.0.0.0', port=self.port, debug=debug, threaded=True)

def create_node(port: int, known_peers: list = None) -> BlockchainNode:
    """Factory function to create and configure a node"""
    node = BlockchainNode(port)
    
    # Connect to known peers
    if known_peers:
        def connect_peers():
            time.sleep(2)  # Give the node time to start
            node.discover_and_register_peers(known_peers)
            node.start_auto_sync()
        
        threading.Thread(target=connect_peers, daemon=True).start()
    
    return node

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Start a blockchain node')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the node on')
    parser.add_argument('--peers', nargs='*', help='Known peer URLs')
    
    args = parser.parse_args()
    
    known_peers = args.peers or []
    node = create_node(args.port, known_peers)
    node.run(debug=False)