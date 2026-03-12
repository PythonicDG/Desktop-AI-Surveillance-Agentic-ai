"""
Desktop AI Surveillance Agent - Configuration Template
Copy this file to config.py and add your keys.
"""

GEMINI_API_KEY = "PASTE_YOUR_GEMINI_KEY_HERE"
GROQ_API_KEY   = "PASTE_YOUR_GROQ_KEY_HERE"

# Settings
CAPTURE_RESIZE_WIDTH = 1280
CAPTURE_SAVE_DIR     = "captures"
MAX_RETRIES          = 2

# Theme & UI
COLORS = {
    "bg_primary":    "#0f1117",
    "bg_secondary":  "#1a1d27",
    "bg_input":      "#1e2130",
    "bg_user_msg":   "#1e3a5f",
    "bg_ai_msg":     "#1a1d27",
    "accent":        "#4f8ef7",
    "accent_hover":  "#6ba3ff",
    "text_primary":  "#e8eaf0",
    "text_secondary":"#6b7280",
    "text_hint":     "#4b5563",
    "border":        "#2a2d3e",
    "dot_green":     "#22c55e",
    "dot_red":       "#ef4444",
}

WINDOW_WIDTH  = 360
WINDOW_HEIGHT = 520
TITLE_HEIGHT  = 38
