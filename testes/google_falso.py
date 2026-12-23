"""Imita as respostas do Google e do ElevenLabs para testar a fábrica sem gastar."""
import base64, json, os, re, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
MP4, PNG, MP3 = (Path(p).read_bytes() for p in sys.argv[2:5])
REG = Path(sys.argv[5]); est = {"n": 0, "arquivos": {}, "ocupado": 0}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, cod, d):
        b = json.dumps(d).encode(); self.send_response(cod); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _bin(self, b, tipo):
        self.send_response(200); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        m = re.search(r"/files/([\w-]+)(:download)?", self.path)
        if not m: return self._json(404, {"error": {"code": 404, "message": "nao existe", "status": "NOT_FOUND"}})
        if m.group(2): return self._bin(MP4, "video/mp4")
        i = est["arquivos"].setdefault(m.group(1), 0); est["arquivos"][m.group(1)] += 1
        self._json(200, {"name": f"files/{m.group(1)}", "state": "ACTIVE" if i >= 1 else "PROCESSING", "mimeType": "video/mp4", "sizeBytes": str(len(MP4)),
                         "uri": f"https://generativelanguage.googleapis.com/v1beta/files/{m.group(1)}", "downloadUri": f"https://generativelanguage.googleapis.com/v1beta/files/{m.group(1)}:download?alt=media"})
    def do_POST(self):
        corpo = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if "speech-to-speech" in self.path:
            with REG.open("a") as f: f.write(json.dumps({"caminho": self.path, "chave": bool(self.headers.get("xi-api-key")), "campos": re.findall(rb'name="(\w+)"', corpo).__repr__(), "tamanho": len(corpo)}) + "\n")
            return self._bin(MP3, "audio/mpeg")
        d = json.loads(corpo); curto = json.loads(corpo)
        for p in curto.get("input", []) if isinstance(curto.get("input"), list) else []:
            if p.get("data"): p["data"] = f"<{len(p['data'])} letras>"
        with REG.open("a") as f: f.write(json.dumps({"caminho": self.path, "chave_no_cabecalho": bool(self.headers.get("x-goog-api-key")), "corpo": curto}, ensure_ascii=False) + "\n")
        est["n"] += 1
        txt = json.dumps(d, ensure_ascii=False)
        if "ERRO_SALDO" in txt: return self._json(402, {"error": {"code": 402, "message": "Prepay balance exhausted", "status": "PAYMENT_REQUIRED"}})
        if "ERRO_CHAVE" in txt: return self._json(400, {"error": {"code": 400, "message": "API key not valid. Please pass a valid API key.", "status": "INVALID_ARGUMENT"}})
        if "OCUPADO" in txt and est["ocupado"] < 2:
            est["ocupado"] += 1; return self._json(429, {"error": {"code": 429, "message": "Resource exhausted", "status": "RESOURCE_EXHAUSTED"}})
        video = d["response_format"]["type"] == "video"
        if "BLOQUEADO" in txt: cont = [{"type": "text", "text": "Nao posso gerar isso."}]
        elif video: cont = [{"type": "video", "mime_type": "video/mp4", "uri": f"https://generativelanguage.googleapis.com/v1beta/files/vid{est['n']}:download?alt=media"}]
        else: cont = [{"type": "image", "mime_type": "image/png", "data": base64.b64encode(PNG).decode()}]
        self._json(200, {"id": f"int{est['n']}", "object": "interaction", "model": d["model"], "status": "completed", "created": "2026-12-23T23:00:00Z", "updated": "2026-12-23T23:01:00Z",
                         "steps": [{"type": "model_output", "content": cont}], "usage": {"total_tokens": 100}})
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
