#!/usr/bin/env python3
"""Trilha sonora ORIGINAL do video de Ano-Novo (estilo abertura de anime), sintetizada aqui mesmo, sem direitos de terceiros.
Gera musica.wav (ja abaixando quando alguem fala) e sfx.wav (efeitos colados nos acontecimentos de cada plano).
uso: trilha_ano.py roteiro.json tempos.json voz.wav pasta_saida"""
import json
import os
import subprocess
import sys
import unicodedata

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trilha_natal import SR, Trilha, acorde, caixinha, coro, dedilhado, hz, pad, sino, tambor  # noqa: E402

RNG = np.random.default_rng(2027)


# ====================================================================== instrumentos novos
def _lp(x, fc, ordem=2):
    b, a = butter(ordem, min(0.99, fc / (SR / 2)), "low")
    return lfilter(b, a, x)


def _hp(x, fc, ordem=2):
    b, a = butter(ordem, min(0.99, fc / (SR / 2)), "high")
    return lfilter(b, a, x)


def _bp(x, f1, f2):
    b, a = butter(2, [f1 / (SR / 2), min(0.99, f2 / (SR / 2))], "band")
    return lfilter(b, a, x)


def kick(vol=0.5):
    n = int(0.38 * SR)
    t = np.arange(n) / SR
    f = 48 + 120 * np.exp(-t * 32)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5)
    x += 0.25 * _hp(RNG.standard_normal(n), 2000) * np.exp(-t * 260)
    return (vol * x).astype(np.float32)


def snare(vol=0.3):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    r = _bp(RNG.standard_normal(n), 900, 9000)
    corpo = np.sin(2 * np.pi * np.cumsum(190 + 60 * np.exp(-t * 40)) / SR) * np.exp(-t * 28)
    return (vol * (0.9 * r * np.exp(-t * 17) + 0.55 * corpo)).astype(np.float32)


def clap(vol=0.22):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    r = _bp(RNG.standard_normal(n), 1000, 3500)
    env = np.zeros(n)
    for d in (0.0, 0.011, 0.022):
        i = int(d * SR)
        env[i:] += np.exp(-(t[i:] - d) * (90 if d < 0.02 else 14))
    return (vol * r * env * 0.6).astype(np.float32)


def hat(vol=0.06, aberto=False):
    n = int((0.32 if aberto else 0.07) * SR)
    t = np.arange(n) / SR
    r = _hp(RNG.standard_normal(n), 7500)
    return (vol * r * np.exp(-t * (9 if aberto else 75))).astype(np.float32)


def crash(vol=0.18, dur=2.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = _hp(RNG.standard_normal(n), 4000)
    return (vol * r * np.exp(-t * 1.8)).astype(np.float32)


def baixo(f, dur, vol=0.16):
    n = int((dur + 0.06) * SR)
    t = np.arange(n) / SR
    x = sum((1.0 / h) * np.sin(2 * np.pi * f * h * t + h * 0.7) for h in range(1, 8))
    env = np.minimum(1, t / 0.004) * np.exp(-t * 2.2)
    i = int(dur * SR)
    env[i:] *= np.exp(-(t[i:] - t[i]) * 70)
    return (vol * _lp(x * env, 900)).astype(np.float32)


def pluck(f, dur=0.5, vol=0.09):
    """corda curta e brilhante (pizzicato/synth pluck)"""
    n = int(max(0.25, dur) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for h in range(1, 9):
        if f * h > 9000:
            break
        x += (1 / h ** 0.9) * np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (6 + h * 3.0))
    x[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return (vol * x).astype(np.float32)


def lead(f, dur, vol=0.08):
    """lead de abertura de anime: quadrada suave com vibrato que entra devagar"""
    n = int((dur + 0.18) * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.0045 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - 0.12) / 0.25, 0, 1)
    fase = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.sin(fase) + 0.30 * np.sin(3 * fase) + 0.16 * np.sin(5 * fase) + 0.10 * np.sin(7 * fase) + 0.35 * np.sin(2 * fase)
    env = np.minimum(1, t / 0.012) * (0.75 + 0.25 * np.exp(-t * 8))
    i = int(dur * SR)
    env[i:] *= np.exp(-(t[i:] - t[i]) * 28)
    return (vol * _lp(x * env, 5200)).astype(np.float32)


def stab(midis, vol=0.12, dur=0.45):
    """acorde 'orquestral' curto e forte"""
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for m in midis:
        f = hz(m)
        for det in (-0.15, 0.0, 0.15):
            fase = 2 * np.pi * f * (1 + det / 100) * t
            x += sum((1.0 / h) * np.sin(h * fase) for h in range(1, 7))
    env = np.minimum(1, t / 0.006) * np.exp(-t * 4.5)
    return (vol * _lp(x * env, 4500) / (len(midis) * 3)).astype(np.float32)


def riser(dur, vol=0.16):
    n = int(dur * SR)
    r = RNG.standard_normal(n)
    out = np.zeros(n)
    passos = 40
    for k in range(passos):
        a, b = k * n // passos, (k + 1) * n // passos
        fc = 400 + 9000 * (k / passos) ** 2
        out[a:b] = _lp(r[a:b], fc, 1)
    t = np.arange(n) / SR
    tom = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / dur) ** 2) / SR) * 0.25
    env = (t / dur) ** 2
    return (vol * (out + tom) * env).astype(np.float32)


