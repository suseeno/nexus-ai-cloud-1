import hmac
import json
import os
from http.server import BaseHTTPRequestHandler
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

GITHUB_API = "https://api.github.com"


def github_get(path):
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        raise RuntimeError("GITHUB_TOKEN belum dikonfigurasi.")
    request = Request(
        GITHUB_API + path,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "NEXUS-AI-Project-Manager"
        }
    )
    try:
        with urlopen(request, timeout=18) as response:
            return json.loads(response.read(2_000_000).decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise RuntimeError("GitHub menolak akses. Periksa token dan izin Actions.")
        raise RuntimeError("GitHub API mengembalikan HTTP " + str(exc.code))
    except URLError as exc:
        raise RuntimeError("Tidak dapat terhubung ke GitHub: " + str(exc.reason))


class handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        expected = os.environ.get("NEXUS_CODING_AGENT_PASSWORD", "")
        supplied = self.headers.get("X-Nexus-Agent-Password", "")
        if not expected or not hmac.compare_digest(supplied, expected):
            self.send_json(401, {"error": "Akses Project Manager tidak diizinkan."})
            return
        try:
            owner = os.environ.get("GITHUB_OWNER", "").strip().lower()
            repos = github_get("/user/repos?visibility=all&affiliation=owner&sort=updated&per_page=100")
            projects = []
            for repo in repos:
                if (repo.get("owner", {}).get("login", "").lower() != owner):
                    continue
                name = repo.get("name", "")
                full_name = repo.get("full_name", "")
                branch = "agent/bootstrap"
                runs_data = github_get(
                    "/repos/" + full_name + "/actions/runs?branch=" + branch + "&per_page=5"
                )
                runs = []
                for run in runs_data.get("workflow_runs", [])[:5]:
                    runs.append({
                        "id": run.get("id"),
                        "name": run.get("name") or run.get("display_title") or "Workflow",
                        "status": run.get("status"),
                        "conclusion": run.get("conclusion"),
                        "created_at": run.get("created_at"),
                        "html_url": run.get("html_url"),
                        "head_branch": run.get("head_branch")
                    })
                projects.append({
                    "name": name,
                    "full_name": full_name,
                    "description": repo.get("description") or "",
                    "private": repo.get("private", False),
                    "html_url": repo.get("html_url"),
                    "updated_at": repo.get("updated_at"),
                    "default_branch": repo.get("default_branch"),
                    "work_branch": branch,
                    "latest_runs": runs
                })
            self.send_json(200, {"ok": True, "owner": owner, "projects": projects})
        except Exception as exc:
            print("NEXUS Project Manager error:", type(exc).__name__, str(exc)[:500])
            self.send_json(502, {"error": str(exc)})

    def log_message(self, format, *args):
        print("NEXUS Project Manager:", format % args)
