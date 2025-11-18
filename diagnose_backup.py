"""
Diagnostic script to troubleshoot backup issues on different computers.

This script will help identify why backups are not being created even though
the application says it's working.
"""

import sys
import os
from pathlib import Path
import tempfile
import shutil
from datetime import datetime

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_basic_permissions():
    """Test basic file system permissions."""
    print("=" * 60)
    print("TESTING BASIC PERMISSIONS")
    print("=" * 60)
    
    # Test C:\ drive access
    try:
        c_drive = Path("C:/")
        if c_drive.exists():
            print("✓ C:\\ drive is accessible")
        else:
            print("✗ C:\\ drive is not accessible")
            return False
    except Exception as e:
        print(f"✗ Error accessing C:\\ drive: {e}")
        return False
    
    # Test creating directory on C:\
    test_dir = Path("C:/BackupTest")
    try:
        test_dir.mkdir(exist_ok=True)
        print("✓ Can create directories on C:\\ drive")
        
        # Test writing file
        test_file = test_dir / "test.txt"
        test_file.write_text("test content")
        print("✓ Can write files to C:\\ drive")
        
        # Cleanup
        test_file.unlink()
        test_dir.rmdir()
        print("✓ Can delete files from C:\\ drive")
        
        return True
        
    except PermissionError as e:
        print(f"✗ Permission denied on C:\\ drive: {e}")
        print("  → Try running as Administrator")
        return False
    except Exception as e:
        print(f"✗ Error testing C:\\ drive permissions: {e}")
        return False

def test_backup_directory():
    """Test backup directory creation and permissions."""
    print("\n" + "=" * 60)
    print("TESTING BACKUP DIRECTORY")
    print("=" * 60)
    
    backup_dir = Path("C:/WordBackups")
    
    # Check if directory exists
    if backup_dir.exists():
        print(f"✓ Backup directory exists: {backup_dir}")
    else:
        print(f"✗ Backup directory does not exist: {backup_dir}")
        try:
            backup_dir.mkdir(parents=True, exist_ok=True)
            print(f"✓ Created backup directory: {backup_dir}")
        except Exception as e:
            print(f"✗ Failed to create backup directory: {e}")
            return False
    
    # Test write permissions
    try:
        test_file = backup_dir / "permission_test.txt"
        test_content = f"Permission test at {datetime.now()}"
        test_file.write_text(test_content)
        print("✓ Can write to backup directory")
        
        # Test read
        read_content = test_file.read_text()
        if read_content == test_content:
            print("✓ Can read from backup directory")
        else:
            print("✗ File content mismatch in backup directory")
        
        # Cleanup
        test_file.unlink()
        print("✓ Can delete from backup directory")
        
        return True
        
    except PermissionError as e:
        print(f"✗ Permission denied in backup directory: {e}")
        return False
    except Exception as e:
        print(f"✗ Error testing backup directory: {e}")
        return False

def test_file_copy():
    """Test file copying functionality."""
    print("\n" + "=" * 60)
    print("TESTING FILE COPY FUNCTIONALITY")
    print("=" * 60)
    
    # Create a test source file
    source_dir = Path.home() / "Documents"
    source_file = source_dir / "backup_test.txt"
    backup_dir = Path("C:/WordBackups")
    
    try:
        # Create test file
        test_content = f"Test file created at {datetime.now()}\nThis is a test for backup functionality."
        source_file.write_text(test_content, encoding='utf-8')
        print(f"✓ Created test file: {source_file}")
        
        # Test backup copy
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup_file = backup_dir / f"backup_test_{timestamp}.txt"
        
        shutil.copy2(source_file, backup_file)
        print(f"✓ Copied file to backup directory: {backup_file}")
        
        # Verify backup file
        if backup_file.exists():
            backup_content = backup_file.read_text(encoding='utf-8')
            if backup_content == test_content:
                print("✓ Backup file content matches original")
            else:
                print("✗ Backup file content does not match original")
                return False
        else:
            print("✗ Backup file was not created")
            return False
        
        # Check file size
        original_size = source_file.stat().st_size
        backup_size = backup_file.stat().st_size
        if original_size == backup_size:
            print(f"✓ File sizes match: {original_size} bytes")
        else:
            print(f"✗ File sizes don't match: original={original_size}, backup={backup_size}")
        
        # Cleanup
        source_file.unlink()
        backup_file.unlink()
        print("✓ Cleanup completed")
        
        return True
        
    except Exception as e:
        print(f"✗ Error during file copy test: {e}")
        # Cleanup on error
        try:
            if source_file.exists():
                source_file.unlink()
            if 'backup_file' in locals() and backup_file.exists():
                backup_file.unlink()
        except:
            pass
        return False

