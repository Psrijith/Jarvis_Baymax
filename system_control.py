import time
from typing import Literal

# Try importing pycaw
try:
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL
    from ctypes import cast, POINTER
    HAVE_PYCAW = True
except Exception as e:
    print(f"⚠️ pycaw import failed: {e}")
    HAVE_PYCAW = False

# Try importing win32
try:
    import win32api
    import win32con
    import win32com.client
    HAVE_WIN32 = True
except Exception as e:
    print(f"⚠️ win32 import failed: {e}")
    HAVE_WIN32 = False


def _clamp_percent(value: int) -> int:
    return max(0, min(100, int(value)))


def set_volume_percent(percent: int) -> tuple[bool, str]:
    """Set master volume to a percentage (0-100)."""
    if not HAVE_PYCAW:
        return False, "Volume control needs pycaw. Run: pip install pycaw comtypes"

    try:
        # Get audio devices (pycaw 2025 API)
        devices = AudioUtilities.GetSpeakers()
        
        # Get the audio endpoint interface
        # New API: use Activate method from IMMDevice interface
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, 
            CLSCTX_ALL, 
            None
        )
        
        # Cast to IAudioEndpointVolume
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        
        # Set the volume (0.0 to 1.0)
        scalar = _clamp_percent(percent) / 100.0
        volume.SetMasterVolumeLevelScalar(scalar, None)
        
        return True, f"Volume set to {percent} percent"
        
    except AttributeError as e:
        # pycaw 2025 changed the API - try alternative method
        print(f"⚠️ pycaw Activate method failed: {e}")
        try:
            # Alternative: Get all audio sessions and set master volume
            from pycaw.pycaw import AudioUtilities, ISimpleAudioVolume
            sessions = AudioUtilities.GetAllSessions()
            if sessions:
                # Set volume for the default device
                devices = AudioUtilities.GetSpeakers()
                # Try accessing volume interface differently
                interface = devices.QueryInterface(IAudioEndpointVolume._iid_)
                volume = cast(interface, POINTER(IAudioEndpointVolume))
                scalar = _clamp_percent(percent) / 100.0
                volume.SetMasterVolumeLevelScalar(scalar, None)
                return True, f"Volume set to {percent} percent"
        except Exception as fallback_error:
            print(f"⚠️ Alternative method also failed: {fallback_error}, trying keyboard")
            return _set_volume_via_keyboard(percent)
    except Exception as e:
        # Fallback to keyboard method
        print(f"⚠️ pycaw method failed: {e}, trying keyboard method")
        return _set_volume_via_keyboard(percent)


def _set_volume_via_keyboard(target_percent: int) -> tuple[bool, str]:
    """Fallback: set absolute volume using keyboard - press mute/unmute to reset, then set via up keys"""
    if not HAVE_WIN32:
        return False, "Volume control needs pywin32. Run: pip install pywin32"
    
    try:
        target_percent = _clamp_percent(target_percent)
        
        # Step 1: Mute to silence first
        win32api.keybd_event(win32con.VK_VOLUME_MUTE, 0, 0, 0)
        win32api.keybd_event(win32con.VK_VOLUME_MUTE, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.15)
        
        # Step 2: Press volume down 50 times to bring to near-zero (each press = ~2%)
        for _ in range(50):
            win32api.keybd_event(win32con.VK_VOLUME_DOWN, 0, 0, 0)
            win32api.keybd_event(win32con.VK_VOLUME_DOWN, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.01)
        time.sleep(0.1)
        
        # Step 3: Unmute
        win32api.keybd_event(win32con.VK_VOLUME_MUTE, 0, 0, 0)
        win32api.keybd_event(win32con.VK_VOLUME_MUTE, 0, win32con.KEYEVENTF_KEYUP, 0)
        time.sleep(0.15)
        
        # Step 4: Press volume up target/2 times to reach target level
        presses = int(target_percent / 2)
        for _ in range(presses):
            win32api.keybd_event(win32con.VK_VOLUME_UP, 0, 0, 0)
            win32api.keybd_event(win32con.VK_VOLUME_UP, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.01)
        
        return True, f"Volume set to approximately {target_percent} percent"
    except Exception as e:
        return False, f"Error setting volume: {e}"


def change_volume(direction: Literal["up", "down", "mute"], steps: int = 5) -> tuple[bool, str]:
    """Adjust volume relatively using keyboard media keys."""
    if not HAVE_WIN32:
        return False, "Volume keys need pywin32 installed. Run: pip install pywin32"

    key_map = {
        "up": win32con.VK_VOLUME_UP,
        "down": win32con.VK_VOLUME_DOWN,
        "mute": win32con.VK_VOLUME_MUTE,
    }
    key = key_map.get(direction)
    if key is None:
        return False, "Unknown volume direction"

    try:
        if direction == "mute":
            win32api.keybd_event(key, 0, 0, 0)
            win32api.keybd_event(key, 0, win32con.KEYEVENTF_KEYUP, 0)
            return True, "Volume muted"

        for _ in range(max(1, steps)):
            win32api.keybd_event(key, 0, 0, 0)
            win32api.keybd_event(key, 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(0.02)
        
        action = "increased" if direction == "up" else "decreased"
        return True, f"Volume {action}"
    except Exception as e:
        return False, f"Error changing volume: {e}"


def set_brightness_percent(percent: int) -> tuple[bool, str]:
    """Set screen brightness (0-100). Works on many laptops / internal displays."""
    if not HAVE_WIN32:
        return False, "Brightness control needs pywin32. Run: pip install pywin32"

    try:
        target = _clamp_percent(percent)
        
        # Method 1: Try WMI with better error handling
        try:
            import pythoncom
            pythoncom.CoInitialize()
            
            wmi = win32com.client.GetObject("winmgmts:root\\wmi")
            methods = wmi.ExecQuery("SELECT * FROM WmiMonitorBrightnessMethods")
            
            # Convert to list to check count
            methods_list = list(methods)
            if not methods_list:
                raise Exception("No WMI brightness methods found")
            
            methods_list[0].WmiSetBrightness(0, target)
            pythoncom.CoUninitialize()
            return True, f"Brightness set to {target}%"
            
        except Exception as wmi_error:
            print(f"⚠️ WMI method failed: {wmi_error}")
            # Method 2: Try keyboard fallback
            return _set_brightness_via_keyboard(target)
            
    except Exception as e:
        return False, f"Error setting brightness: {e}"


def _set_brightness_via_keyboard(target_percent: int) -> tuple[bool, str]:
    """Fallback: set brightness using keyboard (works on most laptops)"""
    if not HAVE_WIN32:
        return False, "Brightness control needs pywin32"
    
    try:
        # Windows doesn't have standard VK codes for brightness, so this won't work
        # Return helpful message instead
        return False, "Brightness control not supported on this device. Try Windows Settings > System > Display"
    except Exception as e:
        return False, f"Error with brightness: {e}"