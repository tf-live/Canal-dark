#!/usr/bin/env python3
"""Tempo de cada palavra falada, para a legenda do canal (palavra ativa na caixa vermelha)."""
import json
import os
import subprocess
from pathlib import Path

import numpy as np

RAIZ = Path(os.environ.get("ZE_RAIZ", Path(__file__).resolve().parent.parent))


def carregar(p):
    bruto = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "1",
                            "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.float32)


def main():
    pedido = json.loads((RAIZ / "pedidos" / "atual.json").read_text("utf-8"))
    base = RAIZ / "saida" / pedido["pedido"]
    pend = []
    for c in pedido.get("clipes", []):
        voz, clipe = base / "vozes" / f"{c['id']}.mp3", base / "clipes" / f"{c['id']}.mp4"
        fonte = voz if voz.is_file() else clipe
        saida = base / "palavras" / f"{c['id']}.json"
        if fonte.is_file() and not (saida.is_file() and saida.stat().st_mtime >= fonte.stat().st_mtime):
            pend.append((fonte, saida, c.get("fala", "")))
    for b in pedido.get("buscar", []):
        if b.get("transcrever") and b["arquivo"].endswith((".mp4", ".mp3")):
            fonte = base / ("clipes" if b["arquivo"].endswith(".mp4") else "sons") / b["arquivo"]
            saida = base / "palavras" / f"{fonte.stem}.json"
            if fonte.is_file() and not (saida.is_file() and saida.stat().st_mtime >= fonte.stat().st_mtime):
                pend.append((fonte, saida, b.get("fala", "")))
    if not pend:
        print("Nada para transcrever.")
        return
    from faster_whisper import WhisperModel
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    for fonte, saida, fala in pend:
        segs, _ = modelo.transcribe(carregar(fonte), language="pt", beam_size=5, word_timestamps=True)
        palavras = [{"w": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2), "p": round(w.probability, 2)}
                    for s in segs for w in (s.words or [])]
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_text(json.dumps({"roteiro": fala, "ouvido": " ".join(x["w"] for x in palavras), "palavras": palavras},
                                    ensure_ascii=False, indent=1), "utf-8")
        print(f"  {saida.stem}: {len(palavras)} palavras")


if __name__ == "__main__":
    main()
