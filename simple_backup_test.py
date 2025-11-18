"""
Simple backup test to verify the backup functionality works.
Run this on the other computer to test if backups are actually being created.
"""

import sys
from pathlib import Path
from datetime import datetime
import shutil

def create_test_file():
    """Create a test Word document."""
    test_dir = Path.home() / "Documents"
    test_file = test_dir / "backup_test.docx"
    
    content = f"Test document created at {datetime.now()}\nThis is a test for backup functionality."
    test_file.write_text(content, encoding='utf-8')
    
    print(f"Created test file: {test_file}")
    return test_file

def manual_backup_test():
    """Manually test the backup process."""
    print("=" * 50)
    print("MANUAL BACKUP TEST")
    print("=" * 50)
    
    # Create backup directory
    backup_dir = Path("C:/WordBackups")
    try:
        backup_dir.mkdir(parents=True, exist_ok=True)
        print(f"✓ Backup directory ready: {backup_dir}")
    except Exception as e:
        print(f"✗ Failed to create backup directory: {e}")
        return False
    
    # Create test file
    try:
        test_file = create_test_file()
    except Exception as e:
        print(f"✗ Failed to create test file: {e}")
        return False
    
    # Create backup manually
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup_name = f"backup_test_{timestamp}.docx"
        backup_path = backup_dir / backup_name
        
        shutil.copy2(test_file, backup_path)
        print(f"✓ Backup created: {backup_path}")
        
        # Verify backup exists
        if backup_path.exists():
            size = backup_path.stat().st_size
            print(f"✓ Backup file verified: {size} bytes")
            
            # List all files in backup directory
            backup_files = list(backup_dir.glob("*"))
            print(f"✓ Total files in backup directory: {len(backup_files)}")
            for f in backup_files:
                print(f"  - {f.name} ({f.stat().st_size} bytes)")
            
            return True
        else:
            print("✗ Backup file was not created")
            return False
            
    except Exception as e:
        print(f"✗ Failed to create backup: {e}")
        return False
    finally:
        # Cleanup test file
        try:
            if test_file.exists():
                test_file.unlink()
                print("✓ Test file cleaned up")
        except:
            pass

def test_with_backup_manager():
    """Test using the actual BackupManager class."""
    print("\n" + "=" * 50)
    print("BACKUP MANAGER TEST")
    print("=" * 50)
    
    try:
        # Add src to path
        sys.path.insert(0, str(Path(__file__).parent / "src"))
        
        from config import BackupConfig
        from logger import BackupLogger
        from backup_manager import BackupManager
        
        # Initialize
        config = BackupConfig()
        print(f"✓ Config loaded - Backup dir: {config.backup_directory}")
        
        logger = BackupLogger(config.get_log_file_path(), config.max_log_size_mb)
        print(f"✓ Logger initialized - Log file: {config.get_log_file_path()}")
        
        backup_manager = BackupManager(
            backup_dir=config.backup_directory,
            logger=logger
        )
        print("✓ BackupManager initialized")
        
        # Create test file
        test_file = create_test_file()
        
        # Perform backup
        print(f"Attempting to backup: {test_file}")
        success = backup_manager.backup_file(test_file)
        
        if success:
            print("✓ BackupManager reported success")
            
            # Check if backup actually exists
            backup_files = list(config.backup_directory.glob("backup_test_*.docx"))
            if backup_files:
                print(f"✓ Found {len(backup_files)} backup file(s):")
                for bf in backup_files:
                    print(f"  - {bf.name} ({bf.stat().st_size} bytes)")
            else:
                print("✗ No backup files found despite success report!")
                
                # List all files in backup directory
                all_files = list(config.backup_directory.glob("*"))
                print(f"All files in backup directory ({len(all_files)}):")
                for f in all_files:
                    print(f"  - {f.name}")
        else:
            print("✗ BackupManager reported failure")
        
        # Cleanup
        test_file.unlink()
        
        return success
        
    except Exception as e:
        print(f"✗ Error in BackupManager test: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run backup tests."""
    print("SIMPLE BACKUP TEST")
    print("This will test if backup functionality works on this computer.")
    print()
    
    # Test 1: Manual backup
    manual_success = manual_backup_test()
    
    # Test 2: BackupManager
    manager_success = test_with_backup_manager()
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Manual backup test: {'✓ PASS' if manual_success else '✗ FAIL'}")
    print(f"BackupManager test: {'✓ PASS' if manager_success else '✗ FAIL'}")
    
    if manual_success and manager_success:
        print("\n🎉 Both tests passed! Backup functionality is working.")
    elif manual_success and not manager_success:
        print("\n⚠️  Manual backup works but BackupManager has issues.")
        print("Check the log file at C:/BackupMonitor/backup_log.txt for errors.")
    else:
        print("\n❌ Backup functionality is not working.")
        print("Possible issues:")
        print("1. No permission to write to C:\\ drive")
        print("2. Antivirus blocking file operations")
        print("3. Insufficient disk space")
        print("4. User account restrictions")

if __name__ == "__main__":
    main()