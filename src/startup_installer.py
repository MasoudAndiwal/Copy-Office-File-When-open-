"""
Windows Startup Registration Module

This module provides functions to register and unregister the Backup Monitor
application in Windows Registry for automatic startup.
"""

import winreg
import os
import sys


def install_startup(exe_path=None):
    """
    Add application to Windows startup registry.
    
    Args:
        exe_path: Path to the executable. If None, uses the current executable path.
        
    Returns:
        bool: True if registration successful, False otherwise.
    """
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "BackupMonitor"
    
    # Determine executable path
    if exe_path is None:
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            exe_path = os.path.abspath(sys.executable)
        else:
            # Running as Python script - use BackupMonitor.exe in dist directory
            exe_path = os.path.abspath("dist/BackupMonitor.exe")
    else:
        exe_path = os.path.abspath(exe_path)
    
    try:
        # Open registry key with write access
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_SET_VALUE
        )
        
        # Set the registry value
        winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        winreg.CloseKey(key)
        
        print(f"Successfully registered {app_name} for startup")
        print(f"Executable path: {exe_path}")
        
        # Verify registration
        if verify_startup_registration():
            return True
        else:
            print("Warning: Registration verification failed")
            return False
            
    except PermissionError as e:
        print(f"Failed to register startup: Permission denied")
        print(f"Error details: {e}")
        return False
    except FileNotFoundError as e:
        print(f"Failed to register startup: Registry key not found")
        print(f"Error details: {e}")
        return False
    except Exception as e:
        print(f"Failed to register startup: {e}")
        return False


def uninstall_startup():
    """
    Remove application from Windows startup registry.
    
    Returns:
        bool: True if unregistration successful or app was not registered, False otherwise.
    """
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "BackupMonitor"
    
    try:
        # Open registry key with write access
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_SET_VALUE
        )
        
        # Delete the registry value
        winreg.DeleteValue(key, app_name)
        winreg.CloseKey(key)
        
        print(f"Successfully unregistered {app_name} from startup")
        return True
        
    except FileNotFoundError:
        # Value doesn't exist - this is fine
        print(f"{app_name} was not registered for startup")
        return True
    except PermissionError as e:
        print(f"Failed to unregister startup: Permission denied")
        print(f"Error details: {e}")
        return False
    except Exception as e:
        print(f"Failed to unregister startup: {e}")
        return False


def verify_startup_registration():
    """
    Verify that the application is registered in Windows startup.
    
    Returns:
        bool: True if registered, False otherwise.
    """
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "BackupMonitor"
    
    try:
        # Open registry key with read access
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_READ
        )
        
        # Try to read the value
        value, reg_type = winreg.QueryValueEx(key, app_name)
        winreg.CloseKey(key)
        
        print(f"Startup registration verified: {value}")
        return True
        
    except FileNotFoundError:
        # Value doesn't exist
        print(f"{app_name} is not registered for startup")
        return False
    except Exception as e:
        print(f"Failed to verify startup registration: {e}")
        return False


def get_startup_path():
    """
    Get the registered startup path for the application.
    
    Returns:
        str: The registered executable path, or None if not registered.
    """
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "BackupMonitor"
    
    try:
        # Open registry key with read access
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_READ
        )
        
        # Read the value
        value, reg_type = winreg.QueryValueEx(key, app_name)
        winreg.CloseKey(key)
        
        return value
        
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"Failed to get startup path: {e}")
        return None


if __name__ == "__main__":
    """
    Command-line interface for testing startup registration.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Manage BackupMonitor startup registration")
    parser.add_argument(
        "action",
        choices=["install", "uninstall", "verify", "status"],
        help="Action to perform"
    )
    parser.add_argument(
        "--path",
        help="Path to executable (for install action)",
        default=None
    )
    
    args = parser.parse_args()
    
    if args.action == "install":
        success = install_startup(args.path)
        sys.exit(0 if success else 1)
    elif args.action == "uninstall":
        success = uninstall_startup()
        sys.exit(0 if success else 1)
    elif args.action == "verify":
        is_registered = verify_startup_registration()
        sys.exit(0 if is_registered else 1)
    elif args.action == "status":
        path = get_startup_path()
        if path:
            print(f"BackupMonitor is registered for startup")
            print(f"Path: {path}")
            sys.exit(0)
        else:
            print("BackupMonitor is not registered for startup")
            sys.exit(1)
