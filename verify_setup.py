#!/usr/bin/env python3
"""
verify_setup.py
───────────────
Pre-launch verification script.
Run this to check if all dependencies are installed and working.
"""

import sys
import os

def check_python_version():
    """Verify Python version."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} – OK")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} – requires 3.10+")
        return False


def check_dependency(module_name, package_name=None):
    """Check if a Python module can be imported."""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"✓ {package_name:<25} – OK")
        return True
    except ImportError as e:
        print(f"✗ {package_name:<25} – MISSING")
        print(f"  Install: pip install {package_name}")
        return False


def check_env_file():
    """Check if .env file exists."""
    if os.path.exists(".env"):
        print("✓ .env file                  – EXISTS")
        # Check for key variables
        with open(".env", "r") as f:
            content = f.read()
            has_key = "GEMINI_API_KEY" in content or "HF_TOKEN" in content
            if has_key:
                print("  ✓ API key found in .env")
            else:
                print("  ⚠️  No API keys configured (app will use TF-IDF fallback)")
        return True
    else:
        print("⚠️  .env file                 – NOT FOUND")
        print("  To create: cp .env.example .env")
        print("  Then edit .env with your API keys")
        return True  # Not a blocker


def check_data_dir():
    """Check if data directory exists."""
    if os.path.exists("data"):
        print("✓ data/ directory            – EXISTS")
        return True
    else:
        print("⚠️  data/ directory           – MISSING (will be created on first run)")
        return True  # Not a blocker


def main():
    print("\n" + "=" * 60)
    print("🤖 AI Customer Support Chatbot – Setup Verification")
    print("=" * 60 + "\n")
    
    all_good = True
    
    print("Python Version:")
    if not check_python_version():
        all_good = False
    print()
    
    print("Core Dependencies:")
    dependencies = [
        ("flask", "Flask"),
        ("datasets", "Hugging Face Datasets"),
        ("pandas", "pandas"),
        ("sklearn", "scikit-learn"),
        ("nltk", "NLTK"),
        ("google", "google-genai"),
        ("huggingface_hub", "Hugging Face Hub"),
        ("dotenv", "python-dotenv"),
        ("numpy", "NumPy"),
    ]
    
    for module, name in dependencies:
        if not check_dependency(module, name):
            all_good = False
    
    print()
    print("Configuration Files:")
    check_env_file()
    check_data_dir()
    
    print()
    print("=" * 60)
    if all_good:
        print("✓ Setup looks good! Ready to run:")
        print("  python app.py")
    else:
        print("✗ Some issues found. Please install missing packages:")
        print("  pip install -r requirements.txt")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
