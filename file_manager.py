# file_manager.py - File and folder operations

import os
import subprocess
import platform
from pathlib import Path

def get_common_folders():
    """Get common Windows folders"""
    user_home = Path.home()
    
    return {
        "desktop": user_home / "Desktop",
        "downloads": user_home / "Downloads",
        "documents": user_home / "Documents",
        "pictures": user_home / "Pictures",
        "videos": user_home / "Videos",
        "music": user_home / "Music"
    }


def open_folder(folder_name, subfolder=None):
    """Open a folder in File Explorer. Use subfolder for paths like 'test' inside 'downloads'."""
    try:
        folders = get_common_folders()
        folder_key = folder_name.lower().replace(" ", "")
        aliases = {"download": "downloads", "doc": "documents", "docs": "documents", "pic": "pictures", "pics": "pictures", "vid": "videos", "vids": "videos"}
        folder_key = aliases.get(folder_key, folder_key)
        
        if folder_key in folders:
            path = folders[folder_key]
            if subfolder:
                # Open subfolder: e.g. Downloads/test or Downloads/test folder
                sub = subfolder.strip().lower().replace(" folder", "").replace("  ", " ")
                sub_path = path / sub
                if sub_path.exists() and sub_path.is_dir():
                    os.startfile(sub_path)
                    return True, f"Opening {sub} in {folder_name}"
                # Try fuzzy match - find folder containing sub name
                try:
                    for item in path.iterdir():
                        if item.is_dir() and sub in item.name.lower():
                            os.startfile(item)
                            return True, f"Opening {item.name}"
                except PermissionError:
                    pass
                return False, f"Could not find {subfolder} in {folder_name}"
            if path.exists():
                os.startfile(path)
                return True, f"Opening {folder_name}"
            return False, f"{folder_name} folder not found"
        # Unknown folder - search for it as subfolder in Downloads, Documents, Desktop
        found = find_folder(folder_name)
        if found:
            os.startfile(found)
            return True, f"Opening {folder_name}"
        return False, f"Unknown folder: {folder_name}"
    
    except Exception as e:
        return False, f"Error opening folder: {e}"


def find_folder(folder_name):
    """Find a folder by name in Downloads, Documents, Desktop. Returns Path or None."""
    folders = get_common_folders()
    folder_key = folder_name.lower().strip().replace(" ", "")
    for name, path in folders.items():
        if not path.exists():
            continue
        try:
            for item in path.iterdir():
                if item.is_dir() and folder_key in item.name.lower().replace(" ", ""):
                    return item
            # Also check one level deeper (e.g. Downloads/test/jarvis)
            for sub in path.iterdir():
                if sub.is_dir():
                    for item in sub.iterdir():
                        if item.is_dir() and folder_key in item.name.lower().replace(" ", ""):
                            return item
        except PermissionError:
            pass
    return None


def find_file(filename, search_locations=None, recursive=True, max_depth=3, in_folder=None):
    """Search for a file. in_folder='test' limits search to subfolders named 'test'."""
    if search_locations is None:
        if in_folder:
            found = find_folder(in_folder)
            search_locations = [found] if found else list(get_common_folders().values())
        else:
            search_locations = list(get_common_folders().values())
    
    search_locations = [p for p in search_locations if p and (not hasattr(p, 'exists') or p.exists())]
    
    found_files = []
    filename_lower = filename.lower()
    
    def search_dir(path, depth=0):
        if depth > max_depth:
            return
        try:
            for item in path.iterdir():
                if filename_lower in item.name.lower():
                    found_files.append(item)
                if recursive and item.is_dir() and not item.name.startswith('.'):
                    search_dir(item, depth + 1)
        except PermissionError:
            pass
    
    for location in search_locations:
        if location.exists():
            search_dir(location)
    
    return found_files


def open_file(filepath):
    """Open a file with default application"""
    try:
        os.startfile(filepath)
        return True, f"Opening {filepath.name}"
    except Exception as e:
        return False, f"Error opening file: {e}"


def write_to_file(filepath, content):
    """Write content to a file. Creates file if it doesn't exist."""
    try:
        path = Path(filepath) if not isinstance(filepath, Path) else filepath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return True, f"Saved to {path.name}"
    except Exception as e:
        return False, f"Error writing: {e}"


def list_recent_files(folder_name, count=5):
    """List most recent files in a folder"""
    try:
        folders = get_common_folders()
        folder_key = folder_name.lower().replace(" ", "")
        
        if folder_key not in folders:
            return []
        
        folder_path = folders[folder_key]
        if not folder_path.exists():
            return []
        
        # Get files sorted by modification time
        files = [f for f in folder_path.iterdir() if f.is_file()]
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        return files[:count]
    
    except Exception as e:
        print(f"Error listing files: {e}")
        return []