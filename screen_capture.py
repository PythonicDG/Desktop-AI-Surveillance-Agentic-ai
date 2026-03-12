"""
Desktop AI Surveillance Agent - Screen Capture Module
Step B: Captures screen and saves it for use by the AI pipeline

Usage:
    from screen_capture import capture_screen
    image, path = capture_screen()
"""

import mss
import mss.tools
from PIL import Image
from datetime import datetime
import os


# ── Config ─────────────────────────────────────────────────────────────────────

SAVE_DIR      = "captures"       # folder to save screenshots
RESIZE_WIDTH  = 1280             # resize before sending to API (saves tokens)
IMAGE_QUALITY = 85               # JPEG quality (1-100)


# ── Setup ──────────────────────────────────────────────────────────────────────

def _ensure_dir():
    """Create captures/ folder if it doesn't exist."""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)


# ── Core Capture ───────────────────────────────────────────────────────────────

def capture_screen(monitor_index: int = 1) -> tuple[Image.Image, str]:
    """
    Captures the primary monitor screenshot.

    Args:
        monitor_index: which monitor to capture (1 = primary)

    Returns:
        tuple of (PIL Image object, file path where it was saved)

    Raises:
        RuntimeError: if capture fails for any reason
    """
    _ensure_dir()

    try:
        with mss.mss() as sct:

            # Safety: if requested monitor doesn't exist, fall back to primary
            total_monitors = len(sct.monitors) - 1   # index 0 is "all monitors"
            if monitor_index > total_monitors:
                print(f"[WARN] Monitor {monitor_index} not found. Falling back to primary.")
                monitor_index = 1

            monitor = sct.monitors[monitor_index]
            raw     = sct.grab(monitor)

            # Convert mss raw → PIL Image
            img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")

    except Exception as e:
        raise RuntimeError(f"Screen capture failed: {e}")

    # Resize to target width (maintain aspect ratio)
    img = _resize(img, RESIZE_WIDTH)

    # Save to disk with timestamp filename
    filename  = datetime.now().strftime("capture_%Y%m%d_%H%M%S.jpg")
    save_path = os.path.join(SAVE_DIR, filename)

    try:
        img.save(save_path, format="JPEG", quality=IMAGE_QUALITY)
    except Exception as e:
        raise RuntimeError(f"Failed to save screenshot: {e}")

    print(f"[INFO] Screenshot saved → {save_path}  |  Size: {img.size}  |  {_file_size_kb(save_path)} KB")

    return img, save_path


def _resize(img: Image.Image, target_width: int) -> Image.Image:
    """Resize image to target width, maintaining aspect ratio."""
    original_width, original_height = img.size

    if original_width <= target_width:
        return img  # already small enough, don't upscale

    ratio        = target_width / original_width
    target_height = int(original_height * ratio)

    return img.resize((target_width, target_height), Image.LANCZOS)


def _file_size_kb(path: str) -> int:
    """Return file size in KB."""
    return round(os.path.getsize(path) / 1024)


# ── Entry Point (test this file directly) ─────────────────────────────────────

if __name__ == "__main__":
    print("Testing screen capture...")
    try:
        img, path = capture_screen()
        print(f"✅ Success!")
        print(f"   Image size : {img.size[0]}x{img.size[1]} px")
        print(f"   Saved to   : {path}")
        print(f"\nOpen the 'captures/' folder to verify the screenshot looks correct.")
    except RuntimeError as e:
        print(f"❌ Failed: {e}")