def test_backup_manager():
    """Test the actual BackupManager class."""
    print("\n" + "=" * 60)
    print("TESTING BACKUP MANAGER")
    print("=" * 60)
    
    try:
        from config import BackupConfig
        from logger import BackupLogger
        from backup_manager import BackupManager
        
        # Initialize components
        config = BackupConfig()
        logger = BackupLogger(config.get_log_file_path(), config.max_log_size_mb)
        backup_manager = BackupManager(
            backup_dir=config.backup_directory,
            logger=logger,
            max_retries=config.max_retry_attempts,
            retry_delay=config.retry_delay_seconds
        )
        
        print("✓ BackupManager initialized successfully")
        
        # Validate backup directory
        is_valid, error_msg = backup_manager.validate_backup_directory()
        if is_valid:
            print("✓ Backup directory validation passed")
        else:
            print(f"✗ Backup directory validation failed: {error_msg}")
            return False
        
        # Create test file
        source_dir = Path.home() / "Documents"
        test_file = source_dir / "backup_manager_test.docx"
        test_content = f"BackupManager test file created at {datetime.now()}"
        test_file.write_text(test_content, encoding='utf-8')
        print(f"✓ Created test file: {test_file}")
        
        # Test backup
        success = backup_manager.backup_file(test_file)
        if success:
            print("✓ BackupManager.backup_file() returned True")
            
            # Check if backup was actually created
            backup_files = list(config.backup_directory.glob("backup_manager_test_*.docx"))
            if backup_files:
                print(f"✓ Backup file created: {backup_files[0]}")
                
                # Verify content
                backup_content = backup_files[0].read_text(encoding='utf-8')
                if backup_content == test_content:
                    print("✓ Backup content matches original")
                else:
                    print("✗ Backup content does not match original")
                
                # Cleanup backup
                backup_files[0].unlink()
            else:
                print("✗ No backup file found despite success=True")
                return False
        else:
            print("✗ BackupManager.backup_file() returned False")
            return False
        
        # Cleanup
        test_file.unlink()
        print("✓ BackupManager test completed successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing BackupManager: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_system_info():
    """Display system information."""
    print("\n" + "=" * 60)
    print("SYSTEM INFORMATION")
    print("=" * 60)
    
    print(f"Operating System: {os.name}")
    print(f"Platform: {sys.platform}")
    print(f"Python Version: {sys.version}")
    print(f"Current Working Directory: {os.getcwd()}")
    print(f"User Home Directory: {Path.home()}")
    print(f"Current User: {os.getenv('USERNAME', 'Unknown')}")
    
    # Check if running as admin
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        print(f"Running as Administrator: {'Yes' if is_admin else 'No'}")
    except:
        print("Running as Administrator: Unknown")
    
    # Check available disk space
    try:
        import shutil
        total, used, free = shutil.disk_usage("C:/")
        print(f"C:\\ Drive Space: {free // (1024**3)} GB free of {total // (1024**3)} GB total")
    except:
        print("C:\\ Drive Space: Unknown")

def main():
    """Run all diagnostic tests."""
    print("BACKUP MONITOR DIAGNOSTIC TOOL")
    print("This tool will help identify why backups are not being created.")
    print()
    
    check_system_info()
    
    # Run tests
    tests = [
        ("Basic Permissions", test_basic_permissions),
        ("Backup Directory", test_backup_directory),
        ("File Copy", test_file_copy),
        ("Backup Manager", test_backup_manager),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"\n✗ {test_name} test failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("🎉 All tests passed! The backup system should work correctly.")
    else:
        print("❌ Some tests failed. Please address the issues above.")
        print("\nCommon solutions:")
        print("1. Run as Administrator if permission errors occur")
        print("2. Check antivirus software - it might be blocking file operations")
        print("3. Ensure C:\\ drive has sufficient free space")
        print("4. Check if backup directory is on a network drive (not supported)")
        print("5. Verify Windows user account has proper permissions")

if __name__ == "__main__":
    main()