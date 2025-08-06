#!/usr/bin/env python3
"""
Test script to verify the CV Evaluation System setup.
This script checks if all dependencies are properly installed.
"""

import sys
import os

def test_imports():
    """Test if all required packages can be imported."""
    print("Testing package imports...")
    
    required_packages = [
        ('pandas', 'pandas'),
        ('fitz', 'PyMuPDF'),
        ('openai', 'openai'),
        ('tqdm', 'tqdm'),
        ('dotenv', 'python-dotenv'),
        ('openpyxl', 'openpyxl')
    ]
    
    failed_imports = []
    
    for package, pip_name in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} ({pip_name}) - OK")
        except ImportError:
            print(f"❌ {package} ({pip_name}) - FAILED")
            failed_imports.append(pip_name)
    
    return failed_imports

def test_directories():
    """Test if required directories exist."""
    print("\nTesting directory structure...")
    
    required_dirs = ['cv_files']
    missing_dirs = []
    
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✅ {dir_name}/ directory - OK")
        else:
            print(f"❌ {dir_name}/ directory - MISSING")
            missing_dirs.append(dir_name)
    
    return missing_dirs

def test_files():
    """Test if required files exist."""
    print("\nTesting required files...")
    
    required_files = [
        'cv_evaluator.py',
        'requirements.txt',
        '.env',
        'README.md'
    ]
    
    missing_files = []
    
    for file_name in required_files:
        if os.path.exists(file_name):
            print(f"✅ {file_name} - OK")
        else:
            print(f"❌ {file_name} - MISSING")
            missing_files.append(file_name)
    
    return missing_files

def test_env_file():
    """Test if .env file is properly configured."""
    print("\nTesting .env configuration...")
    
    if not os.path.exists('.env'):
        print("❌ .env file not found")
        return False
    
    with open('.env', 'r') as f:
        content = f.read()
    
    if 'OPENAI_API_KEY=' in content:
        if 'your_openai_api_key_here' in content:
            print("⚠️  .env file exists but API key needs to be updated")
            return False
        else:
            print("✅ .env file configured (API key appears to be set)")
            return True
    else:
        print("❌ .env file missing OPENAI_API_KEY")
        return False

def main():
    """Run all tests."""
    print("=" * 50)
    print("CV Evaluation System - Setup Test")
    print("=" * 50)
    
    # Test Python version
    print(f"Python version: {sys.version}")
    
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    else:
        print("✅ Python version is compatible")
    
    # Run tests
    failed_imports = test_imports()
    missing_dirs = test_directories()
    missing_files = test_files()
    env_configured = test_env_file()
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    all_good = True
    
    if failed_imports:
        print(f"❌ Missing packages: {', '.join(failed_imports)}")
        print("   Run: pip install -r requirements.txt")
        all_good = False
    
    if missing_dirs:
        print(f"❌ Missing directories: {', '.join(missing_dirs)}")
        print("   Create them manually or run the setup script")
        all_good = False
    
    if missing_files:
        print(f"❌ Missing files: {', '.join(missing_files)}")
        all_good = False
    
    if not env_configured:
        print("❌ .env file needs configuration")
        print("   Add your OpenAI API key to the .env file")
        all_good = False
    
    if all_good:
        print("🎉 All tests passed! The system is ready to use.")
        print("\nTo run the CV evaluator:")
        print("python cv_evaluator.py")
    else:
        print("❌ Some issues found. Please fix them before running the system.")
    
    return all_good

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
