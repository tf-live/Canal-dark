"""Curadoria da fala: transcreve cada narracao nova (faster-whisper) pra comparar com o roteiro."""
import glob
import json
import os
import subprocess

import numpy as np


def carregar(caminho):
    """Decodifica com o ffmpeg (16 kHz mono) pra nao depender do PyAV."""
    import imageio_ffmpeg
    bruto = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-i", caminho, "-f", "f32le", "-ac", "1",
                            "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.float32)


pendentes = [p for p in sorted(glob.glob("narracoes/*/parte_*.mp3")) if not os.path.exists(p[:-4] + ".transcricao.json")]
if not pendentes:
    print("nada pra transcrever")
else:
    from faster_whisper import WhisperModel
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    for p in pendentes:
        segs, _ = modelo.transcribe(carregar(p), language="pt", beam_size=1, word_timestamps=True)
        out = []
        for s in segs:
            out.append({"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(),
                        "palavras": [{"w": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2),
                                      "p": round(w.probability, 2)} for w in (s.words or [])]})
        json.dump({"texto": " ".join(x["texto"] for x in out), "segmentos": out},
                  open(p[:-4] + ".transcricao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"transcrito: {p}")
