import customtkinter as ctk
import threading
from datetime import datetime
from screen_capture import capture_screen
from gemini_client import AIClient
from memory.engine import MemoryEngine
from monitor.window_selector import WindowSelector
from monitor.window_monitor import WindowMonitor
import config

ctk.set_appearance_mode("dark")

class ChatWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.overrideredirect(True)
        self.attributes("-topmost", True, "-alpha", 0.96)
        self.configure(fg_color=config.COLORS["bg_primary"])
        
        # Init components
        self._ai = AIClient(config.GEMINI_API_KEY, config.GROQ_API_KEY)
        self._mem = MemoryEngine()
        self._monitor = WindowMonitor(self._ai, self._mem, self._on_suggestion)
        
        self._build_ui()
        self._add_system_msg(f"Desktop AI Surveillance Agent ready. Memory: {self._mem.get_stats()['errors']} items.")

    def _build_ui(self):
        # Title Bar
        tb = ctk.CTkFrame(self, height=config.TITLE_HEIGHT, fg_color=config.COLORS["bg_secondary"])
        tb.pack(fill="x", side="top")
        ctk.CTkLabel(tb, text="● AI Surveillance Agent", text_color=config.COLORS["dot_green"], font=("", 12, "bold")).pack(side="left", padx=10)
        ctk.CTkButton(tb, text="⟳", width=25, fg_color="transparent", command=self._clear).pack(side="right", padx=5)
        ctk.CTkButton(tb, text="−", width=25, fg_color="transparent", command=self.withdraw).pack(side="right")
        tb.bind("<ButtonPress-1>", self._drag_start); tb.bind("<B1-Motion>", self._drag_move)

        # Chat Area
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=config.COLORS["bg_secondary"])
        self.scroll.pack(fill="both", expand=True)

        # Input Area
        inp = ctk.CTkFrame(self, fg_color=config.COLORS["bg_primary"])
        inp.pack(fill="x", padx=10, pady=10)
        self.entry = ctk.CTkEntry(inp, placeholder_text="Ask anything...", fg_color=config.COLORS["bg_input"])
        self.entry.pack(fill="x", pady=5)
        self.entry.bind("<Return>", lambda e: self._send())

        btn_row = ctk.CTkFrame(inp, fg_color="transparent")
        btn_row.pack(fill="x")
        ctk.CTkButton(btn_row, text="📷 Capture & Ask", fg_color=config.COLORS["accent"], command=self._capture_ask).pack(side="left", expand=True, fill="x")
        self.mon_btn = ctk.CTkButton(btn_row, text="👁", width=40, command=self._toggle_monitor)
        self.mon_btn.pack(side="right", padx=5)

    def _add_msg(self, text, role="ai"):
        color = config.COLORS["bg_ai_msg"] if role == "ai" else config.COLORS["bg_user_msg"]
        f = ctk.CTkFrame(self.scroll, fg_color=color, corner_radius=10)
        f.pack(anchor="w" if role == "ai" else "e", padx=5, pady=2)
        ctk.CTkLabel(f, text=text, wraplength=250, justify="left").pack(padx=10, pady=5)
        self.after(50, lambda: self.scroll._parent_canvas.yview_moveto(1.0))

    def _add_system_msg(self, text):
        ctk.CTkLabel(self.scroll, text=text, font=("", 10, "italic"), text_color=config.COLORS["text_hint"]).pack(pady=5)

    def _capture_ask(self):
        q = self.entry.get() or "What do you see?"
        self.entry.delete(0, "end")
        self._add_msg(q, "user")
        threading.Thread(target=self._ai_task, args=(q,), daemon=True).start()

    def _ai_task(self, q):
        img, _ = capture_screen()
        ctx = self._mem.get_context(q)
        ans = self._ai.send(img, f"{ctx}\nQuestion: {q}")
        self.after(0, lambda: self._add_msg(ans))
        self._mem.save_session(q, ans)

    def _toggle_monitor(self):
        if self._monitor.is_monitoring:
            self._monitor.stop()
            self.mon_btn.configure(text="👁", text_color="white")
        else:
            WindowSelector(self).show_async(self._start_mon)

    def _start_mon(self, hwnd, title):
        if hwnd:
            self._monitor.start(hwnd, title)
            self.mon_btn.configure(text="🔴", text_color="red")

    def _on_suggestion(self, msg):
        self.after(0, lambda: (self.deiconify(), self._add_msg(msg)))

    def _clear(self):
        for w in self.scroll.winfo_children(): w.destroy()
        self._ai.clear_history()

    def _drag_start(self, e): self.dx, self.dy = e.x_root - self.winfo_x(), e.y_root - self.winfo_y()
    def _drag_move(self, e): self.geometry(f"+{e.x_root - self.dx}+{e.y_root - self.dy}")

if __name__ == "__main__":
    ChatWindow().mainloop()