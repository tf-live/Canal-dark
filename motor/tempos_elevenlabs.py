#!/usr/bin/env python3
"""Converte a narracao gerada no GitHub (partes MP3 + tempos por caractere do ElevenLabs)
em tempos por palavra para o render, e junta as partes num audio so.

uso: tempos_elevenlabs.py roteiro.json pasta_narracao saida_tempos.json saida_audio.wav
Se o ElevenLabs nao mandou os tempos (ou o texto nao bater), sincroniza pelo audio com o alinhar.py."""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alinhar

TAG = re.compile(r"\[[^\]]*\]")


def duracao(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def palavras_com_tempo(alinh):
    chars = alinh["characters"]
    ini, fim = alinh["character_start_times_seconds"], alinh["character_end_times_seconds"]
    s = "".join(chars)
    limpo = TAG.sub(lambda m: " " * len(m.group(0)), s)  # tira [tags] mantendo as posicoes
    return [(m.group(0), ini[m.start()], fim[m.end() - 1]) for m in re.finditer(r"\S+", limpo)]


def main():
    rot_p, pasta, saida_t, saida_a = sys.argv[1:5]
    roteiro = json.load(open(rot_p, encoding="utf-8"))
    info = json.load(open(os.path.join(pasta, "info.json"), encoding="utf-8"))
    partes = info["partes"]
    lista = os.path.splitext(os.path.abspath(saida_a))[0] + "_partes.txt"
    with open(lista, "w") as f:
        for p in partes:
            f.write(f"file '{os.path.abspath(os.path.join(pasta, p['arquivo']))}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                    "-ar", "44100", "-ac", "1", saida_a], check=True)

    palavras, deslocamento, ok = [], 0.0, True
    for p in partes:
        meta = json.load(open(os.path.join(pasta, p["arquivo"][:-4] + ".json"), encoding="utf-8"))
        alinh = meta.get("alignment")
        if not alinh or not alinh.get("characters"):
            ok = False
            break
        do_audio = palavras_com_tempo(alinh)
        esperadas = [(w, ci) for ci in meta["cenas"] for w in TAG.sub(" ", roteiro["cenas"][ci]["fala"]).split()]
        if len(do_audio) != len(esperadas):
            print(f"aviso: {len(do_audio)} palavras no audio x {len(esperadas)} no roteiro; sincronizando pelo audio")
            ok = False
            break
        for (_, a, b), (w, ci) in zip(do_audio, esperadas):
            palavras.append({"w": w, "cena": ci, "ini": round(deslocamento + a, 3), "fim": round(deslocamento + b, 3)})
        deslocamento += duracao(os.path.join(pasta, p["arquivo"]))

    if not ok:
        segs, _ = alinhar.trechos_de_fala(saida_a)
        palavras = alinhar.alinhar(alinhar.tokens_do_roteiro(roteiro), segs)
    total = duracao(saida_a)
    json.dump({"duracao_audio": round(total, 3), "palavras": palavras},
              open(saida_t, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(palavras)} palavras, audio {total:.1f}s, tempos: {'ElevenLabs' if ok else 'pelo audio'}")


if __name__ == "__main__":
    main()
