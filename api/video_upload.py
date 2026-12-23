import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler

from session_auth import valid_session


class handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if not valid_session(self.headers.get("Cookie", "")):
            self._send(401, {"error": "Sesi login NEXUS tidak valid. Silakan login kembali."})
            return
        cloud_name = os.environ.get("CLOUDINARY_CLOUD_NAME", "").strip()
        api_key = os.environ.get("CLOUDINARY_API_KEY", "").strip()
        api_secret = os.environ.get("CLOUDINARY_API_SECRET", "").strip()
        if not all((cloud_name, api_key, api_secret)):
            self._send(503, {"error": "Cloudinary belum dikonfigurasi. Tambahkan CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, dan CLOUDINARY_API_SECRET di Vercel Preview."})
            return
        timestamp = int(time.time())
        folder = "nexus-ai/raw-footage"
        params = f"folder={folder}&timestamp={timestamp}"
        signature = hmac.new(api_secret.encode(), params.encode(), hashlib.sha1).hexdigest()
        self._send(200, {
            "cloud_name": cloud_name,
            "api_key": api_key,
            "timestamp": timestamp,
            "folder": folder,
            "signature": signature
        })

    def do_GET(self):
        self._send(405, {"error": "Gunakan POST untuk meminta tanda tangan upload."})

    def log_message(self, format, *args):
        print("NEXUS video upload:", format % args)
