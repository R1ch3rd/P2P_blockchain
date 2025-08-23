import streamlit as st
import requests
import json
import time
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Any

# Page configuration
st.set_page_config(
    page_title="P2P Blockchain Dashboard",
    page_icon="⛓️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .node-status {
        padding: 0.5rem;
        border-radius: 0.25rem;
        margin: 0.25rem 0;
    }
    .node-online {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
    }
    .node-offline {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

class BlockchainDashboard:
    def __init__(self):
        self.default_nodes = [
            "http://localhost:5000",
            "http://localhost:5001", 
            "http://localhost:5002",
            "http://localhost:5003"
        ]
        
        # Initialize session state
        if 'nodes' not in st.session_state:
            st.session_state.nodes = self.default_nodes.copy()
        if 'selected_node' not in st.session_state:
            st.session_state.selected_node = self.default_nodes[0]
        if 'auto_refresh' not in st.session_state:
            st.session_state.auto_refresh = True
    
    def fetch_node_data(self, node_url: str) -> Dict[str, Any]:
        """Fetch data from a blockchain node - optimized version"""
        try:
            # Single request with shorter timeout - /info has most needed data
            info_response = requests.get(f"{node_url}/info", timeout=2)
            info_data = info_response.json()
            
            # Only get full blockchain if we need transaction details
            # For dashboard overview, node info is sufficient
            return {
                'status': 'online',
                'info': info_data,
                'blockchain': {'chain': [], 'pending_transactions': []},  # Minimal data
                'url': node_url
            }
        except Exception as e:
            return {
                'status': 'offline',
                'error': str(e),
                'url': node_url
            }
    
    def fetch_detailed_blockchain(self, node_url: str) -> Dict[str, Any]:
        """Fetch full blockchain data only when needed"""
        try:
            response = requests.get(f"{node_url}/blockchain", timeout=3)
            return response.json()
        except Exception:
            return {'chain': [], 'pending_transactions': []}
    
    def render_sidebar(self):
        """Render the sidebar with controls"""
        st.sidebar.title("⛓️ Blockchain Control Panel")
        
        # Auto-refresh toggle
        st.session_state.auto_refresh = st.sidebar.checkbox(
            "Auto Refresh (30s)", 
            value=st.session_state.auto_refresh
        )
        
        # Manual refresh button
        if st.sidebar.button("🔄 Refresh Now"):
            st.rerun()
        
        st.sidebar.divider()
        
        # Node management
        st.sidebar.subheader("📡 Node Management")
        
        # Add custom node
        with st.sidebar.expander("Add Custom Node"):
            custom_node = st.text_input("Node URL", placeholder="http://localhost:5004")
            if st.button("Add Node") and custom_node:
                if custom_node not in st.session_state.nodes:
                    st.session_state.nodes.append(custom_node)
                    st.success(f"Added {custom_node}")
                    st.rerun()
        
        # Node selection
        st.session_state.selected_node = st.sidebar.selectbox(
            "Select Primary Node",
            st.session_state.nodes,
            index=st.session_state.nodes.index(st.session_state.selected_node) 
            if st.session_state.selected_node in st.session_state.nodes else 0
        )
        
        st.sidebar.divider()
        
        # Quick actions
        st.sidebar.subheader("⚡ Quick Actions")
        
        # Mining section
        if st.sidebar.button("⛏️ Start Mining"):
            try:
                response = requests.post(f"{st.session_state.selected_node}/mine", 
                                       json={'mining_address': 'dashboard_miner'})
                if response.status_code == 200:
                    st.sidebar.success("Mining started!")
                else:
                    st.sidebar.error("Mining failed!")
            except Exception as e:
                st.sidebar.error(f"Error: {e}")
        
        # Sync with peers
        if st.sidebar.button("🔄 Sync with Peers"):
            try:
                response = requests.post(f"{st.session_state.selected_node}/sync")
                result = response.json()
                if result.get('replaced'):
                    st.sidebar.success("Chain updated!")
                else:
                    st.sidebar.info("Chain already up to date")
            except Exception as e:
                st.sidebar.error(f"Sync error: {e}")
    
    def render_network_overview(self, nodes_data: List[Dict]):
        """Render network overview"""
        st.header("🌐 Network Overview")
        
        # Network metrics
        online_nodes = [n for n in nodes_data if n['status'] == 'online']
        offline_nodes = [n for n in nodes_data if n['status'] == 'offline']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Nodes", len(nodes_data))
        with col2:
            st.metric("Online Nodes", len(online_nodes))
        with col3:
            st.metric("Offline Nodes", len(offline_nodes))
        with col4:
            if online_nodes:
                max_chain_length = max(n['info']['blockchain_info']['length'] for n in online_nodes)
                st.metric("Max Chain Length", max_chain_length)
        
        # Node status grid
        st.subheader("📡 Node Status")
        
        node_cols = st.columns(min(len(nodes_data), 4))
        for i, node_data in enumerate(nodes_data):
            with node_cols[i % 4]:
                status_class = "node-online" if node_data['status'] == 'online' else "node-offline"
                status_icon = "🟢" if node_data['status'] == 'online' else "🔴"
                
                st.markdown(f"""
                <div class="node-status {status_class}" style="color: black;">
                    <strong>{status_icon} Node {node_data['url'].split(':')[-1]}</strong><br>
                    Status: {node_data['status'].title()}<br>
                    {f"Chain: {node_data['info']['blockchain_info']['length']} blocks" if node_data['status'] == 'online' else f"Error: {node_data.get('error', 'Unknown')[:30]}..."}
                </div>
                """, unsafe_allow_html=True)

    
    def render_blockchain_view(self, primary_node_data: Dict):
        """Render detailed blockchain view"""
        if primary_node_data['status'] == 'offline':
            st.error(f"Primary node is offline: {primary_node_data.get('error')}")
            return
        
        # Fetch detailed blockchain data only when viewing this tab
        node_url = primary_node_data['url']
        
        with st.spinner("Loading blockchain details..."):
            blockchain = self.fetch_detailed_blockchain(node_url)
        
        node_info = primary_node_data['info']
        
        st.header(f"⛓️ Blockchain Details - Node {primary_node_data['url'].split(':')[-1]}")
        
        # Blockchain metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Chain Length", len(blockchain.get('chain', [])))
        with col2:
            st.metric("Difficulty", blockchain.get('difficulty', 'N/A'))
        with col3:
            st.metric("Pending Transactions", len(blockchain.get('pending_transactions', [])))
        with col4:
            mining_status = "🟡 Mining" if node_info['is_mining'] else "⚪ Idle"
            st.metric("Mining Status", mining_status)
        
        # Chain visualization
        if blockchain.get('chain'):
            st.subheader("📊 Chain Visualization")
            
            # Prepare data for visualization
            blocks_data = []
            for block in blockchain['chain']:
                blocks_data.append({
                    'Index': block['index'],
                    'Timestamp': datetime.fromtimestamp(block['timestamp']),
                    'Transactions': len(block['transactions']),
                    'Hash': block['hash'][:16] + "...",
                    'Nonce': block['nonce']
                })
            
            df = pd.DataFrame(blocks_data)
            
            # Block timeline
            fig = px.scatter(df, x='Timestamp', y='Index', size='Transactions',
                           hover_data=['Hash', 'Nonce'],
                           title="Block Timeline")
            fig.update_traces(marker=dict(line=dict(width=2, color='DarkSlateGrey')))
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent blocks table
        st.subheader("📋 Recent Blocks")
        if blockchain.get('chain'):
            recent_blocks = blockchain['chain'][-5:]  # Last 5 blocks
            
            blocks_df = pd.DataFrame([
                {
                    'Index': block['index'],
                    'Hash': block['hash'][:20] + "...",
                    'Transactions': len(block['transactions']),
                    'Nonce': block['nonce'],
                    'Timestamp': datetime.fromtimestamp(block['timestamp']).strftime('%H:%M:%S')
                }
                for block in recent_blocks
            ])
            
            st.dataframe(blocks_df, use_container_width=True)
        
        # Pending transactions
        if blockchain.get('pending_transactions'):
            st.subheader("⏳ Pending Transactions")
            pending_df = pd.DataFrame([
                {
                    'From': tx['sender'],
                    'To': tx['recipient'],
                    'Amount': tx['amount'],
                    'Time': datetime.fromtimestamp(tx['timestamp']).strftime('%H:%M:%S')
                }
                for tx in blockchain['pending_transactions']
            ])
            st.dataframe(pending_df, use_container_width=True)
    
    def render_transaction_interface(self, primary_node_data: Dict):
        """Render transaction creation interface"""
        st.header("💸 Create Transaction")
        
        if primary_node_data['status'] == 'offline':
            st.error("Cannot create transactions - primary node is offline")
            return
        
        with st.form("transaction_form"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                sender = st.text_input("From Address", value="Alice")
            with col2:
                recipient = st.text_input("To Address", value="Bob")
            with col3:
                amount = st.number_input("Amount", min_value=0.01, value=10.0, step=0.01)
            
            submitted = st.form_submit_button("💰 Send Transaction")
            
            if submitted:
                try:
                    response = requests.post(
                        f"{st.session_state.selected_node}/transactions/new",
                        json={
                            'sender': sender,
                            'recipient': recipient,
                            'amount': amount
                        }
                    )
                    
                    if response.status_code == 201:
                        st.success(f"Transaction sent: {sender} → {recipient} ({amount} coins)")
                    else:
                        st.error(f"Transaction failed: {response.json().get('error')}")
                
                except Exception as e:
                    st.error(f"Error sending transaction: {e}")
        
        # Balance checker
        st.subheader("💰 Check Balance")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            address = st.text_input("Address to check", value="Alice")
        with col2:
            st.write("")  # Spacing
            if st.button("Check Balance"):
                try:
                    response = requests.get(f"{st.session_state.selected_node}/balance/{address}")
                    balance_data = response.json()
                    st.metric(f"Balance for {address}", f"{balance_data['balance']:.2f} coins")
                except Exception as e:
                    st.error(f"Error checking balance: {e}")
    
    def render_network_analysis(self, nodes_data: List[Dict]):
        """Render network analysis and consensus view"""
        st.header("🔍 Network Analysis")
        
        online_nodes = [n for n in nodes_data if n['status'] == 'online']
        
        if not online_nodes:
            st.warning("No online nodes available for analysis")
            return
        
        # Chain length comparison (use node info instead of full blockchain)
        st.subheader("📏 Chain Length Comparison")
        
        chain_data = []
        for node in online_nodes:
            port = node['url'].split(':')[-1]
            chain_length = node['info']['blockchain_info']['length']
            chain_data.append({'Node': f"Port {port}", 'Chain Length': chain_length})
        
        df = pd.DataFrame(chain_data)
        fig = px.bar(df, x='Node', y='Chain Length', title="Chain Length by Node")
        st.plotly_chart(fig, use_container_width=True)
        
        # Consensus status
        chain_lengths = [node['info']['blockchain_info']['length'] for node in online_nodes]
        max_length = max(chain_lengths)
        consensus_nodes = sum(1 for length in chain_lengths if length == max_length)
        
        st.subheader("🤝 Consensus Status")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Longest Chain", max_length)
        with col2:
            st.metric("Nodes in Consensus", f"{consensus_nodes}/{len(online_nodes)}")
        with col3:
            consensus_pct = (consensus_nodes / len(online_nodes)) * 100
            st.metric("Consensus %", f"{consensus_pct:.1f}%")
        
        # Network topology
        st.subheader("🕸️ Network Connections")
        for node in online_nodes:
            port = node['url'].split(':')[-1]
            peers = node['info']['peers']
            peer_ports = [p.split(':')[-1] for p in peers]
            st.write(f"**Node {port}** → Connected to: {', '.join(peer_ports) if peer_ports else 'No peers'}")
    
    def run(self):
        """Main dashboard runner"""
        st.title("⛓️ P2P Blockchain Network Dashboard")
        
        # Render sidebar
        self.render_sidebar()
        
        # Auto-refresh logic (moved after sidebar to avoid conflicts)
        if st.session_state.auto_refresh:
            # Use st.empty() to control refresh timing
            if 'refresh_counter' not in st.session_state:
                st.session_state.refresh_counter = 0
            
            st.session_state.refresh_counter += 1
            if st.session_state.refresh_counter >= 100:  # Refresh every ~30 seconds
                st.session_state.refresh_counter = 0
                st.rerun()
        
        # Fetch data from all nodes (parallel requests for speed)
        try:
            with st.spinner("Fetching node data..."):
                import concurrent.futures
                import threading
                
                nodes_data = []
                
                # Use thread pool for parallel requests
                with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                    future_to_node = {
                        executor.submit(self.fetch_node_data, node_url): node_url 
                        for node_url in st.session_state.nodes
                    }
                    
                    for future in concurrent.futures.as_completed(future_to_node):
                        node_data = future.result()
                        nodes_data.append(node_data)
                
        except Exception as e:
            st.error(f"Error fetching data: {e}")
            nodes_data = []
        
        # Get primary node data
        primary_node_data = None
        if nodes_data:
            primary_node_data = next(
                (n for n in nodes_data if n['url'] == st.session_state.selected_node),
                nodes_data[0]
            )
        
        # Show data fetch results
        online_nodes = [n for n in nodes_data if n['status'] == 'online']
        if not online_nodes:
            st.error("⚠️ No blockchain nodes are responding. Make sure nodes are running on ports 5000, 5001, 5002.")
            st.info("Run: `python blockchain\\node.py --port 5000` in separate terminals")
            return
        
        # Main content tabs
        tab1, tab2, tab3, tab4 = st.tabs(["🌐 Network", "⛓️ Blockchain", "💸 Transactions", "🔍 Analysis"])
        
        with tab1:
            self.render_network_overview(nodes_data)
        
        with tab2:
            if primary_node_data:
                self.render_blockchain_view(primary_node_data)
        
        with tab3:
            if primary_node_data:
                self.render_transaction_interface(primary_node_data)
        
        with tab4:
            self.render_network_analysis(nodes_data)
        
        # Footer with last update time
        st.markdown("---")
        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    dashboard = BlockchainDashboard()
    dashboard.run()