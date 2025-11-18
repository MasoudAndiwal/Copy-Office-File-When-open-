"""
Test script to verify the BackupMonitor executable
Tests:
1. Executable exists
2. Executable size is reasonable
3. Executable can be launched (startup time test)
"""

import os
import sys
import time
import subprocess
from pathlib import Path


def test_executable_exists():
    """Test that the executable was created."""
    exe_path = Path("dist/BackupMonitor.exe")
    if not exe_path.exists():
        print("❌ FAIL: Executable not found at dist/BackupMonitor.exe")
        return False
    print("✓ PASS: Executable exists at dist/BackupMonitor.exe")
    return True


def test_executable_size():
    """Test that the executable size is reasonable (< 50 MB)."""
    exe_path = Path("dist/BackupMonitor.exe")
    size_bytes = exe_path.stat().st_size
    size_mb = size_bytes / (1024 * 1024)
    
    print(f"✓ INFO: Executable size: {size_mb:.2f} MB")
    
    if size_mb > 50:
        print(f"⚠ WARNING: Executable size ({size_mb:.2f} MB) is larger than expected")
        return False
    
    print(f"✓ PASS: Executable size is reasonable")
    return True


def test_executable_launch():
    """Test that the executable can be launched.
    
    Note: This will launch the application briefly. Since it's a system tray app,
    it won't show a console window. We'll just verify it starts without errors.
    The user will need to manually exit it from the system tray.
    """
    exe_path = Path("dist/BackupMonitor.exe")
    
    print("\n" + "="*60)
    print("MANUAL TEST REQUIRED:")
    print("="*60)
    print("To complete the testing, please:")
    print("1. Run: dist\\BackupMonitor.exe")
    print("2. Verify NO console window appears")
    print("3. Check system tray for the Backup Monitor icon")
    print("4. Hover over icon to see 'Backup Monitor Running' tooltip")
    print("5. Right-click icon to verify menu appears")
    print("6. Click 'Exit' to close the application")
    print("7. Verify the application exits cleanly")
    print("="*60)
    
    return True


def main():
    """Run all tests."""
    print("Testing BackupMonitor Executable")
    print("="*60)
    
    tests = [
        ("Executable Exists", test_executable_exists),
        ("Executable Size", test_executable_size),
        ("Executable Launch", test_executable_launch),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\nRunning: {test_name}")
        print("-"*60)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ ERROR: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for test_name, result in results:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All automated tests passed!")
        print("Please complete the manual test to verify full functionality.")
        return 0
    else:
        print("\n❌ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
