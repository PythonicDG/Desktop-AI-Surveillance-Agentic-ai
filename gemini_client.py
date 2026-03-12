import time, io
from google import genai
from google.genai import types
from groq import Groq
from PIL import Image
import pytesseract

class AIClient:
    def __init__(self, gemini_key, groq_key):
        self._gemini = genai.Client(api_key=gemini_key) if gemini_key else None
        self._groq = Groq(api_key=groq_key) if groq_key else None
        self._history = []
        self.last_provider = "none"

    def validate_connection(self):
        try:
            self._gemini.models.generate_content(model="gemini-2.0-flash", contents="ping")
            return True, "OK"
        except Exception as e: return False, str(e)

    def send(self, image, question):
        img_bytes = io.BytesIO()
        image.save(img_bytes, format="JPEG")
        
        try:
            res = self._gemini.models.generate_content(
                model="gemini-2.0-flash",
                contents=[types.Part.from_bytes(data=img_bytes.getvalue(), mime_type="image/jpeg"), question]
            )
            self.last_provider = "Gemini"
            return res.text.strip()
        except:
            if not self._groq: return "Gemini failed and Groq not set."
            text = pytesseract.image_to_string(image)
            res = self._groq.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": f"Context: {text}\nQuestion: {question}"}]
            )
            self.last_provider = "Groq"
            return res.choices[0].message.content.strip()

    def clear_history(self): self._history = []