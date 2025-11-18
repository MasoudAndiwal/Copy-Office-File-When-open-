"""
Automatic fix script for common backup issues.
This script will try to resolve the most common problems.
"""

import sys
import os
import json
from pathlib import Path
import subprocess
import shutil

def fix_permissions():
    """Try to fix permission issues."""
    print("=" * 60)
    print("FIXING PERMISSION ISSUES")
    print("=" * 60)
    
    # Try alternative backup locations with better permissions
    alternative_locations = [
        Path("C:/Users/Public/Documents/WordBackups"),
        Path.home() / "Documents" / "WordBackups",
        Path.home() / "AppData" / "Local" / "WordBackups",
        Path("./WordBackups")  # Same directory as executable
    ]
    
    working_location = None
    
    for location in alternative_locations:
        print(f"\nTesting location: {location}")
        
        try:
            # Try to create directory
            location.mkdir(parents=True, exist_ok=True)
            print("  ✓ Directory created/exists")
            
            # Try to write a test file
            test_file = location / "permission_test.txt"
            test_file.write_text("Permission test")
            print("  ✓ Can write files")
            
            # Try to read the file
            content = test_file.read_text()
            print("  ✓ Can read files")
            
            # Clean up
            test_file.unlink()
            print("  ✓ Can delete files")
            
            working_location = location
            print(f"  🎉 This location works!")
            break
            
        except Exception as e:
            print(f"  ✗ Failed: {e}")
    
    if working_location:
        # Create config file with working location
        config_data = {
            "backup_directory": str(working_location),
            "log_directory": str(working_location.parent / "BackupMonitor"),
            "monitored_paths": [
                str(Path.home() / "Desktop"),
                str(Path.home() / "Documents"),
                str(Path.home() / "Downloads")
            ]
        }
        
        config_file = Path("config.json")
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        
        print(f"\n✓ Created config.json with working backup location")
        print(f"✓ Backup directory: {working_location}")
        
        return True
    else:
        print("\n✗ No working backup location found")
        return False

def fix_antivirus_issues():
    """Provide guidance for antivirus issues."""
    print("\n" + "=" * 60)
    print("ANTIVIRUS CONFIGURATION")
    print("=" * 60)
    
    exe_path = Path("dist/BackupMonitor.exe").resolve()
    backup_dir = Path("C:/WordBackups")
    
    print("If antivirus software is blocking backups, add these to exclusions:")
    print()
    print("EXECUTABLE TO EXCLUDE:")
    print(f"  {exe_path}")
    print()
    print("FOLDERS TO EXCLUDE:")
    print(f"  {backup_dir}")
    print("  C:/BackupMonitor")
    print()
    print("COMMON ANTIVIRUS SETTINGS:")
    print("  - Windows Defender: Settings > Virus & threat protection > Exclusions")
    print("  - Norton: Settings > Antivirus > Scans and Risks > Exclusions")
    print("  - McAfee: Real-Time Scanning > Excluded Files")
    print("  - Avast: Settings > General > Exceptions")

def fix_uac_issues():
    """Provide guidance for UAC issues."""
    print("\n" + "=" * 60)
    print("USER ACCOUNT CONTROL (UAC) FIXES")
    print("=" * 60)
    
    print("If UAC is preventing backups, try these solutions:")
    print()
    print("OPTION 1: Run as Administrator")
    print("  1. Right-click on Command Prompt")
    print("  2. Select 'Run as administrator'")
    print("  3. Navigate to your backup monitor folder")
    print("  4. Run: dist\\BackupMonitor.exe")
    print()
    print("OPTION 2: Create shortcut with admin privileges")
    print("  1. Right-click BackupMonitor.exe > Create shortcut")
    print("  2. Right-click shortcut > Properties")
    print("  3. Click 'Advanced...' button")
    print("  4. Check 'Run as administrator'")
    print("  5. Click OK and use this shortcut")
    print()
    print("OPTION 3: Change backup location (recommended)")
    print("  - Use Documents folder instead of C:\\ root")
    print("  - This script can create a config file for this")

def create_startup_script():
    """Create a startup script that handles common issues."""
    print("\n" + "=" * 60)
    print("CREATING STARTUP SCRIPT")
    print("=" * 60)
    
    startup_script = """@echo off
echo Starting Backup Monitor...

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running as Administrator
) else (
    echo Not running as Administrator - some features may not work
    echo To run as admin: Right-click this script and select "Run as administrator"
)

REM Start BackupMonitor
echo Starting BackupMonitor.exe...
start "" "dist\\BackupMonitor.exe"

REM Wait a moment and check if it's running
timeout /t 3 /nobreak >nul
tasklist /FI "IMAGENAME eq BackupMonitor.exe" 2>NUL | find /I /N "BackupMonitor.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo ✓ BackupMonitor is running
    echo Look for the blue folder icon in your system tray
) else (
    echo ✗ BackupMonitor failed to start
    echo Check the log file at C:\\BackupMonitor\\backup_log.txt
    pause
)
"""
    
    script_file = Path("start_backup_monitor.bat")
    script_file.write_text(startup_script)
    
    print(f"✓ Created startup script: {script_file}")
    print("  - Double-click this file to start BackupMonitor")
    print("  - Right-click > 'Run as administrator' if needed")

def check_dependencies():
    """Check if all required dependencies are available."""
    print("\n" + "=" * 60)
    print("CHECKING DEPENDENCIES")
    print("=" * 60)
    
    required_modules = [
        "watchdog",
        "pystray", 
        "PIL",
        "win32api",
        "win32print"
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✓ {module}")
        except ImportError:
            print(f"✗ {module} - MISSING")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n❌ Missing dependencies: {', '.join(missing_modules)}")
        print("Install with: pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All dependencies are available")
        return True

def main():
    """Run all fixes."""
    print("BACKUP MONITOR ISSUE FIXER")
    print("This script will try to automatically fix common backup issues.")
    print()
    
    # Check dependencies first
    deps_ok = check_dependencies()
    if not deps_ok:
        print("\n❌ Please install missing dependencies first")
        return
    
    # Try to fix permissions
    permissions_fixed = fix_permissions()
    
    # Provide guidance for other issues
    fix_antivirus_issues()
    fix_uac_issues()
    
    # Create helpful startup script
    create_startup_script()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY AND NEXT STEPS")
    print("=" * 60)
    
    if permissions_fixed:
        print("✓ Permission issues have been resolved")
        print("✓ Created config.json with working backup location")
        print()
        print("NEXT STEPS:")
        print("1. Restart BackupMonitor using: start_backup_monitor.bat")
        print("2. Test by opening a Word/Excel document")
        print("3. Check the new backup location for files")
    else:
        print("❌ Could not automatically fix permission issues")
        print()
        print("MANUAL STEPS REQUIRED:")
        print("1. Run BackupMonitor as Administrator")
        print("2. Add BackupMonitor to antivirus exclusions")
        print("3. Use the alternative config file provided")
    
    print()
    print("For ongoing monitoring, run: python check_backup_status.py")

if __name__ == "__main__":
    main()