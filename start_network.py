#!/usr/bin/env python3
"""
P2P Blockchain Network Startup Script

This script helps launch multiple blockchain nodes and optionally the dashboard.
Usage:
    python start_network.py --nodes 4 --dashboard
    python start_network.py --port 5000 --peers http://localhost:5001
"""

import argparse
import subprocess
import sys
import time
import os
import signal
import threading
from typing import List

class NetworkManager:
    def __init__(self):
        self.processes: List[subprocess.Popen] = []
        self.base_port = 5000
        
    def start_node(self, port: int, peers: List[str] = None) -> subprocess.Popen:
        """Start a single blockchain node"""
        cmd = [sys.executable, "blockchain/node.py", "--port", str(port)]
        
        if peers:
            cmd.extend(["--peers"] + peers)
        
        print(f"🚀 Starting node on port {port}...")
        
        # Start the node process
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Start output monitoring in separate thread
        threading.Thread(
            target=self._monitor_process_output,
            args=(process, port),
            daemon=True
        ).start()
        
        self.processes.append(process)
        return process
    
    def _monitor_process_output(self, process: subprocess.Popen, port: int):
        """Monitor and display process output"""
        try:
            for line in iter(process.stdout.readline, ''):
                if line.strip():
                    print(f"[Node {port}] {line.strip()}")
        except:
            pass
    
    def start_network(self, num_nodes: int = 3) -> List[int]:
        """Start a network of interconnected nodes"""
        print(f"🌐 Starting P2P blockchain network with {num_nodes} nodes...")
        
        # Start first node (genesis node)
        first_port = self.base_port
        self.start_node(first_port)
        
        # Wait a moment for first node to start
        time.sleep(3)
        
        # Start remaining nodes and connect them to the first node
        ports = [first_port]
        for i in range(1, num_nodes):
            port = self.base_port + i
            peers = [f"http://localhost:{first_port}"]
            self.start_node(port, peers)
            ports.append(port)
            time.sleep(2)  # Stagger startup
        
        print(f"✅ Network started! Nodes running on ports: {ports}")
        return ports
    
    def start_dashboard(self):
        """Start the Streamlit dashboard"""
        print("📊 Starting Streamlit dashboard...")
        
        cmd = [sys.executable, "-m", "streamlit", "run", "dashboard.py", "--server.port", "8501"]
        
        dashboard_process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        self.processes.append(dashboard_process)
        
        # Give dashboard time to start
        time.sleep(3)
        print("✅ Dashboard started at http://localhost:8501")
        
        return dashboard_process
    
    def shutdown_network(self):
        """Gracefully shutdown all processes"""
        print("\n🛑 Shutting down network...")
        
        for process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            except:
                pass
        
        print("✅ Network shutdown complete")
    
    def wait_for_interrupt(self):
        """Wait for user interrupt and handle shutdown"""
        try:
            print("\n" + "="*60)
            print("🎉 P2P Blockchain Network is running!")
            print("📊 Open http://localhost:8501 for the dashboard")
            print("🔧 Node APIs available on ports 5000, 5001, 5002...")
            print("⚡ Press Ctrl+C to shutdown the network")
            print("="*60 + "\n")
            
            # Keep main thread alive
            while True:
                time.sleep(1)
                
        except KeyboardInterrupt:
            pass
        finally:
            self.shutdown_network()

def create_demo_transactions(port: int = 5000):
    """Create some demo transactions for testing"""
    import requests
    import time
    
    print("💰 Creating demo transactions...")
    
    demo_transactions = [
        {"sender": "Alice", "recipient": "Bob", "amount": 50},
        {"sender": "Bob", "recipient": "Charlie", "amount": 25},
        {"sender": "Charlie", "recipient": "Alice", "amount": 10},
        {"sender": "Alice", "recipient": "Charlie", "amount": 15},
    ]
    
    for tx in demo_transactions:
        try:
            response = requests.post(
                f"http://localhost:{port}/transactions/new",
                json=tx,
                timeout=5
            )
            if response.status_code == 201:
                print(f"✅ Transaction: {tx['sender']} → {tx['recipient']} ({tx['amount']} coins)")
            time.sleep(1)
        except Exception as e:
            print(f"❌ Failed to create transaction: {e}")

def run_demo_sequence(manager: NetworkManager, ports: List[int]):
    """Run a demonstration sequence"""
    print("\n🎭 Running demo sequence...")
    
    # Wait for network to stabilize
    time.sleep(5)
    
    # Create demo transactions
    create_demo_transactions(ports[0])
    
    # Trigger mining on different nodes
    import requests
    for i, port in enumerate(ports[:2]):  # Mine on first 2 nodes
        try:
            response = requests.post(
                f"http://localhost:{port}/mine",
                json={"mining_address": f"Miner_{port}"}
            )
            if response.status_code == 200:
                print(f"⛏️ Started mining on node {port}")
            time.sleep(10)  # Wait between mining attempts
        except Exception as e:
            print(f"❌ Mining failed on port {port}: {e}")

def main():
    parser = argparse.ArgumentParser(description="P2P Blockchain Network Manager")
    
    # Single node mode
    parser.add_argument("--port", type=int, help="Run single node on specific port")
    parser.add_argument("--peers", nargs="*", help="Peer URLs for single node")
    
    # Network mode
    parser.add_argument("--nodes", type=int, default=3, help="Number of nodes to start (default: 3)")
    parser.add_argument("--dashboard", action="store_true", help="Start Streamlit dashboard")
    parser.add_argument("--demo", action="store_true", help="Run demo sequence with transactions")
    parser.add_argument("--base-port", type=int, default=5000, help="Base port for network (default: 5000)")
    
    args = parser.parse_args()
    
    manager = NetworkManager()
    manager.base_port = args.base_port
    
    # Setup signal handler for graceful shutdown
    signal.signal(signal.SIGINT, lambda s, f: manager.shutdown_network())
    
    try:
        if args.port:
            # Single node mode
            print(f"🔧 Starting single node mode on port {args.port}")
            manager.start_node(args.port, args.peers or [])
            
        else:
            # Network mode
            ports = manager.start_network(args.nodes)
            
            if args.dashboard:
                manager.start_dashboard()
            
            if args.demo:
                # Run demo in background thread
                threading.Thread(
                    target=run_demo_sequence,
                    args=(manager, ports),
                    daemon=True
                ).start()
        
        # Wait for interrupt
        manager.wait_for_interrupt()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        manager.shutdown_network()
        sys.exit(1)

if __name__ == "__main__":
    main()