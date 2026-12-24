import json
import os
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

SETTINGS_FILE = "settings.json"
DEFAULT_SETTINGS = {
    "username": "DevZ4nuu007",
    "provider": "Google",
    "theme": "dark",
    "ai_style": "balanced"
}

def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return {**DEFAULT_SETTINGS, **json.load(f)}
    except Exception:
        return DEFAULT_SETTINGS.copy()

def save_settings(data):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

KNOWLEDGE_BASE = {
    "سلاڤ": "سلاڤ! بخێرهاتی بۆ داشبوردێ مینی AI. چاوا دشێم هاریکاریا تە بکەم؟",
    "ai": "ژیرییا دەستکرد (AI) سیستەمەکە کو دشێت ژ داتایان فێر ببیت و بەرسڤا پرسیاران بدەت.",
    "python": "پایتۆن زمانەکێ ب هێز و سادەیە بۆ دروستکرنا Backend و AI.",
    "html": "HTML پەیکەرێ وێبی دروست دکەت و CSS جوانکاری و دیزاینێ ددەتێ.",
}

def generate_ai_reply(prompt: str, settings: dict) -> str:
    text = prompt.strip().lower()
    style = settings.get("ai_style", "balanced")
    user = settings.get("username", "User")

    if not text:
        return "هیڤیە پرسیارەکێ بنڤیسە."

    for key, reply in KNOWLEDGE_BASE.items():
        if key in text:
            if style == "short":
                return reply
            return f"{user}، {reply}"

    words = re.findall(r"\w+", text, flags=re.UNICODE)
    if style == "short":
        return f"وەرگیرا ({len(words)} پەیڤ): «{prompt.strip()}»."
    return f"سلاڤ {user}! هاتە وەرگرتن ({len(words)} پەیڤ): تێگەهشتم ژ «{prompt.strip()}». دشێی د بەشێ Settings دا شێوازێ من بگوهۆری."

class DashboardHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            try:
                with open("index.html", "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(content)
            except FileNotFoundError:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"index.html not found")
        elif self.path == "/api/settings":
            self._send_json(load_settings())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body or "{}")

        if self.path == "/api/login":
            provider = data.get("provider", "Google")
            username = data.get("username", "DevZ4nuu007").strip() or "DevZ4nuu007"
            settings = load_settings()
            settings["provider"] = provider
            settings["username"] = username
            save_settings(settings)
            self._send_json({"ok": True, "settings": settings})

        elif self.path == "/api/settings":
            settings = load_settings()
            for key in ("username", "theme", "ai_style"):
                if key in data:
                    settings[key] = str(data[key])
            save_settings(settings)
            self._send_json({"ok": True, "settings": settings})

        elif self.path == "/api/chat":
            user_msg = data.get("message", "")
            settings = load_settings()
            reply = generate_ai_reply(user_msg, settings)
            self._send_json({"reply": reply})
        else:
            self._send_json({"error": "Not found"}, status=404)

if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), DashboardHandler)
    print("Modern AI Dashboard running on http://localhost:8000")
    server.serve_forever()
