#!/usr/bin/env python3
"""
Quick setup and run script for the HubSpot Tickets Dashboard
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_and_install_requirements():
    """Check if requirements are installed, install if needed."""
    requirements_file = Path("requirements.txt")
    
    if not requirements_file.exists():
        print("❌ Error: requirements.txt not found")
        return False
    
    print("📦 Checking and installing requirements...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True, check=True)
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        print(f"Output: {e.stdout}")
        print(f"Error: {e.stderr}")
        return False

def check_env_file():
    """Check if .env file exists and has required variables."""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("⚠️  No .env file found. Creating from template...")
        example_file = Path(".env.example")
        if example_file.exists():
            env_file.write_text(example_file.read_text())
            print(f"✅ Created .env file from template")
            print("🔑 Please edit the .env file and add your HubSpot API key")
            return False
        else:
            print("❌ No .env.example template found")
            return False
    
    # Check if API key is set
    env_content = env_file.read_text()
    if "your_hubspot_api_key_here" in env_content or "HUBSPOT_API_KEY=" not in env_content:
        print("⚠️  Please update your .env file with a valid HubSpot API key")
        print("📖 Get your API key from: https://app.hubspot.com/settings/integrations/api-key")
        return False
    
    print("✅ Environment configuration looks good")
    return True

def run_dashboard():
    """Run the dashboard application."""
    print("🚀 Starting HubSpot Tickets Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the dashboard")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, "dashboard.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running dashboard: {e}")
        return False
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped by user")
        return True

def main():
    """Main setup and run function."""
    print("🎯 HubSpot Tickets Dashboard Setup")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Install requirements
    if not check_and_install_requirements():
        return 1
    
    # Check environment configuration
    if not check_env_file():
        print("\n📝 Please complete the setup by editing your .env file, then run this script again.")
        return 1
    
    # Run the dashboard
    print("\n🎉 Setup complete! Starting dashboard...")
    if not run_dashboard():
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())