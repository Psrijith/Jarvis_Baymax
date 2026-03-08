# ui.py - Floating Baymax: bottom-right, above taskbar

import tkinter as tk
import threading
import math
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BAYMAX_IMAGE = os.path.join(SCRIPT_DIR, "assets", "baymax.png")

TASKBAR_HEIGHT = 48  # Typical Windows taskbar
MARGIN = 10

class BaymaxUI:
    """Floating Baymax - uses your image, waves, looks at desktop"""
    
    def __init__(self, size=140):
        self.size = size
        self.root = None
        self.canvas = None
        self.photo = None
        self.running = False
        self.thread = None
        self.wave_offset = 0
        self.look_offset = 0
        
    def _create_window(self):
        self.root = tk.Tk()
        self.root.title("Jarvis")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.98)
        self.root.configure(bg="black")
        try:
            self.root.attributes("-transparentcolor", "black")  # Transparent bg on Windows
        except Exception:
            pass
        # Position: bottom-right, above taskbar
        win_h = self.size + 20
        self.root.update()  # Ensure screen dimensions are available
        sw = self.root.winfo_screenwidth() or 1920
        sh = self.root.winfo_screenheight() or 1080
        x = sw - self.size + MARGIN
        y = sh - win_h - TASKBAR_HEIGHT - MARGIN
        self.root.geometry(f"{self.size}x{win_h}+{x}+{y}")
        
        # Draggable
        self._drag_start_x = 0
        self._drag_start_y = 0
        self.root.bind("<Button-1>", self._on_drag_start)
        self.root.bind("<B1-Motion>", self._on_drag)
        
        self.canvas = tk.Canvas(self.root, width=self.size, height=self.size + 20, 
                                bg="black", highlightthickness=0)
        self.canvas.pack()
        self._draw()
        
    def _draw(self):
        """Draw Baymax image - waving (bounce) + looking at desktop"""
        self.canvas.delete("all")
        cx, cy = self.size // 2, (self.size + 20) // 2
        # Subtle wave: gentle bounce (like waving)
        wave_y = cy + int(4 * math.sin(self.wave_offset))
        
        if os.path.exists(BAYMAX_IMAGE):
            try:
                from PIL import Image, ImageTk
                img = Image.open(BAYMAX_IMAGE).convert("RGBA")
                img.thumbnail((self.size, self.size), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(img)
                self.canvas.create_image(cx, wave_y, image=self.photo)
            except Exception:
                self._draw_fallback(cx, cy)
        else:
            self._draw_fallback(cx, cy)
        
    def _draw_fallback(self, cx=None, cy=None):
        """Fallback if image not found"""
        if cx is None:
            cx, cy = self.size // 2, (self.size + 20) // 2 - 10
        wave_y = cy + int(4 * math.sin(self.wave_offset))
        r = self.size // 2 - 10
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#f5f5f5", outline="#e0e0e0", width=2)
        eye_y = cy - 15
        self.canvas.create_line(cx - 25, eye_y, cx - 8, eye_y, fill="#333", width=3)
        self.canvas.create_line(cx + 8, eye_y, cx + 25, eye_y, fill="#333", width=3)
        look_x = cx + int(math.cos(self.look_offset) * 8)
        look_y = eye_y + int(math.sin(self.look_offset) * 5)  # "Looking" at desktop
        self.canvas.create_oval(look_x - 3, look_y - 3, look_x + 3, look_y + 3, fill="#2196F3")
        
    def _on_drag_start(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y
        
    def _on_drag(self, event):
        x = self.root.winfo_x() - self._drag_start_x + event.x
        y = self.root.winfo_y() - self._drag_start_y + event.y
        self.root.geometry(f"+{x}+{y}")
        
    def _animate(self):
        """Waving + looking-at-desktop animation"""
        if not self.running or not self.root:
            return
        self.wave_offset += 0.15
        self.look_offset += 0.08
        self._draw()
        self.root.after(80, self._animate)
        
    def _run_ui(self):
        self._create_window()
        self.running = True
        self._animate()
        self.root.mainloop()
        
    def start(self):
        self.thread = threading.Thread(target=self._run_ui, daemon=True)
        self.thread.start()
        
    def stop(self):
        self.running = False
        if self.root:
            try:
                self.root.quit()
                self.root.destroy()
            except Exception:
                pass


_baymax_ui = None

def start_ui():
    global _baymax_ui
    if _baymax_ui is None:
        _baymax_ui = BaymaxUI()
        _baymax_ui.start()
