"""Configuration management for the Backup Monitor application.

This module defines the BackupConfig dataclass that holds all configuration
settings for the application, including paths, file extensions, and operational
parameters.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import List
import os
import json


@dataclass
class BackupConfig:
    """Configuration settings for the Backup Monitor application.
    
    Attributes:
        backup_directory: Directory where backup files are stored
        log_directory: Directory where log files are stored
        log_file_name: Name of the log file
        max_log_size_mb: Maximum log file size before rotation (in MB)
        max_retry_attempts: Number of retry attempts for locked files
        retry_delay_seconds: Delay between retry attempts (in seconds)
        print_poll_interval_seconds: Interval for polling print spooler (in seconds)
        event_debounce_seconds: Time window to debounce duplicate events (in seconds)
        target_extensions: List of file extensions to monitor and backup
        monitored_paths: List of directories to monitor for file events
    """
    
    backup_directory: Path = Path("C:/WordBackups")
    log_directory: Path = Path("C:/BackupMonitor")
    log_file_name: str = "backup_log.txt"
    max_log_size_mb: int = 10
    max_retry_attempts: int = 3
    retry_delay_seconds: int = 2
    print_poll_interval_seconds: int = 2
    event_debounce_seconds: int = 2
    
    target_extensions: List[str] = field(default_factory=lambda: [
        # Microsoft Word formats
        '.doc', '.docx', '.docm', '.dotx', '.dotm', '.dot',
        # Microsoft Excel formats  
        '.xls', '.xlsx', '.xlsm', '.xltx', '.xltm', '.xlsb', '.xlt', '.xlam', '.xla', '.xlw',
        # Microsoft PowerPoint formats
        '.ppt', '.pptx', '.pptm', '.potx', '.potm', '.pot', '.ppam', '.ppa', '.pps', '.ppsx', '.ppsm',
        # PDF formats
        '.pdf', '.pdfa', '.pdfx'
    ])
    
    monitored_paths: List[Path] = field(default_factory=lambda: [
        Path.home() / "Desktop",
        Path.home() / "Documents",
        Path.home() / "Downloads",
    ])
    
    def __post_init__(self):
        """Convert string paths to Path objects and resolve them."""
        # Try to load from config.json if it exists
        self._load_from_json()
        
        self.backup_directory = self._resolve_path(self.backup_directory)
        self.log_directory = self._resolve_path(self.log_directory)
        self.monitored_paths = [self._resolve_path(p) for p in self.monitored_paths]
    
    def _resolve_path(self, path: Path) -> Path:
        """Resolve a path to an absolute Windows path.
        
        Args:
            path: Path to resolve
            
        Returns:
            Resolved absolute path
        """
        if isinstance(path, str):
            path = Path(path)
        
        # Expand user home directory if present
        path = path.expanduser()
        
        # Convert to absolute path
        if not path.is_absolute():
            path = path.resolve()
        
        return path
    
    def _load_from_json(self):
        """Load configuration from config.json if it exists."""
        config_file = Path("config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # Update configuration from JSON
                if 'backup_directory' in config_data:
                    self.backup_directory = Path(config_data['backup_directory'])
                
                if 'log_directory' in config_data:
                    self.log_directory = Path(config_data['log_directory'])
                
                if 'monitored_paths' in config_data:
                    paths = [Path(p) for p in config_data['monitored_paths']]
                    # Add additional paths if specified
                    if 'additional_paths' in config_data:
                        additional = [Path(p) for p in config_data['additional_paths'] if p.strip()]
                        paths.extend(additional)
                    self.monitored_paths = paths
                
                if 'target_extensions' in config_data:
                    self.target_extensions = config_data['target_extensions']
                
                if 'max_retry_attempts' in config_data:
                    self.max_retry_attempts = config_data['max_retry_attempts']
                
                if 'retry_delay_seconds' in config_data:
                    self.retry_delay_seconds = config_data['retry_delay_seconds']
                
                if 'event_debounce_seconds' in config_data:
                    self.event_debounce_seconds = config_data['event_debounce_seconds']
                
                if 'print_poll_interval_seconds' in config_data:
                    self.print_poll_interval_seconds = config_data['print_poll_interval_seconds']
                
                if 'max_log_size_mb' in config_data:
                    self.max_log_size_mb = config_data['max_log_size_mb']
                    
            except Exception as e:
                print(f"Warning: Could not load config.json: {e}")
                print("Using default configuration")
    
    def validate(self) -> tuple[bool, List[str]]:
        """Validate the configuration settings.
        
        Returns:
            Tuple of (is_valid, list_of_error_messages)
        """
        errors = []
        
        # Validate backup directory
        if not self.backup_directory:
            errors.append("Backup directory cannot be empty")
        
        # Validate log directory
        if not self.log_directory:
            errors.append("Log directory cannot be empty")
        
        # Validate log file name
        if not self.log_file_name or not self.log_file_name.strip():
            errors.append("Log file name cannot be empty")
        
        # Validate numeric parameters
        if self.max_log_size_mb <= 0:
            errors.append("Max log size must be greater than 0")
        
        if self.max_retry_attempts < 0:
            errors.append("Max retry attempts cannot be negative")
        
        if self.retry_delay_seconds < 0:
            errors.append("Retry delay cannot be negative")
        
        if self.print_poll_interval_seconds <= 0:
            errors.append("Print poll interval must be greater than 0")
        
        if self.event_debounce_seconds < 0:
            errors.append("Event debounce seconds cannot be negative")
        
        # Validate target extensions
        if not self.target_extensions:
            errors.append("Target extensions list cannot be empty")
        else:
            for ext in self.target_extensions:
                if not ext.startswith('.'):
                    errors.append(f"Invalid extension format: {ext} (must start with '.')")
        
        # Validate monitored paths
        if not self.monitored_paths:
            errors.append("Monitored paths list cannot be empty")
        
        return (len(errors) == 0, errors)
    
    def get_log_file_path(self) -> Path:
        """Get the full path to the log file.
        
        Returns:
            Full path to the log file
        """
        return self.log_directory / self.log_file_name
    
    def is_target_file(self, file_path: Path) -> bool:
        """Check if a file should be backed up based on its extension.
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            True if the file extension is in the target extensions list
        """
        if isinstance(file_path, str):
            file_path = Path(file_path)
        
        return file_path.suffix.lower() in [ext.lower() for ext in self.target_extensions]
    
    def is_in_backup_directory(self, file_path: Path) -> bool:
        """Check if a file is within the backup directory.
        
        This is used to prevent recursive backups.
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            True if the file is within the backup directory
        """
        if isinstance(file_path, str):
            file_path = Path(file_path)
        
        try:
            file_path = file_path.resolve()
            backup_dir = self.backup_directory.resolve()
            return backup_dir in file_path.parents or file_path == backup_dir
        except (OSError, ValueError):
            # If path resolution fails, assume it's not in backup directory
            return False
