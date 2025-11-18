"""
Fix Permission Denied Error for File Copy

This script specifically addresses the "File Copy: FAIL - Permission denied" issue.
It will test different solutions and apply the one that works.
"""

import sys
import os
import json
import subprocess
from pathlib import Path
import shutil
from datetime import datetime

def check_admin_rights():
    """Check if running with administrator privileges."""
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        return is_admin
    except:
        return False

def test_copy_to_location(location: Path) -> bool:
    """Test if we can copy files to a specific location."""
    try:
        # Create directory
        location.mkdir(parents=True, exist_ok=True)
        
        # Create test source file
        source = Path.home() / "Documents" / "test_backup_copy.txt"
        source.write_text(f"Test file created at {datetime.now()}")
        
        # Try to copy
        dest = location / f"test_copy_{datetime.now().strftime('%H%M%S')}.txt"
        shutil.copy2(source, dest)
        
        # Verify
        if dest.exists() and dest.stat().st_size > 0:
            # Cleanup
            source.unlink()
            dest.unlink()
            return True
        else:
            source.unlink()
            return False
            
    except Exception as e:
        print(f"  Error: {e}")
        try:
            if source.exists():
                source.unlink()
        except:
            pass
        return False

def fix_with_icacls(directory: Path) -> bool:
    """Try to fix permissions using Windows icacls command."""
    print(f"\nAttempting to fix permissions with icacls...")
    
    try:
        # Get current user
        username = os.getenv('USERNAME')
        
        # Grant full control to current user
        cmd = f'icacls "{directory}" /grant {username}:(OI)(CI)F /T'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✓ Successfully granted permissions to {username}")
            return True
        else:
            print(f"✗ icacls failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Error running icacls: {e}")
        return False

def create_alternative_config(working_location: Path):
    """Create a config file with the working backup location."""
    config_data = {
        "backup_directory": str(working_location),
        "log_directory": str(working_location.parent / "BackupMonitor"),
        "monitored_paths": [
            str(Path.home() / "Desktop"),
            str(Path.home() / "Documents"),
            str(Path.home() / "Downloads")
        ],
        "target_extensions": [
            ".doc", ".docx", ".docm", ".dotx", ".dotm",
            ".xls", ".xlsx", ".xlsm", ".xltx", ".xltm", ".xlsb",
            ".ppt", ".pptx", ".pptm", ".potx", ".potm",
            ".pdf"
        ],
        "max_retry_attempts": 5,
        "retry_delay_seconds": 3
    }
    
    config_file = Path("config.json")
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2)
    
    print(f"\n✓ Created config.json with working location:")
    print(f"  Backup Directory: {working_location}")
    print(f"  Log Directory: {config_data['log_directory']}")

def main():
    """Main fix procedure."""
    print("=" * 70)
    print("PERMISSION ERROR FIXER")
    print("=" * 70)
    print()
    
    # Check admin rights
    is_admin = check_admin_rights()
    print(f"Running as Administrator: {'Yes' if is_admin else 'No'}")
    
    if not is_admin:
        print("\n⚠️  WARNING: Not running as Administrator")
        print("Some fixes may not work without admin privileges.")
        print("To run as admin: Right-click Command Prompt → 'Run as administrator'")
    
    print("\n" + "=" * 70)
    print("TESTING BACKUP LOCATIONS")
    print("=" * 70)
    
    # Test different locations in order of preference
    test_locations = [
        ("C:/WordBackups", "Original location (C:\\ root)"),
        ("C:/Users/Public/Documents/WordBackups", "Public Documents"),
        (Path.home() / "Documents" / "WordBackups", "User Documents"),
        (Path.home() / "AppData" / "Local" / "WordBackups", "User AppData"),
        (Path("./WordBackups"), "Application Directory"),
    ]
    
    working_location = None
    
    for location, description in test_locations:
        location = Path(location)
        print(f"\nTesting: {description}")
        print(f"Path: {location}")
        
        if test_copy_to_location(location):
            print("✓ SUCCESS - This location works!")
            working_location = location
            break
        else:
            print("✗ FAILED - Cannot copy files to this location")
    
    # If C:\WordBackups failed but we have admin rights, try to fix it
    if working_location != Path("C:/WordBackups") and is_admin:
        print("\n" + "=" * 70)
        print("ATTEMPTING TO FIX C:\\WordBackups PERMISSIONS")
        print("=" * 70)
        
        c_backup = Path("C:/WordBackups")
        c_backup.mkdir(parents=True, exist_ok=True)
        
        if fix_with_icacls(c_backup):
            print("\nRetesting C:\\WordBackups after permission fix...")
            if test_copy_to_location(c_backup):
                print("✓ C:\\WordBackups now works!")
                working_location = c_backup
    
    # Summary and solution
    print("\n" + "=" * 70)
    print("SOLUTION")
    print("=" * 70)
    
    if working_location:
        print(f"\n✓ Found working backup location: {working_location}")
        
        # Create config file
        create_alternative_config(working_location)
        
        # Create the directories
        working_location.mkdir(parents=True, exist_ok=True)
        log_dir = working_location.parent / "BackupMonitor"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        print("\n" + "=" * 70)
        print("NEXT STEPS")
        print("=" * 70)
        print("\n1. Restart BackupMonitor:")
        print("   dist\\BackupMonitor.exe")
        print()
        print("2. Test the backup:")
        print("   - Open a Word or Excel document")
        print(f"   - Check {working_location} for backup files")
        print()
        print("3. Monitor activity:")
        print("   python check_backup_status.py")
        print()
        print("✓ The permission issue should now be resolved!")
        
    else:
        print("\n✗ Could not find any working backup location")
        print("\nPossible solutions:")
        print()
        print("1. RUN AS ADMINISTRATOR:")
        print("   - Close this window")
        print("   - Right-click Command Prompt")
        print("   - Select 'Run as administrator'")
        print("   - Run this script again")
        print()
        print("2. CHECK ANTIVIRUS:")
        print("   - Your antivirus might be blocking file operations")
        print("   - Add BackupMonitor.exe to exclusions")
        print("   - Add backup folders to exclusions")
        print()
        print("3. CHECK DISK SPACE:")
        print("   - Ensure you have free space on C:\\ drive")
        print()
        print("4. CHECK USER PERMISSIONS:")
        print("   - Your Windows user account might have restrictions")
        print("   - Contact your system administrator")

if __name__ == "__main__":
    main()