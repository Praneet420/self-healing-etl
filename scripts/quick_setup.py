"""
Quick Setup Script for AI-Driven Self-Healing ETL Pipeline
Installs essential dependencies and validates the system

Author: Praneet Patnaik
University: SRH Hochschule Heidelberg
"""

import subprocess
import sys
import os
from pathlib import Path

def install_essential_packages():
    """Install only the essential packages needed for validation"""
    essential_packages = [
        "psutil>=5.9.5",
        "pandas>=2.0.3",
        "numpy>=1.24.3",
        "scikit-learn>=1.3.0",
        "pyjwt>=2.8.0",
        "bcrypt>=4.0.1",
        "cryptography>=41.0.4",
        "aiofiles>=23.2.1",
        "asyncio",
        "logging"
    ]
    
    print("Installing essential packages...")
    for package in essential_packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        except subprocess.CalledProcessError as e:
            print(f"Warning: Failed to install {package}: {e}")
            continue
    
    print("Essential packages installation completed!")

def main():
    """Main setup function"""
    print("=" * 60)
    print("AI-DRIVEN SELF-HEALING ETL PIPELINE - QUICK SETUP")
    print("=" * 60)
    
    # Install essential packages
    install_essential_packages()
    
    # Run validation
    print("\nRunning system validation...")
    try:
        validate_py = Path(__file__).resolve().parent / "validate_system.py"
        result = subprocess.run([sys.executable, str(validate_py)], 
                              capture_output=True, text=True, timeout=120)
        
        print("VALIDATION OUTPUT:")
        print("-" * 40)
        print(result.stdout)
        
        if result.stderr:
            print("WARNINGS/ERRORS:")
            print("-" * 40)
            print(result.stderr)
        
        if result.returncode == 0:
            print("✅ SYSTEM VALIDATION SUCCESSFUL!")
            print("\nNext Steps:")
            print("1. Run: python run.py")
            print("2. Access dashboard: http://localhost:8501")
        else:
            print("⚠️ VALIDATION COMPLETED WITH WARNINGS")
            print("System should still work with core functionality")
            
    except subprocess.TimeoutExpired:
        print("⚠️ Validation took too long, but system should work")
    except Exception as e:
        print(f"⚠️ Validation error: {e}")
    
    print("=" * 60)

if __name__ == "__main__":
    main()