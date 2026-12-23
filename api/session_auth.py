import base64
import hashlib
import hmac
import json
import os
import time

COOKIE_NAME = "nexus_session"
SESSION_SECONDS = 60 * 60 * 12

def _secret():
    return os.environ.get("NEXUS_SESSION_SECRET", "").strip().encode()

def make_session():
    secret = _secret()
    if not secret:
        raise RuntimeError("NEXUS_SESSION_SECRET belum dikonfigurasi.")
    payload = base64.urlsafe_b64encode(json.dumps({"exp": int(time.time()) + SESSION_SECONDS}).encode()).decode().rstrip("=")
    sig = hmac.new(secret, payload.encode(), hashlib.sha256).hexdigest()
    return payload + "." + sig

def valid_session(cookie_header):
    secret = _secret()
    if not secret:
        return False
    cookies = {}
    for item in (cookie_header or "").split(";"):
        if "=" in item:
            k, v = item.strip().split("=", 1)
            cookies[k] = v
    token = cookies.get(COOKIE_NAME, "")
    try:
        payload, sig = token.rsplit(".", 1)
        expected = hmac.new(secret, payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return False
        raw = base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))
        return int(json.loads(raw).get("exp", 0)) > int(time.time())
    except Exception:
        return False

def cookie_header(token, max_age=SESSION_SECONDS):
    return f"{COOKIE_NAME}={token}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age={max_age}"
