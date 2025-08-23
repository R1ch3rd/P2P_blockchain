#!/usr/bin/env python3
"""
Project Setup Script for P2P Blockchain

This script helps organize the project files and install dependencies.
Run this after downloading all the project files.
"""

import os
import sys
import subprocess
import shutil

def create_directory_structure():
    """Create the required directory structure"""
    print("Creating directory structure...")
    
    # Create blockchain directory if it doesn't exist
    if not os.path.exists("blockchain"):
        os.makedirs("blockchain")
        print("   Created blockchain/ directory")
    
    # Create __init__.py for the blockchain package
    init_file = "blockchain/__init__.py"
    if not os.path.exists(init_file):
        with open(init_file, "w", encoding="utf-8") as f:
            f.write('"""P2P Blockchain Package"""\n')
        print("   Created blockchain/__init__.py")

def move_files_to_correct_locations():
    """Move files to their correct locations if needed"""
    print("Organizing files...")
    
    # Files that should be in the blockchain directory
    blockchain_files = ["core.py", "node.py"]
    
    for file in blockchain_files:
        if os.path.exists(file):
            dest = f"blockchain/{file}"
            if not os.path.exists(dest):
                shutil.move(file, dest)
                print(f"   Moved {file} to blockchain/{file}")

def install_dependencies():
    """Install required Python packages"""
    print("Installing dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Failed to install dependencies: {e}")
        print("   Please run: pip install -r requirements.txt")
        return False
    
    return True

def verify_installation():
    """Verify that everything is set up correctly"""
    print("Verifying installation...")
    
    required_packages = ["flask", "streamlit", "requests", "pandas", "plotly"]
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"   OK: {package}")
        except ImportError:
            print(f"   MISSING: {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Missing packages: {missing_packages}")
        print("   Please install them manually: pip install " + " ".join(missing_packages))
        return False
    
    # Check if blockchain module can be imported
    try:
        sys.path.insert(0, "blockchain")
        import core
        print("   OK: Blockchain module")
    except ImportError as e:
        print(f"   ERROR: Blockchain module: {e}")
        return False
    
    return True

def create_quick_start_script():
    """Create a quick start script for convenience"""
    print("Creating quick start script...")
    
    script_content = '''#!/usr/bin/env python3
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
'''
    
    with open("quick_start.py", "w", encoding="utf-8") as f:
        f.write(script_content)
    
    # Make it executable on Unix systems
    try:
        os.chmod("quick_start.py", 0o755)
    except:
        pass
    
    print("   Created quick_start.py")

def print_next_steps():
    """Print instructions for next steps"""
    print("\n" + "="*60)
    print("SETUP COMPLETE!")
    print("="*60)
    print("\nNext steps:")
    print("1. Quick start:")
    print("   python quick_start.py")
    print("\n2. Manual start:")
    print("   python start_network.py --nodes 3 --dashboard")
    print("\n3. Access dashboard:")
    print("   http://localhost:8501")
    print("\n4. For help:")
    print("   python start_network.py --help")
    print("\nSee README.md for detailed documentation")
    print("="*60)

def main():
    """Main setup function"""
    print("P2P Blockchain Project Setup")
    print("="*40)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("ERROR: Python 3.7 or higher is required")
        sys.exit(1)
    
    print(f"Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Setup steps
    create_directory_structure()
    move_files_to_correct_locations()
    
    if install_dependencies():
        if verify_installation():
            create_quick_start_script()
            print_next_steps()
        else:
            print("\nInstallation verification failed. Please check the errors above.")
    else:
        print("\nSetup failed. Please install dependencies manually.")

if __name__ == "__main__":
    main()