"""Rascunho do mapa de som: pega o roteiro e a narracao ja gravada e devolve o mapa com todas as falas no lugar,
cada cena com o seu tempo. O VanHalen completa com ambientes, trilha, efeitos e silencios.

python vanhalen/rascunho.py <nome-do-roteiro> som/<video>.json [--cenas 0-10] [--comeca 0.4]"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import SR, le, rms_ms  # noqa: E402


def cenas_da_parte(pasta, parte):
    """[(cena, de, ate)] dentro do arquivo da parte, cortando sempre no ponto mais quieto entre duas cenas"""
    d = json.load(open(os.path.join(pasta, parte["arquivo"].replace(".mp3", ".json")), encoding="utf-8"))
    al = d["alignment"]
    txt, t0, t1 = "".join(al["characters"]), al["character_start_times_seconds"], al["character_end_times_seconds"]
    x = le(os.path.join(pasta, parte["arquivo"]), mono=True)
    r = rms_ms(x, 25)
    fim = len(x) / SR
    lim, p = [], 0
    for b in txt.split("\n\n"):
        a, z = p, p + len(b)
        q = [k for k in range(a, min(z, len(t0))) if not txt[k].isspace()]
        lim.append((t0[q[0]], t1[q[-1]]))
        p = z + 2
    if len(lim) != len(parte["cenas"]):
        raise RuntimeError(f"{parte['arquivo']}: {len(lim)} blocos de texto para {len(parte['cenas'])} cenas")
    C = [0.]
    for (_, e), (s, _) in zip(lim, lim[1:]):
        a, z = int(max(0, e - .06) * 1000), int(min(fim, s + .06) * 1000)
        C.append((a + int(np.argmin(np.convolve(r[a:max(z, a + 40)], np.ones(21) / 21, "same")))) / 1000)
    C.append(fim)
    out = []
    for c, a, z in zip(parte["cenas"], C, C[1:]):
        k = r[int(a * 1000):int(z * 1000)]
        v = np.flatnonzero(k > np.percentile(r, 95) - 42)
        if len(v):
            a, z = max(a, a + v[0] / 1000 - .05), min(z, a + v[-1] / 1000 + .14)
        out.append((c, round(a, 3), round(z, 3)))
    return out


def rascunho(nome, raiz=".", so=None, comeca=.4, pausa=.26, secao=.9, troca=.32):
    rot = json.load(open(os.path.join(raiz, "roteiros", nome + ".json"), encoding="utf-8"))
    pasta = os.path.join(raiz, "narracoes", nome)
    inf = json.load(open(os.path.join(pasta, "info.json"), encoding="utf-8"))
    vozes, cenas, t, ant = [], [], comeca, None
    for p in inf["partes"]:
        for c, a, z in cenas_da_parte(pasta, p):
            if so and not so[0] <= c <= so[1]:
                continue
            r = rot["cenas"][c]
            quem = r.get("voz", "narrador")
            if cenas:
                t += secao if r.get("secao") else troca if quem != ant else pausa
            vozes.append(dict(quem=quem, arquivo=f"narracoes/{nome}/{p['arquivo']}", em=round(t, 3), de=a, ate=z, jeito="narracao" if quem == "narrador" else "cena"))
            cenas.append(dict(cena=c, em=round(t, 3), ate=round(t + z - a, 3), quem=quem, secao=r.get("secao"), fala=r["fala"]))
            t += z - a
            ant = quem
    return dict(video=nome, canal="dark", duracao=round(t + 1.6, 2), semente=1, vozes=vozes, ambientes=[], trilha=[], efeitos=[], silencios=[], cenas=cenas)


if __name__ == "__main__":
    A = sys.argv[1:]
    op = {A[i][2:]: A[i + 1] for i in range(len(A) - 1) if A[i].startswith("--")}
    so = tuple(int(k) for k in op["cenas"].split("-")) if "cenas" in op else None
    m = rascunho(A[0], so=so, comeca=float(op.get("comeca", .4)))
    os.makedirs(os.path.dirname(os.path.abspath(A[1])), exist_ok=True)
    json.dump(m, open(A[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(m['vozes'])} falas, {m['duracao']} s, em {A[1]}")
