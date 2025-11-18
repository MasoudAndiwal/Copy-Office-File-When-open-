"""
Installation script for the Backup Monitor application.

This script performs first-time setup including:
- Creating backup directory (C:\\WordBackups)
- Creating log directory (C:\\BackupMonitor)
- Registering the application in Windows startup
- Creating initial log entry

Requirements: 1.1, 7.2, 9.2, 11.2
"""

import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from config import BackupConfig
from logger import BackupLogger
from startup_installer import install_startup, verify_startup_registration


def create_directory(directory: Path, name: str) -> tuple[bool, str]:
    """Create a directory if it doesn't exist.
    
    Args:
        directory: Path to the directory to create
        name: Human-readable name for the directory (for messages)
    
    Returns:
        Tuple of (success, message)
    """
    try:
        directory.mkdir(parents=True, exist_ok=True)
        
        # Verify the directory was created and is writable
        if directory.exists() and directory.is_dir():
            # Test write permissions by creating a temporary file
            test_file = directory / ".test_write"
            try:
                test_file.touch()
                test_file.unlink()
                return True, f"[OK] {name} created successfully: {directory}"
            except Exception as e:
                return False, f"[ERROR] {name} created but not writable: {directory}\n  Error: {e}"
        else:
            return False, f"[ERROR] Failed to create {name}: {directory}"
    except PermissionError as e:
        return False, f"[ERROR] Permission denied creating {name}: {directory}\n  Error: {e}"
    except Exception as e:
        return False, f"[ERROR] Error creating {name}: {directory}\n  Error: {type(e).__name__}: {e}"


def install():
    """Perform complete installation of the Backup Monitor application.
    
    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    print("=" * 60)
    print("Backup Monitor - Installation")
    print("=" * 60)
    print()
    
    # Track overall success
    all_success = True
    
    # Load configuration
    print("Loading configuration...")
    config = BackupConfig()
    
    # Validate configuration
    is_valid, errors = config.validate()
    if not is_valid:
        print("[ERROR] Configuration validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("[OK] Configuration validated")
    print()
    
    # Step 1: Create backup directory
    print("Step 1: Creating backup directory...")
    success, message = create_directory(config.backup_directory, "Backup directory")
    print(f"  {message}")
    if not success:
        all_success = False
    print()
    
    # Step 2: Create log directory
    print("Step 2: Creating log directory...")
    success, message = create_directory(config.log_directory, "Log directory")
    print(f"  {message}")
    if not success:
        all_success = False
    print()
    
    # Step 3: Initialize logger and create initial log entry
    print("Step 3: Initializing logging system...")
    try:
        logger = BackupLogger(config.get_log_file_path(), config.max_log_size_mb)
        logger.log_info("=" * 50)
        logger.log_info("Backup Monitor Installation")
        logger.log_info("=" * 50)
        logger.log_info(f"Backup directory: {config.backup_directory}")
        logger.log_info(f"Log directory: {config.log_directory}")
        logger.log_info("Installation started")
        print(f"  [OK] Log file initialized: {config.get_log_file_path()}")
    except Exception as e:
        print(f"  [ERROR] Failed to initialize logging: {type(e).__name__}: {e}")
        all_success = False
        logger = None
    print()
    
    # Step 4: Register in Windows startup
    print("Step 4: Registering application for Windows startup...")
    try:
        success = install_startup()
        if success:
            print(f"  [OK] Application registered for Windows startup")
            if logger:
                logger.log_info("Application registered for Windows startup")
        else:
            print(f"  [ERROR] Failed to register for Windows startup")
            if logger:
                logger.log_error("Startup registration failed")
            all_success = False
        
        # Verify startup registration
        is_registered = verify_startup_registration()
        if is_registered:
            print(f"  [OK] Startup registration verified")
            if logger:
                logger.log_info("Startup registration verified successfully")
        else:
            print(f"  [ERROR] Startup verification failed")
            if logger:
                logger.log_error("Startup verification failed")
            all_success = False
    except Exception as e:
        print(f"  [ERROR] Unexpected error during startup registration: {type(e).__name__}: {e}")
        if logger:
            logger.log_error(f"Startup registration error: {type(e).__name__}: {e}")
        all_success = False
    print()
    
    # Final status
    print("=" * 60)
    if all_success:
        print("[SUCCESS] Installation completed successfully!")
        print()
        print("Next steps:")
        print("  1. Run 'BackupMonitor.exe' to start the application")
        print("  2. Look for the system tray icon (blue folder with checkmark)")
        print("  3. Right-click the icon to access options")
        print("  4. The application will start automatically on next reboot")
        print()
        print(f"Backup location: {config.backup_directory}")
        print(f"Log file: {config.get_log_file_path()}")
        
        if logger:
            logger.log_info("Installation completed successfully")
            logger.log_info("=" * 50)
        
        return 0
    else:
        print("[ERROR] Installation completed with errors")
        print()
        print("Some components failed to install. Please review the errors above.")
        print("You may need to:")
        print("  - Run the installer with administrator privileges")
        print("  - Check that the installation directories are accessible")
        print("  - Ensure you have write permissions to C:\\ drive")
        
        if logger:
            logger.log_error("Installation completed with errors")
            logger.log_info("=" * 50)
        
        return 1


def uninstall():
    """Uninstall the Backup Monitor application.
    
    This removes the startup registration but preserves backup files and logs.
    
    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    print("=" * 60)
    print("Backup Monitor - Uninstallation")
    print("=" * 60)
    print()
    
    from startup_installer import uninstall_startup
    
    print("Removing Windows startup registration...")
    success = uninstall_startup()
    
    if success:
        print(f"[OK] Successfully removed from Windows startup")
        print()
        print("Uninstallation completed successfully!")
        print()
        print("Note: Backup files and logs have been preserved:")
        print("  - Backups: C:\\WordBackups")
        print("  - Logs: C:\\BackupMonitor")
        print()
        print("To completely remove the application:")
        print("  1. Delete the BackupMonitor.exe file")
        print("  2. Optionally delete C:\\WordBackups (your backups)")
        print("  3. Optionally delete C:\\BackupMonitor (logs)")
        return 0
    else:
        print(f"[ERROR] Failed to remove from Windows startup")
        print()
        print("Uninstallation failed. You may need to:")
        print("  - Run with administrator privileges")
        print("  - Manually remove the registry entry")
        return 1


if __name__ == "__main__":
    """
    Command-line interface for installation and uninstallation.
    
    Usage:
        python install.py           - Install the application
        python install.py install   - Install the application
        python install.py uninstall - Uninstall the application
    """
    # Determine command
    command = "install"  # Default command
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
    
    # Execute command
    if command == "install":
        exit_code = install()
    elif command == "uninstall":
        exit_code = uninstall()
    else:
        print(f"Unknown command: {command}")
        print()
        print("Usage:")
        print("  python install.py           - Install the application")
        print("  python install.py install   - Install the application")
        print("  python install.py uninstall - Uninstall the application")
        exit_code = 1
    
    sys.exit(exit_code)
