#!/usr/bin/env python3
"""Curadoria do MP4 final do documentario: duracoes, quadros pretos, folhas de contato e o fim do audio.
uso: curadoria_natal.py video.mp4 pasta_saida [intervalo_s]"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np


def main():
    video, pasta = sys.argv[1:3]
    passo = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
    os.makedirs(pasta, exist_ok=True)
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video],
                                   capture_output=True, text=True).stdout)
    dur = float(pr["format"]["duration"])
    for s in pr["streams"]:
        if s["codec_type"] == "video":
            print(f"video: {s['width']}x{s['height']} {s['r_frame_rate']} {s.get('pix_fmt')} dur={float(s.get('duration', 0)):.2f}s")
        else:
            print(f"audio: {s['codec_name']} {s.get('sample_rate')}Hz {s.get('channels')}ch dur={float(s.get('duration', 0)):.2f}s")
    print(f"arquivo: {dur / 60:.2f} min, {os.path.getsize(video) / 1e6:.0f} MB")
    # quadros pretos (fora o fade do comeco e do fim)
    err = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", video, "-vf", "blackdetect=d=0.3:pix_th=0.06", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    pretos = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    pretos = [(float(a), float(b)) for a, b in pretos if float(a) > 1.0 and float(b) < dur - 2.0]
    print("trechos pretos no meio:", pretos if pretos else "nenhum")
    # folhas de contato
    tempos = list(np.arange(passo / 2, dur, passo))
    imgs = []
    cap = cv2.VideoCapture(video)
    for t in tempos:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, im = cap.read()
        if not ok:
            im = np.zeros((1080, 1920, 3), np.uint8)
        im = cv2.resize(im, (640, 360), interpolation=cv2.INTER_AREA)
        m, s = divmod(int(t), 60)
        cv2.putText(im, f"{m:02d}:{s:02d}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
        imgs.append(im)
    for pg in range(0, len(imgs), 24):
        lote = imgs[pg:pg + 24]
        while len(lote) % 3:
            lote.append(np.full_like(lote[0], 255))
        folha = np.vstack([np.hstack(lote[r:r + 3]) for r in range(0, len(lote), 3)])
        cv2.imwrite(os.path.join(pasta, f"final_{pg // 24:02d}.jpg"), folha, [cv2.IMWRITE_JPEG_QUALITY, 80])
    # fim do audio: volume dos ultimos segundos
    err = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-sseof", "-8", "-i", video, "-vn", "-af",
                          "astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    niveis = [float(x) for x in re.findall(r"RMS_level=(-?[\d.]+|-inf)", err.replace("-inf", "-120"))]
    if niveis:
        n = len(niveis)
        print("RMS nos ultimos 8 s (por segundo):", [round(float(np.mean(niveis[int(k * n / 8):int((k + 1) * n / 8)])), 1) for k in range(8)])
    err = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128=framelog=quiet:peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    print("loudness:", " ".join(re.findall(r"^\s+(I:.*|Peak:.*)$", err, re.M)))


if __name__ == "__main__":
    main()
