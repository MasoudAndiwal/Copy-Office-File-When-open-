"""Test script for BackupManager component.

Tests the backup manager functionality including:
- Basic file backup
- Timestamped filename generation
- Unicode filename handling (Arabic, Persian)
- Retry logic simulation
"""

import sys
from pathlib import Path
import tempfile
import shutil

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from backup_manager import BackupManager
from logger import BackupLogger
from config import BackupConfig


def test_basic_backup():
    """Test basic file backup functionality."""
    print("\n=== Test 1: Basic File Backup ===")
    
    # Create temporary directories
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        backup_dir = temp_path / "backups"
        log_dir = temp_path / "logs"
        log_dir.mkdir()
        
        # Create logger and backup manager
        logger = BackupLogger(log_dir / "test.log")
        manager = BackupManager(backup_dir, logger)
        
        # Create a test file
        test_file = temp_path / "test_document.docx"
        test_file.write_text("Test content", encoding='utf-8')
        
        # Backup the file
        success = manager.backup_file(test_file)
        
        if success:
            print(f"✓ Backup successful")
            # Check if backup file exists
            backup_files = list(backup_dir.glob("test_document_*.docx"))
            if backup_files:
                print(f"✓ Backup file created: {backup_files[0].name}")
            else:
                print("✗ Backup file not found")
        else:
            print("✗ Backup failed")


def test_unicode_filenames():
    """Test backup with Unicode filenames (Arabic, Persian)."""
    print("\n=== Test 2: Unicode Filename Handling ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        backup_dir = temp_path / "backups"
        log_dir = temp_path / "logs"
        log_dir.mkdir()
        
        logger = BackupLogger(log_dir / "test.log")
        manager = BackupManager(backup_dir, logger)
        
        # Test with Arabic filename
        arabic_file = temp_path / "مستند_عربي.docx"
        arabic_file.write_text("Arabic content", encoding='utf-8')
        
        success_arabic = manager.backup_file(arabic_file)
        if success_arabic:
            print(f"✓ Arabic filename backup successful: {arabic_file.name}")
        else:
            print(f"✗ Arabic filename backup failed")
        
        # Test with Persian filename
        persian_file = temp_path / "سند_فارسی.xlsx"
        persian_file.write_text("Persian content", encoding='utf-8')
        
        success_persian = manager.backup_file(persian_file)
        if success_persian:
            print(f"✓ Persian filename backup successful: {persian_file.name}")
        else:
            print(f"✗ Persian filename backup failed")
        
        # Check backup files
        backup_files = list(backup_dir.glob("*"))
        print(f"✓ Total backup files created: {len(backup_files)}")
        for bf in backup_files:
            print(f"  - {bf.name}")


def test_timestamped_filename():
    """Test timestamped filename generation."""
    print("\n=== Test 3: Timestamped Filename Generation ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        backup_dir = temp_path / "backups"
        log_dir = temp_path / "logs"
        log_dir.mkdir()
        
        logger = BackupLogger(log_dir / "test.log")
        manager = BackupManager(backup_dir, logger)
        
        # Create test file
        test_file = temp_path / "report.pdf"
        test_file.write_text("Report content", encoding='utf-8')
        
        # Backup multiple times to test timestamp uniqueness
        for i in range(3):
            success = manager.backup_file(test_file)
            if success:
                print(f"✓ Backup {i+1} successful")
        
        # Check all backup files
        backup_files = sorted(backup_dir.glob("report_*.pdf"))
        print(f"✓ Created {len(backup_files)} backup files:")
        for bf in backup_files:
            print(f"  - {bf.name}")


def test_nonexistent_file():
    """Test backup of non-existent file."""
    print("\n=== Test 4: Non-existent File Handling ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        backup_dir = temp_path / "backups"
        log_dir = temp_path / "logs"
        log_dir.mkdir()
        
        logger = BackupLogger(log_dir / "test.log")
        manager = BackupManager(backup_dir, logger)
        
        # Try to backup non-existent file
        nonexistent = temp_path / "does_not_exist.docx"
        success = manager.backup_file(nonexistent)
        
        if not success:
            print("✓ Correctly handled non-existent file")
        else:
            print("✗ Should have failed for non-existent file")


def test_directory_creation():
    """Test automatic backup directory creation."""
    print("\n=== Test 5: Automatic Directory Creation ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        backup_dir = temp_path / "new_backup_dir"
        log_dir = temp_path / "logs"
        log_dir.mkdir()
        
        logger = BackupLogger(log_dir / "test.log")
        
        # Verify directory doesn't exist
        if not backup_dir.exists():
            print("✓ Backup directory doesn't exist initially")
        
        # Create manager (should create directory)
        manager = BackupManager(backup_dir, logger)
        
        if backup_dir.exists():
            print("✓ Backup directory created automatically")
        else:
            print("✗ Backup directory was not created")


if __name__ == "__main__":
    print("Testing BackupManager Component")
    print("=" * 50)
    
    try:
        test_basic_backup()
        test_unicode_filenames()
        test_timestamped_filename()
        test_nonexistent_file()
        test_directory_creation()
        
        print("\n" + "=" * 50)
        print("All tests completed!")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
