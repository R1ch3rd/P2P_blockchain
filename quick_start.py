#!/usr/bin/env python3
"""Quick Start Script for P2P Blockchain"""

import subprocess
import sys
import time

def main():
    print("P2P Blockchain Quick Start")
    print("="*50)
    
    choice = input("""
Choose an option:
1. Start 3-node network with dashboard
2. Start 4-node network with demo
3. Start single node (port 5000)
4. Start dashboard only
5. Exit

Enter choice (1-5): """)
    
    if choice == "1":
        print("Starting 3-node network with dashboard...")
        subprocess.run([sys.executable, "start_network.py", "--nodes", "3", "--dashboard"])
    
    elif choice == "2":
        print("Starting 4-node network with demo...")
        subprocess.run([sys.executable, "start_network.py", "--nodes", "4", "--dashboard", "--demo"])
    
    elif choice == "3":
        print("Starting single node on port 5000...")
        subprocess.run([sys.executable, "start_network.py", "--port", "5000"])
    
    elif choice == "4":
        print("Starting dashboard only...")
        subprocess.run([sys.executable, "-m", "streamlit", "run", "dashboard.py"])
    
    elif choice == "5":
        print("Goodbye!")
        sys.exit(0)
    
    else:
        print("Invalid choice. Please try again.")
        main()

if __name__ == "__main__":
    main()
