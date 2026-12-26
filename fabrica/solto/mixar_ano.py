#!/usr/bin/env python3
"""Mixagem final do video de Ano-Novo: voz (comprimida) + musica (pseudo-estereo) + efeitos, levada a -14 LUFS com limitador.
uso: mixar_ano.py video_mudo.mp4 voz.wav musica.wav sfx.wav saida.mp4"""
import re
import subprocess
import sys

ALVO = -14.0
GANHO_MUSICA_DB = 1.5
GANHO_SFX = 0.6


def lufs(arq):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af", "ebur128=framelog=quiet:peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    tp = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)
    return i, (float(tp[-1]) if tp and tp[-1] != "-inf" else None)


def dur(arq, tipo="v"):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", tipo, "-show_entries", "stream=duration", "-of", "csv=p=0", arq],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def main():
    video, voz, mus, sfx, saida = sys.argv[1:6]
    dv = dur(video)
    pre = saida[:-4] + "_premix.wav"
    filtro = ("[0:a]aresample=48000,highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=6:release=140:makeup=2,"
              "pan=stereo|c0=c0|c1=c0[v];"
              f"[1:a]aresample=48000,volume={GANHO_MUSICA_DB}dB,pan=stereo|c0=c0|c1=c0,adelay=delays=0|14,"
              "highpass=f=30[m];"
              f"[2:a]aresample=48000,volume={GANHO_SFX},pan=stereo|c0=c0|c1=c0[e];"
              "[v][m][e]amix=inputs=3:normalize=0:duration=longest[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voz, "-i", mus, "-i", sfx, "-filter_complex", filtro, "-map", "[a]",
                    "-t", f"{dv:.3f}", "-c:a", "pcm_f32le", pre], check=True)
    i0, _ = lufs(pre)
    g = ALVO - i0
    print(f"premix {i0:.1f} LUFS -> ganho {g:+.1f} dB")
    tmp = saida[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", pre, "-filter_complex",
                    f"[1:a]volume={g:.2f}dB,alimiter=limit=0.891:level=0:attack=5:release=60:latency=1,apad[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-t", f"{dv:.3f}", "-movflags", "+faststart", tmp], check=True)
    da = dur(tmp, "a")
    if da < dv - 0.1:
        sys.exit(f"ERRO: audio {da:.2f}s mais curto que o video {dv:.2f}s")
    import os
    os.replace(tmp, saida)
    os.remove(pre)
    i1, tp1 = lufs(saida)
    print(f"final: {i1:.1f} LUFS, pico {tp1} dBFS, video {dv:.2f}s, audio {da:.2f}s")


if __name__ == "__main__":
    main()
