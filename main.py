"""
Offline Windows Backup Monitor
Main entry point for the application
"""

import sys
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

# Import application components
from src.config import BackupConfig
from src.logger import BackupLogger
from src.backup_manager import BackupManager
from src.file_monitor import FileMonitor
from src.print_monitor import PrintMonitor
from src.system_tray import SystemTrayUI


class BackupMonitor:
    """Main application controller for the Backup Monitor.
    
    Orchestrates all components including configuration, logging, backup management,
    file monitoring, print monitoring, and system tray UI. Handles application
    lifecycle with graceful startup and shutdown.
    
    Attributes:
        config: Application configuration
        logger: Logging component
        backup_manager: Backup operations manager
        file_monitor: File system event monitor
        print_monitor: Print spooler monitor
        system_tray: System tray UI component
        is_running: Flag indicating if application is running
        exception_count: Counter for tracking exceptions
        exception_window_start: Timestamp for exception rate limiting window
    """
    
    def __init__(self):
        """Initialize the Backup Monitor application."""
        self.config: Optional[BackupConfig] = None
        self.logger: Optional[BackupLogger] = None
        self.backup_manager: Optional[BackupManager] = None
        self.file_monitor: Optional[FileMonitor] = None
        self.print_monitor: Optional[PrintMonitor] = None
        self.system_tray: Optional[SystemTrayUI] = None
        self.is_running = False
        
        # Exception rate limiting
        self.exception_count = 0
        self.exception_window_start = datetime.now()
        self.max_exceptions_per_minute = 100
    
    def _initialize_components(self):
        """Initialize all application components.
        
        Creates and configures all components in the correct order:
        1. Configuration
        2. Logger
        3. Backup Manager
        4. File Monitor
        5. Print Monitor
        6. System Tray UI
        
        Raises:
            Exception: If any component fails to initialize
        """
        try:
            # Initialize configuration
            self.config = BackupConfig()
            
            # Validate configuration
            is_valid, errors = self.config.validate()
            if not is_valid:
                error_msg = "Configuration validation failed:\n" + "\n".join(errors)
                print(f"ERROR: {error_msg}")
                raise ValueError(error_msg)
            
            # Initialize logger
            log_file_path = self.config.get_log_file_path()
            self.logger = BackupLogger(
                log_file_path=log_file_path,
                max_size_mb=self.config.max_log_size_mb
            )
            
            # Log application start
            self.logger.log_info("=" * 60)
            self.logger.log_info("Backup Monitor starting...")
            self.logger.log_info(f"Version: 1.0.0")
            self.logger.log_info(f"Backup Directory: {self.config.backup_directory}")
            self.logger.log_info(f"Log Directory: {self.config.log_directory}")
            
            # Initialize backup manager
            self.backup_manager = BackupManager(
                backup_dir=self.config.backup_directory,
                logger=self.logger,
                max_retries=self.config.max_retry_attempts,
                retry_delay=self.config.retry_delay_seconds
            )
            
            # Validate backup directory
            is_valid, error_msg = self.backup_manager.validate_backup_directory()
            if not is_valid:
                self.logger.log_error(f"Backup directory validation failed: {error_msg}")
            
            # Initialize file monitor
            self.file_monitor = FileMonitor(
                callback=self._on_file_event,
                logger=self.logger,
                config=self.config
            )
            
            # Initialize print monitor
            self.print_monitor = PrintMonitor(
                callback=self._on_print_event,
                logger=self.logger,
                config=self.config
            )
            
            # Initialize system tray UI
            self.system_tray = SystemTrayUI(
                on_exit_callback=self.stop,
                log_file_path=log_file_path
            )
            
            self.logger.log_info("All components initialized successfully")
            
        except Exception as e:
            error_msg = f"Failed to initialize components: {e}"
            if self.logger:
                self.logger.log_error(error_msg, e)
            else:
                print(f"ERROR: {error_msg}")
            raise
    
    def _on_file_event(self, file_path: Path):
        """Handle file event from file monitor.
        
        Called when a target file is opened or modified. Triggers backup
        operation and updates print monitor's recent files cache.
        
        Args:
            file_path: Path to the file that triggered the event
        """
        try:
            # Add to print monitor's recent files cache for path resolution
            if self.print_monitor:
                self.print_monitor.add_recent_file(file_path)
            
            # Trigger backup
            self.backup_manager.backup_file(file_path)
            
        except Exception as e:
            self.logger.log_error(f"Error handling file event for {file_path}", e)
            self._track_exception()
    
    def _on_print_event(self, file_path: Path):
        """Handle print event from print monitor.
        
        Called when a target file is sent to a printer. Triggers backup operation.
        
        Args:
            file_path: Path to the file that was printed
        """
        try:
            # Trigger backup
            self.backup_manager.backup_file(file_path)
            
        except Exception as e:
            self.logger.log_error(f"Error handling print event for {file_path}", e)
            self._track_exception()
    
    def _track_exception(self):
        """Track exception count for rate limiting.
        
        Monitors the number of exceptions within a 1-minute window.
        If more than max_exceptions_per_minute occur, the application
        will exit to prevent runaway errors.
        """
        current_time = datetime.now()
        
        # Reset counter if we're in a new time window
        time_diff = (current_time - self.exception_window_start).total_seconds()
        if time_diff >= 60:
            self.exception_count = 0
            self.exception_window_start = current_time
        
        # Increment exception count
        self.exception_count += 1
        
        # Check if we've exceeded the limit
        if self.exception_count > self.max_exceptions_per_minute:
            error_msg = f"Exception rate limit exceeded: {self.exception_count} exceptions in 1 minute"
            self.logger.log_error(error_msg)
            self.logger.log_info("Shutting down due to excessive errors")
            self.stop()
            sys.exit(1)
    
    def start(self):
        """Start all monitoring services and system tray UI.
        
        Initializes components, starts file and print monitoring,
        and displays the system tray icon. This method blocks until
        the application is stopped.
        """
        try:
            # Initialize all components
            self._initialize_components()
            
            # Mark as running
            self.is_running = True
            
            # Start file monitoring
            self.file_monitor.start()
            
            # Start print monitoring
            self.print_monitor.start()
            
            self.logger.log_info("Backup Monitor started successfully")
            self.logger.log_info("Monitoring for file and print events...")
            
            # Start system tray UI (blocking call)
            # This will run until user exits from system tray menu
            self.system_tray.start()
            
        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            self.logger.log_info("Keyboard interrupt received")
            self.stop()
            
        except Exception as e:
            error_msg = f"Fatal error in main application: {e}"
            if self.logger:
                self.logger.log_error(error_msg, e)
            else:
                print(f"ERROR: {error_msg}")
            self.stop()
            sys.exit(1)
    
    def stop(self):
        """Gracefully shutdown all components.
        
        Stops all monitoring services, cleans up resources, and logs
        the application shutdown. Can be called from exit callback
        or exception handler.
        """
        if not self.is_running:
            return
        
        try:
            self.is_running = False
            
            if self.logger:
                self.logger.log_info("Backup Monitor shutting down...")
            
            # Stop file monitoring
            if self.file_monitor:
                try:
                    self.file_monitor.stop()
                except Exception as e:
                    if self.logger:
                        self.logger.log_error("Error stopping file monitor", e)
            
            # Stop print monitoring
            if self.print_monitor:
                try:
                    self.print_monitor.stop()
                except Exception as e:
                    if self.logger:
                        self.logger.log_error("Error stopping print monitor", e)
            
            # Stop system tray (if not already stopped)
            if self.system_tray:
                try:
                    self.system_tray.stop()
                except Exception as e:
                    if self.logger:
                        self.logger.log_error("Error stopping system tray", e)
            
            if self.logger:
                self.logger.log_info("Backup Monitor stopped")
                self.logger.log_info("=" * 60)
            
        except Exception as e:
            error_msg = f"Error during shutdown: {e}"
            if self.logger:
                self.logger.log_error(error_msg, e)
            else:
                print(f"ERROR: {error_msg}")
    
    def run(self):
        """Main event loop with error handling wrapper.
        
        Wraps the start() method with comprehensive error handling.
        Catches all exceptions, logs them, and continues operation
        unless the exception rate limit is exceeded.
        """
        try:
            self.start()
        except Exception as e:
            # Log the error
            error_msg = f"Unhandled exception in main event loop: {e}"
            if self.logger:
                self.logger.log_error(error_msg, e)
            else:
                print(f"ERROR: {error_msg}")
            
            # Track exception for rate limiting
            self._track_exception()
            
            # Attempt graceful shutdown
            self.stop()
            sys.exit(1)


def main():
    """Main entry point for the Backup Monitor application."""
    try:
        # Create and run the application
        app = BackupMonitor()
        app.run()
        
    except Exception as e:
        print(f"FATAL ERROR: Failed to start Backup Monitor: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
