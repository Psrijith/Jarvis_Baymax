import pyautogui
from PIL import Image, ImageDraw
import win32api
import win32con

def capture_screen(include_cursor=False):
    """Take a screenshot with optional cursor"""
    try:
        screenshot = pyautogui.screenshot()
        
        # Add cursor if requested
        if include_cursor:
            # Get cursor position
            cursor_x, cursor_y = win32api.GetCursorPos()
            
            # Draw a crosshair where cursor is
            draw = ImageDraw.Draw(screenshot)
            size = 20
            color = (255, 0, 0)  # Red
            
            # Draw crosshair
            draw.line((cursor_x - size, cursor_y, cursor_x + size, cursor_y), fill=color, width=3)
            draw.line((cursor_x, cursor_y - size, cursor_x, cursor_y + size), fill=color, width=3)
        
        # Resize for faster processing
        width, height = screenshot.size
        if width > 800:
            new_height = int((800 / width) * height)
            screenshot = screenshot.resize((800, new_height), Image.LANCZOS)
        
        save_path = "jarvis_screenshot.png"
        screenshot.save(save_path, optimize=True, quality=75)
        
        print(f"✅ Screenshot saved: {save_path}")
        return save_path
    
    except Exception as e:
        print(f"❌ Screenshot failed: {e}")
        return None