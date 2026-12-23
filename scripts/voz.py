#!/usr/bin/env python3
"""Voz fixa: troca a voz de cada clipe pela voz oficial do personagem (ElevenLabs, voz para voz).

Mantém a interpretação e o tempo da boca; muda só o timbre. Usa o segredo ELEVENLABS_API_KEY,
o mesmo da narração do canal dark. O áudio sai em saida/<pedido>/vozes/<clipe>.mp3.
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

RAIZ = Path(os.environ.get("ZE_RAIZ", Path(__file__).resolve().parent.parent))
API = os.environ.get("ZE_ELEVEN_TESTE", "https://api.elevenlabs.io")


def multipart(campos, nome_arquivo, conteudo):
    b = uuid.uuid4().hex
    partes = []
    for k, v in campos.items():
        partes.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    partes.append(f'--{b}\r\nContent-Disposition: form-data; name="audio"; filename="{nome_arquivo}"\r\n'
                  f"Content-Type: audio/mpeg\r\n\r\n".encode() + conteudo + b"\r\n")
    partes.append(f"--{b}--\r\n".encode())
    return b"".join(partes), f"multipart/form-data; boundary={b}"


def trocar(mp3, voz_id, chave, cfg):
    corpo, tipo = multipart({
        "model_id": cfg["modelo_voz"],
        "remove_background_noise": "true",
        "voice_settings": json.dumps({"stability": cfg["estabilidade"], "similarity_boost": cfg["similaridade"]}),
    }, "fala.mp3", mp3)
    r = urllib.request.Request(f"{API}/v1/speech-to-speech/{voz_id}?output_format=mp3_44100_128", data=corpo,
                               method="POST", headers={"xi-api-key": chave, "Content-Type": tipo, "Accept": "audio/mpeg"})
    with urllib.request.urlopen(r, timeout=300) as resp:
        return resp.read()


def main():
    pedido = json.loads((RAIZ / "pedidos" / "atual.json").read_text("utf-8"))
    cfg = json.loads((RAIZ / "config.json").read_text("utf-8"))
    vozes = [c for c in pedido.get("clipes", []) if c.get("personagem")]
    if not vozes:
        print("Nenhum clipe pede troca de voz.")
        return 0
    chave = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not chave:
        print("Sem ELEVENLABS_API_KEY: os clipes ficam com a voz original.")
        return 0
    base = RAIZ / "saida" / pedido["pedido"]
    erros = 0
    for c in vozes:
        clipe = base / "clipes" / f"{c['id']}.mp4"
        if not clipe.is_file():
            continue
        voz_id = cfg["vozes"].get(c["personagem"])
        if not voz_id:
            print(f"  {c['id']}: personagem sem voz cadastrada ({c['personagem']})")
            erros += 1
            continue
        saida = base / "vozes" / f"{c['id']}.mp3"
        marca = hashlib.sha256(clipe.read_bytes() + voz_id.encode() + cfg["modelo_voz"].encode()).hexdigest()
        ficha = saida.with_suffix(".marca")
        if saida.is_file() and ficha.is_file() and ficha.read_text() == marca:
            print(f"  {c['id']}: voz já pronta")
            continue
        bruto = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(clipe), "-vn", "-ac", "1",
                                "-ar", "44100", "-b:a", "192k", "-f", "mp3", "-"], capture_output=True)
        if bruto.returncode or not bruto.stdout:
            print(f"  {c['id']}: clipe sem áudio aproveitável")
            erros += 1
            continue
        try:
            novo = trocar(bruto.stdout, voz_id, chave, cfg)
        except urllib.error.HTTPError as e:
            print(f"  {c['id']}: ElevenLabs respondeu {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
            erros += 1
            continue
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_bytes(novo)
        ficha.write_text(marca)
        print(f"  {c['id']}: voz de {c['personagem']} pronta")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
