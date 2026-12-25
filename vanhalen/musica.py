"""Trilha: compoe na hora a musica de cada trecho, no tom da casa, com os compassos caindo nos cortes do video.
Nada e copiado: as progressoes sao de uso comum e as melodias saem daqui. Quem toca e a Banda (instrumentos reais)."""
from itertools import combinations

import numpy as np

from banda import Banda
from base import SR, aplica_ms, beiras, lin, lufs, nivel_curto

MENOR, DORICO, FRIGIO, MAIOR, LIDIO, MIXO = ([0, 2, 3, 5, 7, 8, 10], [0, 2, 3, 5, 7, 9, 10], [0, 1, 3, 5, 7, 8, 10], [0, 2, 4, 5, 7, 9, 11], [0, 2, 4, 6, 7, 9, 11], [0, 2, 4, 5, 7, 9, 10])
AC = {"i": (0, (0, 3, 7)), "i9": (0, (0, 3, 7, 14)), "i7": (0, (0, 3, 7, 10)), "I": (0, (0, 4, 7)), "I6": (0, (0, 4, 7, 9)), "Iadd9": (0, (0, 4, 7, 14)), "Imaj7": (0, (0, 4, 7, 11)),
      "ii7": (2, (0, 3, 7, 10)), "II": (2, (0, 4, 7)), "II7": (2, (0, 4, 7, 10)), "bII": (1, (0, 4, 7)), "bIImaj7": (1, (0, 4, 7, 11)), "III": (3, (0, 4, 7)), "iv": (5, (0, 3, 7)), "iv6": (5, (0, 3, 7, 9)),
      "IV": (5, (0, 4, 7)), "IVadd9": (5, (0, 4, 7, 14)), "v": (7, (0, 3, 7)), "V": (7, (0, 4, 7)), "V7": (7, (0, 4, 7, 10)), "Vsus": (7, (0, 5, 7)), "V7b9": (7, (0, 4, 10, 13)), "VI": (8, (0, 4, 7)), "VImaj7": (8, (0, 4, 7, 11)),
      "vi": (9, (0, 3, 7)), "vi7": (9, (0, 3, 7, 10)), "VI7": (9, (0, 4, 7, 10)), "VII": (10, (0, 4, 7)), "viio7": (11, (0, 3, 6, 9)), "#ivo7": (6, (0, 3, 6, 9))}
CASA = {"menor": 50, "maior": 53}   # tom da casa: re menor e fa maior usam as mesmas notas, entao um trecho entra no outro sem tropeco


def abre(ac, tom, lo, hi, n, ant=None):
    """escolhe n notas do acorde entre lo e hi andando o minimo desde o acorde anterior"""
    r, iv = AC[ac]
    cl = [(tom + r + i) % 12 for i in iv]
    pode = [m for m in range(lo, hi + 1) if m % 12 in cl]
    alma = {cl[1], cl[-1]} if len(cl) > 3 else {cl[1]}
    melhor = None
    for c in combinations(pode, min(n, len(pode))):
        if any(b - a < 3 for a, b in zip(c, c[1:])):
            continue
        s = {m % 12 for m in c}
        nota = 3 * len(alma - s) + (len(c) - len(s)) + .02 * abs(np.mean(c) - (lo + hi) / 2)
        if ant is not None and len(ant) == len(c):
            nota += .22 * sum(abs(a - b) for a, b in zip(c, ant)) / len(c)
        if melhor is None or nota < melhor[0]:
            melhor = (nota, c)
    return list(melhor[1]) if melhor else pode[:n]


def baixo(ac, tom, lo=28, hi=40):
    m = (tom + AC[ac][0]) % 12
    return next(k for k in range(lo, hi + 12) if k % 12 == m)


