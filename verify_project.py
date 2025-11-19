#!/usr/bin/env python
"""
Quick verification script to check project completeness
Run this to verify all required files are present
"""
import os
import sys

def check_file(path, description):
    """Check if a file exists"""
    if os.path.exists(path):
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} - MISSING: {path}")
        return False

def check_directory(path, description):
    """Check if a directory exists"""
    if os.path.isdir(path):
        print(f"✅ {description}")
        return True
    else:
        print(f"❌ {description} - MISSING: {path}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("Event Management System - Project Verification")
    print("=" * 60)
    print()
    
    all_good = True
    
    print("📁 Checking Directory Structure...")
    all_good &= check_directory("backend", "Backend directory")
    all_good &= check_directory("frontend", "Frontend directory")
    all_good &= check_directory("tests", "Tests directory")
    print()
    
    print("🐍 Checking Backend Files...")
    all_good &= check_file("backend/app.py", "Flask application")
    all_good &= check_file("backend/__init__.py", "Backend package init")
    print()
    
    print("🎨 Checking Frontend Files...")
    all_good &= check_file("frontend/index.html", "HTML structure")
    all_good &= check_file("frontend/styles.css", "CSS styling")
    all_good &= check_file("frontend/app.js", "JavaScript logic")
    all_good &= check_file("frontend/service-worker.js", "Service Worker")
    all_good &= check_file("frontend/manifest.json", "PWA manifest")
    print()
    
    print("🧪 Checking Test Files...")
    all_good &= check_file("tests/test_api.py", "Unit tests")
    all_good &= check_file("tests/test_integration.py", "Integration tests")
    all_good &= check_file("tests/__init__.py", "Tests package init")
    print()
    
    print("🔧 Checking Configuration Files...")
    all_good &= check_file("requirements.txt", "Python dependencies")
    all_good &= check_file("Dockerfile", "Docker configuration")
    all_good &= check_file("setup.sh", "Linux/Mac setup script")
    all_good &= check_file("setup.bat", "Windows setup script")
    all_good &= check_file("run_test.sh", "Linux/Mac test script")
    all_good &= check_file("run_test.bat", "Windows test script")
    all_good &= check_file("test_report_template.json", "Test report template")
    all_good &= check_file(".gitignore", "Git ignore file")
    print()
    
    print("📖 Checking Documentation Files...")
    all_good &= check_file("README.md", "Main documentation")
    all_good &= check_file("QUICKSTART.md", "Quick start guide")
    all_good &= check_file("PROJECT_STRUCTURE.md", "Structure documentation")
    all_good &= check_file("FEATURES.md", "Features checklist")
    print()
    
    print("=" * 60)
    if all_good:
        print("✅ All checks passed! Project is complete.")
        print("=" * 60)
        print()
        print("Next Steps:")
        print("1. Run setup:    setup.bat (Windows) or ./setup.sh (Linux/Mac)")
        print("2. Start app:    python backend/app.py")
        print("3. Open browser: http://localhost:5000")
        print("4. Run tests:    run_test.bat or ./run_test.sh")
        return 0
    else:
        print("❌ Some files are missing. Please check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
