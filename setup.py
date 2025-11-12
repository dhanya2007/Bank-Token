#!/usr/bin/env python
"""
Development environment setup script for Bank Token Queue System
This script sets up and runs the entire system
"""

import subprocess
import sys
import os
import platform
import time

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def run_command(command, description, cwd=None):
    """Run a shell command and handle errors"""
    print(f"⏳ {description}...")
    try:
        if platform.system() == "Windows":
            subprocess.run(command, shell=True, cwd=cwd, check=True)
        else:
            subprocess.run(command, shell=True, cwd=cwd, check=True)
        print(f"✅ {description} completed!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {description} failed!")
        print(f"   {e}")
        return False

def main():
    """Main setup function"""
    print_header("Bank Token Queue System - Setup Wizard")
    
    # Get current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(current_dir, "backend")
    frontend_dir = os.path.join(current_dir, "frontend")
    
    print(f"📁 Project directory: {current_dir}\n")
    
    # Check if directories exist
    if not os.path.exists(backend_dir):
        print("❌ Error: backend directory not found!")
        return False
    
    if not os.path.exists(frontend_dir):
        print("❌ Error: frontend directory not found!")
        return False
    
    print_header("Step 1: Checking Python Installation")
    
    # Check Python version
    version_command = f"{sys.executable} --version"
    print(f"Using: {sys.executable}")
    os.system(version_command)
    
    print_header("Step 2: Installing Dependencies")
    
    # Install requirements
    requirements_file = os.path.join(backend_dir, "requirements.txt")
    if os.path.exists(requirements_file):
        if not run_command(
            f"{sys.executable} -m pip install -r requirements.txt",
            "Installing Python packages",
            cwd=backend_dir
        ):
            print("⚠️  Warning: Some packages may not have installed correctly")
    else:
        print(f"❌ Error: requirements.txt not found at {requirements_file}")
        return False
    
    print_header("Step 3: Project Structure Verification")
    
    files_to_check = {
        backend_dir: ["app.py", "requirements.txt"],
        frontend_dir: ["index.html", "styles.css", "script.js"]
    }
    
    all_files_exist = True
    for directory, files in files_to_check.items():
        print(f"\n📂 {directory}")
        for file in files:
            file_path = os.path.join(directory, file)
            if os.path.exists(file_path):
                print(f"   ✅ {file}")
            else:
                print(f"   ❌ {file} (MISSING)")
                all_files_exist = False
    
    if not all_files_exist:
        print("\n❌ Error: Some required files are missing!")
        return False
    
    print_header("✨ Setup Complete!")
    
    print("""
📋 Next Steps:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣  Start Backend Server:
    
    • Open PowerShell/Terminal in: backend/
    • Run: python app.py
    • Backend will run on http://localhost:5000
    
2️⃣  Start Frontend Server:
    
    • Open another PowerShell/Terminal in: frontend/
    • Run: python -m http.server 8000
    • Frontend will be at http://localhost:8000

3️⃣  Open in Browser:
    
    • Go to: http://localhost:8000
    • Start using the queue system!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 Documentation:
    • README.md - Complete documentation
    • QUICKSTART.md - Quick start guide
    • app.py - API documentation in comments

🆘 Troubleshooting:
    • Check both servers are running
    • Verify ports 5000 and 8000 are available
    • Check browser console for errors (F12)
    • Review README.md for detailed help

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Happy queuing! 🎉
    """)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