def impacto(vol=0.5, grave=1.0):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(40 * grave + 90 * np.exp(-t * 18)) / SR) * np.exp(-t * 3.2)
    r = _lp(RNG.standard_normal(n), 2500) * np.exp(-t * 6)
    return (vol * (boom + 0.35 * r)).astype(np.float32)


def brilho_sfx(vol=0.06):
    out = np.zeros(int(1.6 * SR), np.float32)
    for k, m in enumerate((88, 93, 97, 100)):
        s = sino(hz(m), 1.4, vol)
        i = int(k * 0.055 * SR)
        out[i:i + len(s)] += s[:len(out) - i]
    return out


def whoosh(dur=0.42, vol=0.35, sem=0):
    n = int(dur * SR)
    r = np.random.default_rng(100 + sem).standard_normal(n)
    out = np.zeros(n)
    passos = 24
    for k in range(passos):
        a, b = k * n // passos, (k + 1) * n // passos
        u = (k + 0.5) / passos
        out[a:b] = _bp(r[a:b], 250 + 300 * u, 1200 + 5000 * np.sin(np.pi * u) ** 2)
    u = np.arange(n) / n
    return (vol * out * np.sin(np.pi * u) ** 1.6 / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)


def pop(tom=1.0, vol=0.22):
    n = int(0.13 * SR)
    t = np.arange(n) / SR
    f = 950 * tom * np.exp(-t * 20) + 300 * tom
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.002) * np.exp(-t / 0.035)
    return (vol * x).astype(np.float32)


def thump(vol=0.25):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(110 + 120 * np.exp(-t * 30)) / SR) * np.exp(-t * 14)
    return (vol * x).astype(np.float32)


def virar_folha(vol=0.3):
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    r = _bp(RNG.standard_normal(n), 1500, 7000)
    env = np.zeros(n)
    for d in (0.0, 0.05, 0.11, 0.18):
        i = int(d * SR)
        env[i:] += np.exp(-(t[i:] - d) * 45) * (1.0 - d * 2)
    return (vol * r * env * 0.5).astype(np.float32)


def boing(vol=0.22):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 220 + 260 * (1 - np.exp(-t * 9)) + 30 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4)
    return (vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)).astype(np.float32)


def plip(vol=0.18):
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = 1400 * np.exp(-t * 18) + 500
    return (vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)).astype(np.float32)


def ding(vol=0.16):
    a, b = sino(hz(93), 1.2, vol), sino(hz(100), 0.9, vol * 0.5)
    a[:len(b)] += b
    return a


def grr(vol=0.12):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * 95 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    return (vol * _lp(x, 1200) * np.exp(-t * 6)).astype(np.float32)


def toc(vol=0.12):
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 160) + 0.4 * _hp(RNG.standard_normal(n), 3000) * np.exp(-t * 300)
    return (vol * x).astype(np.float32)


