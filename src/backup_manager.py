"""Backup manager component for the Backup Monitor application.

This module provides the BackupManager class that handles file backup operations
including timestamped filename generation, file copying with metadata preservation,
and retry logic for locked files.
"""

from pathlib import Path
from datetime import datetime
import shutil
import time
from typing import Optional, Tuple
import os


class BackupManager:
    """Manager class for handling file backup operations.
    
    Handles creating timestamped backups of files with retry logic for locked files,
    proper error handling, and Unicode filename support.
    
    Attributes:
        backup_dir: Directory where backup files are stored
        logger: Logger instance for logging backup operations
        max_retries: Maximum number of retry attempts for locked files
        retry_delay: Delay in seconds between retry attempts
    """
    
    def __init__(self, backup_dir: Path, logger, max_retries: int = 3, retry_delay: int = 2):
        """Initialize the BackupManager.
        
        Args:
            backup_dir: Path to the backup directory
            logger: BackupLogger instance for logging operations
            max_retries: Maximum number of retry attempts (default: 3)
            retry_delay: Delay between retries in seconds (default: 2)
        """
        self.backup_dir = Path(backup_dir)
        self.logger = logger
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Ensure backup directory exists
        self._ensure_backup_directory()
    
    def _ensure_backup_directory(self):
        """Create backup directory if it doesn't exist.
        
        Creates the backup directory and all parent directories as needed.
        Logs success or failure of directory creation.
        """
        try:
            if not self.backup_dir.exists():
                self.backup_dir.mkdir(parents=True, exist_ok=True)
                self.logger.log_info(f"Created backup directory: {self.backup_dir}")
            
            # Verify directory is writable by creating a test file
            if self.backup_dir.exists():
                test_file = self.backup_dir / ".write_test"
                try:
                    test_file.write_text("test")
                    test_file.unlink()
                    self.logger.log_info(f"Backup directory is writable: {self.backup_dir}")
                except PermissionError:
                    self.logger.log_error(f"Backup directory exists but is NOT writable: {self.backup_dir}")
                    self.logger.log_error(f"Please check folder permissions or run as Administrator")
                except Exception as e:
                    self.logger.log_error(f"Backup directory write test failed: {e}")
        except PermissionError as e:
            self.logger.log_error(f"Permission denied creating backup directory: {self.backup_dir}", e)
            self.logger.log_error(f"Try running as Administrator or use a different backup location")
        except Exception as e:
            self.logger.log_error(f"Failed to create backup directory: {self.backup_dir}", e)
    
    def _generate_backup_filename(self, original_path: Path) -> Path:
        """Generate a timestamped filename for the backup.
        
        Creates a filename in the format: filename_YYYY-MM-DD_HH-MM-SS.ext
        Preserves the original file extension and handles Unicode characters.
        
        Args:
            original_path: Path to the original file
            
        Returns:
            Path object for the backup file with timestamped name
            
        Example:
            report.docx -> C:/WordBackups/report_2025-01-15_14-30-00.docx
        """
        path_obj = Path(original_path)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        
        # Generate new filename with timestamp
        new_name = f"{path_obj.stem}_{timestamp}{path_obj.suffix}"
        
        return self.backup_dir / new_name

    def _copy_with_retry(self, source: Path, destination: Path) -> Tuple[bool, Optional[str]]:
        """Copy file with retry logic for locked files.
        
        Attempts to copy the file using multiple methods:
        1. shutil.copy2() - preserves metadata
        2. shutil.copy() - basic copy without metadata
        3. Manual read/write - fallback for permission issues
        
        Args:
            source: Path to the source file
            destination: Path to the destination file
            
        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        for attempt in range(1, self.max_retries + 1):
            try:
                # Method 1: Try shutil.copy2() to preserve file metadata
                shutil.copy2(source, destination)
                
                # Verify the copy was successful
                if destination.exists() and destination.stat().st_size > 0:
                    if attempt > 1:
                        self.logger.log_info(f"Successfully copied file on attempt {attempt}: {source}")
                    return (True, None)
                else:
                    raise IOError("File copied but verification failed")
                
            except PermissionError as e:
                # Try alternative copy methods before giving up
                if attempt < self.max_retries:
                    self.logger.log_info(f"Permission error, trying alternative method (attempt {attempt}/{self.max_retries}): {source}")
                    time.sleep(self.retry_delay)
                    
                    # Try Method 2: Basic copy without metadata
                    try:
                        shutil.copy(source, destination)
                        if destination.exists() and destination.stat().st_size > 0:
                            self.logger.log_info(f"Successfully copied using basic copy method: {source}")
                            return (True, None)
                    except:
                        pass
                    
                    # Try Method 3: Manual read/write
                    try:
                        with open(source, 'rb') as src_file:
                            content = src_file.read()
                        with open(destination, 'wb') as dst_file:
                            dst_file.write(content)
                        if destination.exists() and destination.stat().st_size > 0:
                            self.logger.log_info(f"Successfully copied using manual read/write: {source}")
                            return (True, None)
                    except Exception as manual_error:
                        self.logger.log_error(f"Manual copy also failed: {manual_error}")
                else:
                    error_msg = f"Permission denied after {self.max_retries} attempts and all copy methods: {str(e)}"
                    return (False, error_msg)
                    
            except FileNotFoundError as e:
                # Source file doesn't exist or was deleted
                error_msg = f"Source file not found: {str(e)}"
                return (False, error_msg)
                
            except OSError as e:
                # Other OS-level errors (disk full, invalid path, etc.)
                # Check if it's a sharing violation (file locked)
                if "sharing violation" in str(e).lower() or "being used by another process" in str(e).lower():
                    if attempt < self.max_retries:
                        self.logger.log_info(f"File in use, retry attempt {attempt}/{self.max_retries}: {source}")
                        time.sleep(self.retry_delay)
                    else:
                        error_msg = f"File in use after {self.max_retries} attempts: {str(e)}"
                        return (False, error_msg)
                else:
                    # Non-retryable OS error
                    error_msg = f"OS error: {str(e)}"
                    return (False, error_msg)
                    
            except Exception as e:
                # Unexpected error, don't retry
                error_msg = f"Unexpected error: {type(e).__name__}: {str(e)}"
                return (False, error_msg)
        
        # Should not reach here, but just in case
        return (False, "Unknown error during file copy")
    
    def backup_file(self, source_path: Path) -> bool:
        """Create a timestamped backup of the specified file.
        
        Main entry point for backing up a file. Validates the source file,
        generates a timestamped backup filename, ensures the backup directory
        exists, and copies the file with retry logic.
        
        Args:
            source_path: Path to the file to backup
            
        Returns:
            True if backup was successful, False otherwise
        """
        try:
            # Convert to Path object if string
            if isinstance(source_path, str):
                source_path = Path(source_path)
            
            # Validate source file exists
            if not source_path.exists():
                self.logger.log_backup_failure(source_path, "Source file does not exist")
                return False
            
            # Validate source is a file (not a directory)
            if not source_path.is_file():
                self.logger.log_backup_failure(source_path, "Source is not a file")
                return False
            
            # Ensure backup directory exists and is writable
            self._ensure_backup_directory()
            
            # Verify backup directory is accessible
            if not self.backup_dir.exists():
                self.logger.log_backup_failure(source_path, "Backup directory does not exist and could not be created")
                return False
            
            # Generate timestamped backup filename
            destination_path = self._generate_backup_filename(source_path)
            
            # Handle filename collision (if backup with same timestamp exists)
            counter = 1
            original_destination = destination_path
            while destination_path.exists():
                # Add counter to filename
                new_name = f"{original_destination.stem}_{counter}{original_destination.suffix}"
                destination_path = self.backup_dir / new_name
                counter += 1
            
            # Copy file with retry logic
            success, error_msg = self._copy_with_retry(source_path, destination_path)
            
            if success:
                self.logger.log_backup_success(source_path, destination_path)
                return True
            else:
                self.logger.log_backup_failure(source_path, error_msg)
                return False
                
        except Exception as e:
            # Catch any unexpected errors
            self.logger.log_error(f"Unexpected error during backup of {source_path}", e)
            return False
    
    def validate_backup_directory(self) -> Tuple[bool, Optional[str]]:
        """Validate that the backup directory exists and is writable.
        
        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        try:
            # Check if directory exists
            if not self.backup_dir.exists():
                return (False, f"Backup directory does not exist: {self.backup_dir}")
            
            # Check if it's actually a directory
            if not self.backup_dir.is_dir():
                return (False, f"Backup path is not a directory: {self.backup_dir}")
            
            # Check if directory is writable
            if not os.access(self.backup_dir, os.W_OK):
                return (False, f"Backup directory is not writable: {self.backup_dir}")
            
            return (True, None)
            
        except Exception as e:
            return (False, f"Error validating backup directory: {str(e)}")
