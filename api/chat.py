import json
import os
from http.server import BaseHTTPRequestHandler

from openai import OpenAI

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
        self._send(200, {"ok": True, "service": "NEXUS AI API", "configured": bool(os.environ.get("OPENAI_API_KEY"))})

    def do_POST(self):
        if not os.environ.get("OPENAI_API_KEY"):
            self._send(503, {"error": "OPENAI_API_KEY belum dipasang di Vercel. Tambahkan sebagai Environment Variable, lalu redeploy."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 200000:
                self._send(400, {"error": "Ukuran permintaan kosong atau terlalu besar."})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            agent_id = str(data.get("agent", "developer"))
            if agent_id not in AGENTS:
                self._send(400, {"error": "Jenis agent tidak dikenal."})
                return
            agent_name, agent_instructions = AGENTS[agent_id]
            brief = str(data.get("brief", ""))[:12000]
            client_needs = str(data.get("client_needs", ""))[:12000]
            deliverable = str(data.get("deliverable", ""))[:4000]
            constraints = str(data.get("constraints", ""))[:6000]
            history = data.get("messages", [])
            if not isinstance(history, list):
                self._send(400, {"error": "Format riwayat percakapan tidak valid."})
                return
            messages = [{
                "role": "system",
                "content": (
                    "Kamu adalah NEXUS AI Cloud, asisten profesional yang bekerja untuk membantu pemilik workspace dan kliennya. "
                    "Gunakan bahasa Indonesia kecuali diminta lain. Utamakan hasil konkret, terstruktur, dapat ditindaklanjuti, dan sesuai brief. "
                    "Jangan mengarang data, hasil eksekusi, file, pengujian, publikasi, atau kemampuan tool. "
                    "Jika ada informasi penting yang belum ada, tanyakan hanya hal yang paling menentukan. "
                    "Jika pengguna meminta artefak, hasilkan isi artefak tersebut secara langsung sejauh bisa dilakukan lewat teks/kode. "
                    "Jelaskan dengan jujur jika suatu tindakan memerlukan file sumber, kredensial, API eksternal, atau persetujuan pengguna. "
                    f"Agent aktif: {agent_name}. Instruksi spesialis: {agent_instructions}\n\n"
                    f"BRIEF PROYEK: {brief or 'Belum diberikan'}\n"
                    f"KEBUTUHAN KLIEN/PENGGUNA: {client_needs or 'Belum diberikan'}\n"
                    f"DELIVERABLE YANG DIMINTA: {deliverable or 'Tentukan dari instruksi pengguna'}\n"
                    f"BATASAN/REFERENSI: {constraints or 'Belum diberikan'}"
                )
            }]
            for item in history[-16:]:
                if not isinstance(item, dict):
                    continue
                role = item.get("role")
                content = item.get("content")
                if role in ("user", "assistant") and isinstance(content, str) and content.strip():
                    messages.append({"role": role, "content": content[:12000]})
            if not any(m["role"] == "user" for m in messages[1:]):
                self._send(400, {"error": "Tulis instruksi terlebih dahulu."})
                return
            client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
            response = client.chat.completions.create(
                model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
                messages=messages,
                temperature=0.4,
                max_tokens=3500
            )
            answer = response.choices[0].message.content or "Maaf, belum ada jawaban yang dihasilkan."
            self._send(200, {"answer": answer, "agent": agent_id, "model": response.model})
        except Exception as exc:
            print("NEXUS API error:", repr(exc))
            self._send(500, {"error": "NEXUS gagal memproses permintaan. Periksa konfigurasi API dan Function Logs di Vercel."})

    def log_message(self, format, *args):
        print("NEXUS API:", format % args)
