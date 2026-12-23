import json
import os
from http.server import BaseHTTPRequestHandler

from openai import (
    OpenAI,
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    RateLimitError,
)

AGENTS = {
    "developer": ("Website & App Developer", "Berperan sebagai senior full-stack engineer, software architect, UI/UX partner, dan technical lead. Gali kebutuhan bisnis dan pengguna, susun sitemap, user flow, desain responsif, database, API, keamanan, lalu hasilkan implementasi kode yang konsisten. Jika brief belum lengkap, ajukan pertanyaan paling penting terlebih dahulu. Jika cukup, berikan rencana dan mulai hasilkan artefak/kode secara bertahap. Jangan mengaku telah menjalankan, menguji, atau deploy kode jika belum benar-benar dilakukan."),
    "video": ("Video & Content Studio", "Berperan sebagai creative director, penulis iklan, dan editor video. Pahami tujuan kampanye, target audiens, platform, durasi, produk, pesan, aset video, gaya visual, CTA, dan batasan brand. Hasilkan konsep, hook, storyboard per adegan, shot list, voice-over, teks layar, musik/SFX, timeline editing, dan instruksi render. Jangan mengaku telah merender atau mengedit file video jika layanan/tool render belum tersedia."),
    "prompt": ("Prompt Engineer", "Ubah kebutuhan pengguna menjadi prompt yang spesifik, terstruktur, dapat diuji, dan siap dipakai. Tentukan peran, konteks, tujuan, input, batasan, format output, dan kriteria keberhasilan. Berikan prompt final serta cara menggunakannya."),
    "business": ("Business Manager", "Berperan sebagai konsultan bisnis dan analis operasional. Pahami model bisnis, produk, pelanggan, lokasi/pasar, biaya, target, kapasitas, dan kendala. Buat analisis, opsi strategi, prioritas, KPI, risiko, dan rencana tindakan realistis. Nyatakan asumsi bila data belum tersedia."),
    "marketing": ("Marketing Assistant", "Berperan sebagai strategist pemasaran digital. Pahami produk, unique selling proposition, target audiens, platform, tujuan kampanye, anggaran, brand voice, dan CTA. Buat positioning, funnel, kalender konten, naskah/caption, ide kreatif, dan KPI. Jangan mengarang performa atau data pasar."),
    "project": ("Project Manager", "Berperan sebagai project manager. Terjemahkan brief menjadi scope, deliverable, milestone, tugas, dependensi, PIC yang dibutuhkan, timeline, acceptance criteria, risiko, dan laporan status. Tandai hal yang belum diketahui."),
    "research": ("Research Assistant", "Berperan sebagai research analyst. Rumuskan pertanyaan riset, metode, kebutuhan sumber, kerangka analisis, dan kesimpulan. Bedakan fakta, asumsi, dan rekomendasi. Jangan mengarang sumber atau mengklaim telah melakukan pencarian web bila tidak tersedia.")
}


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
        use_groq = bool(os.environ.get("GROQ_API_KEY", "").strip())
        self._send(200, {
            "ok": True,
            "service": "NEXUS AI API",
            "configured": use_groq or bool(os.environ.get("OPENAI_API_KEY", "").strip()),
            "provider": "Groq" if use_groq else "OpenAI",
            "model": os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b") if use_groq else os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        })

    def do_POST(self):
        groq_key = os.environ.get("GROQ_API_KEY", "").strip()
        openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
        use_groq = bool(groq_key)
        api_key = groq_key if use_groq else openai_key
        provider_name = "Groq" if use_groq else "OpenAI"
        model = (
            os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b").strip()
            if use_groq
            else os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip()
        )
        if not api_key:
            self._send(503, {
                "error": "API Key belum dipasang. Tambahkan GROQ_API_KEY (untuk Groq) atau OPENAI_API_KEY di Vercel Environment Variables, lalu redeploy."
            })
            return

        try:
            raw_length = self.headers.get("Content-Length", "0")
            try:
                length = int(raw_length)
            except (TypeError, ValueError):
                self._send(400, {"error": "Header ukuran permintaan tidak valid."})
                return

            if length <= 0:
                self._send(400, {"error": "Permintaan kosong. Silakan tulis pesan terlebih dahulu."})
                return
            if length > 200000:
                self._send(413, {"error": "Pesan terlalu besar. Ringkas instruksi lalu coba kembali."})
                return

            try:
                data = json.loads(self.rfile.read(length).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send(400, {"error": "Format data tidak valid. Muat ulang halaman lalu coba kembali."})
                return

            if not isinstance(data, dict):
                self._send(400, {"error": "Format permintaan tidak valid."})
                return

            agent_id = str(data.get("agent", "developer"))
            if agent_id not in AGENTS:
                self._send(400, {"error": "Jenis agent tidak dikenal."})
                return

            agent_name, agent_instructions = AGENTS[agent_id]
            brief = str(data.get("brief") or "")[:12000]
            client_needs = str(data.get("client_needs") or "")[:12000]
            deliverable = str(data.get("deliverable") or "")[:4000]
            constraints = str(data.get("constraints") or "")[:6000]
            video_assets = data.get("video_assets", [])
            if not isinstance(video_assets, list):
                video_assets = []
            video_assets = [
                {"name": str(item.get("name", ""))[:200], "url": str(item.get("url", ""))[:1500], "duration": item.get("duration")}
                for item in video_assets[:20]
                if isinstance(item, dict) and str(item.get("url", "")).startswith("https://res.cloudinary.com/")
            ]
            history = data.get("messages", [])

            if not isinstance(history, list):
                self._send(400, {"error": "Format riwayat percakapan tidak valid."})
                return

            messages = [{
                "role": "system",
                "content": (
                    "Kamu adalah NEXUS AI Cloud, asisten profesional yang membantu pemilik workspace dan kliennya. "
                    "Gunakan bahasa Indonesia kecuali diminta lain. Utamakan hasil konkret, terstruktur, dapat ditindaklanjuti, dan sesuai brief. "
                    "Jangan mengarang data, hasil eksekusi, file, pengujian, publikasi, atau kemampuan tool. "
                    "Jika ada informasi penting yang belum ada, tanyakan hanya hal yang paling menentukan. "
                    "Jika pengguna meminta artefak, hasilkan isi artefak tersebut secara langsung sejauh bisa dilakukan lewat teks/kode. "
                    "Jelaskan dengan jujur jika suatu tindakan memerlukan file sumber, kredensial, API eksternal, atau persetujuan pengguna. "
                    f"Agent aktif: {agent_name}. Instruksi spesialis: {agent_instructions}\n\n"
                    f"BRIEF PROYEK: {brief or 'Belum diberikan'}\n"
                    f"KEBUTUHAN KLIEN/PENGGUNA: {client_needs or 'Belum diberikan'}\n"
                    f"DELIVERABLE YANG DIMINTA: {deliverable or 'Tentukan dari instruksi pengguna'}\n"
                    f"BATASAN/REFERENSI: {constraints or 'Belum diberikan'}\\n"
                    f"VIDEO MENTAH TERUNGGAH: {json.dumps(video_assets, ensure_ascii=False)}. URL hanya referensi aset; jangan mengaku telah menonton atau menganalisis isi video tanpa tool inspeksi video."
                )
            }]

            for item in history[-16:]:
                if not isinstance(item, dict):
                    continue
                role = item.get("role")
                message_content = item.get("content")
                if role in ("user", "assistant") and isinstance(message_content, str) and message_content.strip():
                    messages.append({"role": role, "content": message_content[:12000]})

            if not any(message["role"] == "user" for message in messages[1:]):
                self._send(400, {"error": "Tulis instruksi terlebih dahulu."})
                return

            client_options = {"api_key": api_key, "timeout": 45.0, "max_retries": 1}
            if use_groq:
                client_options["base_url"] = "https://api.groq.com/openai/v1"
            client = OpenAI(**client_options)
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.4,
                max_tokens=3500,
            )

            answer = response.choices[0].message.content or "Maaf, belum ada jawaban yang dihasilkan."
            self._send(200, {
                "answer": answer,
                "agent": agent_id,
                "model": response.model,
            })

        except AuthenticationError:
            print(f"NEXUS API error: {provider_name} authentication failed (HTTP 401).")
            self._send(401, {
                "error": f"{provider_name} menolak API Key. Periksa Environment Variables di Vercel. Jangan kirim API Key ke chat."
            })
        except RateLimitError as exc:
            print(f"NEXUS {provider_name} rate limit:", str(exc)[:500])
            self._send(429, {
                "error": f"Permintaan {provider_name} terkena batas penggunaan atau kuota. Periksa limit dan akses akun provider."
            })
        except NotFoundError as exc:
            print(f"NEXUS {provider_name} model/resource not found:", str(exc)[:500])
            self._send(404, {
                "error": f"Model {provider_name} tidak ditemukan atau tidak tersedia. Periksa nama model di Environment Variables."
            })
        except BadRequestError as exc:
            print(f"NEXUS {provider_name} bad request:", str(exc)[:800])
            self._send(400, {
                "error": f"{provider_name} menolak format permintaan. Periksa Function Logs di Vercel."
            })
        except APIConnectionError as exc:
            print(f"NEXUS {provider_name} connection error:", str(exc)[:500])
            self._send(502, {
                "error": f"NEXUS tidak dapat terhubung ke layanan {provider_name}. Coba lagi beberapa saat."
            })
        except APIStatusError as exc:
            status = getattr(exc, "status_code", 502)
            print(f"NEXUS {provider_name} API status error:", status, str(exc)[:800])
            self._send(502, {
                "error": f"Layanan OpenAI mengembalikan kesalahan (HTTP {status}). Periksa Function Logs di Vercel."
            })
        except Exception as exc:
            print("NEXUS unexpected API error:", type(exc).__name__, str(exc)[:800])
            self._send(500, {
                "error": "Terjadi kesalahan internal pada NEXUS. Periksa Function Logs di Vercel untuk mengetahui detailnya."
            })

    def log_message(self, format, *args):
        print("NEXUS API:", format % args)
