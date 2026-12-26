#!/usr/bin/env python3
"""Refaz voz.wav do documentario sem mudar nenhum tempo do tempos.json (o video ja renderizado continua sincronizado),
mas escolhendo melhor onde cortar cada bloco: o corte vai para o ponto mais silencioso perto do comeco e do fim
da fala, para nunca cortar a primeira consoante nem o fim da ultima palavra.
uso: refazer_voz_natal.py roteiro.json pasta_narracao tempos.json voz_saida.wav"""
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar_audio_natal as MA

SR = MA.SR
HOP = int(0.005 * SR)
JAN = int(0.02 * SR)


def envelope_db(x):
    n = max(1, (len(x) - JAN) // HOP)
    idx = np.arange(n) * HOP
    sq = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    e = (sq[idx + JAN] - sq[idx]) / JAN
    return 10 * np.log10(e + 1e-12)


def ponto_quieto(env, a, b, limiar=-46.0, preferir="perto_a", firme=0.12):
    """instante (s) dentro de [a,b] a partir do qual fica silencio de verdade por 'firme' segundos
    (perto_a: o primeiro depois do fim da fala; perto_b: o ultimo antes do comeco); senao o ponto mais baixo"""
    ia, ib = max(0, int(a * SR / HOP)), min(len(env) - 1, int(b * SR / HOP))
    if ib <= ia:
        return a
    trecho = env[ia:ib]
    q = (trecho < limiar).astype(np.int32)
    nf = max(1, int(firme * SR / HOP))
    if len(q) >= nf:
        soma = np.convolve(q, np.ones(nf, np.int32), "valid")          # janelas inteiras em silencio
        ok = np.where(soma == nf)[0]
        if len(ok):
            k = ok[0] if preferir == "perto_a" else ok[-1] + nf - 1
            return (ia + k) * HOP / SR + JAN / 2 / SR
    suave = np.convolve(trecho, np.ones(5) / 5, "same")
    k = int(np.argmin(suave))
    return (ia + k) * HOP / SR + JAN / 2 / SR


def main():
    rot_p, pasta, tempos_p, saida = sys.argv[1:5]
    rot = json.load(open(rot_p, encoding="utf-8"))
    cenas = rot["cenas"]
    tp = json.load(open(tempos_p, encoding="utf-8"))
    glob_t0 = {b["i"]: b["t0"] for b in tp["blocos"]}
    ganhos = tp.get("ganhos", {})
    info = json.load(open(os.path.join(pasta, "info.json"), encoding="utf-8"))
    total = np.zeros(int(tp["dur"] * SR) + SR, np.float32)
    segs = []
    for parte in info["partes"]:
        base = os.path.join(pasta, parte["arquivo"][:-4])
        tj = json.load(open(base + ".json", encoding="utf-8"))
        al = tj["alignment"]
        texto = tj["texto"]
        chars = al.get("characters", [])
        if "".join(chars) != texto:                 # a API pode devolver os caracteres um pouco diferentes (marcacoes)
            import difflib
            sm = difflib.SequenceMatcher(None, texto, "".join(chars), autojunk=False)
            mapa = {}
            for a_, b_, n_ in sm.get_matching_blocks():
                for k_ in range(n_):
                    mapa[a_ + k_] = b_ + k_
            idx = [mapa.get(k_) for k_ in range(len(texto))]
        else:
            idx = list(range(len(texto)))
        x = MA.decodificar(base + ".mp3")
        env = envelope_db(x)
        dur = len(x) / SR
        pos = 0
        bl = []
        for i in tj["cenas"]:
            tv = cenas[i].get("fala_voz") or cenas[i]["fala"]
            a0 = texto.index(tv, pos)
            pos = a0 + len(tv)
            ws = MA.palavras_com_offset(tv)
            ks0 = [idx[a0 + k] for k in range(ws[0][1], ws[0][2]) if idx[a0 + k] is not None]
            ks1 = [idx[a0 + k] for k in range(ws[-1][1], ws[-1][2]) if idx[a0 + k] is not None]
            bl.append((i, al["character_start_times_seconds"][ks0[0]], al["character_end_times_seconds"][ks1[-1]]))
        for j, (i, t0, t1) in enumerate(bl):
            ant_fim = bl[j - 1][2] if j > 0 else 0.0
            prox_ini = bl[j + 1][1] if j + 1 < len(bl) else dur
            # comeco: procura para tras um trecho silencioso (antes da primeira consoante)
            lim_a = max(ant_fim + 0.02, t0 - 0.35, 0.0)
            ini = ponto_quieto(env, lim_a, t0, preferir="perto_b") if t0 - lim_a > 0.01 else lim_a
            ini = max(lim_a, ini - 0.02)
            # fim: procura para frente o ponto onde a ultima palavra realmente terminou
            lim_b = min(prox_ini - 0.02, t1 + 0.7, dur)
            fim = ponto_quieto(env, t1, lim_b, preferir="perto_a") if lim_b - t1 > 0.01 else lim_b
            fim = min(lim_b, fim + 0.06)
            seg = x[int(ini * SR):int(fim * SR)].copy()
            n = min(len(seg) // 4, int(0.008 * SR))
            if n > 1:
                seg[:n] *= np.linspace(0, 1, n)
                seg[-n:] *= np.linspace(1, 0, n)
            segs.append({"i": i, "x": seg, "inicio_global": glob_t0[i] - (t0 - ini), "voz": parte["voz"],
                         "corte_ini": round(t0 - ini, 3), "corte_fim": round(fim - t1, 3)})
    segs.sort(key=lambda s: s["i"])
    # efeitos do anjo (os mesmos da montagem original)
    for s in segs:
        if s["voz"] == "anjo":
            i = s["i"]
            if i == 93:
                filtro = ("chorus=0.6:0.9:55|70|42:0.45|0.38|0.34:0.22|0.33|0.27:2|2.6|1.7,"
                          "aecho=0.8:0.8:90|170|260:0.32|0.22|0.14,highpass=f=90")
            elif i in (42, 135):
                filtro = "aecho=0.8:0.82:120|240|360:0.3|0.2|0.12,highpass=f=100"
            else:
                filtro = "aecho=0.8:0.85:70|140:0.22|0.12,highpass=f=80"
            y = MA.filtrar(np.concatenate([s["x"], np.zeros(int(0.6 * SR), np.float32)]), filtro)
            vivos = np.where(np.abs(y) > 0.004)[0]
            s["x"] = y[:min(len(y), vivos[-1] + int(0.08 * SR))] if len(vivos) else y
    # nao deixa um bloco invadir o comeco do proximo (corta no meio da sobra, onde e silencio)
    for a, b in zip(segs, segs[1:]):
        fim_a = a["inicio_global"] + len(a["x"]) / SR
        if fim_a > b["inicio_global"] and a["voz"] != "anjo":
            novo = max(0.0, b["inicio_global"] - a["inicio_global"])
            a["x"] = a["x"][:int(novo * SR)]
            n = min(len(a["x"]) // 4, int(0.008 * SR))
            if n > 1:
                a["x"][-n:] *= np.linspace(1, 0, n)
            a["aparado"] = True
    for s in segs:
        g = 10 ** (ganhos.get(s["voz"], 0.0) / 20)
        i0 = int(round(s["inicio_global"] * SR))
        if i0 < 0:
            s["x"] = s["x"][-i0:]
            i0 = 0
        j = min(len(total), i0 + len(s["x"]))
        total[i0:j] += g * s["x"][:j - i0]
    total = total[:int(tp["dur"] * SR)]
    pico = float(np.max(np.abs(total)))
    if pico > 0.98:
        total *= 0.98 / pico
    sf.write(saida, total, SR, subtype="PCM_16")
    ap = [s["i"] for s in segs if s.get("aparado")]
    print(f"ok: {len(segs)} blocos; aparados contra o vizinho: {ap}")
    print("maiores folgas no fim:", sorted(((s["corte_fim"], s["i"]) for s in segs), reverse=True)[:6])


if __name__ == "__main__":
    main()
