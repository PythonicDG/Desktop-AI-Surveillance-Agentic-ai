import customtkinter as ctk
import win32gui, win32con, win32process, psutil
import config

def get_open_windows():
    windows = []
    def _cb(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd): return
        title = win32gui.GetWindowText(hwnd).strip()
        if not title or title == "Desktop AI Surveillance Agent": return
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            app = psutil.Process(pid).name().replace(".exe", "").lower()
            windows.append({"hwnd": hwnd, "title": title, "app": app})
        except: pass
    win32gui.EnumWindows(_cb, None)
    return sorted(windows, key=lambda x: x["title"].lower())

class WindowSelector:
    def __init__(self, parent):
        self._parent = parent

    def show_async(self, callback):
        self._cb = callback
        self._popup = ctk.CTkToplevel()
        self._popup.title("Select Window")
        self._popup.geometry("400x400")
        self._popup.attributes("-topmost", True)
        self._popup.configure(fg_color=config.COLORS["bg_primary"])
        
        self.list_frame = ctk.CTkScrollableFrame(self._popup, fg_color=config.COLORS["bg_secondary"])
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        for w in get_open_windows():
            btn = ctk.CTkButton(self.list_frame, text=f"[{w['app']}] {w['title'][:40]}", 
                               fg_color=config.COLORS["bg_primary"], hover_color=config.COLORS["accent"],
                               command=lambda win=w: self._select(win))
            btn.pack(fill="x", pady=2)

    def _select(self, w):
        self._cb(w["hwnd"], w["title"])
        self._popup.destroy()