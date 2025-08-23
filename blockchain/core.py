import hashlib
import json
import time
from typing import List, Dict, Any, Optional

class Transaction:
    """Represents a blockchain transaction"""
    
    def __init__(self, sender: str, recipient: str, amount: float, timestamp: float = None):
        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.timestamp = timestamp or time.time()
        self.transaction_id = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calculate the hash of the transaction"""
        transaction_string = f"{self.sender}{self.recipient}{self.amount}{self.timestamp}"
        return hashlib.sha256(transaction_string.encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert transaction to dictionary"""
        return {
            'sender': self.sender,
            'recipient': self.recipient,
            'amount': self.amount,
            'timestamp': self.timestamp,
            'transaction_id': self.transaction_id
        }
    
    def is_valid(self) -> bool:
        """Basic transaction validation"""
        return (
            self.sender != self.recipient and
            self.amount > 0 and
            len(self.sender) > 0 and
            len(self.recipient) > 0
        )

class Block:
    """Represents a block in the blockchain"""
    
    def __init__(self, index: int, transactions: List[Transaction], 
                 previous_hash: str, timestamp: float = None):
        self.index = index
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.timestamp = timestamp or time.time()
        self.nonce = 0
        self.hash = None
        
    def calculate_hash(self) -> str:
        """Calculate the hash of the block"""
        # Convert transactions to strings for hashing
        transactions_string = ''.join([json.dumps(tx.to_dict(), sort_keys=True) 
                                     for tx in self.transactions])
        
        block_string = f"{self.index}{transactions_string}{self.previous_hash}{self.timestamp}{self.nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int = 4) -> None:
        """Mine the block using proof-of-work"""
        target = "0" * difficulty
        start_time = time.time()
        
        print(f"⛏️  Mining block {self.index}...")
        
        while not self.hash or not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()
            
            # Progress indicator
            if self.nonce % 10000 == 0:
                print(f"   Trying nonce: {self.nonce}, hash: {self.hash[:20]}...")
        
        mining_time = time.time() - start_time
        print(f"✅ Block {self.index} mined! Hash: {self.hash}")
        print(f"   Nonce: {self.nonce}, Time: {mining_time:.2f}s")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert block to dictionary"""
        return {
            'index': self.index,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'nonce': self.nonce,
            'hash': self.hash
        }
    
    def is_valid(self, previous_block=None, difficulty: int = 4) -> bool:
        """Validate the block"""
        # Check if hash is correct
        if self.hash != self.calculate_hash():
            return False
        
        # Check proof of work
        if not self.hash.startswith("0" * difficulty):
            return False
        
        # Check previous hash link
        if previous_block and self.previous_hash != previous_block.hash:
            return False
        
        # Validate all transactions
        for tx in self.transactions:
            if not tx.is_valid():
                return False
        
        return True

class Blockchain:
    """The main blockchain class"""
    
    def __init__(self, difficulty: int = 4):
        self.chain: List[Block] = []
        self.difficulty = difficulty
        self.pending_transactions: List[Transaction] = []
        self.mining_reward = 10.0
        self.node_id = None
        
        # Create genesis block
        self.create_genesis_block()
    
    def create_genesis_block(self) -> None:
        """Create the first block in the chain"""
        genesis_transactions = [
            Transaction("Genesis", "Genesis", 0, time.time())
        ]
        genesis_block = Block(0, genesis_transactions, "0")
        genesis_block.mine_block(self.difficulty)
        self.chain.append(genesis_block)
        print("🎯 Genesis block created!")
    
    def get_latest_block(self) -> Block:
        """Get the last block in the chain"""
        return self.chain[-1]
    
    def add_transaction(self, transaction: Transaction) -> bool:
        """Add a transaction to the pending pool"""
        if transaction.is_valid():
            # Check if sender has sufficient balance (except for mining rewards)
            if transaction.sender != "Mining_Reward":
                sender_balance = self.get_balance(transaction.sender)
                if sender_balance < transaction.amount:
                    print(f"❌ Insufficient balance for {transaction.sender}")
                    return False
            
            self.pending_transactions.append(transaction)
            print(f"📝 Transaction added: {transaction.sender} -> {transaction.recipient}: {transaction.amount}")
            return True
        return False
    
    def mine_pending_transactions(self, mining_reward_address: str) -> Block:
        """Mine all pending transactions"""
        if not self.pending_transactions:
            print("❌ No pending transactions to mine")
            return None
        
        # Add mining reward transaction
        reward_transaction = Transaction("Mining_Reward", mining_reward_address, 
                                       self.mining_reward, time.time())
        self.pending_transactions.append(reward_transaction)
        
        # Create new block
        new_block = Block(
            len(self.chain),
            self.pending_transactions.copy(),
            self.get_latest_block().hash
        )
        
        # Mine the block
        new_block.mine_block(self.difficulty)
        
        # Add to chain and clear pending transactions
        self.chain.append(new_block)
        self.pending_transactions = []
        
        return new_block
    
    def get_balance(self, address: str) -> float:
        """Calculate the balance for an address"""
        balance = 0.0
        
        for block in self.chain:
            for transaction in block.transactions:
                if transaction.sender == address:
                    balance -= transaction.amount
                if transaction.recipient == address:
                    balance += transaction.amount
        
        return balance
    
    def is_chain_valid(self) -> bool:
        """Validate the entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            if not current_block.is_valid(previous_block, self.difficulty):
                return False
        
        return True
    
    def replace_chain(self, new_chain: List[Dict]) -> bool:
        """Replace chain if the new one is longer and valid"""
        # Convert dictionaries back to Block objects
        converted_chain = []
        for block_data in new_chain:
            transactions = []
            for tx_data in block_data['transactions']:
                tx = Transaction(
                    tx_data['sender'], 
                    tx_data['recipient'], 
                    tx_data['amount'], 
                    tx_data['timestamp']
                )
                transactions.append(tx)
            
            block = Block(
                block_data['index'],
                transactions,
                block_data['previous_hash'],
                block_data['timestamp']
            )
            block.nonce = block_data['nonce']
            block.hash = block_data['hash']
            converted_chain.append(block)
        
        # Validate the new chain
        temp_blockchain = Blockchain(self.difficulty)
        temp_blockchain.chain = converted_chain
        
        if (len(converted_chain) > len(self.chain) and 
            temp_blockchain.is_chain_valid()):
            self.chain = converted_chain
            print(f"🔄 Chain replaced! New length: {len(self.chain)}")
            return True
        
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert blockchain to dictionary for JSON serialization"""
        return {
            'chain': [block.to_dict() for block in self.chain],
            'difficulty': self.difficulty,
            'pending_transactions': [tx.to_dict() for tx in self.pending_transactions],
            'mining_reward': self.mining_reward
        }
    
    def get_chain_info(self) -> Dict[str, Any]:
        """Get summary information about the blockchain"""
        return {
            'length': len(self.chain),
            'difficulty': self.difficulty,
            'pending_transactions': len(self.pending_transactions),
            'latest_block_hash': self.get_latest_block().hash,
            'is_valid': self.is_chain_valid()
        }