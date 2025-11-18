# Offline Windows Backup Monitor

A lightweight Python-based application that automatically backs up Microsoft Office documents (Word, Excel) and PDF files whenever they are opened or printed. The application runs silently in the background, requires no internet connectivity, and starts automatically with Windows.

## Features

- **Automatic Backup on File Open**: Detects when Word, Excel, or PDF files are opened and creates timestamped backups
- **Print Detection**: Monitors print jobs and backs up documents being printed
- **Offline Operation**: Works completely offline with no internet connectivity required
- **Silent Background Operation**: Runs as a system tray application with minimal resource usage
- **Timestamped Backups**: Each backup includes a timestamp in the format `filename_YYYY-MM-DD_HH-MM-SS.ext`
- **Retry Logic**: Automatically retries failed backups (e.g., when files are locked)
- **Unicode Support**: Handles filenames with Arabic, Persian, and other Unicode characters
- **Automatic Startup**: Launches automatically when Windows starts
- **Comprehensive Logging**: All backup operations are logged for troubleshooting

## Supported File Types

- **Word Documents**: .doc, .docx, .docm, .dotx, .dotm
- **Excel Files**: .xls, .xlsx, .xlsm, .xltx, .xltm, .xlsb
- **PDF Files**: .pdf

## System Requirements

- **Operating System**: Windows 10 (version 1809 or later) or Windows 11
- **Microsoft Office**: 2016, 2019, 2021, or Office 365
- **Python**: 3.8 or higher (for building from source)
- **RAM**: 100 MB recommended
- **Disk Space**: 10 MB for application + space for backups
- **Permissions**: User-level permissions (no administrator rights required)

## Installation

### Option 1: Using Pre-built Executable (Recommended)

1. Download `BackupMonitor.exe` from the releases page
2. Run `install.py` to set up directories and register for automatic startup:
   ```
   python install.py
   ```
3. Launch `BackupMonitor.exe`
4. The application will appear in your system tray and begin monitoring

### Option 2: Building from Source

1. Clone or download this repository
2. Install Python 3.8 or higher
3. Install required dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Build the executable:
   ```
   pyinstaller BackupMonitor.spec
   ```
5. The executable will be created in the `dist` folder
6. Run `install.py` to complete setup:
   ```
   python install.py
   ```
7. Launch `dist/BackupMonitor.exe`

## Usage

### Starting the Application

- **Automatic**: The application starts automatically when Windows boots (after running `install.py`)
- **Manual**: Double-click `BackupMonitor.exe`

### System Tray Interface

Once running, the Backup Monitor displays an icon in the Windows system tray (notification area).

**System Tray Icon**: Blue folder with checkmark

**Tooltip**: Hover over the icon to see "Backup Monitor Running"

**Context Menu**: Right-click the icon to access:
- **Open Log File**: Opens the backup log in your default text editor
- **Exit**: Stops the application

### Monitored Locations

The application monitors the following directories for file open events:
- Desktop
- Documents
- Downloads

### Backup Location

All backed up files are stored in:
```
C:\WordBackups\
```

Backup files are named with timestamps:
```
Original: report.docx
Backup:   report_2025-01-15_14-30-00.docx
```

### Log File Location

Application logs are stored in:
```
C:\BackupMonitor\backup_log.txt
```

## Log File Format

The log file records all backup operations and errors with timestamps:

```
[2025-01-15 14:30:00] INFO: Backup Monitor started
[2025-01-15 14:30:15] BACKUP: C:\Users\John\Documents\report.docx -> C:\WordBackups\report_2025-01-15_14-30-15.docx
[2025-01-15 14:31:00] ERROR: Failed to backup C:\Users\John\Documents\locked.xlsx - File is locked
[2025-01-15 14:35:00] INFO: Backup Monitor stopped
```

**Log Rotation**: Log files are automatically rotated when they exceed 10 MB in size. Old logs are renamed with timestamps and the last 5 rotated logs are kept.

## How It Works

