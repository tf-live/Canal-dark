#!/usr/bin/env python3
"""Trilha sonora original do documentario de Natal, sintetizada aqui mesmo (sem direitos de terceiros).
A melodia de "Noite Feliz" (Franz Gruber, 1818) e de dominio publico.
Gera musica.wav (ja com a musica abaixando quando alguem fala) e sfx.wav.
uso: trilha_natal.py tempos.json voz.wav pasta_saida"""
import json
import math
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import lfilter

SR = 48000
RNG = np.random.default_rng(7)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


NOTAS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
         "A#": 10, "Bb": 10, "B": 11}


def midi(n):
    """'D4' -> 62"""
    nome, oit = (n[:-1], int(n[-1]))
    return 12 * (oit + 1) + NOTAS[nome]


ACORDES = {"maj": (0, 4, 7), "min": (0, 3, 7), "7": (0, 4, 7, 10), "sus": (0, 5, 7), "maj7": (0, 4, 7, 11), "min7": (0, 3, 7, 10),
           "5": (0, 7)}


def acorde(nome, oit=3):
    """'D', 'Bm', 'A7', 'Gmaj7' -> lista de midi (baixo + tres vozes)"""
    raiz = nome[0] + (nome[1] if len(nome) > 1 and nome[1] in "#b" else "")
    resto = nome[len(raiz):]
    tipo = {"": "maj", "m": "min", "7": "7", "sus": "sus", "maj7": "maj7", "m7": "min7", "5": "5"}[resto]
    r = 12 * (oit + 1) + NOTAS[raiz]
    vozes = [r + i for i in ACORDES[tipo]]
    return [r - 12] + [v + 12 for v in vozes]


# ====================================================================== instrumentos
def env_adsr(n, a, d, s, r, dur_s):
    t = np.arange(n) / SR
    e = np.ones(n, np.float32) * s
    ia = max(1, int(a * SR))
    e[:ia] = np.linspace(0, 1, ia)
    idd = int(d * SR)
    if idd > 0:
        e[ia:ia + idd] = np.linspace(1, s, min(idd, max(0, n - ia)))[:max(0, min(idd, n - ia))]
    ir = int(dur_s * SR)
    if ir < n:
        rel = np.exp(-(t[ir:] - t[ir]) / max(0.01, r / 4))
        e[ir:] = e[min(ir, n - 1)] * rel
    return e


def pad(f, dur, vol=0.12, ataque=1.4, solta=2.0, brilho=0.4, vib=0.0):
    n = int((dur + solta) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n, np.float32)
    lfo = 1 + vib * np.sin(2 * np.pi * 5.0 * t)
    for det in (-0.12, 0.0, 0.13):
        ff = f * (1 + det / 100) * lfo
        fase = 2 * np.pi * np.cumsum(ff) / SR
        x += np.sin(fase) + brilho * 0.5 * np.sin(2 * fase + 0.3) + brilho * 0.22 * np.sin(3 * fase + 1.1) + brilho * 0.1 * np.sin(4 * fase)
    x *= vol / 3 * env_adsr(n, ataque, 0.5, 0.85, solta, dur)
    return x


def coro(f, dur, vol=0.1, ataque=1.0, solta=2.5):
    """vozes 'ah': harmonicos reforcados perto de 700-1100 Hz, vibrato e unissono desafinado"""
    n = int((dur + solta) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n, np.float32)
    for k, det in enumerate((-0.25, -0.08, 0.1, 0.27)):
        vib = 1 + 0.006 * np.sin(2 * np.pi * (5.2 + 0.3 * k) * t + k)
        fase = 2 * np.pi * np.cumsum(f * (1 + det / 100) * vib) / SR
        for h in range(1, 12):
            fh = f * h
            ganho = (1 / h) * (1.0 + 2.5 * math.exp(-((fh - 850) / 380) ** 2) + 1.2 * math.exp(-((fh - 1200) / 300) ** 2))
            if fh > 5000:
                break
            x += ganho * np.sin(h * fase + k * h)
    x *= vol / 10 * env_adsr(n, ataque, 0.4, 0.9, solta, dur)
    return x


