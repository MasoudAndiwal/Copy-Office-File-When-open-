"""
System Tray UI Component for Backup Monitor

Provides a minimal user interface via system tray icon with context menu
for viewing logs and exiting the application.
"""

import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item


class SystemTrayUI:
    """
    Manages the system tray icon and menu for the Backup Monitor application.
    
    Provides:
    - System tray icon with tooltip
    - Context menu with "Open Log File" and "Exit" options
    - Graceful shutdown callback
    """
    
    def __init__(self, on_exit_callback, log_file_path):
        """
        Initialize system tray UI.
        
        Args:
            on_exit_callback: Callback function to execute when user exits
            log_file_path: Path to the log file to open
        """
        self.on_exit_callback = on_exit_callback
        self.log_file_path = Path(log_file_path)
        self.icon = None
        
    def _create_icon(self):
        """
        Generate application icon programmatically.
        
        Creates a 64x64 pixel icon with a blue folder and white checkmark.
        
        Returns:
            PIL.Image: Generated icon image
        """
        # Create 64x64 image with transparent background
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Draw blue folder shape
        folder_color = (52, 152, 219, 255)  # Blue
        
        # Folder tab (top left)
        draw.rectangle([8, 16, 28, 24], fill=folder_color)
        
        # Main folder body
        draw.rectangle([8, 24, 56, 52], fill=folder_color)
        
        # Draw white checkmark
        checkmark_color = (255, 255, 255, 255)  # White
        checkmark_width = 4
        
        # Checkmark short stroke (bottom left to middle)
        draw.line([18, 38, 26, 46], fill=checkmark_color, width=checkmark_width)
        
        # Checkmark long stroke (middle to top right)
        draw.line([26, 46, 46, 26], fill=checkmark_color, width=checkmark_width)
        
        return image
    
    def _create_menu(self):
        """
        Create context menu for system tray icon.
        
        Returns:
            pystray.Menu: Context menu with options
        """
        return pystray.Menu(
            item('Open Log File', self._open_log_file),
            item('Exit', self._exit_application)
        )
    
    def _open_log_file(self):
        """
        Open log file in default text editor.
        
        Uses os.startfile on Windows to open the log file with the
        default application associated with .txt files.
        """
        try:
            if self.log_file_path.exists():
                # Use os.startfile for Windows to open with default editor
                os.startfile(str(self.log_file_path))
            else:
                # If log file doesn't exist yet, create it
                self.log_file_path.parent.mkdir(parents=True, exist_ok=True)
                self.log_file_path.touch()
                os.startfile(str(self.log_file_path))
        except Exception as e:
            # If opening fails, silently continue (logged elsewhere)
            pass
    
    def _exit_application(self):
        """
        Exit application gracefully.
        
        Calls the exit callback to shutdown all components,
        then stops the system tray icon.
        """
        if self.on_exit_callback:
            self.on_exit_callback()
        
        if self.icon:
            self.icon.stop()
    
    def start(self):
        """
        Display system tray icon and start event loop.
        
        This is a blocking call that runs the system tray event loop.
        Should be called from the main thread.
        """
        icon_image = self._create_icon()
        menu = self._create_menu()
        
        self.icon = pystray.Icon(
            name="BackupMonitor",
            icon=icon_image,
            title="Backup Monitor Running",
            menu=menu
        )
        
        # Run the icon (blocking call)
        self.icon.run()
    
    def stop(self):
        """
        Remove system tray icon and cleanup.
        
        Can be called from exit callback or externally to shutdown the UI.
        """
        if self.icon:
            self.icon.stop()
