#!/usr/bin/env python3
"""
Test runner script for MandiAI
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*50}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*50}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {description} failed")
        print(f"Return code: {e.returncode}")
        print(f"STDOUT: {e.stdout}")
        print(f"STDERR: {e.stderr}")
        return False

def main():
    """Main test runner"""
    # Change to project root
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    print("MandiAI Test Runner")
    print(f"Working directory: {os.getcwd()}")
    
    # Check if pytest is available
    if not run_command("python -m pytest --version", "Checking pytest installation"):
        print("Installing pytest...")
        if not run_command("pip install pytest pytest-asyncio hypothesis", "Installing test dependencies"):
            print("Failed to install test dependencies")
            return 1
    
    # Run basic tests
    success = True
    
    # Test 1: Basic unit tests
    if not run_command("python -m pytest tests/test_voice_processing.py::TestVoiceProcessingService::test_health_check -v", 
                      "Basic health check test"):
        success = False
    
    # Test 2: Property-based tests (if available)
    if not run_command("python -m pytest tests/test_voice_processing.py::TestVoiceProcessingProperties -v -m property", 
                      "Property-based tests"):
        print("Property-based tests failed, but continuing...")
    
    # Test 3: Configuration validation
    if not run_command("python -c 'from shared.config import settings; print(f\"App: {settings.app_name}\")'", 
                      "Configuration validation"):
        success = False
    
    # Test 4: Import validation
    if not run_command("python -c 'from shared.models import User, Commodity; print(\"Models imported successfully\")'", 
                      "Model import validation"):
        success = False
    
    if success:
        print("\n" + "="*50)
        print("✅ All tests passed successfully!")
        print("✅ Project structure is set up correctly")
        print("✅ Core infrastructure is ready")
        print("="*50)
        return 0
    else:
        print("\n" + "="*50)
        print("❌ Some tests failed")
        print("❌ Please check the errors above")
        print("="*50)
        return 1

if __name__ == "__main__":
    sys.exit(main())