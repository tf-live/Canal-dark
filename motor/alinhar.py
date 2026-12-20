#!/usr/bin/env python3
"""Sincroniza o roteiro com a narracao (qualquer voz: ElevenLabs, gravada ou guia).

Acha os trechos de fala pelo silencio e distribui as palavras do roteiro neles
(programacao dinamica, preferindo quebrar em pontuacao). Sai um JSON com o
inicio/fim de cada palavra e a cena a que ela pertence.

uso: alinhar.py roteiro.json narracao.wav saida_tempos.json
"""
import json
import re
import subprocess
import sys
import unicodedata

PUNCT_END = re.compile(r"(\.\.\.|[.,!?;:…])$")


def tokens_do_roteiro(roteiro):
    toks = []
    for ci, cena in enumerate(roteiro["cenas"]):
        texto = re.sub(r"\[[^\]]*\]", " ", cena["fala"])  # tira tags tipo [laughs]
        for w in texto.split():
            toks.append({"w": w, "cena": ci})
    return toks


def silabas(w):
    s = unicodedata.normalize("NFD", w.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]", "", s)
    if s.isdigit():
        return 2 * len(s)
    return max(1, len(re.findall(r"[aeiouy]+", s)))


def duracao(wav):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", wav], capture_output=True, text=True)
    return float(r.stdout.strip())


def trechos_de_fala(wav, ruido_db=-40, min_sil=0.14):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af",
                        f"silencedetect=noise={ruido_db}dB:d={min_sil}", "-f", "null", "-"],
                       capture_output=True, text=True)
    ini_sil = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    fim_sil = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    total = duracao(wav)
    fim_sil += [total] * (len(ini_sil) - len(fim_sil))
    segs, cur = [], 0.0
    for s, e in zip(ini_sil, fim_sil):
        s = max(0.0, s)
        if s - cur > 0.06:
            segs.append([cur, s])
        cur = e
    if total - cur > 0.06:
        segs.append([cur, total])
    return segs, total


def alinhar(toks, segs):
    pesos = [silabas(t["w"]) + 0.6 for t in toks]
    # custo de quebrar o trecho depois de cada palavra: ponto final ~0, virgula baixo, sem pontuacao alto
    # pausa longa quase sempre e fim de frase; pausa curta pode ser virgula
    def custo_quebra(w, pausa):
        if re.search(r"(\.\.\.|[.!?…])$", w):
            return 0.0
        if re.search(r"[,;:]$", w):
            return 0.06 + (0.3 if pausa > 0.28 else 0.0)
        return 0.45 + (0.3 if pausa > 0.28 else 0.0)
    pausas = [segs[j + 1][0] - segs[j][1] for j in range(len(segs) - 1)] + [0.0]
    n, m = len(toks), len(segs)
    D = [e - s for s, e in segs]
    k = sum(D) / sum(pesos)
    P = [0.0]
    for p in pesos:
        P.append(P[-1] + p)
    INF = float("inf")
    MAXT = 45
    dp = [[INF] * (n + 1) for _ in range(m + 1)]
    bp = [[0] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = 0.0
    for j in range(1, m + 1):
        dj = D[j - 1]
        prev = dp[j - 1]
        for i in range(0, n + 1):
            best, arg = INF, 0
            for i0 in range(max(0, i - MAXT), i + 1):
                c0 = prev[i0]
                if c0 == INF:
                    continue
                if i0 == i:  # trecho sem palavra (risada, respiracao)
                    c = c0 + dj * dj + 0.35
                else:
                    est = k * (P[i] - P[i0])
                    c = c0 + (est - dj) ** 2
                    if i < n:
                        c += custo_quebra(toks[i - 1]["w"], pausas[j - 1])
                if c < best:
                    best, arg = c, i0
            dp[j][i], bp[j][i] = best, arg
    # reconstroi
    cortes, i = [], n
    for j in range(m, 0, -1):
        i0 = bp[j][i]
        cortes.append((i0, i, j - 1))
        i = i0
    cortes.reverse()
    out = [dict(t) for t in toks]
    for i0, i1, j in cortes:
        if i1 <= i0:
            continue
        s, e = segs[j]
        tot = P[i1] - P[i0]
        acc = s
        for t in range(i0, i1):
            d = (e - s) * pesos[t] / tot
            out[t]["ini"], out[t]["fim"] = round(acc, 3), round(acc + d, 3)
            acc += d
    return out


def main():
    rot_path, wav, saida = sys.argv[1:4]
    roteiro = json.load(open(rot_path, encoding="utf-8"))
    toks = tokens_do_roteiro(roteiro)
    segs, total = trechos_de_fala(wav)
    palavras = alinhar(toks, segs)
    json.dump({"duracao_audio": round(total, 3), "trechos": len(segs), "palavras": palavras},
              open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(palavras)} palavras em {len(segs)} trechos de fala, audio {total:.1f}s")


if __name__ == "__main__":
    main()
