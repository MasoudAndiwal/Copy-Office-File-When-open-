"""Print monitoring component for the Backup Monitor application.

This module provides the PrintMonitor class that monitors Windows print spooler
events and triggers backup operations when target files are printed.
"""

from pathlib import Path
from datetime import datetime, timedelta
from typing import Callable, Dict, Set, Optional, List
import threading
import time


class PrintMonitor:
    """Monitor Windows print spooler for print job events.
    
    Polls the Windows print spooler at regular intervals to detect when target
    file types are sent to printers. Tracks processed job IDs to avoid duplicate
    backups and maintains a cache of recent files to resolve document paths.
    
    Attributes:
        callback: Function to call when a target file print event is detected
        logger: Logger instance for logging monitoring events
        config: Configuration object with polling interval and settings
        is_running: Flag indicating if monitoring is active
        monitor_thread: Background thread for polling print spooler
        processed_job_ids: Set of job IDs that have been processed
        recent_files_cache: Cache of recently accessed files for path resolution
    """
    
    def __init__(self, callback: Callable[[Path], None], logger, config):
        """Initialize the PrintMonitor.
        
        Args:
            callback: Function to call with file path when print event detected
            logger: BackupLogger instance for logging operations
            config: BackupConfig instance with monitoring settings
        """
        self.callback = callback
        self.logger = logger
        self.config = config
        self.is_running = False
        self.monitor_thread = None
        self.processed_job_ids: Set[int] = set()
        self.recent_files_cache: Dict[str, Path] = {}
        
        # Try to import win32print, log error if not available
        try:
            import win32print
            import win32api
            self.win32print = win32print
            self.win32api = win32api
        except ImportError as e:
            self.logger.log_error("Failed to import win32print module. Print monitoring will not work.", e)
            self.win32print = None
            self.win32api = None

    def start(self):
        """Start monitoring print spooler events.
        
        Starts a background thread that polls the Windows print spooler at
        regular intervals. Logs the start of monitoring and any errors.
        """
        if self.win32print is None:
            self.logger.log_error("Cannot start print monitoring: win32print module not available")
            return
        
        try:
            self.is_running = True
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
            self.logger.log_info("Print monitoring started successfully")
        except Exception as e:
            self.logger.log_error("Failed to start print monitoring", e)
            self.is_running = False
            raise
    
    def stop(self):
        """Stop monitoring print spooler events.
        
        Gracefully stops the monitoring thread and cleans up resources.
        """
        try:
            if self.is_running:
                self.is_running = False
                if self.monitor_thread:
                    self.monitor_thread.join(timeout=5)
                self.logger.log_info("Print monitoring stopped")
        except Exception as e:
            self.logger.log_error("Error stopping print monitoring", e)
    
    def add_recent_file(self, file_path: Path):
        """Add a file to the recent files cache for path resolution.
        
        This cache is used to resolve full file paths from print job document names.
        Called by the file monitor when files are accessed.
        
        Args:
            file_path: Path to the file to add to cache
        """
        try:
            if isinstance(file_path, str):
                file_path = Path(file_path)
            
            # Use filename (without path) as key
            filename = file_path.name.lower()
            self.recent_files_cache[filename] = file_path
            
            # Clean up old cache entries (keep last 100)
            if len(self.recent_files_cache) > 100:
                # Remove oldest entries (first 20)
                keys_to_remove = list(self.recent_files_cache.keys())[:20]
                for key in keys_to_remove:
                    del self.recent_files_cache[key]
        except Exception as e:
            self.logger.log_error(f"Error adding file to recent cache: {file_path}", e)
    
    def _monitor_loop(self):
        """Main monitoring loop that polls the print spooler.
        
        Runs in a background thread and polls the print spooler at regular
        intervals defined by config.print_poll_interval_seconds.
        """
        while self.is_running:
            try:
                self._poll_print_jobs()
                time.sleep(self.config.print_poll_interval_seconds)
            except Exception as e:
                self.logger.log_error("Error in print monitoring loop", e)
                # Continue monitoring even if an error occurs
                time.sleep(self.config.print_poll_interval_seconds)

    def _poll_print_jobs(self):
        """Check for new print jobs in the Windows print spooler.
        
        Enumerates all print jobs across all printers, extracts document names,
        filters by target file extensions, and triggers backups for new jobs.
        """
        try:
            # Get list of all printers
            printers = self._get_all_printers()
            
            for printer_name in printers:
                try:
                    # Open printer handle
                    printer_handle = self.win32print.OpenPrinter(printer_name)
                    
                    try:
                        # Enumerate print jobs for this printer
                        jobs = self.win32print.EnumJobs(
                            printer_handle,
                            0,  # First job
                            -1,  # All jobs
                            1   # Level 1 (basic job info)
                        )
                        
                        # Process each job
                        for job in jobs:
                            self._process_print_job(job, printer_name)
                    finally:
                        # Always close printer handle
                        self.win32print.ClosePrinter(printer_handle)
                        
                except Exception as e:
                    # Log error for this printer but continue with others
                    self.logger.log_error(f"Error accessing printer {printer_name}", e)
                    
        except Exception as e:
            self.logger.log_error("Error polling print jobs", e)
    
    def _get_all_printers(self) -> List[str]:
        """Get list of all available printers on the system.
        
        Returns:
            List of printer names
        """
        try:
            # EnumPrinters with flags 2 (local) and 4 (network)
            printers_info = self.win32print.EnumPrinters(
                self.win32print.PRINTER_ENUM_LOCAL | self.win32print.PRINTER_ENUM_CONNECTIONS,
                None,
                1  # Level 1 (basic printer info)
            )
            
            # Extract printer names
            return [printer[2] for printer in printers_info]
        except Exception as e:
            self.logger.log_error("Error enumerating printers", e)
            return []
    
    def _process_print_job(self, job: tuple, printer_name: str):
        """Process a single print job.
        
        Extracts job information, checks if it's a new job, filters by file
        extension, resolves the file path, and triggers backup if applicable.
        
        Args:
            job: Print job tuple from EnumJobs (Level 1)
            printer_name: Name of the printer handling this job
        """
        try:
            # Extract job information from tuple
            # Level 1 job info: (JobId, pPrinterName, pMachineName, pUserName, 
            #                    pDocument, pDatatype, pStatus, Status, Priority, 
            #                    Position, TotalPages, PagesPrinted, Submitted)
            job_id = job[0]
            document_name = job[4]
            
            # Check if we've already processed this job
            if job_id in self.processed_job_ids:
                return
            
            # Mark job as processed
            self.processed_job_ids.add(job_id)
            
            # Clean up old job IDs (keep last 1000)
            if len(self.processed_job_ids) > 1000:
                # Remove oldest entries (first 200)
                old_ids = list(self.processed_job_ids)[:200]
                for old_id in old_ids:
                    self.processed_job_ids.discard(old_id)
            
            # Check if document name has a target file extension
            if not self._is_target_document(document_name):
                return
            
            # Log the print event
            self.logger.log_info(f"Print job detected: {document_name} on {printer_name}")
            
            # Try to resolve full file path
            file_path = self._resolve_file_path(document_name)
            
            if file_path:
                # Trigger backup callback
                self.callback(file_path)
            else:
                self.logger.log_info(f"Could not resolve file path for printed document: {document_name}")
                
        except Exception as e:
            self.logger.log_error(f"Error processing print job", e)

    def _is_target_document(self, document_name: str) -> bool:
        """Check if a document name has a target file extension.
        
        Args:
            document_name: Name of the document from print job
            
        Returns:
            True if the document has a target file extension
        """
        if not document_name:
            return False
        
        # Convert to lowercase for case-insensitive comparison
        doc_lower = document_name.lower()
        
        # Check if any target extension is in the document name
        for ext in self.config.target_extensions:
            if doc_lower.endswith(ext.lower()):
                return True
        
        return False
    
    def _resolve_file_path(self, document_name: str) -> Optional[Path]:
        """Attempt to resolve the full file path from a document name.
        
        Uses multiple strategies to find the file:
        1. Check recent files cache (from file monitor)
        2. Search in monitored directories
        3. Search in common document locations
        
        Args:
            document_name: Name of the document from print job
            
        Returns:
            Path to the file if found, None otherwise
        """
        try:
            # Strategy 1: Check recent files cache
            filename_lower = document_name.lower()
            if filename_lower in self.recent_files_cache:
                cached_path = self.recent_files_cache[filename_lower]
                if cached_path.exists():
                    return cached_path
            
            # Strategy 2: Search in monitored directories
            for monitored_path in self.config.monitored_paths:
                if monitored_path.exists() and monitored_path.is_dir():
                    # Search recursively in monitored directory
                    found_path = self._search_directory(monitored_path, document_name)
                    if found_path:
                        return found_path
            
            # Strategy 3: Search in additional common locations
            additional_paths = [
                Path.home() / "OneDrive" / "Documents",
                Path.home() / "OneDrive" / "Desktop",
                Path.home(),
            ]
            
            for search_path in additional_paths:
                if search_path.exists() and search_path.is_dir():
                    found_path = self._search_directory(search_path, document_name)
                    if found_path:
                        return found_path
            
            # Could not resolve file path
            return None
            
        except Exception as e:
            self.logger.log_error(f"Error resolving file path for {document_name}", e)
            return None
    
    def _search_directory(self, directory: Path, filename: str) -> Optional[Path]:
        """Search for a file in a directory and its subdirectories.
        
        Performs a recursive search with a depth limit to avoid excessive
        searching. Case-insensitive filename matching.
        
        Args:
            directory: Directory to search in
            filename: Filename to search for
            
        Returns:
            Path to the file if found, None otherwise
        """
        try:
            filename_lower = filename.lower()
            
            # Use rglob for recursive search (limited depth)
            # Search only up to 3 levels deep to avoid performance issues
            for file_path in directory.rglob("*"):
                try:
                    # Check if it's a file (not directory)
                    if not file_path.is_file():
                        continue
                    
                    # Check depth (avoid going too deep)
                    relative_path = file_path.relative_to(directory)
                    if len(relative_path.parts) > 3:
                        continue
                    
                    # Check if filename matches (case-insensitive)
                    if file_path.name.lower() == filename_lower:
                        return file_path
                        
                except (OSError, ValueError):
                    # Skip files that can't be accessed
                    continue
            
            return None
            
        except Exception as e:
            # Log error but don't crash
            self.logger.log_error(f"Error searching directory {directory}", e)
            return None