def fogo_artificio(vol=0.16):
    """assobio subindo + estouro + estalinhos"""
    sobe = 0.55 + RNG.uniform(0, 0.25)
    n = int((sobe + 1.6) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    ns = int(sobe * SR)
    ts = t[:ns]
    f = 900 + 1700 * ts / sobe
    out[:ns] += 0.18 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (ts / sobe) * 0.8
    out[:ns] += 0.05 * _hp(RNG.standard_normal(ns), 3000) * (ts / sobe)
    tb = t[ns:] - sobe
    out[ns:] += 0.9 * _lp(RNG.standard_normal(n - ns), 900) * np.exp(-tb * 7)
    out[ns:] += 0.5 * np.sin(2 * np.pi * np.cumsum(60 + 60 * np.exp(-tb * 20)) / SR) * np.exp(-tb * 6)
    for _ in range(14):
        d = sobe + 0.15 + RNG.uniform(0, 1.2)
        i = int(d * SR)
        m = min(n - i, int(0.02 * SR))
        if m > 0:
            out[i:i + m] += 0.35 * RNG.standard_normal(m) * np.exp(-np.arange(m) / SR * 250)
    return (vol * out).astype(np.float32)


def env_simples(n, a, r):
    e = np.ones(n)
    ia, ir = max(1, int(a * SR)), max(1, int(r * SR))
    e[:ia] = np.linspace(0, 1, ia)
    e[-ir:] *= np.linspace(1, 0, ir)
    return e


# ====================================================================== estilos
def notas_acorde(nome, oit=3):
    a = acorde(nome, oit)
    return a[0], a[1:]


def bateria(tr, t0, t1, bpm, tipo="pop", vol=1.0):
    b = 60 / bpm
    t, k = t0, 0
    while t < t1 - 0.02:
        pos = k % 8                           # colcheias
        if tipo == "festa":
            if pos % 2 == 0:
                tr.por(t, kick(0.42 * vol))
            if pos in (2, 6):
                tr.por(t, snare(0.26 * vol))
                tr.por(t, clap(0.12 * vol))
            tr.por(t, hat(0.05 * vol, aberto=(pos % 2 == 1)))
        elif tipo == "pop":
            if pos in (0, 3, 4):
                tr.por(t, kick(0.36 * vol))
            if pos in (2, 6):
                tr.por(t, snare(0.20 * vol))
            tr.por(t, hat(0.04 * vol * (1.0 if pos % 2 == 0 else 0.7)))
        elif tipo == "leve":
            if pos == 0:
                tr.por(t, kick(0.28 * vol))
            if pos == 4:
                tr.por(t, clap(0.10 * vol))
            if pos % 2 == 1:
                tr.por(t, hat(0.035 * vol))
        elif tipo == "marcha":
            if pos in (0, 4):
                tr.por(t, kick(0.30 * vol))
            ac = 1.0 if pos in (2, 6) else 0.45
            tr.por(t, snare(0.17 * vol * ac))
            if pos == 7:
                tr.por(t + b / 4, snare(0.10 * vol))
        t += b / 2
        k += 1


def linha_baixo(tr, t0, t1, prog, bpm, batidas_acorde=4, vol=1.0, colcheias=False):
    b = 60 / bpm
    t, k = t0, 0
    while t < t1 - 0.05:
        r, _ = notas_acorde(prog[k % len(prog)])
        passo = b / 2 if colcheias else b
        tt, j = t, 0
        while tt < min(t1, t + batidas_acorde * b) - 0.02:
            m = r if (j % 4 != 3 or colcheias) else r + 7
            tr.por(tt, baixo(hz(m), passo * 0.85, 0.15 * vol))
            tt += passo
            j += 1
        t += batidas_acorde * b
        k += 1


def arpejo(tr, t0, t1, prog, bpm, batidas_acorde=4, sub=2, vol=1.0, inst=pluck, oit=4, dur_nota=0.5):
    b = 60 / bpm
    t, k = t0, 0
    while t < t1 - 0.05:
        _, voz = notas_acorde(prog[k % len(prog)], oit - 1)
        padrao = [voz[0], voz[1], voz[2], voz[0] + 12, voz[2], voz[1]]
        tt, j = t, 0
        while tt < min(t1, t + batidas_acorde * b) - 0.02:
            m = padrao[j % len(padrao)]
            tr.por(tt, inst(hz(m), dur_nota, 0.075 * vol * (1.0 if j % sub == 0 else 0.72)))
            tt += b / sub
            j += 1
        t += batidas_acorde * b
        k += 1


def melodia(tr, t0, notas, bpm, vol=1.0, inst=lead, t_max=None):
    b = 60 / bpm
    t = t0
    for m, d in notas:
        if t_max is not None and t >= t_max:
            break
        if m:
            dd = d * b * 0.92 if t_max is None else min(d * b * 0.92, t_max - t)
            tr.por(t, inst(hz(m), dd, 0.07 * vol))
        t += d * b
    return t


def pads(tr, t0, t1, prog, dur_acorde, vol=0.06, brilho=0.4, oit=3):
    tr.pads(t0, t1, prog, dur_acorde, vol=vol, oit=oit, brilho=brilho)


def groove(tr, t0, t1, prog, bpm, bat="pop", vol=1.0, sub=2, inst=pluck, pad_vol=0.035, baixo_vol=1.0):
    bar = 4 * 60 / bpm
    bateria(tr, t0, t1, bpm, bat, 0.8 * vol)
    linha_baixo(tr, t0, t1, prog, bpm, vol=0.9 * vol * baixo_vol, colcheias=(bat == "festa"))
    arpejo(tr, t0, t1, prog, bpm, sub=sub, vol=vol, inst=inst)
    if pad_vol:
        pads(tr, t0, t1, prog, bar, vol=pad_vol * vol, brilho=0.35)


def misterio(tr, t0, t1, prog, dur_acorde=6.0, vol=1.0, escala=(2, 5, 7, 9, 12, 14, 17), sem=3):
    pads(tr, t0, t1, prog, dur_acorde, vol=0.06 * vol, brilho=0.25)
    tr.melodia_escala(t0 + 0.4, t1 - 0.8, list(escala), 0.75, vol=0.045 * vol, oit=5, inst=sino, sem=sem)


def escuro(tr, t0, t1):
    pads(tr, t0, t1, ["Dm", "Bb", "Dm"], 4.0, vol=0.06, brilho=0.15, oit=2)
    t = t0
    while t < t1 - 0.3:
        tr.por(t, tambor(0.16, True))
        t += 1.6


def taiko(tr, t0, t1, bpm=100):
    b = 60 / bpm
    t = t0
    while t < t1 - 0.05:
        for d, v in ((0, 0.22), (0.75, 0.12), (1.5, 0.16), (2.0, 0.22), (3.0, 0.18), (3.5, 0.12)):
            if t + d * b < t1:
                tr.por(t + d * b, tambor(v, True))
        t += 4 * b
    pads(tr, t0, t1, ["Dm", "C", "Bb", "A"], 4 * b, vol=0.05, brilho=0.5, oit=2)


def coral(tr, t0, t1, prog, dur_acorde=3.0, vol=1.0):
    tr.coros(t0, t1, prog, dur_acorde, vol=0.05 * vol)
    pads(tr, t0, t1, prog, dur_acorde, vol=0.045 * vol, brilho=0.8)


def espaco(tr, t0, t1, vol=1.0, sem=21):
    pads(tr, t0, t1, ["Em", "C", "G", "D"], 5.0, vol=0.05 * vol, brilho=0.2)
    tr.melodia_escala(t0 + 0.3, t1 - 0.6, [4, 7, 9, 11, 14, 16, 19], 0.6, vol=0.035 * vol, oit=5, inst=sino, sem=sem)


def valsa(tr, t0, t1, prog, bpm=150, vol=1.0):
    b = 60 / bpm
    t, k = t0, 0
    while t < t1 - 0.05:
        r, voz = notas_acorde(prog[k % len(prog)])
        tr.por(t, baixo(hz(r if k % 2 == 0 else r + 7), b * 0.8, 0.14 * vol))
        for j in (1, 2):
            if t + j * b < t1:
                for m in voz:
                    tr.por(t + j * b, pluck(hz(m), 0.3, 0.035 * vol))
        if k % 2 == 0:
            tr.por(t, sino(hz(voz[2] + 12), 1.4, 0.03 * vol))
        t += 3 * b
        k += 1


def russo(tr, t0, t1, bpm=138, vol=1.0):
    b = 60 / bpm
    prog = ["Dm", "Dm", "A7", "Dm", "Gm", "Dm", "A7", "Dm"]
    t, k = t0, 0
    while t < t1 - 0.05:
        r, voz = notas_acorde(prog[k % len(prog)])
        tr.por(t, baixo(hz(r), b * 0.8, 0.14 * vol))
        tr.por(t + 2 * b, baixo(hz(r - 5), b * 0.8, 0.12 * vol))
        tt = t
        while tt < min(t1, t + 4 * b) - 0.02:                     # balalaica: tremolo de colcheias
            tr.por(tt, pluck(hz(voz[2] + 12), 0.25, 0.04 * vol))
            tr.por(tt, pluck(hz(voz[0] + 12), 0.25, 0.03 * vol))
            tt += b / 2
        t += 4 * b
        k += 1
    mel = [(74, 1), (76, 1), (77, 2), (76, 1), (74, 1), (73, 2), (74, 1), (76, 1), (77, 1), (79, 1), (77, 1), (76, 1), (74, 2)]
    tt = t0 + 4 * b
    while tt < t1 - 1:
        tt = melodia(tr, tt, mel, bpm, vol=0.8 * vol, inst=lambda f, d, v: pluck(f, 0.6, v * 1.2), t_max=t1 - 0.3)


def ninar(tr, t0, t1, vol=1.0):
    mel = [(74, 1), (71, 1), (67, 1), (71, 1), (69, 1), (66, 1), (62, 2), (67, 1), (71, 1), (74, 2)]
    pads(tr, t0, t1 + 1, ["G", "D", "G"], 3.0, vol=0.04 * vol, brilho=0.2)
    melodia(tr, t0 + 0.2, mel, 84, vol=1.4 * vol, inst=lambda f, d, v: caixinha(f, 1.8, v), t_max=t1)


def silencio_comico(tr, t):
    """'dun dun!' de comedia"""
    tr.por(t, stab([38, 50, 53, 57], 0.10, 0.2))
    tr.por(t + 0.32, stab([37, 49, 52, 56], 0.11, 0.5))


# ====================================================================== principal
def nn(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum() and not unicodedata.combining(c))


def main():
    rot_p, tempos_p, voz_p, saida = sys.argv[1:5]
    import render_ano as RA
    rot = json.load(open(rot_p, encoding="utf-8"))
    tempos = json.load(open(tempos_p, encoding="utf-8"))
    m = RA.Motor(rot, tempos)
    dur = tempos["dur"]
    planos = m.planos
    A0, A1 = m.abertura
    caps = {c["n"]: c["t"] for c in m.capitulos}

    def ini(nome, n=1):
        achou = [p for p in planos if p["nome"] == nome]
        return achou[n - 1]["t0"]

    def fim(nome):
        return [p for p in planos if p["nome"] == nome][-1]["t1"]

    tr = Trilha(dur)
    # ---------------- gancho (antes da abertura)
    t_imp = ini("c_445_impacto")
    arpejo(tr, 0.15, t_imp, ["D", "A"], 116, batidas_acorde=4, sub=2, vol=0.7, inst=pluck)
    tr.por(t_imp, stab([50, 62, 66, 69, 74], 0.16, 0.6))
    tr.por(t_imp, crash(0.12))
    groove(tr, t_imp, A0 - 2.0, ["D", "A", "Bm", "G"], 116, bat="pop", vol=0.9)
    groove(tr, A0 - 2.0, A0, ["G", "A"], 116, bat="leve", vol=0.8, pad_vol=0)
    for k in range(16):                                        # rufar subindo
        tr.por(A0 - 2.0 + k * 0.125, snare(0.04 + 0.01 * k))
    tr.por(A0 - 2.0, riser(2.0, 0.12))
    # ---------------- abertura do canal (6,5 s)
    bpm_ab = 131
    b = 60 / bpm_ab
    tr.por(A0, impacto(0.35))
    tr.por(A0, crash(0.12))
    arpejo(tr, A0, A0 + 2.75, ["D", "Bm"], bpm_ab, batidas_acorde=2, sub=4, vol=0.75, inst=pluck)
    t = A0
    while t < A0 + 2.7:
        tr.por(t, kick(0.30))
        tr.por(t + b / 2, hat(0.05))
        t += b
    tr.por(A0 + 0.2, riser(2.35, 0.13))
    tr.por(A0 + 2.75, stab([50, 62, 66, 69, 74, 78], 0.2, 0.9))
    tr.por(A0 + 2.75, crash(0.16))
    tr.por(A0 + 2.75, impacto(0.32))
    groove(tr, A0 + 2.75, A0 + 6.15, ["D", "Bm", "G", "A"], bpm_ab, bat="festa", vol=1.0, sub=4)
    melodia(tr, A0 + 2.75, [(81, 0.5), (78, 0.5), (74, 0.5), (78, 0.5), (81, 1), (83, 1), (83, 0.5), (81, 0.5), (79, 0.5), (78, 0.5),
                             (76, 1), (81, 1)], bpm_ab, vol=1.1, t_max=A0 + 6.15)
    for k in range(8):
        tr.por(A0 + 5.65 + k * 0.0625, snare(0.06 + 0.012 * k))
    tr.por(A0 + 6.2, stab([50, 62, 66, 69, 74, 81], 0.2, 1.2))
    tr.por(A0 + 6.2, crash(0.15))
    # ---------------- capitulo 1: Roma (bagunca comica)
    c2, c3, c4, c5, c6 = caps[2], caps[3], caps[4], caps[5], caps[6]
    t_pont, t_quedia = ini("c_pontifice_entra"), ini("c_que_dia")
    groove(tr, A1 + 0.4, t_pont, ["C", "Am", "F", "G"], 112, bat="leve", vol=0.85, inst=pluck)
    groove(tr, t_pont, t_quedia, ["Am", "Dm", "E", "Am"], 104, bat="leve", vol=0.8, inst=lambda f, d, v: pluck(f, 0.3, v))
    groove(tr, t_quedia, c2, ["C", "G", "Am", "F"], 112, bat="pop", vol=0.8)
    # ---------------- capitulo 2: o ano de 445 dias
    t_tres, t_total = ini("c_tres_meses"), ini("c_total_445")
    misterio(tr, c2, t_tres, ["Dm", "Bb", "C", "A"], 5.0, vol=1.0, sem=5)
    groove(tr, t_tres, t_total, ["Dm", "Bb", "C", "A"], 112, bat="leve", vol=0.75, pad_vol=0.03)
    tr.por(t_total - 1.2, riser(1.2, 0.1))
    tr.por(t_total, stab([50, 62, 66, 69, 74, 78], 0.2, 1.0))
    tr.por(t_total, crash(0.14))
    coral(tr, t_total, fim("c_total_445") + 0.5, ["D", "G", "D"], 2.2, vol=1.1)
    t_ult, t_cic, t_1jan, t_ass, t_jul = (ini(n) for n in ("c_ultimo_ano", "c_cicero_fala", "c_1jan_45", "c_assassinado", "c_julho"))
    groove(tr, t_ult, t_cic, ["D", "G", "A", "D"], 112, bat="pop", vol=0.75)
    silencio_comico(tr, t_cic + 0.15)
    groove(tr, t_cic + 1.0, t_ass, ["D", "Bm", "G", "A"], 112, bat="leve", vol=0.75)
    escuro(tr, t_ass, t_jul)
    pads(tr, t_jul, c3, ["G", "Em", "C", "D"], 3.5, vol=0.045, brilho=0.3)
    arpejo(tr, t_jul, c3, ["G", "Em", "C", "D"], 96, batidas_acorde=6, sub=2, vol=0.6, inst=lambda f, d, v: caixinha(f, 1.4, v * 1.2))
    # ---------------- capitulo 3: por que o ano comeca em janeiro?
    t_reb, t_con, t_bur, t_jano = (ini(n) for n in ("c_rebeliao", "c_consul", "c_burocracia", "c_jano"))
    groove(tr, c3 + 0.3, t_reb, ["G", "D", "Em", "C"], 112, bat="leve", vol=0.8)
    taiko(tr, t_reb, t_con)
    groove(tr, t_con, t_bur, ["Dm", "Gm", "A", "Dm"], 108, bat="marcha", vol=0.65, pad_vol=0.02)
    groove(tr, t_bur, t_jano, ["G", "D", "Em", "C"], 124, bat="festa", vol=0.8)
    misterio(tr, t_jano, c4, ["Am", "F", "C", "G"], 3.5, vol=0.9, escala=(9, 12, 14, 16, 19, 21), sem=8)
    # ---------------- capitulo 4: os dez dias que sumiram
    t_eq, t_papa, t_pais, t_dorme, t_acorda, t_dfala, t_sem, t_ter, t_reg = (
        ini(n) for n in ("c_equinocio", "c_papa_entra", "c_paises", "c_dorme", "c_acorda", "c_dorminhoca_fala", "c_semana", "c_teresa",
                         "c_regra400"))
    espaco(tr, c4, t_eq, vol=1.0)
    t = ini("c_128")
    while t < t_papa - 0.2:                                    # relogio andando
        tr.por(t, toc(0.07))
        t += 0.5
    pads(tr, t_eq, t_papa, ["Em", "C", "D", "B"], 2.4, vol=0.04, brilho=0.3)
    coral(tr, t_papa, t_pais, ["D", "G", "A", "D", "Bm", "G", "A", "D"], 2.6, vol=1.0)
    tr.por(ini("c_papa_fala") + 0.1, sino(hz(62), 4.0, 0.10))
    groove(tr, t_pais, t_dorme, ["D", "A", "Bm", "G"], 112, bat="leve", vol=0.7)
    ninar(tr, t_dorme, t_acorda + 0.3)
    silencio_comico(tr, t_acorda + 0.7)
    groove(tr, t_dfala + 0.3, t_ter, ["G", "D", "Em", "C"], 112, bat="leve", vol=0.75)
    pads(tr, t_ter, t_reg, ["Em", "C", "G", "D"], 3.0, vol=0.05, brilho=0.2)
    tr.melodia_escala(t_ter + 0.3, t_reg - 0.5, [4, 7, 11, 12, 16, 19], 0.9, vol=0.04, oit=5, inst=sino, sem=12)
    groove(tr, t_reg, c5, ["C", "G", "Am", "F"], 112, bat="pop", vol=0.7)
    # ---------------- capitulo 5: os paises que nao quiseram
    t_ing, t_prot, t_lenda, t_sue, t_cas, t_sfala, t_rus, t_out = (
        ini(n) for n in ("c_inglaterra", "c_protesto", "c_lenda_quadro", "c_suecia_ideia", "c_casamento", "c_sueca_fala", "c_russia",
                         "c_outubro_novembro"))
    silencio_comico(tr, c5 + 2.6)
    groove(tr, t_ing, t_prot, ["F", "C", "Dm", "C", "Bb", "F", "C", "F"], 116, bat="marcha", vol=0.75, pad_vol=0.02)
    groove(tr, t_prot, t_lenda, ["F", "C", "Bb", "C"], 120, bat="marcha", vol=1.0, pad_vol=0.03)
    pads(tr, t_lenda, t_sue, ["Dm", "Bb", "F", "C"], 2.6, vol=0.045, brilho=0.3)
    arpejo(tr, t_lenda, t_sue, ["Dm", "Bb", "F", "C"], 92, batidas_acorde=4, sub=2, vol=0.55, inst=dedilhado)
    valsa(tr, t_sue, t_cas, ["A", "E", "E", "A", "D", "A", "E", "A"], 150, vol=1.0)
    valsa(tr, t_cas, t_rus, ["A", "D", "E", "A"], 140, vol=0.9)
    for k, nota in enumerate((81, 85, 88, 93)):
        tr.por(t_cas + 0.4 + k * 0.18, sino(hz(nota), 2.5, 0.05))
    russo(tr, t_rus, t_out + 1.0, vol=1.0)
    pads(tr, t_out, c6, ["Dm", "A", "Dm"], 2.2, vol=0.05, brilho=0.5)
    # ---------------- capitulo 6: o calendario perfeito nao existe + final festivo
    t_meia, t_prox, t_insc = ini("c_meia_noite"), ini("c_proximo"), ini("c_inscreva")
    espaco(tr, c6, t_meia, vol=1.0, sem=33)
    groove(tr, t_meia, t_meia + (t_prox - t_meia) / 2, ["G", "A", "F#m", "Bm"], 128, bat="leve", vol=0.75)
    groove(tr, t_meia + (t_prox - t_meia) / 2, t_prox, ["G", "A", "F#m", "Bm"], 128, bat="pop", vol=0.85)
    misterio(tr, t_prox, t_insc, ["Bm", "G"], 3.0, vol=0.9, escala=(11, 14, 16, 18, 21, 23), sem=4)
    tr.por(t_insc - 1.2, riser(1.2, 0.1))
    tr.por(t_insc, stab([50, 62, 66, 69, 74], 0.17, 0.6))
    tr.por(t_insc, crash(0.12))
    t_fim_mus = dur - 2.2
    groove(tr, t_insc, t_fim_mus, ["G", "A", "F#m", "Bm", "G", "A", "D", "D"], 128, bat="festa", vol=0.95, sub=4)
    mel_final = [(71, 1), (74, 0.5), (71, 0.5), (69, 1), (67, 1), (69, 1), (73, 0.5), (76, 0.5), (73, 1), (69, 1),
                 (78, 1.5), (76, 0.5), (73, 1), (69, 1), (71, 1), (74, 0.5), (78, 0.5), (76, 1), (74, 1),
                 (79, 1), (78, 0.5), (76, 0.5), (74, 1), (71, 1), (73, 1), (76, 0.5), (81, 0.5), (79, 1), (76, 1),
                 (78, 2), (81, 1), (78, 1), (86, 4)]
    melodia(tr, t_insc, mel_final, 128, vol=0.9, t_max=t_fim_mus)
    tr.por(t_fim_mus, stab([50, 62, 66, 69, 74, 78, 81], 0.2, 2.0))
    tr.por(t_fim_mus, crash(0.15, 3.0))
    pads(tr, t_fim_mus, dur + 2.5, ["D"], 4.5, vol=0.06, brilho=0.5)

    x = tr.x[:int(dur * SR)].copy()
    # ---- abaixa a musica quando ha voz (ducking suave: ataque rapido, volta lenta)
    v, sr_v = sf.read(voz_p, dtype="float32")
    if v.ndim > 1:
        v = v.mean(axis=1)
    jan = int(0.05 * SR)
    nj = len(v) // jan
    rms = np.sqrt(np.mean(v[:nj * jan].reshape(nj, jan) ** 2, axis=1) + 1e-12)
    ativo = (20 * np.log10(rms) > -38).astype(np.float32)
    alvo = np.where(ativo > 0, 0.36, 1.0).astype(np.float32)
    g = np.empty_like(alvo)
    cur = 1.0
    for k in range(len(alvo)):
        cur += (alvo[k] - cur) * (0.5 if alvo[k] < cur else 0.07)
        g[k] = cur
    gs = np.interp(np.arange(len(x)), np.arange(len(g)) * jan + jan / 2, g).astype(np.float32)
    x *= gs
    x = np.tanh(x * 1.3) / 1.3
    os.makedirs(saida, exist_ok=True)
    seco = os.path.join(saida, "musica_seca.wav")
    sf.write(seco, x, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", seco, "-af",
                    "aecho=0.8:0.7:60|120|190:0.25|0.16|0.1,highpass=f=35,lowpass=f=14000", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le",
                    os.path.join(saida, "musica.wav")], check=True)
    os.remove(seco)

    # ====================================================================== efeitos colados nos planos
    ef = Trilha(dur)

    W1, W2 = whoosh(0.42, 0.32, 1), whoosh(0.5, 0.36, 2)
    for c in m.capitulos:                         # faixa do capitulo entrando
        ef.por(c["t"] - 0.08, W2)
        ef.por(c["t"] + 0.28, thump(0.22))
    # abertura do canal
    ef.por(A0 + 2.5, W1, 1.1)
    ef.por(A0 + 3.7, brilho_sfx(0.07))
    ef.por(A0 + 5.55, riser(0.65, 0.12))
    for k, p in enumerate(planos):
        sp, t0, t1 = p["spec"], p["t0"], p["t1"]
        d = t1 - t0
        if sp.get("entrada") == "chicote":
            ef.por(t0 - 0.06, W1, 0.9)
        impactos = []
        for s in sp.get("sfx", []):
            ts = t0 + s["t"]
            if s["t"] > d:
                continue
            txt = s["texto"]
            if txt.strip() == "?":
                ef.por(ts, boing(0.24))
            elif "TCHAU" in txt:
                ef.por(ts - 0.1, whoosh(0.5, 0.4, 7))
            else:
                ef.por(ts, impacto(0.30, grave=1.0 + 0.3 * (len(impactos) % 2)))
                ef.por(ts, pop(0.8, 0.12))
                impactos.append(ts)
        for fl in sp.get("flash", []):
            ts = t0 + fl
            if fl <= d and all(abs(ts - u) > 0.35 for u in impactos):
                ef.por(ts, impacto(0.22, 1.1))
                ef.por(ts, brilho_sfx(0.04))
                impactos.append(ts)
        for tm in sp.get("tremores", []):
            ts = t0 + tm["t"]
            if tm["t"] <= d and all(abs(ts - u) > 0.35 for u in impactos):
                ef.por(ts, impacto(0.2, 0.8))
        for em in sp.get("emotes", []):
            ts = t0 + em["t"]
            if em["t"] > d:
                continue
            tipo = em["tipo"]
            som = {"!": ding(0.13), "?": boing(0.16), "suor": plip(0.16), "brilho": brilho_sfx(0.05), "raiva": grr(0.12),
                   "coracao": sino(hz(88), 1.5, 0.06), "choque": impacto(0.15, 1.2)}.get(tipo)
            if som is not None:
                ef.por(ts, som)
        for o in sp.get("objetos", []):
            tp = o.get("tipo")
            to = o.get("t")
            if tp == "rotulo" and to is not None and 0 <= to < d:
                ef.por(t0 + to, pop(1.0 + 0.15 * (len(o["texto"]) % 3), 0.16))
            elif tp == "texto" and to is not None and 0.05 <= to < d:
                ef.por(t0 + to, thump(0.16))
            elif tp == "calendario":
                if to is not None and 0.05 <= to < d:
                    ef.por(t0 + to, pop(0.8, 0.14))
                if o.get("para") and o.get("t_vira") is not None and o["t_vira"] < d:
                    ef.por(t0 + o["t_vira"], virar_folha(0.32))
            elif tp == "contador":
                ta, dd = o.get("t0", 0.0), o.get("dur", 1.0)
                tt = ta
                while tt < min(ta + dd, d):
                    ef.por(t0 + tt, toc(0.09))
                    tt += 0.055
                if ta + dd < d:
                    ef.por(t0 + ta + dd, ding(0.10))
            elif tp == "barra_ano":
                for te in o.get("extras_t", []):
                    if te < d:
                        ef.por(t0 + te, pop(1.2, 0.15))
            elif tp == "linha_tempo":
                for (_, _, tm) in o.get("marcos", []):
                    if 0 <= tm < d:
                        ef.por(t0 + tm, pop(1.1, 0.12))
            elif tp == "bissexto":
                for te in o.get("tempos", []):
                    if te < d:
                        ef.por(t0 + te, pop(0.9, 0.15))
        if sp.get("fundo") == "reveillon":
            tt = t0 + RNG.uniform(0.2, 0.8)
            while tt < t1 - 0.3:
                ef.por(tt, fogo_artificio(0.11))
                tt += RNG.uniform(1.1, 2.0)
    sf.write(os.path.join(saida, "sfx.wav"), ef.x[:int(dur * SR)], SR, subtype="FLOAT")
    print("trilha ok", f"{dur:.1f}s")


if __name__ == "__main__":
    main()