1. **File Monitoring**: Uses the `watchdog` library to detect file system events in real-time
2. **Print Monitoring**: Polls the Windows print spooler every 2 seconds for new print jobs
3. **Event Detection**: When a target file is opened or printed, the backup process is triggered
4. **Backup Creation**: Creates a timestamped copy of the file in `C:\WordBackups\`
5. **Retry Logic**: If a file is locked, retries up to 3 times with 2-second delays
6. **Logging**: All operations are logged to `C:\BackupMonitor\backup_log.txt`

## Troubleshooting

### Application doesn't start automatically

**Solution**:
1. Run `install.py` again to register the application for startup
2. Check Windows Registry at `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`
3. Verify that "BackupMonitor" entry exists with the correct path to the executable

### Backups are not being created

**Possible causes and solutions**:

1. **Check if the application is running**
   - Look for the system tray icon
   - If not visible, launch `BackupMonitor.exe`

2. **Verify backup directory exists**
   - Check if `C:\WordBackups\` exists
   - If not, create it manually or run `install.py`

3. **Check log file for errors**
   - Right-click system tray icon → "Open Log File"
   - Look for ERROR entries that explain the issue

4. **File permissions**
   - Ensure you have write permissions to `C:\WordBackups\`
   - Try creating a test file in that directory manually

### Files with special characters not backing up

**Solution**:
- The application supports Unicode filenames (Arabic, Persian, etc.)
- Check the log file for specific error messages
- Ensure your Windows system has proper language support installed

### Print detection not working

**Possible causes and solutions**:

1. **Print spooler service not running**
   - Open Services (services.msc)
   - Verify "Print Spooler" service is running
   - Restart the service if needed

2. **Test with Microsoft Print to PDF**
   - Try printing a document to "Microsoft Print to PDF"
   - Check if backup is created

3. **Check log file**
   - Look for print-related entries or errors

### High CPU or memory usage

**Normal behavior**:
- CPU: < 1% during idle, < 5% during backup operations
- RAM: < 100 MB

**If usage is higher**:
- Check log file for repeated errors
- Restart the application
- Check for very large files being backed up

### Log file too large

**Solution**:
- Log files automatically rotate at 10 MB
- If rotation isn't working, manually delete or rename `C:\BackupMonitor\backup_log.txt`
- Restart the application

### Application crashes or stops unexpectedly

**Solution**:
1. Check the log file for error messages before the crash
2. Ensure all dependencies are installed correctly
3. Try rebuilding the executable from source
4. Check Windows Event Viewer for application errors

## Uninstalling

To remove the Backup Monitor:

1. Exit the application (right-click system tray icon → Exit)
2. Remove from Windows startup:
   - Open Registry Editor (regedit)
   - Navigate to `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`
   - Delete the "BackupMonitor" entry
3. Delete the executable and related files
4. Optionally delete backup files from `C:\WordBackups\`
5. Optionally delete log files from `C:\BackupMonitor\`

## Build Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Dependencies

Install required packages:
```
pip install -r requirements.txt
```

Required packages:
- `watchdog==3.0.0` - File system monitoring
- `pywin32==306` - Windows API access
- `pystray==0.19.5` - System tray icon
- `Pillow==10.1.0` - Image generation
- `pyinstaller` - Executable builder (for building only)

### Building the Executable

1. Ensure all dependencies are installed
2. Generate the application icon (if not already present):
   ```
   python generate_icon.py
   ```
3. Build using PyInstaller:
   ```
   pyinstaller BackupMonitor.spec
   ```
   Or use the command directly:
   ```
   pyinstaller --onefile --windowed --icon=app_icon.ico --name=BackupMonitor main.py
   ```
4. The executable will be created in `dist/BackupMonitor.exe`

### Testing the Build

1. Run the executable:
   ```
   dist\BackupMonitor.exe
   ```
2. Verify the system tray icon appears
3. Open a Word or Excel document
4. Check if a backup is created in `C:\WordBackups\`
5. Check the log file at `C:\BackupMonitor\backup_log.txt`

## Compatibility

### Operating Systems
- Windows 10 (version 1809 or later)
- Windows 11

### Microsoft Office Versions
- Microsoft Office 2016
- Microsoft Office 2019
- Microsoft Office 2021
- Microsoft Office 365 (Microsoft 365)

### Language Support
- Full Unicode support for filenames
- Tested with Arabic (العربية) and Persian (فارسی) characters
- Compatible with all Windows language settings

## Architecture

The application consists of several components:

- **Main Controller**: Orchestrates all components and manages the application lifecycle
- **File Monitor**: Detects file open events using the watchdog library
- **Print Monitor**: Monitors Windows print spooler for print jobs
- **Backup Manager**: Handles file copying with retry logic
- **Logger**: Centralized logging with automatic rotation
- **System Tray UI**: Provides minimal user interface

## Privacy and Security

- **No Internet Connection**: All operations are performed locally
- **No Telemetry**: No data is sent to external servers
- **User-Level Permissions**: No administrator rights required
- **Local Storage Only**: All backups remain on your computer
- **No Encryption**: Files are stored in plain text (same as originals)

## Performance

- **Startup Time**: < 10 seconds
- **CPU Usage**: < 1% idle, < 5% during backups
- **Memory Usage**: < 100 MB
- **Disk I/O**: Minimal (event-driven, not polling)

## Known Limitations

- Monitors only Desktop, Documents, and Downloads folders by default
- Processes one backup at a time (sequential, not parallel)
- No automatic backup deletion or retention policies
- No backup compression or encryption
- Cannot backup files from network drives (local files only)

## Contributing

This is a standalone utility project. For bug reports or feature requests, please check the project repository.

## License

[Specify your license here]

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the log file at `C:\BackupMonitor\backup_log.txt`
3. Check the project repository for known issues

## Version History

### Version 1.0.0
- Initial release
- Automatic backup on file open
- Print job detection
- System tray interface
- Automatic Windows startup
- Unicode filename support
- Retry logic for locked files
- Comprehensive logging

---

**Note**: This application is designed for personal use and local backup purposes. For enterprise deployments or cloud backup solutions, consider professional backup software.
