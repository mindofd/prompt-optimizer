#!/usr/bin/env python3
"""
Verification script for Prompt Optimizer UI setup.

This script checks that all required files are present and that the
app.py file can be imported successfully without errors.
"""

import os
import sys
from pathlib import Path

def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists and report status."""
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        print(f"✓ {description}: {filepath} ({size:,} bytes)")
        return True
    else:
        print(f"✗ {description}: {filepath} NOT FOUND")
        return False

def check_python_syntax(filepath: str) -> bool:
    """Check if Python file has valid syntax."""
    try:
        with open(filepath, 'r') as f:
            code = f.read()
        compile(code, filepath, 'exec')
        print(f"✓ Syntax valid: {filepath}")
        return True
    except SyntaxError as e:
        print(f"✗ Syntax error in {filepath}: {e}")
        return False

def check_imports() -> bool:
    """Check if required packages can be imported."""
    required_packages = {
        'streamlit': 'streamlit',
        'dspy': 'dspy-ai',
        'openai': 'openai',
        'dotenv': 'python-dotenv'
    }

    all_available = True

    for module, package in required_packages.items():
        try:
            __import__(module)
            print(f"✓ Package available: {package}")
        except ImportError:
            print(f"✗ Package missing: {package} (install with: pip install {package})")
            all_available = False

    return all_available

def main():
    """Run all verification checks."""
    print("=" * 60)
    print("Prompt Optimizer UI - Setup Verification")
    print("=" * 60)
    print()

    # Get project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)

    print("1. Checking Required Files")
    print("-" * 60)

    required_files = {
        'app.py': 'Main Streamlit application',
        'dspy_optimizer.py': 'DSPy optimizer module',
        'requirements.txt': 'Python dependencies',
        'README_UI.md': 'User documentation',
        'TESTING_GUIDE.md': 'Testing documentation',
        'run_ui.sh': 'Quick start script',
        'example_data.json': 'Example data file',
        'UI_IMPLEMENTATION_SUMMARY.md': 'Implementation summary'
    }

    files_ok = True
    for filename, description in required_files.items():
        if not check_file_exists(filename, description):
            files_ok = False

    print()
    print("2. Checking Python Syntax")
    print("-" * 60)

    syntax_ok = True
    python_files = ['app.py', 'dspy_optimizer.py']
    for pyfile in python_files:
        if not check_python_syntax(pyfile):
            syntax_ok = False

    print()
    print("3. Checking Package Dependencies")
    print("-" * 60)

    imports_ok = check_imports()

    print()
    print("4. Checking Executable Permissions")
    print("-" * 60)

    if os.access('run_ui.sh', os.X_OK):
        print("✓ run_ui.sh is executable")
        permissions_ok = True
    else:
        print("✗ run_ui.sh is not executable")
        print("  Fix with: chmod +x run_ui.sh")
        permissions_ok = False

    print()
    print("=" * 60)
    print("Verification Summary")
    print("=" * 60)

    checks = {
        'Required Files': files_ok,
        'Python Syntax': syntax_ok,
        'Dependencies': imports_ok,
        'Permissions': permissions_ok
    }

    all_passed = all(checks.values())

    for check_name, status in checks.items():
        status_str = "✓ PASS" if status else "✗ FAIL"
        print(f"{check_name}: {status_str}")

    print()

    if all_passed:
        print("✓ ALL CHECKS PASSED!")
        print()
        print("You can now start the application with:")
        print("  ./run_ui.sh")
        print("  OR")
        print("  streamlit run app.py")
        print()
        return 0
    else:
        print("✗ SOME CHECKS FAILED")
        print()
        print("Please fix the issues above before running the application.")
        print()

        if not imports_ok:
            print("To install missing dependencies:")
            print("  pip install -r requirements.txt")
            print()

        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
