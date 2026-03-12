import re
from dataclasses import dataclass, field

@dataclass
class DetectionResult:
    has_error: bool = False
    error_type: str = ""
    error_text: str = ""
    language: str = ""
    severity: str = ""
    line_number: str = ""

ERROR_PATTERNS = [
    (r"Traceback", "PythonTraceback", "python", "high"),
    (r"\b(TypeError|ValueError|AttributeError|NameError|KeyError|SyntaxError)\s*:", "PythonException", "python", "high"),
    (r"\b(ReferenceError|TypeError|SyntaxError)\s*:", "JSException", "javascript", "high"),
    (r"(Uncaught|is not a function|is not defined)", "JSRuntimeError", "javascript", "high"),
    (r"\b(404|403|500)\s*(Not Found|Forbidden|Internal Server Error)", "HTTPError", "web", "high"),
    (r"(ERROR|Failed|Exception)\b.{0,60}", "GenericError", "unknown", "low"),
]

class ErrorDetector:
    def analyze(self, text: str) -> DetectionResult:
        if not text or len(text) < 10: return DetectionResult()
        for pat, etype, lang, sev in ERROR_PATTERNS:
            match = re.search(pat, text, re.I)
            if match:
                line_match = re.search(r"line (\d+)", text, re.I)
                return DetectionResult(True, etype, match.group(0), lang, sev, line_match.group(1) if line_match else "")
        return DetectionResult()