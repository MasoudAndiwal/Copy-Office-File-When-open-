"""Logging component for the Backup Monitor application.

This module provides centralized logging functionality with automatic log rotation
and UTF-8 encoding support for Unicode filenames.
"""

from pathlib import Path
from datetime import datetime
import traceback
from typing import Optional


class BackupLogger:
    """Logger class for the Backup Monitor application.
    
    Handles all logging operations including informational messages, errors,
    backup events, and automatic log rotation when file size exceeds threshold.
    
    Attributes:
        log_file_path: Path to the log file
        max_size_bytes: Maximum log file size before rotation (in bytes)
        encoding: Character encoding for log file (UTF-8 for Unicode support)
    """
    
    def __init__(self, log_file_path: Path, max_size_mb: int = 10):
        """Initialize the BackupLogger.
        
        Args:
            log_file_path: Path to the log file
            max_size_mb: Maximum log file size in MB before rotation (default: 10)
        """
        self.log_file_path = Path(log_file_path)
        self.max_size_bytes = max_size_mb * 1024 * 1024  # Convert MB to bytes
        self.encoding = 'utf-8'
        
        # Initialize log file and directory
        self._initialize_log_file()
    
    def _initialize_log_file(self):
        """Initialize the log file and create directory if needed.
        
        Creates the log directory if it doesn't exist and ensures the log file
        is accessible for writing.
        """
        try:
            # Create log directory if it doesn't exist
            self.log_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create log file if it doesn't exist
            if not self.log_file_path.exists():
                self.log_file_path.touch()
                self._write_log("INFO", "Log file initialized")
        except Exception as e:
            # If we can't initialize the log file, print to console as fallback
            print(f"ERROR: Failed to initialize log file at {self.log_file_path}: {e}")
    
    def _format_timestamp(self) -> str:
        """Format current timestamp for log entries.
        
        Returns:
            Formatted timestamp string in format: YYYY-MM-DD HH:MM:SS
        """
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _write_log(self, level: str, message: str):
        """Write a log entry to the log file.
        
        Args:
            level: Log level (INFO, ERROR, BACKUP, etc.)
            message: Log message to write
        """
        try:
            # Check if rotation is needed before writing
            self._rotate_if_needed()
            
            # Format log entry
            timestamp = self._format_timestamp()
            log_entry = f"[{timestamp}] {level}: {message}\n"
            
            # Write to log file with UTF-8 encoding
            with open(self.log_file_path, 'a', encoding=self.encoding) as f:
                f.write(log_entry)
        except Exception as e:
            # Fallback to console if file writing fails
            print(f"ERROR: Failed to write to log file: {e}")
            print(f"Original message: [{level}] {message}")
    
    def _rotate_if_needed(self):
        """Check log file size and rotate if it exceeds the maximum size.
        
        When the log file exceeds max_size_bytes, it is renamed with a timestamp
        and a new log file is created.
        """
        try:
            # Check if log file exists and get its size
            if not self.log_file_path.exists():
                return
            
            file_size = self.log_file_path.stat().st_size
            
            # Rotate if file size exceeds maximum
            if file_size >= self.max_size_bytes:
                # Generate timestamped filename for rotated log
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                rotated_name = f"{self.log_file_path.stem}_{timestamp}{self.log_file_path.suffix}"
                rotated_path = self.log_file_path.parent / rotated_name
                
                # Handle filename collision by adding a counter
                counter = 1
                while rotated_path.exists():
                    rotated_name = f"{self.log_file_path.stem}_{timestamp}_{counter}{self.log_file_path.suffix}"
                    rotated_path = self.log_file_path.parent / rotated_name
                    counter += 1
                
                # Rename current log file
                self.log_file_path.rename(rotated_path)
                
                # Create new log file
                self.log_file_path.touch()
                self._write_log("INFO", f"Log rotated. Previous log saved as: {rotated_name}")
                
                # Clean up old rotated logs (keep last 5)
                self._cleanup_old_logs()
        except Exception as e:
            # If rotation fails, log the error but continue
            print(f"ERROR: Failed to rotate log file: {e}")
    
    def _cleanup_old_logs(self):
        """Remove old rotated log files, keeping only the most recent 5.
        
        This prevents unlimited accumulation of rotated log files.
        """
        try:
            # Find all rotated log files
            log_pattern = f"{self.log_file_path.stem}_*{self.log_file_path.suffix}"
            rotated_logs = sorted(
                self.log_file_path.parent.glob(log_pattern),
                key=lambda p: p.stat().st_mtime,
                reverse=True
            )
            
            # Delete logs beyond the 5 most recent
            for old_log in rotated_logs[5:]:
                old_log.unlink()
        except Exception as e:
            print(f"ERROR: Failed to cleanup old log files: {e}")
    
    def log_info(self, message: str):
        """Log an informational message.
        
        Args:
            message: Informational message to log
        """
        self._write_log("INFO", message)
    
    def log_error(self, message: str, exception: Optional[Exception] = None):
        """Log an error message with optional exception details.
        
        Args:
            message: Error message to log
            exception: Optional exception object to include in the log
        """
        error_msg = message
        
        if exception:
            error_msg += f"\n  Exception: {type(exception).__name__}: {str(exception)}"
            error_msg += f"\n  Traceback: {traceback.format_exc()}"
        
        self._write_log("ERROR", error_msg)
    
    def log_backup_success(self, source: Path, destination: Path):
        """Log a successful backup operation.
        
        Args:
            source: Path to the source file that was backed up
            destination: Path to the backup destination file
        """
        message = f"{source} -> {destination}"
        self._write_log("BACKUP", message)
    
    def log_backup_failure(self, source: Path, error: str):
        """Log a failed backup operation.
        
        Args:
            source: Path to the source file that failed to backup
            error: Error message describing the failure
        """
        message = f"Failed to backup {source} - {error}"
        self._write_log("ERROR", message)
