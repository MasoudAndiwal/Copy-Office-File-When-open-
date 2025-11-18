"""
Global file monitoring using Windows API to detect file opens system-wide.

This approach monitors file opens regardless of location (USB, phone, network, etc.)
"""

import os
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Callable, Set, Dict
import psutil


class GlobalFileMonitor:
    """Monitor file opens system-wide using process monitoring.
    
    This approach monitors all running processes to detect when Office applications
    or PDF readers open files, regardless of file location.
    """
    
    def __init__(self, callback: Callable[[Path], None], logger, config):
        """Initialize the global file monitor.
        
        Args:
            callback: Function to call when a target file is opened
            logger: Logger instance for logging
            config: Configuration with target extensions and settings
        """
        self.callback = callback
        self.logger = logger
        self.config = config
        self.is_running = False
        self.monitor_thread = None
        self.last_event_times: Dict[str, datetime] = {}
        
        # Applications that open our target file types
        self.target_processes = {
            'winword.exe',      # Microsoft Word
            'excel.exe',        # Microsoft Excel
            'powerpnt.exe',     # Microsoft PowerPoint
            'acrord32.exe',     # Adobe Acrobat Reader
            'acrobat.exe',      # Adobe Acrobat Pro
            'foxitreader.exe',  # Foxit Reader
            'sumatra.exe',      # SumatraPDF
            'chrome.exe',       # Chrome (can open PDFs)
            'msedge.exe',       # Edge (can open PDFs)
            'firefox.exe',      # Firefox (can open PDFs)
        }
        
        # Track processes we've already seen
        self.seen_processes: Set[int] = set()
    
    def start(self):
        """Start global file monitoring."""
        if self.is_running:
            return
        
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        self.logger.log_info("Global file monitoring started")
    
    def stop(self):
        """Stop global file monitoring."""
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        self.logger.log_info("Global file monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop that checks for new processes."""
        while self.is_running:
            try:
                self._check_processes()
                time.sleep(2)  # Check every 2 seconds
            except Exception as e:
                self.logger.log_error("Error in global file monitoring loop", e)
                time.sleep(5)  # Wait longer on error
    
    def _check_processes(self):
        """Check all running processes for target applications."""
        try:
            current_processes = set()
            
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'create_time']):
                try:
                    proc_info = proc.info
                    pid = proc_info['pid']
                    name = proc_info['name']
                    cmdline = proc_info['cmdline']
                    
                    current_processes.add(pid)
                    
                    # Skip if we've already processed this process
                    if pid in self.seen_processes:
                        continue
                    
                    # Check if it's a target application
                    if name and name.lower() in self.target_processes:
                        self._process_new_application(pid, name, cmdline)
                
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    # Process disappeared or access denied, skip it
                    continue
            
            # Update seen processes (remove dead processes)
            self.seen_processes = current_processes
            
        except Exception as e:
            self.logger.log_error("Error checking processes", e)
    
    def _process_new_application(self, pid: int, name: str, cmdline: list):
        """Process a newly detected target application.
        
        Args:
            pid: Process ID
            name: Process name
            cmdline: Command line arguments
        """
        try:
            # Add to seen processes
            self.seen_processes.add(pid)
            
            # Extract file paths from command line
            file_paths = self._extract_file_paths(cmdline)
            
            for file_path in file_paths:
                if self._should_backup_file(file_path):
                    self.logger.log_info(f"Detected file open: {file_path} (via {name})")
                    self._trigger_backup(file_path)
        
        except Exception as e:
            self.logger.log_error(f"Error processing application {name} (PID: {pid})", e)
    
    def _extract_file_paths(self, cmdline: list) -> list[Path]:
        """Extract potential file paths from command line arguments.
        
        Args:
            cmdline: List of command line arguments
            
        Returns:
            List of valid file paths
        """
        file_paths = []
        
        if not cmdline:
            return file_paths
        
        for arg in cmdline[1:]:  # Skip the executable name
            try:
                # Skip obvious non-file arguments
                if not arg or arg.startswith('-') or arg.startswith('/'):
                    continue
                
                # Try to create a Path object
                path = Path(arg)
                
                # Check if it exists and is a file
                if path.exists() and path.is_file():
                    file_paths.append(path)
                
            except Exception:
                # Invalid path, skip it
                continue
        
        return file_paths
    
    def _should_backup_file(self, file_path: Path) -> bool:
        """Check if a file should be backed up.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if file should be backed up
        """
        try:
            # Check file extension
            if not self.config.is_target_file(file_path):
                return False
            
            # Check if it's in the backup directory (prevent recursive backups)
            if self.config.is_in_backup_directory(file_path):
                return False
            
            # Check debouncing
            file_key = str(file_path.resolve())
            current_time = datetime.now()
            
            if file_key in self.last_event_times:
                last_time = self.last_event_times[file_key]
                time_diff = (current_time - last_time).total_seconds()
                
                if time_diff < self.config.event_debounce_seconds:
                    return False
            
            # Update last event time
            self.last_event_times[file_key] = current_time
            
            return True
            
        except Exception as e:
            self.logger.log_error(f"Error checking if should backup {file_path}", e)
            return False
    
    def _trigger_backup(self, file_path: Path):
        """Trigger backup for a file.
        
        Args:
            file_path: Path to the file to backup
        """
        try:
            self.callback(file_path)
        except Exception as e:
            self.logger.log_error(f"Error triggering backup for {file_path}", e)


# Alternative approach using Windows Event Tracing (more advanced)
class WindowsETWFileMonitor:
    """
    Advanced file monitoring using Windows Event Tracing (ETW).
    This would require additional dependencies and is more complex.
    """
    
    def __init__(self, callback: Callable[[Path], None], logger, config):
        self.callback = callback
        self.logger = logger
        self.config = config
        # This would require pywin32 and ETW setup
        # Implementation would be more complex but more accurate
        pass
    
    def start(self):
        """Start ETW-based monitoring."""
        # Would implement ETW file access monitoring
        # This is more advanced and requires additional setup
        self.logger.log_info("ETW monitoring not implemented yet")
        pass
    
    def stop(self):
        """Stop ETW-based monitoring."""
        pass