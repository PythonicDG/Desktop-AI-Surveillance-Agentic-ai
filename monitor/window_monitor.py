import threading, time, numpy as np
from PIL import Image, ImageGrab
from monitor.error_detector import ErrorDetector
import config

class WindowMonitor:
    def __init__(self, ai_client, memory, on_suggest=None):
        self._ai, self._mem, self._on_suggest = ai_client, memory, on_suggest
        self._detector = ErrorDetector()
        self._running, self.is_monitoring = False, False
        self._hwnd, self._last_hash = None, ""

    def start(self, hwnd, title):
        self._hwnd, self._title, self._running, self.is_monitoring = hwnd, title, True, True
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self): self._running = self.is_monitoring = False

    def _loop(self):
        prev_frame = None
        while self._running:
            try:
                frame = self._capture()
                if not frame: 
                    time.sleep(2); continue
                
                curr = np.array(frame.convert("L"))
                if prev_frame is not None:
                    if (np.abs(curr.astype(int) - prev_frame.astype(int)) > 30).mean() < 0.08:
                        time.sleep(2); continue
                
                prev_frame = curr
                import pytesseract
                text = pytesseract.image_to_string(frame.resize((int(frame.width*1.5), int(frame.height*1.5))), config="--psm 6")
                res = self._detector.analyze(text)
                
                if res.has_error and hash(res.error_text) != self._last_hash:
                    self._last_hash = hash(res.error_text)
                    cached = self._mem.get_cached_fix(res.error_text)
                    if cached:
                        self._on_suggest(f"🔴 **{res.error_type} detected**\n\n{cached}")
                    else:
                        ctx = self._mem.get_context(res.error_text, res.error_text)
                        ans = self._ai.send(frame, f"Error: {res.error_text}\n{ctx}\nHow do I fix this?")
                        self._on_suggest(f"🔴 **{res.error_type} detected**\n\n{ans}")
                        self._mem.save_error_fix(res.error_text, ans)
                
                time.sleep(2)
            except Exception as e: print(f"Monitor Error: {e}"); time.sleep(2)

    def _capture(self):
        try:
            import win32gui
            if not win32gui.IsWindowVisible(self._hwnd): return None
            l, t, r, b = win32gui.GetWindowRect(self._hwnd)
            return ImageGrab.grab(bbox=(l, t, r, b)) if r-l > 50 else None
        except: return None