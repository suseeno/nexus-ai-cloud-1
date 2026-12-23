import json
import os
import time
import urllib.parse
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler

from session_auth import valid_session


def youtube_get(endpoint, params):
    params["key"] = os.environ.get("YOUTUBE_API_KEY", "").strip()
    url = "https://www.googleapis.com/youtube/v3/" + endpoint + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "NEXUS-AI/1.0"})
    with urllib.request.urlopen(request, timeout=18) as response:
        return json.loads(response.read().decode("utf-8"))


class handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not valid_session(self.headers.get("Cookie", "")):
            self._send(401, {"error": "Sesi login NEXUS tidak valid. Silakan login kembali."})
            return
        key = os.environ.get("YOUTUBE_API_KEY", "").strip()
        if not key:
            self._send(503, {"error": "YouTube Data API belum dikonfigurasi. Tambahkan YOUTUBE_API_KEY di Vercel Preview."})
            return
        query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("query", [""])[0].strip()[:150]
        if not query:
            self._send(400, {"error": "Masukkan niche, produk, atau kata kunci untuk mencari referensi."})
            return
        try:
            published_after = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 30 * 86400))
            search = youtube_get("search", {
                "part": "snippet", "type": "video", "q": query,
                "regionCode": "ID", "relevanceLanguage": "id",
                "order": "viewCount", "publishedAfter": published_after,
                "maxResults": 12, "safeSearch": "moderate"
            })
            ids = [item.get("id", {}).get("videoId") for item in search.get("items", []) if item.get("id", {}).get("videoId")]
            if not ids:
                self._send(200, {"videos": [], "region": "ID", "window_days": 30})
                return
            details = youtube_get("videos", {
                "part": "snippet,statistics,contentDetails", "id": ",".join(ids)
            })
            videos = []
            for item in details.get("items", []):
                snippet = item.get("snippet", {})
                stats = item.get("statistics", {})
                thumbs = snippet.get("thumbnails", {})
                thumb = thumbs.get("high", thumbs.get("medium", thumbs.get("default", {}))).get("url", "")
                videos.append({
                    "video_id": item.get("id", ""),
                    "title": snippet.get("title", ""),
                    "channel": snippet.get("channelTitle", ""),
                    "published_at": snippet.get("publishedAt", ""),
                    "thumbnail": thumb,
                    "views": int(stats.get("viewCount", 0)),
                    "likes": int(stats.get("likeCount", 0)),
                    "url": "https://www.youtube.com/watch?v=" + item.get("id", "")
                })
            videos.sort(key=lambda item: item["views"], reverse=True)
            self._send(200, {"videos": videos, "region": "ID", "window_days": 30, "query": query})
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "ignore")[:500]
            print("YouTube API HTTP error:", exc.code, detail)
            self._send(502, {"error": "YouTube API menolak permintaan. Periksa API aktif, kuota, dan pembatasan key di Google Cloud."})
        except Exception as exc:
            print("NEXUS video trends error:", type(exc).__name__, str(exc)[:500])
            self._send(502, {"error": "Tidak dapat mengambil referensi video saat ini. Periksa koneksi dan Function Logs."})

    def log_message(self, format, *args):
        print("NEXUS video trends:", format % args)
