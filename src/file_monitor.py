"""File monitoring component for the Backup Monitor application.

This module provides the FileMonitor class that uses watchdog to monitor file system
events and trigger backup operations when target files are opened or modified.
"""

from pathlib import Path
from datetime import datetime, timedelta
from typing import Callable, Dict, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent


class FileMonitor:
    """Monitor file system events for target file types.
    
    Uses watchdog library with Windows-specific observer to detect file open
    and modified events. Implements event debouncing to prevent duplicate backups
    and excludes the backup directory from monitoring.
    
    Attributes:
        callback: Function to call when a target file event is detected
        logger: Logger instance for logging monitoring events
        config: Configuration object with monitored paths and settings
        observer: Watchdog observer instance for file system monitoring
        event_handler: Custom event handler for processing file events
        last_event_times: Dictionary tracking last event time for each file
    """
    
    def __init__(self, callback: Callable[[Path], None], logger, config):
        """Initialize the FileMonitor.
        
        Args:
            callback: Function to call with file path when target file event detected
            logger: BackupLogger instance for logging operations
            config: BackupConfig instance with monitoring settings
        """
        self.callback = callback
        self.logger = logger
        self.config = config
        self.observer = None
        self.event_handler = None
        self.last_event_times: Dict[str, datetime] = {}
    
    def start(self):
        """Start monitoring file system events.
        
        Initializes the watchdog observer and starts monitoring all configured
        paths. Logs the start of monitoring and any errors encountered.
        """
        try:
            # Create custom event handler
            self.event_handler = TargetFileEventHandler(
                callback=self._on_file_event,
                config=self.config,
                logger=self.logger
            )
            
            # Create observer (uses WindowsApiObserver on Windows)
            self.observer = Observer()
            
            # Schedule monitoring for each configured path
            for path in self.config.monitored_paths:
                if path.exists() and path.is_dir():
                    self.observer.schedule(
                        self.event_handler,
                        str(path),
                        recursive=True
                    )
                    self.logger.log_info(f"Monitoring started for: {path}")
                else:
                    self.logger.log_error(f"Monitored path does not exist or is not a directory: {path}")
            
            # Start the observer
            self.observer.start()
            self.logger.log_info("File monitoring started successfully")
            
        except Exception as e:
            self.logger.log_error("Failed to start file monitoring", e)
            raise
    
    def stop(self):
        """Stop monitoring file system events.
        
        Gracefully stops the watchdog observer and cleans up resources.
        """
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join(timeout=5)
                self.logger.log_info("File monitoring stopped")
        except Exception as e:
            self.logger.log_error("Error stopping file monitoring", e)
    
    def _on_file_event(self, file_path: Path):
        """Handle file event with debouncing logic.
        
        Called by the event handler when a target file event is detected.
        Implements debouncing to prevent duplicate backups of the same file
        within the configured time window.
        
        Args:
            file_path: Path to the file that triggered the event
        """
        try:
            # Convert to absolute path for consistent tracking
            file_path = file_path.resolve()
            file_key = str(file_path)
            
            # Check if this file was recently processed (debouncing)
            current_time = datetime.now()
            if file_key in self.last_event_times:
                last_time = self.last_event_times[file_key]
                time_diff = (current_time - last_time).total_seconds()
                
                if time_diff < self.config.event_debounce_seconds:
                    # Event is within debounce window, ignore it
                    return
            
            # Update last event time for this file
            self.last_event_times[file_key] = current_time
            
            # Clean up old entries from tracking dictionary (older than 1 hour)
            self._cleanup_old_event_times()
            
            # Call the backup callback
            self.logger.log_info(f"File event detected: {file_path}")
            self.callback(file_path)
            
        except Exception as e:
            self.logger.log_error(f"Error processing file event for {file_path}", e)
    
    def _cleanup_old_event_times(self):
        """Remove old entries from event tracking dictionary.
        
        Removes entries older than 1 hour to prevent unlimited memory growth.
        """
        try:
            current_time = datetime.now()
            cutoff_time = current_time - timedelta(hours=1)
            
            # Find keys to remove
            keys_to_remove = [
                key for key, timestamp in self.last_event_times.items()
                if timestamp < cutoff_time
            ]
            
            # Remove old entries
            for key in keys_to_remove:
                del self.last_event_times[key]
                
        except Exception as e:
            self.logger.log_error("Error cleaning up event times", e)


class TargetFileEventHandler(FileSystemEventHandler):
    """Custom event handler for watchdog file system events.
    
    Filters events to only process target file types and excludes files
    in the backup directory to prevent recursive backups.
    
    Attributes:
        callback: Function to call when a target file event is detected
        config: Configuration object with file extensions and backup directory
        logger: Logger instance for logging events
    """
    
    def __init__(self, callback: Callable[[Path], None], config, logger):
        """Initialize the event handler.
        
        Args:
            callback: Function to call with file path when event detected
            config: BackupConfig instance with filtering settings
            logger: BackupLogger instance for logging
        """
        super().__init__()
        self.callback = callback
        self.config = config
        self.logger = logger
    
    def on_modified(self, event: FileSystemEvent):
        """Handle file modified events.
        
        Args:
            event: File system event from watchdog
        """
        if not event.is_directory:
            self._process_event(event.src_path)
    
    def on_created(self, event: FileSystemEvent):
        """Handle file created events.
        
        Args:
            event: File system event from watchdog
        """
        if not event.is_directory:
            self._process_event(event.src_path)
    
    def _process_event(self, file_path_str: str):
        """Process a file system event.
        
        Filters events based on file extension and location, then calls
        the callback for valid target files.
        
        Args:
            file_path_str: String path to the file that triggered the event
        """
        try:
            file_path = Path(file_path_str)
            
            # Check if file exists (it might have been deleted already)
            if not file_path.exists():
                return
            
            # Check if it's a file (not a directory)
            if not file_path.is_file():
                return
            
            # Check if file is in backup directory (prevent recursive backups)
            if self.config.is_in_backup_directory(file_path):
                return
            
            # Check if file extension matches target extensions
            if not self.config.is_target_file(file_path):
                return
            
            # File passed all filters, trigger callback
            self.callback(file_path)
            
        except Exception as e:
            # Log error but don't crash the monitoring
            self.logger.log_error(f"Error processing event for {file_path_str}", e)
