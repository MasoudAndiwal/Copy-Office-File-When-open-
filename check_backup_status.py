"""
Quick status checker to see what's happening with backups.
Run this while BackupMonitor.exe is running to see real-time status.
"""

import sys
import time
from pathlib import Path
from datetime import datetime, timedelta

def check_log_file():
    """Check the log file for recent entries."""
    print("=" * 60)
    print("CHECKING LOG FILE")
    print("=" * 60)
    
    log_paths = [
        Path("C:/BackupMonitor/backup_log.txt"),
        Path("./backup_log.txt"),
        Path("./C/BackupMonitor/backup_log.txt")
    ]
    
    log_file = None
    for path in log_paths:
        if path.exists():
            log_file = path
            break
    
    if not log_file:
        print("✗ No log file found. Checked:")
        for path in log_paths:
            print(f"  - {path}")
        return False
    
    print(f"✓ Found log file: {log_file}")
    
    try:
        # Read last 20 lines
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if not lines:
            print("✗ Log file is empty")
            return False
        
        print(f"✓ Log file has {len(lines)} lines")
        print("\nLast 10 log entries:")
        print("-" * 40)
        
        for line in lines[-10:]:
            print(line.strip())
        
        # Check for recent backup attempts
        recent_backups = []
        recent_errors = []
        cutoff_time = datetime.now() - timedelta(hours=1)
        
        for line in lines[-50:]:  # Check last 50 lines
            if "BACKUP:" in line:
                recent_backups.append(line.strip())
            elif "ERROR:" in line and "backup" in line.lower():
                recent_errors.append(line.strip())
        
        print(f"\nRecent backup attempts: {len(recent_backups)}")
        for backup in recent_backups[-5:]:  # Show last 5
            print(f"  {backup}")
        
        print(f"\nRecent backup errors: {len(recent_errors)}")
        for error in recent_errors[-5:]:  # Show last 5
            print(f"  {error}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error reading log file: {e}")
        return False

def check_backup_directory():
    """Check the backup directory status."""
    print("\n" + "=" * 60)
    print("CHECKING BACKUP DIRECTORY")
    print("=" * 60)
    
    backup_paths = [
        Path("C:/WordBackups"),
        Path("./WordBackups"),
        Path.home() / "WordBackups",
        Path.home() / "Documents" / "WordBackups"
    ]
    
    for backup_dir in backup_paths:
        print(f"\nChecking: {backup_dir}")
        
        if not backup_dir.exists():
            print("  ✗ Directory does not exist")
            continue
        
        print("  ✓ Directory exists")
        
        # List files
        try:
            files = list(backup_dir.glob("*"))
            print(f"  ✓ Contains {len(files)} files")
            
            if files:
                print("  Recent files:")
                # Sort by modification time, show newest first
                files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                for f in files[:5]:  # Show 5 most recent
                    mtime = datetime.fromtimestamp(f.stat().st_mtime)
                    size = f.stat().st_size
                    print(f"    - {f.name} ({size} bytes, {mtime.strftime('%Y-%m-%d %H:%M:%S')})")
            else:
                print("  ⚠️  Directory is empty")
                
        except Exception as e:
            print(f"  ✗ Error listing files: {e}")

def check_process_status():
    """Check if BackupMonitor is running."""
    print("\n" + "=" * 60)
    print("CHECKING PROCESS STATUS")
    print("=" * 60)
    
    try:
        import subprocess
        result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq BackupMonitor.exe'], 
                              capture_output=True, text=True)
        
        if "BackupMonitor.exe" in result.stdout:
            print("✓ BackupMonitor.exe is running")
            
            # Count instances
            lines = result.stdout.split('\n')
            instances = [line for line in lines if "BackupMonitor.exe" in line]
            print(f"✓ Found {len(instances)} instance(s)")
            
            for instance in instances:
                parts = instance.split()
                if len(parts) >= 5:
                    pid = parts[1]
                    memory = parts[4]
                    print(f"  - PID: {pid}, Memory: {memory}")
        else:
            print("✗ BackupMonitor.exe is not running")
            print("  → Start it with: dist\\BackupMonitor.exe")
            
    except Exception as e:
        print(f"✗ Error checking process status: {e}")

