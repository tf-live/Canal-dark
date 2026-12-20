"""curadoria do arquivo final: formato, duracoes, loudness/pico e folhas de contato tiradas do proprio MP4"""
import json, subprocess, sys, re, os
import cv2, numpy as np


def probe(arq):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,duration",
                          "-of", "json", arq], capture_output=True, text=True).stdout
    return json.loads(out)["streams"]


def loud(arq):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-map", "0:a", "-af",
                          "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)[-1])
    return i, pk


def quadro(arq, t, larg):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", arq, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True).stdout
    img = cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR)
    h = int(img.shape[0] * larg / img.shape[1])
    img = cv2.resize(img, (larg, h), interpolation=cv2.INTER_AREA)
    cv2.rectangle(img, (0, 0), (92, 24), (255, 255, 255), -1)
    cv2.putText(img, f"{int(t) // 60}:{int(t) % 60:02d}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2)
    return img


if __name__ == "__main__":
    arq, passo, prefixo = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    st = probe(arq)
    for s in st:
        print({k: v for k, v in s.items()})
    i, pk = loud(arq)
    print(f"loudness integrado: {i:.1f} LUFS | pico real: {pk:.1f} dBTP")
    dur = float([s for s in st if s["codec_type"] == "video"][0]["duration"])
    vertical = int(st[0].get("height", 0) or 0) > int(st[0].get("width", 1) or 1)
    larg, cols = (240, 8) if vertical else (384, 5)
    ts = list(np.arange(passo / 2, dur, passo))
    por_folha = cols * (3 if vertical else 6)
    for k in range(0, len(ts), por_folha):
        imgs = [quadro(arq, t, larg) for t in ts[k:k + por_folha]]
        while len(imgs) % cols:
            imgs.append(np.full_like(imgs[0], 255))
        linhas = [np.hstack(imgs[j:j + cols]) for j in range(0, len(imgs), cols)]
        out = f"{prefixo}_{k // por_folha + 1}.jpg"
        cv2.imwrite(out, np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 80])
        print(out)
