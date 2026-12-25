"""Poe um som novo no acervo: corta o silencio, acha o instante da batida, iguala o volume e anota no catalogo.

python vanhalen/novo_som.py efeito  <nome> arquivo1.wav [arquivo2.wav ...] [--tipo batida|passa|sobe|cama] [--nivel -13] [--fonte "de onde veio"]
python vanhalen/novo_som.py ambiente <nome> arquivo.wav [--fonte "de onde veio"]
python vanhalen/novo_som.py guardar                      envia o acervo para o ramo acervo-som

Varios arquivos do mesmo efeito viram variacoes. Um ambiente novo ainda precisa entrar em LUGARES, no ambiente.py."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import ACERVO, SR, _k_blocos, _L, filtra, le  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def envelope(x):
    k = len(x) // 48
    return np.abs(x[: k * 48]).max(1).reshape(k, 48).max(1)


def apara(x, piso=-50.):
    e = envelope(x)
    a = max(0, int(np.flatnonzero(e > e.max() * .012)[0]) * 48 - 96)
    z = min(len(x), int(np.flatnonzero(e > e.max() * 10 ** (piso / 20))[-1] + 20) * 48)
    y = x[a:z].copy()
    f = min(len(y) // 3, int(.06 * SR))
    y[-f:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, f)))[:, None].astype(np.float32)
    y[:48] *= np.linspace(0, 1, 48, dtype=np.float32)[:, None]
    return y


def grava(rel, x):
    arq = os.path.join(ACERVO, rel)
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    with sf.SoundFile(arq, "w", SR, 2, format="OGG", subtype="VORBIS", compression_level=.4) as o:
        for i in range(0, len(x), SR):
            o.write(x[i:i + SR])


def nivela(x, alvo, jan=.05):
    f = np.sort(_L(_k_blocos(np.pad(x, ((0, SR // 10), (0, 0))), jan)))
    x = x * 10 ** ((alvo - f[-min(4, len(f)):].mean()) / 20)
    p = np.abs(x).max()
    return (x * (.97 / p) if p > .97 else x).astype(np.float32)


def main():
    A = sys.argv[1:]
    op = {A[i][2:]: A[i + 1] for i in range(len(A) - 1) if A[i].startswith("--")}
    pos = [a for i, a in enumerate(A) if not a.startswith("--") and not (i and A[i - 1].startswith("--"))]
    cat = os.path.join(ACERVO, "catalogo.json")
    c = json.load(open(cat, encoding="utf-8"))
    if pos[0] == "guardar":
        T = tempfile.mkdtemp()
        shutil.copytree(ACERVO, T + "/a")
        url = subprocess.run(["git", "-C", RAIZ, "remote", "get-url", "origin"], capture_output=True, text=True, check=True).stdout.strip()
        for cmd in (["init", "-q", "-b", "acervo-som"], ["add", "-A"], ["-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m", "Acervo de som da mesa do VanHalen"], ["push", "-q", "--force", url, "acervo-som"]):
            subprocess.run(["git", "-C", T + "/a", *cmd], check=True)
        print("acervo guardado no ramo acervo-som")
        return
    nome, arqs, fonte = pos[1], pos[2:], op.get("fonte", "FALTA DIZER")
    if nome in c["proibidos"]:
        raise SystemExit(f"'{nome}' e proibido: {c['proibidos'][nome]}")
    if pos[0] == "ambiente":
        x = le(arqs[0])
        x = filtra(x - x.mean(0), ("hp", 28, .7))
        grava(f"ambientes/{nome}.ogg", nivela(x, -21, .1))
        c["ambientes"][nome] = dict(f=f"ambientes/{nome}.ogg", dur=round(len(x) / SR, 2), fonte=fonte)
    else:
        L = []
        for i, a in enumerate(arqs, 1):
            x = nivela(apara(le(a))[: 6 * SR], -20)
            e = envelope(x)
            k = len(x) // 48
            p = np.convolve((x[: k * 48] ** 2).mean(1).reshape(k, 48).mean(1), np.hanning(23)[1:-1], "same")
            L.append(dict(f=f"efeitos/{nome}-{i}.ogg", dur=round(len(x) / SR, 3), bate=round(int(np.flatnonzero(e > e.max() * .35)[0]) / 1000, 3), pico=round(int(p.argmax()) / 1000, 3)))
            grava(L[-1]["f"], x)
        c["efeitos"][nome] = dict(tipo=op.get("tipo", "batida"), nivel=float(op.get("nivel", -13)), familia=nome.split("-")[0], fonte=fonte, arquivos=L)
    json.dump(c, open(cat, "w", encoding="utf-8"), ensure_ascii=False)
    print("no catalogo:", nome, c["efeitos" if pos[0] == "efeito" else "ambientes"][nome])


if __name__ == "__main__":
    main()