def grau(tom, escala, k):
    """k-esima nota da escala a partir do tom"""
    return tom + 12 * (k // 7) + escala[k % 7]


def cola(m, ac, tom):
    """leva a nota para o vizinho mais perto que faz parte do acorde"""
    r, iv = AC[ac]
    cl = {(tom + r + i) % 12 for i in iv}
    return next(m + d for d in (0, -1, 1, -2, 2, -3, 3) if (m + d) % 12 in cl)


def passa(m, ac, tom):
    """nota de passagem: so conserta quando raspa em meio tom com o acorde"""
    r, iv = AC[ac]
    cl = {(tom + r + i) % 12 for i in iv}
    if m % 12 in cl:
        return m
    if (m + 1) % 12 in cl and AC[ac][1][1] == 4 and (m + 1 - tom - r) % 12 == 4:
        return m + 1
    return m


def compassos(de, ate, marcos, bpm, tempos=4):
    """compassos que caem exatamente em cada marco (corte importante), mudando o andamento o minimo"""
    P = [de] + sorted(m for m in marcos if de + .6 < m < ate - .6) + [ate]
    C = []
    for a, b in zip(P, P[1:]):
        T = max(1, round((b - a) * bpm / 60))
        q = (b - a) / T
        L = [tempos] * (T // tempos)
        r = T % tempos
        if r == 1 and L:
            L[-1] += 1
        elif r:
            L.append(r)
        t = a
        for j, k in enumerate(L):
            C.append(dict(t=t, b=q, nb=k, marco=j == 0))
            t += k * q
    for i, c in enumerate(C):
        c["i"], c["N"] = i, len(C)
    return C


class Folha:
    """papel de musica: guarda as notas"""

    def __init__(self, semente):
        self.ev = []
        self.r = np.random.default_rng(semente)

    def n(self, t, inst, nota, d, f):
        self.ev.append((float(t), inst, int(nota), float(d), float(f)))

    def ac(self, t, inst, notas, d, f, rola=0.):
        for k, m in enumerate(notas):
            self.n(t + k * rola, inst, m, d, f)

    def um(self, L):
        return L[int(self.r.integers(len(L)))]


def _prog(F, opcoes, C, cada=1):
    P = F.um(opcoes)
    return [P[(c["i"] // cada) % len(P)] for c in C]


# ---------- climas ----------
def curioso(F, C, tom, fo):
    """anda na ponta dos pes: pizzicato, marimba e madeiras. E o clima-base do canal"""
    H = _prog(F, [["i", "IV", "i", "VII"], ["i", "III", "IV", "v"], ["i", "i", "VI", "VII"], ["i", "VII", "IV", "i"]], C)
    esc = MENOR if "VI" in H else DORICO
    v, pd = None, None
    des = F.um([[0, 2, 1, 3, 2, 1, 3, 1], [0, 1, 2, 1, 3, 1, 2, 1], [0, 2, 3, 2, 1, 2, 3, 2]])
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        v = abre(h, tom, 60, 79, 4, v)
        pd = abre(h, tom, 53, 67, 2, pd)
        g = baixo(h, tom)
        for q, k, w in ((0, 0, .75), (1.5, 7, .45), (3, 0, .5)):
            if q < c["nb"]:
                F.n(t + q * b, "cellos_pizz", g + 12 + k, b, w * (.6 + .4 * f))
                if q == 0 or f > .5:
                    F.n(t + q * b, "baixo_pizz", g + (k if k < 7 else -5 if g > 33 else 7), b * 1.2, w * (.55 + .4 * f))
        for q in range(c["nb"] * 2):
            if f < .3 and q % 2 and F.r.random() < .5:
                continue
            ap = q % 8 in (0, 3, 6)
            F.n(t + q * b / 2, "marimba", v[des[q % 8] % len(v)], b * .6, (.5 if ap else .3) * (.65 + .35 * f))
        if f > .15:
            F.ac(t, "violas_longo", pd, c["nb"] * b, .2 + .18 * f)
        if f > .3:
            for q in (1.5, 3.5):
                if q < c["nb"]:
                    F.ac(t + q * b, "violas_pizz", [m - 12 if m > 72 else m for m in v[1:3]], b * .5, .28 + .2 * f)
        if f > .38:
            for q in range(c["nb"] * 2):
                F.n(t + q * b / 2, "chocalho_vem" if q % 2 else "chocalho_vai", 0, .2, (.5 if q % 2 else .32) * (.6 + .4 * f))
        if f > .48:
            for q, k in ((.75, "cajon_dedo"), (2.5, "cajon_dedo"), (0, "tambor_mao_seco"), (2.75, "tambor_mao_seco")):
                if q < c["nb"]:
                    F.n(t + q * b, k, 0, .3, .4 + .25 * f)
        if f > .33 and i % 8 == 4:
            F.n(t + b * .5, "vibrafone", v[-1], b * 3, .4)
            F.n(t + b * 2, "vibrafone", v[-2], b * 3, .32)
        if f > .4 and i % 4 == 3 and c["nb"] >= 4:
            inst = "clarinete_curto" if i % 8 == 3 else "fagote_curto"
            base = tom + (12 if inst[0] == "c" else 0)
            for k, d in enumerate(F.um([(4, 5, 6, 7), (7, 6, 4, 5), (2, 4, 3, 4)])):
                F.n(t + (2 + k * .5) * b, inst, (cola if k == 3 else passa)(grau(base, esc, d), h, tom), b * .4, .42 + .08 * k)
        if f > .72:
            for q in range(c["nb"] * 4):
                F.n(t + q * b / 4, "violinos_curto", v[-1] + (12 if v[-1] < 74 else 0), .12, (.42 if q % 4 == 0 else .22) * f)


def misterio(F, C, tom, fo):
    """espaco vazio e pergunta no ar: cordas paradas, harpa, tacas de cristal"""
    H = _prog(F, [["i9", "VImaj7", "iv6", "Vsus"], ["i", "bIImaj7", "i9", "iv6"], ["i9", "iv6", "VImaj7", "bIImaj7"]], C, 2)
    v = None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        v = abre(h, tom, 55, 70, 3, v)
        g = baixo(h, tom)
        F.n(t, "baixo_longo", g, d * 1.05, .3 + .2 * f)
        F.n(t, "cellos_longo", g + 12 + (7 if i % 2 else 0), d * 1.05, .24 + .22 * f)
        F.ac(t + (.06 if i % 2 else 0), "violas_longo", v[:2] if f < .5 else v, d * 1.05, .18 + .22 * f)
        if i % 2 == 0:
            arp = abre(h, tom, 50, 86, 6)
            for k, m in enumerate(arp):
                F.n(t + k * b / 2, "harpa", m, d, (.42 - .03 * k) * (.7 + .3 * f))
        else:
            F.n(t + b * F.um([1, 1.5, 2]), "tacas", F.um([m for m in range(75, 88) if (m - tom) % 12 in (7, 2, 0, 3)]), 4.5, .35 + .2 * f)
        if i % 4 == 2 and f > .2:
            F.n(t + b * 1.5, "vibrafone", v[-1] + 12, 4, .36)
            F.n(t + b * 2.5, "vibrafone", v[-2] + 12, 4, .28)
        if i % 4 == 0:
            F.ac(t, "piano", [g + 12, g + 24], d, .28 + .15 * f)
        if f > .45 and i % 2 == 0:
            F.n(t, "bumbo", 0, 2.5, .25 + .2 * f)
        if f > .4 and i % 8 == 6:
            F.n(t, "prato_arco", 0, 5, .4)
        if f > .6:
            F.n(t, "violinos_tremolo", v[-1] + 12, d, .16 + .2 * f)


def suspense(F, C, tom, fo):
    """aperta ate o fim do trecho: o que vem depois tem de merecer"""
    N = len(C)
    for c in C:
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d, p = c["nb"] * b, (c["i"] + 1) / N
        f = min(1., f * (.55 + .6 * p))
        g = baixo("i", tom)
        sobe = int(p * 5.99) if N > 2 else 2 + i
        F.n(t, "cellos_tremolo", g + 12, d, .2 + .5 * f)
        F.n(t, "baixo_longo", g, d, .25 + .4 * f)
        F.ac(t, "violas_tremolo", [tom + 7 + sobe, tom + 10 + sobe], d, .16 + .45 * f)
        if p > .5:
            F.n(t, "violinos_tremolo", tom + 24 + sobe, d, .12 + .4 * f)
        for q in range(c["nb"] * 2):
            F.n(t + q * b / 2, "violinos_pizz" if q % 2 == 0 else "bloco", tom + 24 if q % 2 == 0 else 0, .2, (.3 + .3 * f) * (1 if q % 2 == 0 else .7))
        F.n(t, "bumbo", 0, 1.5, .35 + .35 * f)
        F.n(t + b * .5, "bumbo", 0, 1.5, .22 + .3 * f)
    fim = C[-1]["t"] + C[-1]["nb"] * C[-1]["b"]
    if fim - C[0]["t"] > 3.2:
        F.n(fim - 2., "timpano_rufo", baixo("i", tom, 41, 52), 1.98, .4 + .4 * fo(fim))
        F.ev.append((fim - 2.05, "prato_sobe", 0, 2.05, .4 + .35 * fo(fim)))


def tensao(F, C, tom, fo):
    """correndo contra o tempo: cordas curtas e tambor"""
    H = _prog(F, [["i", "VI", "i", "bII"], ["i", "iv", "VI", "V"], ["i", "i", "VI", "VII"]], C, 2)
    ost = F.um([[0, 0, 12, 0, 0, 7, 0, 0, 12, 0, 3, 0, 0, 7, 5, 3], [0, 0, 0, 7, 0, 0, 8, 7, 0, 0, 0, 3, 0, 0, 5, 3]])
    v = None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        g = baixo(h, tom)
        v = abre(h, tom, 57, 74, 3, v)
        for q in range(c["nb"] * 4):
            ap = q % 16 in (0, 3, 6, 8, 11, 14)
            if f < .35 and not ap and q % 2:
                continue
            k = ost[q % 16]
            if AC[h][1][1] == 4:
                k = {3: 4, 8: 9}.get(k, k)
            F.n(t + q * b / 4, "cellos_curto", g + 12 + k, b * .2, (.72 if ap else .42) * (.6 + .4 * f))
            if ap and f > .3:
                F.n(t + q * b / 4, "baixo_curto", g, b * .3, .55 * (.6 + .4 * f))
        for q in range(c["nb"]):
            if f > .4:
                F.ac(t + (q + .5) * b, "violas_curto", v[:2], b * .3, .4 * (.6 + .5 * f))
        for q, k, w in ((0, "bumbo", .8), (2.5, "bumbo", .55), (1, "tom", .45), (1.75, "tom", .35), (3, "tom", .55), (3.5, "tambor_mao", .45)):
            if q < c["nb"] and f > .25:
                F.n(t + q * b, k, 0, 1., w * (.55 + .45 * f))
        if i % 2 == 0 and f > .45:
            F.n(t, "trompa_longo", g + 24 if g < 36 else g + 12, d * 1.8, .35 + .35 * f)
            F.n(t, "trombone_longo", g + 12, d * 1.8, .3 + .4 * f)
        if f > .65:
            for q in range(c["nb"] * 2):
                F.n(t + q * b / 2, "violinos_curto", (cola if q % 2 == 0 else passa)(grau(tom + 12, MENOR, (i % 4) * 2 + q % 4), h, tom), b * .3, .36 * f)
            if c["nb"] >= 4:
                F.n(t + 3 * b, "caixa", 0, .4, .4 * f)
        if c["marco"] and i and f > .4:
            F.n(t, "prato", 0, 4, .35 + .4 * f)


def epico(F, C, tom, fo):
    """a grande revelacao: orquestra inteira"""
    H = _prog(F, [["i", "VI", "III", "VII"], ["i", "VII", "VI", "VII"], ["VI", "VII", "i", "i"]], C)
    v, w = None, None
    mel = F.um([[7, None, 9, 8, 7], [4, 7, 8, 7, 9], [9, 8, 7, 4, None]])
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        g = baixo(h, tom)
        v, w = abre(h, tom, 57, 72, 3, v), abre(h, tom, 69, 84, 3, w)
        F.n(t, "baixo_longo", g, d * 1.03, .5 + .4 * f)
        F.ac(t, "cellos_longo", [g + 12, g + 19 if g < 34 else g + 12], d * 1.03, .4 + .4 * f)
        F.ac(t, "violas_longo", v, d * 1.03, .35 + .4 * f)
        F.ac(t, "violinos_longo", w[1:], d * 1.03, .28 + .35 * f)
        F.ac(t, "trombone_longo", [m - 12 for m in v[:2]], d, .3 + .35 * f)
        F.n(t, "tuba_longo", g + 12 if g < 34 else g, d, .3 + .35 * f)
        m = mel[i % len(mel)]
        if m is not None:
            mm = cola(grau(tom, MENOR, m), h, tom)
            F.n(t, "trompa_longo", mm, d * .98, .5 + .4 * f)
            if f > .55:
                F.n(t, "violinos_longo", mm + 12, d * .98, .4 + .4 * f)
        for q, x in ((0, .8), (2.5, .5), (3, .6)):
            if q < c["nb"]:
                F.n(t + q * b, "timpano", min(max(g + 12, 41), 56), 1.6, x * (.5 + .5 * f))
        F.n(t, "bumbo", 0, 2.5, .5 + .4 * f)
        for q in range(c["nb"] * 2):
            F.n(t + q * b / 2, "violas_curto", v[q % 3], b * .3, (.45 if q % 2 == 0 else .3) * (.5 + .5 * f))
        if i % 8 == 0:
            F.n(t, "prato", 0, 5, .5 + .4 * f)
        if i % 4 == 3 and f > .4:
            F.ev.append((t + d - min(d, 2.), "prato_sobe", 0, min(d, 2.), .35 + .3 * f))


def emocao(F, C, tom, fo):
    """gente e bicho de verdade: piano e cordas"""
    H = _prog(F, [["VI", "III", "VII", "i"], ["i", "VI", "III", "VII"], ["III", "VII", "VI", "VI"]], C)
    v, pd = None, None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        g = baixo(h, tom, 33, 45)
        v, pd = abre(h, tom, 62, 79, 3, v), abre(h, tom, 53, 67, 3, pd)
        tr = AC[h][1][1]
        esq = [0, 7, 12, 12 + tr, 12 + 7, 12 + tr, 12, 7]
        for q in range(c["nb"] * 2):
            F.n(t + q * b / 2, "piano", g + esq[q % 8], d - q * b / 2 + .3, (.42 if q == 0 else .26) * (.7 + .4 * f))
        for q, m in F.um([[(0, 2), (3, 1)], [(0, 1), (2, 2)], [(1, 2), (2.5, 1), (3, 0)], [(0, 2)]]):
            if q < c["nb"]:
                F.n(t + q * b, "piano", v[m] + (12 if v[m] < 70 else 0), b * 3, .38 + .2 * f)
        F.n(t, "cellos_longo", g if g > 35 else g + 12, d * 1.05, .2 + .3 * f)
        F.ac(t, "violas_longo", pd[:2], d * 1.05, .14 + .22 * f)
        if f > .45:
            F.ac(t, "violinos_longo", v[1:], d * 1.05, .12 + .22 * f)
        if f > .5 and i % 4 in (1, 2):
            F.n(t + b, "oboe_longo" if i % 8 < 4 else "flauta_longo", v[-1] if v[-1] > 70 else v[-1] + 12, b * 2.8, .4)
        if i % 4 == 0:
            for k, m in enumerate(abre(h, tom, 57, 88, 5)):
                F.n(t + k * .11, "harpa", m, d, .28)


def comedia(F, C, tom, fo):
    """bumbo de circo sem circo: tuba e fagote no tempo, pizzicato no contratempo, clarineta conversando"""
    H = _prog(F, [["I", "I", "V7", "I"], ["I", "vi", "ii7", "V7"], ["I", "#ivo7", "V7", "I"], ["I6", "II7", "V7", "I"]], C)
    v = None
    fr = F.um([[(0, 4), (.5, 5), (1, 7), (2, 4), (3, 2)], [(0, 7), (1, 6), (1.5, 7), (2.5, 9), (3, 7)], [(.5, 2), (1, 4), (1.5, 5), (2, 7), (3.5, 4)]])
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        g = baixo(h, tom, 29, 41)
        v = abre(h, tom, 60, 77, 3, v)
        for q in range(0, c["nb"], 2):
            m = g if q % 4 == 0 else (g + 7 if g + 7 < 46 else g - 5)
            F.n(t + q * b, "fagote_curto", m + 12, b * .5, .55 * (.7 + .3 * f))
            if f > .4:
                F.n(t + q * b, "tuba_curto", m + 12 if m < 34 else m, b * .5, .5 * (.6 + .4 * f))
            else:
                F.n(t + q * b, "baixo_pizz", m, b * .6, .55)
        for q in range(1, c["nb"], 2):
            F.ac(t + q * b, "violas_pizz", v[:2], b * .4, .42 * (.7 + .3 * f))
            F.n(t + q * b, "violinos_pizz", v[2], b * .4, .4 * (.7 + .3 * f))
            if f > .3:
                F.n(t + q * b, "bloco", 0, .2, .4)
        if f > .35:
            quem = ("clarinete_curto", 12) if i % 4 < 2 else ("fagote_curto", 0) if i % 8 < 4 else ("xilofone", 12)
            if i % 4 in (0, 1, 2):
                for q, k in (fr if i % 2 == 0 else [(a, k + 1) for a, k in fr[:3]]):
                    if q < c["nb"]:
                        m = (cola if q in (0, 2, 3) else passa)(grau(tom + quem[1], MAIOR, k), h, tom)
                        F.n(t + q * b, quem[0], m, b * .4, .5 + .12 * (q == 0))
        if i % 4 == 3 and c["nb"] >= 4:
            for k in range(3):
                F.n(t + (2 + k * .5) * b, "tuba_curto" if f > .4 else "fagote_curto", tom - 12 + 3 - k + 12 * (f <= .4), b * .35, .5)
        if f > .55:
            for q in range(c["nb"] * 2):
                F.n(t + q * b / 2 + (b * .08 if q % 2 else 0), "caixa_aro" if q % 4 == 2 else "chocalho_vai", 0, .2, .3 + .2 * f)


def aprontando(F, C, tom, fo):
    """alguem vai fazer besteira e ainda nao sabe: muito silencio entre as notas"""
    pas = F.um([[0, None, 3, None, 6, 7, None, None], [0, None, 3, 5, None, 6, None, 7], [0, 1, None, 3, None, None, 7, 6]])
    for c in C:
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        des = [0, 0, 5, 3][i % 4]
        for q in range(c["nb"] * 2):
            k = pas[q % 8]
            if k is None:
                continue
            F.n(t + q * b / 2, "baixo_pizz", tom - 24 + des + k + (12 if tom - 24 + des + k < 28 else 0), b * .5, .6)
            if f > .3:
                F.n(t + q * b / 2, "fagote_curto", tom + des + k - 12, b * .3, .42)
        if i % 2 and c["nb"] >= 4:
            for q, k in F.um([[(2, 7), (2.5, 6), (3, 3)], [(1.5, 12), (3, 10)], [(2, 3), (3, 7), (3.5, 6)]]):
                F.n(t + q * b, "violinos_pizz" if i % 4 == 1 else "clarinete_curto", tom + 12 + des + k, b * .3, .45)
        F.n(t + b, "triangulo_seco", 0, .2, .4)
        if c["nb"] > 3:
            F.n(t + 3 * b, "bloco_alto" if i % 4 == 3 else "triangulo_seco", 0, .2, .4)
        if f > .5 and i % 4 == 3:
            F.n(t + 2 * b, "vibraslap", 0, 1.8, .4)


def correria(F, C, tom, fo):
    """faltam cinco minutos para a live"""
    H = _prog(F, [["i", "i", "iv", "V7"], ["i", "VI", "ii7", "V7"], ["i", "VII", "VI", "V7"]], C)
    v = None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        g = baixo(h, tom, 29, 41)
        v = abre(h, tom, 60, 77, 3, v)
        an = [0, 7, 12, 7] if i % 2 == 0 else [0, 3 if AC[h][1][1] == 3 else 4, 7, 6]
        for q in range(c["nb"]):
            m = g + an[q % 4]
            F.n(t + q * b, "baixo_pizz", m if m < 50 else m - 12, b * .7, .62)
            F.n(t + q * b, "cellos_curto", m + 12, b * .3, .45)
            F.ac(t + (q + .5) * b, "violas_curto", v[:2], b * .25, .42 + .15 * f)
            F.n(t + (q + .5) * b, "caixa_aro", 0, .2, .45)
        for q in range(c["nb"] * 2):
            F.n(t + q * b / 2, "chocalho_vem" if q % 2 else "chocalho_vai", 0, .15, .45)
        if f > .4:
            k0 = F.um([0, 2, 4])
            sb = 1 if i % 2 == 0 else -1
            for q in range(c["nb"] * 2):
                m = (cola if q % 2 == 0 else passa)(grau(tom + 12, MENOR, k0 + (q if sb > 0 else 7 - q)), h, tom)
                F.n(t + q * b / 2, "violinos_curto" if i % 4 < 2 else "xilofone", m if i % 4 < 2 else m + 12, b * .3, .4 + .15 * f)
        if f > .5 and i % 4 == 3:
            F.n(t + 2 * b, "catraca", 0, .7, .4)
        if c["marco"]:
            F.n(t, "timpano", 41, 1.4, .6)
            F.n(t, "tuba_curto", g + 12 if g < 34 else g, b * .5, .6)


def samba(F, C, tom, fo):
    """batucada: surdo, caixa, tamborim, agogo e chocalho"""
    H = _prog(F, [["I6", "VI7", "ii7", "V7"], ["I6", "I6", "ii7", "V7"], ["vi7", "ii7", "V7", "I6"]], C)
    tel = [1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0]
    ago = "a.a.bb.a.a.b.bb."
    v = None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        g = baixo(h, tom, 29, 41)
        v = abre(h, tom, 62, 79, 3, v)
        for q in range(c["nb"]):
            F.n(t + q * b, "bumbo", 2 if q % 2 == 0 else 0, .35 if q % 2 == 0 else 1.2, (.45 if q % 2 == 0 else .8) * (.65 + .35 * f))
            F.n(t + q * b, "baixo_pizz", g if q % 2 == 0 else (g + 7 if g < 36 else g - 5), b * .7, .6)
        if c["nb"] >= 4 and i % 2:
            F.n(t + 3.75 * b, "bumbo", 5, .3, .5)
        for q in range(c["nb"] * 4):
            u = t + q * b / 4 + (b * .02 if q % 2 else 0)
            F.n(u, "chocalho_vem" if q % 2 else "chocalho_vai", 0, .1, (.6 if q % 4 == 2 else .4) * (.7 + .3 * f))
            if f > .25:
                F.n(u, "caixa", 0, .12, (.4 if q % 8 in (0, 3, 6) else .16) * (.6 + .4 * f))
            if f > .35 and tel[q % 16]:
                F.n(u, "tamborim_mao", 9, .15, .55)
            if f > .45 and ago[q % 16] != ".":
                F.n(u, "agogo_alto" if ago[q % 16] == "a" else "agogo_baixo", 0, .3, .45)
            if f > .2 and tel[(q + 2) % 16] and q % 2 == 0:
                F.ac(u, "marimba", v[:3], b * .3, .3 + .12 * f)
        if f > .55 and i % 4 in (1, 3):
            for q, k in F.um([[(.5, 4), (.75, 5), (1, 7), (2, 6), (2.5, 4)], [(0, 9), (.75, 7), (1.5, 6), (2, 7), (3, 4)]]):
                F.n(t + q * b, "flauta_curto" if i % 8 < 4 else "clarinete_curto", (cola if q in (0, 1, 2, 3) else passa)(grau(tom + 12, MAIOR, k), h, tom), b * .35, .5)


def epoca(F, C, tom, fo):
    """outros seculos: harpa como lira, tambor de mao, oboe"""
    H = _prog(F, [["i", "i", "VII", "i"], ["i", "bII", "i", "VII"], ["i", "IV", "VII", "i"]], C, 2)
    esc = FRIGIO if "bII" in H else DORICO
    fr = F.um([[(0, 4, 1.5), (1.5, 5, .5), (2, 4, 1), (3, 3, 1)], [(0, 7, 2), (2, 6, .5), (2.5, 5, .5), (3, 4, 1)], [(0, 2, 1), (1, 3, .5), (1.5, 4, 2)]])
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        g = baixo(h, tom, 36, 48)
        F.n(t, "cellos_longo", g, d * 1.04, .26 + .15 * f)
        F.n(t, "violas_longo", g + 7 if g + 7 > 47 else g + 19, d * 1.04, .2 + .12 * f)
        tr = AC[h][1][1]
        for q, k in enumerate([0, 7, 12, 12 + tr, 19, 12 + tr, 12, 7]):
            if q < c["nb"] * 2 and (f > .3 or q % 2 == 0):
                F.n(t + q * b / 2, "harpa", g + 12 + k, b * 2, (.5 if q == 0 else .34) * (.75 + .25 * f))
        if f > .28:
            for q, k, w in ((0, "tambor_mao", .6), (1.5, "tambor_mao_seco", .4), (2, "tambor_mao_seco", .35), (3, "tambor_mao", .42), (3.5, "tambor_mao_seco", .3)):
                if q < c["nb"]:
                    F.n(t + q * b, k, 0, 1.2, w * (.6 + .4 * f))
        if f > .5:
            for q in range(c["nb"]):
                F.n(t + (q + .5) * b, "pandeirola", 0, .3, .35)
        if f > .33 and i % 4 in (1, 2):
            for q, k, l in fr:
                if q < c["nb"]:
                    F.n(t + q * b, "oboe_longo" if i % 8 < 4 else "flauta_longo", (cola if q in (0, 2) else passa)(grau(tom + 12, esc, k), h, tom), l * b * .95, .42)


def espaco(F, C, tom, fo):
    """tamanho e distancia: notas longas e altas, chao grave"""
    H = _prog(F, [["Iadd9", "II", "Iadd9", "vi7"], ["Iadd9", "vi7", "IVadd9", "II"]], C, 2)
    v = None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        v = abre(h, tom, 57, 74, 3, v)
        F.n(t, "baixo_longo", baixo("I", tom), d * 1.05, .3 + .2 * f)
        F.n(t, "cellos_longo", baixo("I", tom) + 12, d * 1.05, .22 + .2 * f)
        F.ac(t, "violas_longo", v, d * 1.05, .16 + .22 * f)
        F.n(t, "violinos_longo", v[-1] + 12, d * 1.05, .13 + .22 * f)
        if i % 2 == 0:
            F.n(t + b, "vibrafone_arco", v[1] + 12, 5.5, .4)
            F.n(t + b * 2.5, "tacas", v[-1] + 12 if v[-1] > 66 else v[-1] + 24, 4.5, .35)
        for q, k in F.um([[(1, 2), (2.5, 1)], [(.5, 0), (2, 2), (3, 1)], [(2, 2)]]):
            if q < c["nb"]:
                F.n(t + q * b, "piano", v[k] + 12, d, .26 + .15 * f)
        if i % 4 == 0:
            F.n(t, "bumbo_ronco" if i % 8 else "gongo", 0, 5, .3 + .2 * f)


def tecnico(F, C, tom, fo):
    """explicando como funciona: pulso claro que nao disputa com a fala"""
    H = _prog(F, [["I", "I", "VII", "IV"], ["i7", "IV", "i7", "VII"], ["I", "IV", "I", "VII"]], C, 2)
    a, k2 = F.um([([0, 2, 1, 3], 3), ([0, 1, 3, 2], 5)])
    v = None
    for c, h in zip(C, H):
        t, b, i, f = c["t"], c["b"], c["i"], fo(c["t"])
        d = c["nb"] * b
        v = abre(h, tom, 62, 81, 4, v)
        g = baixo(h, tom)
        for q in range(c["nb"] * 4):
            if (q * k2) % 8 in (0, 3, 6) or (f > .55 and q % 2 == 0):
                F.n(t + q * b / 4, "marimba" if q % 2 == 0 else "kalimba", v[a[q % 4]], b * .5, (.46 if q % 4 == 0 else .3) * (.7 + .3 * f))
        for q in (0, 2.5):
            if q < c["nb"]:
                F.n(t + q * b, "baixo_pizz", g, b, .55 if q == 0 else .4)
        if f > .3:
            for q in range(c["nb"] * 2):
                F.n(t + q * b / 2, "chocalho_vem" if q % 2 else "chocalho_vai", 0, .15, .35 if q % 2 else .22)
        if f > .4:
            for q, k in ((0, "cajon_grave"), (1, "cajon_dedo"), (2.5, "cajon_grave"), (3, "cajon_dedo")):
                if q < c["nb"]:
                    F.n(t + q * b, k, 0, .3, .42)
        if f > .2:
            F.ac(t, "violas_longo", [m - 12 for m in v[1:3]], d * 1.04, .16 + .12 * f)
        if i % 4 == 2 and f > .35:
            F.n(t + b, "vibrafone", v[-1], b * 3, .34)


# clima: quem compoe, andamento de base, tom da casa
CLIMAS = {"curioso": (curioso, 98, "menor"), "misterio": (misterio, 64, "menor"), "suspense": (suspense, 84, "menor"), "tensao": (tensao, 126, "menor"), "epico": (epico, 88, "menor"), "emocao": (emocao, 68, "menor"),
          "comedia": (comedia, 112, "maior"), "aprontando": (aprontando, 94, "menor"), "correria": (correria, 150, "menor"), "samba": (samba, 104, "maior"), "epoca": (epoca, 78, "menor"), "espaco": (espaco, 54, "maior"), "tecnico": (tecnico, 108, "maior")}


def assinatura(F, t, canal="dark", fim=False, b=.42):
    """cinco notas da casa. No comeco ficam em pergunta; no fim, a ultima nota responde.
    Canal Dark: sobe e para fora do repouso. Ze Banana: sobe, erra uma nota (ele sempre erra) e conserta no fim."""
    T = CASA["menor" if canal == "dark" else "maior"]
    if canal == "dark":
        L = [7, 12, 10, 14, 12] if fim else [7, 12, 10, 15, 14]
        for k, n in enumerate(L):
            u = t + k * b
            d = 3.5 if k == 4 else b * (.9 if k < 3 else .55)   # a penultima sai de cena antes da ultima, para nao embolar
            F.n(u, "vibrafone", T + n + 12, d, .62 if k == 4 else .5)
            F.n(u, "piano", T + n + 12, d, .5)
            F.n(u, "harpa", T + n, d, .5)
            F.n(u, "violinos_pizz", T + n + 12, b, .4)
        u = t + 4 * b
        F.ac(u, "violas_longo", [57, 66] if fim else [57, 62], 3.4, .32)   # fim: re maior, em casa. Comeco: la suspenso, em pergunta
        F.n(u, "cellos_longo", 50 if fim else 45, 3.4, .36)
        F.n(u, "baixo_pizz", 38 if fim else 33, 2.4, .62)
        return 4 * b + 2.6
    for k, n in enumerate([0, 4, 7]):
        F.n(t + k * b * .75, "fagote_curto", T + n, b * .5, .6)
        F.n(t + k * b * .75, "violas_pizz", T + n + 12, b * .5, .45)
    u = t + 3 * b * .75 + b * .5
    F.n(u, "fagote_curto", T + 6, b * .5, .8)
    F.n(u, "tuba_curto", T + 6 - 12, b * .5, .7)
    if fim:
        for k, (n, i2) in enumerate(((7, "clarinete_curto"), (12, "clarinete_curto"))):
            F.n(u + (1.5 + k * .5) * b, i2, T + n + 12, b * .4, .6)
            F.n(u + (1.5 + k * .5) * b, "xilofone", T + n + 12, b * .4, .5)
        F.n(u + 3 * b, "tuba_curto", T - 12, b * .5, .75)
        F.n(u + 3 * b, "baixo_pizz", T - 12 - 12 + 12, b, .7)
        return u + 3.6 * b - t
    return u + b - t


def compoe(trechos, dur, canal="dark", semente=1, relato=None):
    """trechos: [{clima, de, ate, forca (numero ou [comeco, fim]), marcos, fecho, assina, tom, bpm}]. Devolve a trilha estereo.
    fecho: 'segue' (a ultima nota soa e some), 'seco' (corta no instante), 'nota' (termina no acorde de repouso)."""
    banda = Banda(semente)
    total = np.zeros((int(round(dur * SR)), 2), np.float32)
    info = []
    for k, s in enumerate(trechos):
        de, ate = float(s["de"]), float(min(s["ate"], dur))
        fn, bpm, modo = CLIMAS[s["clima"]]
        fo_ = s.get("forca", .5)
        a, z = fo_ if isinstance(fo_, (list, tuple)) else (fo_, fo_)
        fo = lambda t, a=a, z=z, de=de, ate=ate: a + (z - a) * min(1, max(0, (t - de) / max(ate - de, .1)))
        F = Folha(semente * 100 + k * 7 + int(s.get("semente", 0)))
        ini = de
        tom = CASA[modo] + s.get("tom", 0)
        if s.get("assina"):
            ini = de + assinatura(F, de, canal, fim=s["assina"] == "fim")
        C = compassos(ini, ate, s.get("marcos", []), s.get("bpm", bpm)) if ate - ini > .8 else []
        if C:
            fn(F, C, tom, fo)
        fecho = s.get("fecho", "segue")
        if fecho == "nota":
            q = "I" if modo == "maior" else "i"
            F.ac(ate, "piano", [baixo(q, tom) + 12, *abre(q, tom, 55, 74, 3)], 3.5, .42)
            F.ac(ate, "violas_longo", abre(q, tom, 55, 70, 2), 2.6, .26)
            F.n(ate, "cellos_pizz", baixo(q, tom) + 12, 1.5, .6)
            F.n(ate, "baixo_pizz", baixo(q, tom), 2, .6)
        cauda, pre = 5., min(.6, de)          # pre: a corda comeca a soar um pouco antes do tempo, como musico de verdade
        ev = [(t - de + pre, *r) for t, *r in F.ev]
        seco, molhado = banda.toca(ev, ate - de + pre + cauda)
        y = seco + molhado
        if fecho == "seco":
            c = int((ate - de + pre) * SR)
            m = int(.03 * SR)
            r = np.ones(len(y), np.float32)
            r[c - m:c] = np.linspace(1, 0, m)
            r[c:] = 0
            y = seco * r[:, None] + molhado * np.maximum(r, .5 * np.exp(-np.maximum(np.arange(len(y)) - c, 0) / (.35 * SR)).astype(np.float32))[:, None]
        alvo = -24 + 9 * ((a + z) / 2 - .5) + s.get("nivel", 0)
        n = lufs(y[int(pre * SR): int((ate - de + pre) * SR)])
        y *= float(lin(alvo - n))
        y = beiras(y, .006, .3)
        if s.get("entra"):
            e = int((s["entra"] + pre) * SR)
            y[:e] *= (np.sin(np.linspace(0, np.pi / 2, e)) ** 2)[:, None].astype(np.float32)
        i = int((de - pre) * SR)
        m = min(len(y), len(total) - i)
        total[i:i + m] += y[:m]
        info.append(dict(clima=s["clima"], de=round(de, 2), ate=round(ate, 2), notas=len(F.ev), compassos=[round(c["t"], 2) for c in C if c["marco"]], andamento=[round(60 / c["b"], 1) for c in C if c["marco"]]))
    if relato is not None:
        relato.extend(info)
    return total
