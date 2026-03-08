# app_launcher.py - Launch applications by voice

import subprocess
import os
from pathlib import Path

def get_common_apps():
    """Map app names to their executable paths"""
    
    # Common installation paths
    program_files = Path(os.environ.get("ProgramFiles", "C:\\Program Files"))
    program_files_x86 = Path(os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"))
    local_appdata = Path(os.environ.get("LOCALAPPDATA", ""))
    
    apps = {
        # Browsers (Chrome: use default profile only to avoid opening all profiles)
        "chrome": [
            program_files / "Google" / "Chrome" / "Application" / "chrome.exe",
            program_files_x86 / "Google" / "Chrome" / "Application" / "chrome.exe",
        ],
        "firefox": [
            program_files / "Mozilla Firefox" / "firefox.exe",
            program_files_x86 / "Mozilla Firefox" / "firefox.exe",
        ],
        "edge": [
            program_files_x86 / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            program_files / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        ],
        
        # Code Editors
        "vscode": [
            local_appdata / "Programs" / "Microsoft VS Code" / "Code.exe",
            program_files / "Microsoft VS Code" / "Code.exe",
        ],
        "notepad++": [
            program_files / "Notepad++" / "notepad++.exe",
            program_files_x86 / "Notepad++" / "notepad++.exe",
        ],
        "pycharm": [
            program_files / "JetBrains" / "PyCharm Community Edition" / "bin" / "pycharm64.exe",
        ],
        
        # IDEs
        "intellij": [
            program_files / "JetBrains" / "IntelliJ IDEA" / "bin" / "idea64.exe",
        ],
        "visual studio": [
            program_files / "Microsoft Visual Studio" / "2022" / "Community" / "Common7" / "IDE" / "devenv.exe",
        ],
        
        # Communication
        "discord": [
            local_appdata / "Discord" / "Update.exe",
        ],
        "slack": [
            local_appdata / "slack" / "slack.exe",
        ],
        "zoom": [
            program_files / "Zoom" / "bin" / "Zoom.exe",
        ],
        
        # Media
        "spotify": [
            local_appdata / "Microsoft" / "WindowsApps" / "Spotify.exe",
        ],
        "vlc": [
            program_files / "VideoLAN" / "VLC" / "vlc.exe",
            program_files_x86 / "VideoLAN" / "VLC" / "vlc.exe",
        ],
        
        # System
        "notepad": ["notepad.exe"],  # Built-in Windows
        "calculator": ["calc.exe"],  # Built-in Windows
        "paint": ["mspaint.exe"],  # Built-in Windows
        "file explorer": ["explorer.exe"],
        "task manager": ["taskmgr.exe"],
        "cmd": ["cmd.exe"],
        "powershell": ["powershell.exe"],
    }
    
    return apps


def launch_app(app_name, profile=None):
    """Launch an application by name. For Chrome, use profile='default' to avoid opening all profiles."""
    try:
        apps = get_common_apps()
        app_key = app_name.lower().strip()
        
        if app_key not in apps:
            return False, f"Unknown application: {app_name}"
        
        # Chrome: launch with default profile only (avoids profile picker / all profiles)
        chrome_args = []
        if app_key == "chrome":
            chrome_args = ["--profile-directory=Default"]
        
        # Try each possible path
        for path in apps[app_key]:
            if isinstance(path, str):
                try:
                    cmd = [path] + chrome_args if chrome_args else path
                    subprocess.Popen(cmd if isinstance(cmd, list) else [path])
                    return True, f"Launching {app_name}"
                except Exception:
                    continue
            
            if path.exists():
                cmd = [str(path)] + chrome_args
                subprocess.Popen(cmd)
                return True, f"Launching {app_name}"
        
        return False, f"Could not find {app_name} on your system"
    
    except Exception as e:
        return False, f"Error launching {app_name}: {e}"


def close_app(app_name):
    """Close an application (using taskkill)"""
    try:
        # Map app names to process names (Windows 10/11 compatible)
        process_names = {
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "vscode": "Code.exe",
            "notepad": "notepad.exe",
            "calculator": "Calculator.exe",  # Win10/11 Calculator
            "paint": "mspaint.exe",
            "discord": "Discord.exe",
            "spotify": "Spotify.exe",
            "vlc": "vlc.exe",
        }
        
        app_key = app_name.lower().strip()
        if app_key in process_names:
            process = process_names[app_key]
            subprocess.run(["taskkill", "/F", "/IM", process], capture_output=True)
            return True, f"Closing {app_name}"
        
        return False, f"Cannot close {app_name}"
    
    except Exception as e:
        return False, f"Error closing {app_name}: {e}"