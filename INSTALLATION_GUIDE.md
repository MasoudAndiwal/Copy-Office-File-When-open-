# Backup Monitor - Simple Installation Guide

## Quick Start (3 Steps)

### Step 1: Run the Installation Script

Open Command Prompt or PowerShell in the project folder and run:

```bash
python install.py
```

This will:
- Create the backup folder at `C:\WordBackups`
- Create the log folder at `C:\BackupMonitor`
- Register the app to start automatically with Windows
- Set up the logging system

You should see output like this:
```
============================================================
Backup Monitor - Installation
============================================================

Loading configuration...
✓ Configuration validated

Step 1: Creating backup directory...
  ✓ Backup directory created successfully: C:\WordBackups

Step 2: Creating log directory...
  ✓ Log directory created successfully: C:\BackupMonitor

Step 3: Initializing logging system...
  ✓ Log file initialized: C:\BackupMonitor\backup_log.txt

Step 4: Registering application for Windows startup...
  ✓ Application registered for Windows startup
  ✓ Startup registration verified

============================================================
✓ Installation completed successfully!
```

### Step 2: Start the Application

Run the executable:

```bash
dist\BackupMonitor.exe
```

Or simply double-click `BackupMonitor.exe` in the `dist` folder.

### Step 3: Verify It's Running

Look for the **blue folder icon with a checkmark** in your Windows system tray (bottom-right corner, near the clock).

**That's it! The app is now running and monitoring your files.**

---

## What Happens Now?

The Backup Monitor is now:
- ✅ Running in the background
- ✅ Monitoring your Desktop, Documents, and Downloads folders
- ✅ Ready to backup Word, Excel, and PDF files when you open or print them
- ✅ Set to start automatically when Windows boots

### Where Are Backups Saved?

All backups go to: **`C:\WordBackups\`**

Files are saved with timestamps like:
- Original: `report.docx`
- Backup: `report_2025-01-15_14-30-00.docx`

### Where Are Logs Saved?

Logs are saved to: **`C:\BackupMonitor\backup_log.txt`**

To view logs:
1. Right-click the system tray icon
2. Click "Open Log File"

---

## Using the Application

### System Tray Menu

Right-click the blue folder icon in the system tray to see:
- **Open Log File** - View backup history and errors
- **Exit** - Stop the application

### Testing the Backup

1. Open any Word, Excel, or PDF file from your Desktop, Documents, or Downloads
2. Check `C:\WordBackups\` - you should see a timestamped backup
3. Check the log file to see the backup recorded

---

## Uninstalling

To remove the application:

```bash
python install.py uninstall
```

This removes the Windows startup registration but keeps your backups and logs.

To completely remove everything:
1. Run `python install.py uninstall`
2. Delete the `BackupMonitor.exe` file
3. Delete `C:\WordBackups` (your backups)
4. Delete `C:\BackupMonitor` (logs)

---

## Troubleshooting

### "Application doesn't start"

**Check if Python dependencies are installed:**
```bash
pip install -r requirements.txt
```

### "No backups are being created" (COMMON ISSUE)

This is the most common problem! The app says it's working but backup folder is empty.

**Quick Diagnosis:**
```bash
python check_backup_status.py
```

**Automatic Fix:**
```bash
python fix_backup_issues.py
```

**Manual Steps:**
1. Check if the app is running (look for system tray icon)
2. Open the log file (right-click icon → Open Log File)
3. Look for error messages like "Permission denied"
4. Verify `C:\WordBackups` exists and is writable

**Common Causes:**
- **Permission Issues**: Can't write to C:\ drive
- **Antivirus Blocking**: Antivirus prevents file copying
- **UAC Restrictions**: User Account Control blocks operations
- **Network Drives**: C:\ mapped to network location

### "Can't see the system tray icon"

1. Click the up arrow (^) in the system tray to show hidden icons
2. The icon is a blue folder with a white checkmark

### "Permission denied errors"

**Option 1: Run as Administrator**
```bash
# Right-click Command Prompt → "Run as Administrator"
python install.py
dist\BackupMonitor.exe
```

**Option 2: Use alternative backup location**
Copy `config_alternative.json` to `config.json` - this uses a location with better permissions.

**Option 3: Run the automatic fixer**
```bash
python fix_backup_issues.py
```

---

## Building from Source (Optional)

If you want to rebuild the executable:

1. Install dependencies:
```bash
pip install -r requirements.txt
pip install pyinstaller
```

2. Generate the icon:
```bash
python generate_icon.py
```

3. Build the executable:
```bash
pyinstaller BackupMonitor.spec
```

The new executable will be in `dist\BackupMonitor.exe`

---

## Diagnostic Tools

I've created several tools to help diagnose and fix backup issues:

### **check_backup_status.py** - Real-time monitoring
```bash
python check_backup_status.py
```
- Shows if BackupMonitor is running
- Displays recent log entries
- Lists backup files
- Can monitor in real-time

### **diagnose_backup.py** - Comprehensive testing
```bash
python diagnose_backup.py
```
- Tests all system permissions
- Validates backup functionality
- Identifies specific problems
- Provides detailed error analysis

### **fix_backup_issues.py** - Automatic fixes
```bash
python fix_backup_issues.py
```
- Automatically fixes permission issues
- Creates alternative config files
- Provides antivirus guidance
- Creates startup scripts

### **simple_backup_test.py** - Quick verification
```bash
python simple_backup_test.py
```
- Tests basic backup functionality
- Creates test files and backups
- Verifies the backup process works

---

## Need Help?

1. **First**: Run `python fix_backup_issues.py` for automatic fixes
2. **Then**: Run `python check_backup_status.py` to monitor activity
3. **Check**: The log file at `C:\BackupMonitor\backup_log.txt` for errors
4. **Review**: The detailed README.md for complete documentation

**Most backup issues are permission-related and can be fixed automatically!**