def sino(f, dur=3.0, vol=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.6) + 0.45 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 2.8)
         + 0.25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 4.5) + 0.12 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 7))
    x[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return (vol * x).astype(np.float32)


def caixinha(f, dur=2.2, vol=0.11):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.3 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 6)
         + 0.15 * np.sin(2 * np.pi * f * 5.04 * t) * np.exp(-t * 9))
    x[:int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return (vol * x).astype(np.float32)


def dedilhado(f, dur=2.5, vol=0.12, brilho=1.0):
    """corda dedilhada (harpa/violao/oud) por soma de harmonicos que morrem mais rapido nos agudos"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for h in range(1, 10):
        if f * h > 7000:
            break
        x += (1 / h ** (1.3 - 0.4 * brilho)) * np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (1.2 + h * 0.9))
    x[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return (vol * x).astype(np.float32)


def tambor(vol=0.25, grave=True):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = (95 if grave else 180) * np.exp(-t * 6) + (55 if grave else 120)
    corpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    ruido = RNG.standard_normal(n) * np.exp(-t * 40) * 0.25
    ruido = lfilter([0.15], [1, -0.85], ruido)
    return (vol * (corpo + ruido)).astype(np.float32)


def chocalho(vol=0.05):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    r = RNG.standard_normal(n)
    r = r - lfilter([0.5], [1, -0.5], r)       # tira o grave
    return (vol * r * np.exp(-t * 35)).astype(np.float32)


# ====================================================================== composicao
class Trilha:
    def __init__(self, dur):
        self.x = np.zeros(int(dur * SR) + SR * 8, np.float32)

    def por(self, t, som, ganho=1.0):
        i = int(t * SR)
        if i < 0 or i >= len(self.x):
            return
        j = min(len(self.x), i + len(som))
        self.x[i:j] += ganho * som[:j - i]

    def pads(self, t0, t1, progressao, dur_acorde, vol=0.1, oit=3, brilho=0.4, vib=0.0):
        t, k = t0, 0
        while t < t1 - 0.5:
            d = min(dur_acorde, t1 - t)
            for m in acorde(progressao[k % len(progressao)], oit):
                self.por(t, pad(hz(m), d, vol * (0.8 if m < 48 else 1.0), brilho=brilho, vib=vib))
            t += dur_acorde
            k += 1

    def arpejo(self, t0, t1, progressao, dur_acorde, passo, vol=0.08, oit=4, inst=dedilhado):
        t, k = t0, 0
        while t < t1 - 0.3:
            ac = acorde(progressao[k % len(progressao)], oit)[1:]
            padrao = [ac[0], ac[1], ac[2], ac[1] + 12 if len(ac) > 2 else ac[0] + 12]
            tt, j = t, 0
            while tt < min(t1, t + dur_acorde) - 0.05:
                self.por(tt, inst(hz(padrao[j % len(padrao)]), 2.2, vol * (1.0 if j % 4 == 0 else 0.75)))
                tt += passo
                j += 1
            t += dur_acorde
            k += 1

    def melodia(self, t0, notas, unidade, vol=0.12, inst=caixinha, transp=0, t_max=None):
        t = t0
        for n, u in notas:
            if t_max and t > t_max:
                break
            if n:
                self.por(t, inst(hz(midi(n) + transp), max(1.2, u * unidade * 1.3), vol))
            t += u * unidade
        return t

    def ritmo(self, t0, t1, bpm, vol=0.2):
        b = 60 / bpm
        t, k = t0, 0
        while t < t1:
            if k % 4 in (0, 3):
                self.por(t, tambor(vol, True))
            if k % 4 == 2:
                self.por(t, tambor(vol * 0.6, False))
            self.por(t + b / 2, chocalho(vol * 0.2))
            t += b
            k += 1

    def melodia_escala(self, t0, t1, escala, passo, vol=0.07, oit=4, inst=dedilhado, sem=1):
        r = np.random.default_rng(sem)
        t, i = t0, 0
        while t < t1:
            if r.random() < 0.72:
                i = int(np.clip(i + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(escala) - 1))
                self.por(t, inst(hz(12 * (oit + 1) + escala[i]), 2.0, vol * r.uniform(0.7, 1.0)))
            t += passo * r.choice([1, 1, 2])

    def coros(self, t0, t1, progressao, dur_acorde, vol=0.08, oit=3):
        t, k = t0, 0
        while t < t1 - 0.5:
            d = min(dur_acorde, t1 - t)
            for m in acorde(progressao[k % len(progressao)], oit)[1:]:
                self.por(t, coro(hz(m), d, vol))
            t += dur_acorde
            k += 1


NOITE_FELIZ = [("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
               ("D5", 4), ("D5", 2), ("B4", 6), ("C5", 4), ("C5", 2), ("G4", 6),
               ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
               ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
               ("D5", 4), ("D5", 2), ("F5", 3), ("D5", 1), ("B4", 2), ("C5", 6), ("E5", 6),
               ("C5", 3), ("G4", 1), ("E4", 2), ("G4", 3), ("F4", 1), ("D4", 2), ("C4", 12)]
# acordes de Noite Feliz (um por compasso de 6 colcheias), em Do
NOITE_FELIZ_AC = ["C", "C", "C", "C", "G7", "G7", "C", "C", "F", "F", "C", "C", "F", "F", "C", "C", "G7", "G7", "C", "C", "C", "G7",
                  "C", "C"]


def tocar_noite_feliz(tr, t0, unidade, vol_mel=0.13, vol_pad=0.07, transp=2, inst=caixinha, com_pad=True, coro_junto=False, t_max=None):
    fim = tr.melodia(t0, NOITE_FELIZ, unidade, vol_mel, inst, transp, t_max)
    if com_pad:
        for k, a in enumerate(NOITE_FELIZ_AC):
            t = t0 + k * 6 * unidade
            if t_max and t > t_max:
                break
            nome = transpor_acorde(a, transp)
            for m in acorde(nome, 3):
                tr.por(t, pad(hz(m), 6 * unidade, vol_pad, ataque=0.6, solta=1.2))
                if coro_junto:
                    tr.por(t, coro(hz(m + 12), 6 * unidade, vol_pad * 0.5, ataque=0.5, solta=1.2))
    return fim


def transpor_acorde(a, st):
    nomes = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
    raiz = a[0] + (a[1] if len(a) > 1 and a[1] in "#b" else "")
    resto = a[len(raiz):]
    return nomes[(NOTAS[raiz] + st) % 12] + resto


# ====================================================================== principal
def main():
    tempos_p, voz_p, saida = sys.argv[1:4]
    tp = json.load(open(tempos_p, encoding="utf-8"))
    bl = {b["i"]: b for b in tp["blocos"]}
    dur = tp["dur"]
    tr = Trilha(dur)
    ini = lambda i: bl[i]["t0"]
    fim = lambda i: bl[i]["t1"]

    def palavra(i, chave, padrao=None):
        import unicodedata
        def nn(s):
            return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalnum() and not unicodedata.combining(c))
        for p in bl[i]["palavras"]:
            if nn(p["w"]).startswith(chave):
                return p["ini"]
        return padrao if padrao is not None else bl[i]["t0"]

    secoes = [(i, b["secao"]) for i, b in bl.items() if b.get("secao")]
    secoes.sort()
    inicio_sec = {s: (ini(i) - 2.0 if s != "abertura" else 0.0) for i, s in secoes}
    ordem = [s for _, s in secoes]
    fim_sec = {s: (inicio_sec[ordem[k + 1]] + 1.5 if k + 1 < len(ordem) else dur + 4) for k, s in enumerate(ordem)}

    # ---- abertura: caixinha de musica com Noite Feliz
    a0, a1 = inicio_sec["abertura"], fim_sec["abertura"]
    f = tocar_noite_feliz(tr, 0.6, 0.30, vol_mel=0.12, vol_pad=0.06, t_max=a1 - 3)
    tr.pads(f, a1, ["D", "Bm", "G", "A"], 6.0, vol=0.06)
    tr.arpejo(f, a1, ["D", "Bm", "G", "A"], 6.0, 0.5, vol=0.05)
    # ---- o mundo: tenso, menor
    m0, m1 = inicio_sec["mundo"], fim_sec["mundo"]
    tr.pads(m0, m1, ["Dm", "Bb", "C", "Dm", "Gm", "A"], 7.0, vol=0.08, brilho=0.6)
    for t in np.arange(m0, m1, 2.4):
        tr.por(t, tambor(0.12, True))
    # ---- Zacarias: misterioso
    z0, z1 = inicio_sec["zacarias"], fim_sec["zacarias"]
    tr.pads(z0, z1, ["Am", "F", "Dm", "E"], 8.0, vol=0.07, brilho=0.3)
    tr.melodia_escala(z0, z1, [9, 12, 14, 16, 19, 21], 0.9, vol=0.05, oit=5, inst=sino, sem=3)
    t_anjo = palavra(18, "anjo")
    tr.coros(t_anjo, fim(21), ["A", "F", "C", "E"], 4.0, vol=0.05)
    # ---- Anunciacao: esperanca
    n0, n1 = inicio_sec["anunciacao"], fim_sec["anunciacao"]
    tr.pads(n0, n1, ["G", "D", "Em", "C"], 6.0, vol=0.07)
    tr.arpejo(n0, ini(29) - 0.5, ["G", "D", "Em", "C"], 6.0, 0.6, vol=0.05, oit=4, inst=caixinha)
    tr.coros(ini(29) - 0.3, fim(35), ["G", "C", "D", "G", "Em", "C"], 4.0, vol=0.045)
    # ---- Jose: violao quente; sonho com coro
    j0, j1 = inicio_sec["jose"], fim_sec["jose"]
    tr.arpejo(j0, ini(41), ["D", "A", "Bm", "G"], 4.0, 0.5, vol=0.07)
    tr.pads(j0, j1, ["D", "A", "Bm", "G"], 4.0, vol=0.045)
    tr.coros(palavra(41, "anjo"), fim(43), ["D", "G", "A", "D"], 4.0, vol=0.045, oit=3)
    # ---- Visita: alegre
    v0, v1 = inicio_sec["visita"], fim_sec["visita"]
    tr.arpejo(v0, v1, ["G", "C", "D", "G"], 3.0, 0.375, vol=0.06)
    tr.pads(v0, v1, ["G", "C", "D", "G"], 3.0, vol=0.04)
    tr.ritmo(v0, v1, 80, vol=0.08)
    # ---- Viagem: caminhada com tambor e escala do Oriente
    g0, g1 = inicio_sec["viagem"], fim_sec["viagem"]
    tr.ritmo(g0, g1, 84, vol=0.12)
    for t in np.arange(g0, g1, 6.0):
        tr.por(t, pad(hz(38), 6.0, 0.08, ataque=0.8, solta=1.5))
        tr.por(t, pad(hz(45), 6.0, 0.05, ataque=0.8, solta=1.5))
    tr.melodia_escala(g0 + 2, g1, [2, 3, 6, 7, 9, 10, 12, 14], 0.36, vol=0.055, oit=4, sem=5)
    # ---- Nascimento: ternura, e Noite Feliz no momento do parto
    b0, b1 = inicio_sec["nascimento"], fim_sec["nascimento"]
    tr.pads(b0, ini(76) - 1.0, ["D", "G", "Bm", "A"], 6.0, vol=0.05)
    tr.arpejo(b0, ini(76) - 1.0, ["D", "G", "Bm", "A"], 6.0, 0.5, vol=0.045)
    fnf = tocar_noite_feliz(tr, ini(76) - 0.6, 0.34, vol_mel=0.1, vol_pad=0.06, t_max=b1 - 2)
    if fnf < b1:
        tr.pads(fnf, b1, ["D", "G", "A", "D"], 6.0, vol=0.05)
    # ---- Pastores: noite; anjo; Gloria; dialogo engracado
    p0, p1 = inicio_sec["pastores"], fim_sec["pastores"]
    tr.pads(p0, ini(87) - 0.3, ["F", "C", "Dm", "Bb"], 7.0, vol=0.055, brilho=0.3)
    tr.melodia_escala(p0, ini(85), [5, 7, 9, 12, 14, 17], 1.1, vol=0.04, oit=5, inst=sino, sem=9)
    tr.coros(ini(87) - 0.3, ini(92), ["D", "G", "Bm", "A", "D"], 4.0, vol=0.06)
    tr.coros(ini(92) - 0.2, fim(93) + 2.0, ["D", "G", "A", "D", "G", "A"], 2.5, vol=0.1, oit=3)
    for k, nota in enumerate((74, 78, 81, 86, 81, 78)):
        tr.por(ini(92) + k * 0.6, sino(hz(nota), 3.5, 0.08))
    tr.pads(fim(93) + 1.5, p1, ["F", "C", "Bb", "F"], 5.0, vol=0.045)
    tr.arpejo(ini(95), fim(98) + 0.5, ["F", "C"], 2.0, 0.25, vol=0.05, oit=4, inst=dedilhado)
    # ---- Templo: reverente
    e0, e1 = inicio_sec["templo"], fim_sec["templo"]
    tr.pads(e0, e1, ["Bb", "F", "Gm", "Eb"], 7.0, vol=0.06)
    tr.coros(ini(106), fim(107), ["Bb", "Eb", "F", "Bb"], 4.0, vol=0.045)
    # ---- Magos: Oriente
    g0, g1 = inicio_sec["magos"], fim_sec["magos"]
    tr.ritmo(g0, ini(116), 72, vol=0.09)
    for t in np.arange(g0, g1, 8.0):
        tr.por(t, pad(hz(45), 8.0, 0.07, ataque=1.0, solta=2.0))
    tr.melodia_escala(g0 + 1, ini(116), [9, 10, 13, 14, 16, 17, 19, 21], 0.42, vol=0.05, oit=4, sem=11)
    tr.pads(ini(116) - 0.5, fim(118), ["Am", "F", "C", "G"], 6.0, vol=0.05, brilho=0.2)
    tr.melodia_escala(ini(116), fim(118), [9, 12, 16, 19, 21, 24], 0.8, vol=0.045, oit=5, inst=sino, sem=13)
    tr.ritmo(ini(119), ini(120), 72, vol=0.08)
    for t in np.arange(ini(120), fim(128), 1.6):
        tr.por(t, tambor(0.1, True))
    tr.pads(ini(120), fim(128), ["Dm", "Bb", "Gm", "A"], 5.0, vol=0.06)
    # spoiler: "tan-tan-taaan"
    for k, (nota, d) in enumerate(((45, 0.25), (45, 0.25), (44, 1.6))):
        tr.por(ini(128) + 0.15 + k * 0.32, pad(hz(nota), d, 0.11, ataque=0.02, solta=0.4, brilho=1.0))
    tr.pads(ini(129), g1, ["D", "G", "A", "D"], 5.0, vol=0.055)
    tr.arpejo(ini(129), g1, ["D", "G", "A", "D"], 5.0, 0.42, vol=0.05, inst=caixinha)
    # ---- Fuga: tensao, luto, alivio
    u0, u1 = inicio_sec["fuga"], fim_sec["fuga"]
    tr.pads(u0, ini(139), ["Dm", "Gm", "A", "Dm"], 6.0, vol=0.06)
    tr.melodia_escala(ini(136), ini(139), [2, 3, 6, 7, 9, 10, 14], 0.6, vol=0.04, oit=4, sem=17)
    tr.pads(ini(139), fim(141), ["Dm", "Bb", "Gm", "A"], 7.0, vol=0.05, brilho=0.15)
    tr.pads(ini(142), u1, ["F", "C", "Dm", "Bb"], 6.0, vol=0.05)
    # ---- Final: curiosidade, depois emocao com Noite Feliz completa
    x0 = inicio_sec["final"]
    tr.arpejo(x0, ini(147) - 0.5, ["G", "D", "Em", "C"], 4.0, 0.5, vol=0.05)
    tr.pads(x0, ini(147) - 0.5, ["G", "D", "Em", "C"], 4.0, vol=0.04)
    fnf = tocar_noite_feliz(tr, ini(147) - 0.8, 0.40, vol_mel=0.12, vol_pad=0.08, inst=dedilhado, coro_junto=True, t_max=dur - 6)
    if fnf < dur:
        tr.pads(fnf, dur + 3, ["D", "G", "D"], 6.0, vol=0.07)
    for k, nota in enumerate((74, 78, 81, 86)):
        tr.por(ini(155) + k * 0.25, sino(hz(nota), 5.0, 0.09))

    x = tr.x[:int((dur + 0.0) * SR)]
    # ---- abaixa a musica quando ha voz (ducking suave)
    v, sr_v = sf.read(voz_p, dtype="float32")
    if v.ndim > 1:
        v = v.mean(axis=1)
    jan = int(0.05 * SR)
    nj = len(v) // jan
    rms = np.sqrt(np.mean(v[:nj * jan].reshape(nj, jan) ** 2, axis=1) + 1e-12)
    ativo = (20 * np.log10(rms) > -38).astype(np.float32)
    ganho = np.where(ativo > 0, 0.42, 1.0).astype(np.float32)
    g = np.empty_like(ganho)
    cur = 1.0
    for k in range(len(ganho)):                # ataque rapido, volta lenta
        alvo = ganho[k]
        cur += (alvo - cur) * (0.5 if alvo < cur else 0.06)
        g[k] = cur
    gs = np.interp(np.arange(len(x)), np.arange(len(g)) * jan + jan / 2, g).astype(np.float32)
    x *= gs
    x = np.tanh(x * 1.2) / 1.2
    os.makedirs(saida, exist_ok=True)
    seco = os.path.join(saida, "musica_seca.wav")
    sf.write(seco, x, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", seco, "-af",
                    "aecho=0.8:0.75:70|140|230|350:0.3|0.22|0.15|0.1,highpass=f=40,lowpass=f=12000", "-ar", str(SR), "-ac", "1",
                    os.path.join(saida, "musica.wav")], check=True)
    os.remove(seco)

    # ---- efeitos
    ef = Trilha(dur)
    for i, s in secoes:
        if s != "abertura":
            ef.por(ini(i) - 2.0, whoosh_suave(), 0.5)
    for t in (palavra(18, "anjo"), ini(29) - 0.3, palavra(41, "anjo"), ini(87) - 0.2, ini(92) - 0.2, ini(135) - 0.3):
        ef.por(t, brilho_anjo(), 0.55)
    ef.por(palavra(46, "pulo") + 0.05, bloop(), 0.5)
    ef.por(fim(146) - 1.0, folha(), 0.5)
    for t in np.arange(ini(81) - 2, fim(98), 0.37):     # fogueira estalando, bem baixinho
        if RNG.random() < 0.45:
            ef.por(t + RNG.uniform(0, 0.3), estalo(), 0.18)
    sf.write(os.path.join(saida, "sfx.wav"), ef.x[:int(dur * SR)], SR, subtype="FLOAT")
    print("trilha ok")


def whoosh_suave():
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    r = RNG.standard_normal(n)
    env = np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** 2
    a = 0.97 - 0.2 * np.sin(np.pi * t / 1.1)
    y = np.zeros(n)
    acc = 0.0
    for k in range(n):                       # filtro passa-baixa que abre e fecha
        acc = a[k] * acc + (1 - a[k]) * r[k]
        y[k] = acc
    return (0.6 * y * env).astype(np.float32)


def brilho_anjo():
    out = np.zeros(int(2.6 * SR), np.float32)
    for k, m in enumerate((86, 90, 93, 98, 102)):
        s = sino(hz(m), 2.2, 0.08)
        i = int(k * 0.07 * SR)
        out[i:i + len(s)] += s[:len(out) - i]
    return out


def bloop():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 300 + 900 * t / 0.35
    return (0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)).astype(np.float32)


def folha():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    r = RNG.standard_normal(n)
    r = r - lfilter([0.3], [1, -0.7], r)
    return (0.35 * r * np.sin(np.pi * t / 0.5) ** 3).astype(np.float32)


def estalo():
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    r = RNG.standard_normal(n) * np.exp(-t * 220)
    return (0.5 * r).astype(np.float32)


if __name__ == "__main__":
    main()