def check_system_tray():
    """Check if system tray icon should be visible."""
    print("\n" + "=" * 60)
    print("SYSTEM TRAY ICON")
    print("=" * 60)
    
    print("If BackupMonitor is running, you should see:")
    print("  - A blue folder icon with checkmark in system tray")
    print("  - Tooltip: 'Backup Monitor Running'")
    print("  - Right-click menu with 'Open Log File' and 'Exit'")
    print()
    print("If you don't see the icon:")
    print("  1. Click the up arrow (^) in system tray to show hidden icons")
    print("  2. Check if BackupMonitor.exe is actually running")
    print("  3. Try restarting the application")

def monitor_real_time():
    """Monitor for new backup activity in real-time."""
    print("\n" + "=" * 60)
    print("REAL-TIME MONITORING")
    print("=" * 60)
    
    log_file = Path("C:/BackupMonitor/backup_log.txt")
    backup_dir = Path("C:/WordBackups")
    
    if not log_file.exists():
        print("✗ Log file not found - cannot monitor")
        return
    
    print("Monitoring for new backup activity...")
    print("Open a Word/Excel/PDF file to test backup detection")
    print("Press Ctrl+C to stop monitoring")
    print()
    
    try:
        # Get initial file count
        initial_backup_count = len(list(backup_dir.glob("*"))) if backup_dir.exists() else 0
        initial_log_size = log_file.stat().st_size if log_file.exists() else 0
        
        print(f"Initial state:")
        print(f"  - Backup files: {initial_backup_count}")
        print(f"  - Log file size: {initial_log_size} bytes")
        print()
        
        start_time = datetime.now()
        
        while True:
            time.sleep(2)  # Check every 2 seconds
            
            # Check for new backup files
            current_backup_count = len(list(backup_dir.glob("*"))) if backup_dir.exists() else 0
            if current_backup_count > initial_backup_count:
                new_files = current_backup_count - initial_backup_count
                print(f"🎉 NEW BACKUP DETECTED! {new_files} new file(s) in backup directory")
                
                # Show newest files
                if backup_dir.exists():
                    files = list(backup_dir.glob("*"))
                    files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                    for f in files[:new_files]:
                        mtime = datetime.fromtimestamp(f.stat().st_mtime)
                        print(f"   - {f.name} (created {mtime.strftime('%H:%M:%S')})")
                
                initial_backup_count = current_backup_count
            
            # Check for new log entries
            current_log_size = log_file.stat().st_size if log_file.exists() else 0
            if current_log_size > initial_log_size:
                print(f"📝 New log activity detected")
                
                # Read new log entries
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        f.seek(initial_log_size)
                        new_content = f.read()
                        if new_content.strip():
                            print("   New log entries:")
                            for line in new_content.strip().split('\n'):
                                if line.strip():
                                    print(f"   {line}")
                except:
                    pass
                
                initial_log_size = current_log_size
            
            # Show elapsed time every 30 seconds
            elapsed = datetime.now() - start_time
            if elapsed.total_seconds() % 30 < 2:
                print(f"⏱️  Monitoring for {int(elapsed.total_seconds())} seconds...")
                
    except KeyboardInterrupt:
        print("\n✓ Monitoring stopped")

def main():
    """Run all status checks."""
    print("BACKUP MONITOR STATUS CHECKER")
    print("This tool checks the current status of your backup system.")
    print()
    
    # Run checks
    check_process_status()
    check_backup_directory()
    check_log_file()
    check_system_tray()
    
    # Ask if user wants real-time monitoring
    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    
    try:
        response = input("\nWould you like to monitor for backup activity in real-time? (y/n): ")
        if response.lower().startswith('y'):
            monitor_real_time()
    except KeyboardInterrupt:
        print("\n✓ Exiting")

if __name__ == "__main__":
    main()