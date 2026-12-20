import hmac
import json
import os
from http.server import BaseHTTPRequestHandler
from session_auth import COOKIE_NAME, cookie_header, make_session, valid_session

class handler(BaseHTTPRequestHandler):
    def send_json(self, status, data, cookie=None):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.send_json(200, {"authenticated": valid_session(self.headers.get("Cookie", ""))})

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > 4096:
                self.send_json(400, {"error": "Permintaan login tidak valid."})
                return
            data = json.loads(self.rfile.read(size).decode())
            expected = os.environ.get("NEXUS_CODING_AGENT_PASSWORD", "")
            supplied = str(data.get("password", ""))
            if not expected or not hmac.compare_digest(supplied, expected):
                self.send_json(401, {"error": "Password NEXUS tidak benar."})
                return
            self.send_json(200, {"authenticated": True}, cookie_header(make_session()))
        except Exception as exc:
            self.send_json(500, {"error": "Login belum dapat diproses. Periksa konfigurasi session di Vercel."})
    def do_DELETE(self):
        self.send_json(200, {"authenticated": False}, cookie_header("", 0))
    def log_message(self, fmt, *args):
        print("NEXUS Auth:", fmt % args)
