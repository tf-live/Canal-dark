"""Musica original do filme da Starship: composta e tocada aqui, casada com os acontecimentos da tela.
uso: trilha_star.py saida.wav [ini fim]"""
import sys, json, os
import numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from inst_star import *
import unicodedata, re
SD = '/home/claude/work/starship'; BL = json.load(open(SD + '/audio/tempos.json')); TOTAL = BL['dur']; BL = BL['blocos']; PAL = json.load(open(SD + '/audio/palavras.json')); ABRE = (58.333, 62.833)
def _norm(t): t = unicodedata.normalize('NFD', str(t).lower()); return re.sub(r'[^a-z0-9]', '', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))
def p(b, palavra, n=1, fim=False):
    al = _norm(palavra); k = 0
    for w, a, z in PAL[b]:
        if (_norm(w) == al) if len(al) <= 2 else _norm(w).startswith(al):
            k += 1
            if k == n: return z if fim else a
    raise KeyError((b, palavra, n))
AC = {'Dm': (50, 53, 57), 'Bb': (46, 50, 53), 'F': (41, 45, 48), 'C': (48, 52, 55), 'Gm': (43, 46, 50), 'A': (45, 49, 52), 'Am': (45, 48, 52), 'G': (43, 47, 50), 'Em': (40, 43, 47), 'D': (50, 54, 57), 'Dsus': (50, 55, 57), 'Csus': (48, 53, 55), 'Asus': (45, 50, 52), 'Bb9': (46, 53, 60), 'F9': (41, 48, 55), 'E': (40, 44, 47), 'C7': (48, 52, 58)}
def baixa(n): r = AC[n][0] % 12; return 36 + (r - 0 if r < 9 else r - 12)       # raiz entre 33 e 44
def meio(n, c=58):
    """acorde fechado perto de c, para as vozes andarem pouco"""
    return tuple(sorted(int(c + ((m - c + 6) % 12) - 6) for m in AC[n]))
EP = ['Dm', 'Bb', 'F', 'C']; GL = ['F', 'C', 'Dm', 'Bb']; MI = ['Dm', 'Bb', 'Gm', 'A']; MA = ['Bb', 'F', 'C', 'Dm']
TEMA = {'EP': [[(62, 1.5), (69, 1.5), (67, 1)], [(65, 1.5), (67, .5), (65, 1), (62, 1)], [(72, 2), (69, 1), (65, 1)], [(67, 3), (64, 1)]], 'GL': [[(69, 1.5), (72, 1.5), (77, 1)], [(76, 1.5), (74, .5), (72, 1), (67, 1)], [(69, 1.5), (74, 1.5), (72, 1)], [(70, 1), (72, 1), (74, 2)]], 'MA': [[(70, 1.5), (74, 1.5), (77, 1)], [(72, 3), (69, 1)], [(67, 1.5), (72, 1.5), (76, 1)], [(74, 3), (72, 1)]]}
M = Pista(TOTAL)
def trecho(a, z, bpm, prog, bt=4, pad=0, esc=0, coro=0, corou=0, baixo=0, bx='longo', spi=0, sp='16', arp=0, ar='dedo', arr=8, pz=0, pzz='pah', bat=None, bv=1., tema=None, tv=0, ti='trompa', tr=0, alto=0, met=0, cresc=None, sai=.25, sem=0, rev=.25, ent=0):
    """um trecho com pulso proprio. cresc=(g0, g1): volume de ponta a ponta"""
    b = 60 / bpm; k = 0; t = a; G_ = lambda t_: 1. if cresc is None else cresc[0] + (cresc[1] - cresc[0]) * min(1, max(0, (t_ - a) / max(.1, z - a))) ** 1.4
    while t < z - .04:
        n = prog[k % len(prog)]; d = min(bt * b, z - t); g = G_(t); ch = meio(n); r = baixa(n); fim_ = t + bt * b >= z - .04; s = sai if fim_ else .5
        if pad: M.por(t, naipe('corda', ch + (ch[0] + 12,), d, pad * g, .30 if k or ent == 0 else ent, s + .25, 5, 10, .0025, .9, sem + k), 1, rev)
        if esc: M.por(t, naipe('escura', (r + 12, r + 19), d, esc * g, .25, s + .2, 4, 8, .002, .6, sem + k), 1, rev)
        if coro: M.por(t, naipe('coro', tuple(x + 12 for x in ch), d, coro * g, .35, s + .35, 5, 13, .0035, 1., sem + k), 1, .45)
        if corou: M.por(t, naipe('coro_u', tuple(x + 12 for x in ch[:2]) + (ch[2],), d, corou * g, .45, s + .4, 5, 12, .003, 1., sem + k), 1, .5)
        if met: M.por(t, naipe('metal', (r + 12, r + 19, r + 24, ch[1] + (0 if ch[1] > 54 else 12)), d * .94, met * g, .05, s, 4, 9, .0015, .8, sem + k, 'metal2', .5), 1, .3)
        if baixo:
            if bx == 'longo': M.por(t, baixo_s(r, d, baixo * g, 300), 1, .05)
            else:
                pa = {'8': [(i * .5, .42, 0, 1. if i % 2 == 0 else .8) for i in range(int(bt * 2))], 'p': [(i, .7, 0, 1.) for i in range(int(bt))], 'gal': [q for i in range(int(bt)) for q in ((i, .3, 0, 1.), (i + .5, .16, 0, .7), (i + .75, .16, 0, .8))], 'bossa': [(0, .9, 0, 1.), (1.5, .4, 7, .8), (2, .9, 7, .9), (3.5, .4, 0, .8)], 'anda': [(0, .9, 0, 1.), (1, .5, 7, .8), (2, .9, 12, .9), (3, .5, 7, .8)], 'groove': [(0, .7, 0, 1.), (.75, .2, 0, .7), (1.5, .4, 7, .8), (2, .6, 0, .9), (3, .3, 12, .7), (3.5, .3, 7, .8)]}[bx]
                for q, dd, iv, vv in pa:
                    if t + q * b < z - .05: M.por(t + q * b, baixo_s(r + iv, dd * b, baixo * vv * g), 1, .04)
        if spi:
            st = {'16': .25, '8': .5, '12': 1 / 3}[sp]; pa = [0, 0, 7, 0, 12, 0, 7, 3 if 'm' in n else 4]; c = r + (12 if r < 40 else 0)
            for i in range(int(bt / st + .01)):
                tt = t + i * st * b
                if tt < z - .03: M.por(tt, spic(c + pa[i % 8] + (12 if alto and (i // 8) % 2 else 0), spi * G_(tt), min(.2, st * b * .8), .25 * (-1) ** i, (k * 16 + i) % 7, 1.25 if i % 4 == 0 else .85), 1, .16)
        if arp:
            st = 4 / arr; c = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]; f_ = dict(dedo=dedo, marimba=marimba, piano=piano, pizz=pizz)[ar]
            for i in range(int(bt / st + .01)):
                tt = t + i * st * b
                if tt < z - .05: M.por(tt, f_(c[i % 8], (1.35 if ar == 'marimba' else 1.) * arp * (1.15 if i % 4 == 0 else .85) * G_(tt), p=.45 * np.sin(i * 1.9 + k)), 1, .30)
        if pz:
            if pzz == 'pah': pa = [(0, (r + 12,), 1.1), (1, ch, .7), (2, (r + 19,), 1.), (3, ch, .7)]
            elif pzz == 'espia': pa = [(0, (r + 24,), 1.), (.5, (r + 24 + (3 if 'm' in n else 4),), .7), (1.5, (r + 31,), .9), (2, (r + 24,), .8), (3, (r + 31,), .8), (3.5, (r + 30,), .7)]
            elif pzz == 'valsa': pa = [(0, (r + 12,), 1.1), (1, ch, .65), (2, ch, .65)]
            else: pa = [(0, ch, .8), (1.5, ch, .7), (2.5, ch, .7), (3, ch, .6)]          # bossa
            for q, ms, vv in pa:
                if t + q * b < z - .05: [M.por(t + q * b, pizz(m_, 1.65 * pz * vv * g / len(ms) ** .5, .25 * (j - 1)), 1, .22) for j, m_ in enumerate(ms)]
        if tema and tv:
            q = 0
            for m_, dd in TEMA[tema][k % 4]:
                tt = t + q * b
                if tt < z - .1:
                    dn = min(dd * b, z - tt); x = naipe(ti, (m_ + tr,), dn * .96, tv * G_(tt), .05, .28, 4, 8, .004, .5, sem + k, 'metal' if ti == 'trompa' else None, .5) if ti in ('trompa', 'corda', 'corda2', 'coro') else dict(piano=piano, dedo=dedo, marimba=marimba)[ti](m_ + tr, tv * G_(tt)); M.por(tt, x, 1, .35)
                q += dd
        if bat:
            for i in range(int(bt * 4)):
                tt = t + i * b / 4
                if tt >= z - .04: break
                q = i / 4; v = bv * G_(tt); e = i % 16
                if bat == 'leve':
                    if e in (0, 10): M.por(tt, bumbo(.30), v, .05)
                    if e in (4, 12): M.por(tt, estalo(.13, i % 3), v, .25)
                    if e % 2 == 0: M.por(tt, chimbal(.022, False, i % 4), v * (1. if e % 4 == 2 else .6), .05)
                elif bat == 'rock':
                    if e in (0, 6, 8): M.por(tt, bumbo(.36), v, .05)
                    if e in (4, 12): M.por(tt, caixa(.17, i % 3), v, .22)
                    if e % 2 == 0: M.por(tt, chimbal(.026, e == 14, i % 4), v, .05)
                elif bat == 'marcha':
                    if e in (0, 8): M.por(tt, bumbo(.30), v, .06)
                    if e in (4, 12): M.por(tt, caixa(.14, 1), v, .2)
                    if e in (6, 7, 14, 15): M.por(tt, caixa(.06, 2), v, .2)
                elif bat == 'taiko':
                    if e in (0, 6, 10): M.por(tt, taiko(.42 if e == 0 else .28, 58. if e == 0 else 74., i % 3), v, .28)
                elif bat == 'taiko2':
                    if e in (0, 3, 6, 8, 11, 14): M.por(tt, taiko(.42 if e in (0, 8) else .24, 56. if e in (0, 8) else 82., i % 3), v, .26)
                    if e in (4, 12): M.por(tt, tom(.16, 150., .4 * (-1) ** k, 2), v, .3)
                elif bat == 'taiko3':
                    M.por(tt, taiko(.44, 56., i % 3) if e % 8 == 0 else tom(.16 if e % 2 == 0 else .10, 120. + 14 * (e % 4), .35 * (-1) ** i, i % 3), v, .24)
                elif bat == 'estalo':
                    if e in (4, 12): M.por(tt, estalo(.12, i % 3), v, .3)
                    if e in (0,): M.por(tt, bumbo(.22), v, .06)
                elif bat == 'bossa':
                    if e % 2 == 0: M.por(tt, chocalho(.030 if e % 4 == 0 else .020, i % 4), v, .1)
                    if e in (0, 6, 12): M.por(tt, estalo(.055, 1), v, .2)
                    if e in (3, 10): M.por(tt, estalo(.045, 2), v, .2)
                    if e in (0, 8): M.por(tt, tom(.10, 78., 0, 1), v, .1)
                elif bat == 'valsa':
                    if i % 12 == 0: M.por(tt, bumbo(.20), v, .08)
                    if i % 12 in (4, 8): M.por(tt, chocalho(.026, i % 4), v, .1)
        t += bt * b; k += 1
hit = lambda t, v=.5, f=44., s=0: M.por(t, baque(v, f, 2.6, s), 1, .22)
def corda_final(t, ch, d=2.6, v=.13): M.por(t, naipe('corda', ch, d, v, .03, 1.6, 6, 10, .003, 1., 5), 1, .4)
def tudo():
    P = p
    # ---------------------------------------------------------------- gancho
    trecho(0, 12.6, 72, MI, pad=.055, corou=.030, esc=.05, baixo=.05, rev=.4, ent=1.6, cresc=(.9, 1.1)); [M.por(t, piano(m_, .075, 3.6, q), 1, .55) for t, m_, q in ((.9, 74, .2), (3.6, 81, -.2), (5.9, 77, .3), (8.2, 79, -.1), (10.5, 76, .2), (11.4, 73, .1))]
    trecho(12.7, 20.6, 116, ['Dm', 'A'], pz=.085, pzz='espia', baixo=.03, bx='p', bat='estalo', bv=.45)
    tf = P(4, 'foguete'); trecho(20.7, 26.9, 116, ['F', 'C', 'Dm', 'Bb'], pz=.08, pzz='pah', arp=.035, ar='marimba', bat='bossa', bv=.8); M.por(tf - 1.5, sobe(1.5, .13, 1), 1, .2); hit(tf, .50); M.por(tf, braam(38, 2.4, .25), 1, .25)
    trecho(tf + .02, 36.1, 92, EP, pad=.05, coro=.035, esc=.05, baixo=.07, spi=.05, sp='8', bat='taiko', bv=.55, cresc=(.75, 1.1))
    tp = P(5, 'pego'); trecho(36.15, tp - .12, 116, EP, pad=.05, met=.035, baixo=.085, bx='8', spi=.075, bat='taiko2', bv=.6, coro=.02, cresc=(.55, 1.25), sai=.06); M.por(tp - 2.2, sobe(2.1, .15, 2), 1, .15); hit(tp + .02, .55, 40.); M.por(tp + .02, naipe('coro', (50, 57, 62, 69), 1.0, .06, .05, 1.2, 6, 12, .003, 1., 3), 1, .6)
    for k in range(13): M.por(51.0 + .5 * k, tique_m(.050, k % 2 == 0), 1, .35)
    M.por(50.95, sub(6.6, 36.7, .10, .5, .5), 1, 0); M.por(51.2, naipe('escura', (38, 45), 5.6, .05, 1., 1., 5, 9, .002, .8, 4), 1, .3); hit(P(6, 'um', 2), .34, 42., 1); M.por(P(6, 'um', 2), piano(38, .20, 3.4), 1, .5); M.por(56.7, sobe(1.62, .10, 3), 1, .15)
    # ---------------------------------------------------------------- 1. gigante
    M.por(62.85, prato(.12, 3.), 1, .2); trecho(62.85, 69.3, 104, EP, pad=.045, arp=.05, baixo=.07, bat='estalo', bv=.6); trecho(69.35, 95.95, 104, EP, pad=.040, arp=.045, baixo=.085, bx='groove', bat='leve', bv=.85, spi=.022, sp='8'); hit(69.36, .30, 46.)
    trecho(96.0, P(9, 'cinco') - .04, 104, ['Dm', 'Bb'], pad=.032, pz=.07, pzz='espia', baixo=.05, bat='estalo', bv=.5); hit(P(9, 'cinco'), .36, 40., 2); trecho(P(9, 'cinco'), 109.35, 104, ['Dm', 'Bb'], esc=.06, baixo=.09, bat='taiko', bv=.5)
    trecho(109.45, 128.1, 78, ['Dm', 'Am', 'Bb', 'F', 'Gm', 'A'], pad=.055, esc=.03, baixo=.055, arp=.045, ar='piano', arr=4, rev=.38); hit(P(10, 'todos', 1), .26, 42., 1)
    trecho(128.25, 137.55, 118, ['F', 'C7', 'C7', 'F'], pz=.10, pzz='pah', arp=.040, ar='marimba', bat='bossa', bv=1.); [M.por(t, pizz(m_, .11), 1, .2) for t, m_ in ((137.0, 65), (137.2, 60), (137.4, 53))]
    trecho(137.6, 145.3, 88, ['Bb', 'C', 'Dm', 'C'], pad=.05, baixo=.06, spi=.028, sp='8', cresc=(.7, 1.15)); M.por(P(12, 'tudo', 1) - 1.4, sobe(1.4, .09, 4), 1, .15); trecho(145.35, 149.0, 88, ['Bb', 'C'], pad=.055, coro=.03, baixo=.08, bat='taiko', bv=.5); hit(P(12, 'tudo', 2), .42, 44., 2)
    # ---------------------------------------------------------------- 2. torre
    trecho(149.15, 164.3, 98, ['Dm', 'Dm', 'Gm', 'A'], pz=.080, pzz='espia', baixo=.075, bx='groove', bat='estalo', bv=.9, pad=.018); hit(P(13, 'torre'), .42, 42., 1); M.por(P(13, 'torre'), pancada_metais((38, 45, 50), .16, .8), 1, .35)
    trecho(164.4, P(15, 'mecazila') - .05, 108, ['Dm', 'C', 'Bb', 'A'], arp=.050, ar='marimba', baixo=.06, bx='anda', pad=.022, bat='leve', bv=.55)
    tm = P(15, 'mecazila'); hit(tm, .50, 38., 3); M.por(tm, braam(36, 1.9, .24), 1, .25); trecho(tm + .02, 192.8, 88, ['Dm', 'Dm', 'Bb', 'C'], met=.030, baixo=.09, bx='p', bat='taiko', bv=.75, esc=.05, spi=.022, sp='8')
    trecho(193.0, 200.6, 112, ['F', 'Bb', 'C', 'F'], arp=.055, ar='dedo', baixo=.07, bx='anda', bat='leve', bv=.7, pad=.02)
    # ---------------------------------------------------------------- 3. estilo
    trecho(200.8, 233.1, 132, EP, baixo=.080, bx='8', bat='rock', bv=.62, spi=.030, sp='8', pad=.024, met=.010); [hit(t, .30, 46., i) for i, t in enumerate((202.35, P(18, 'voo'), P(19, 'voo', 1), P(19, 'voo', 2), P(19, 'voo', 3)))]
    trecho(233.25, 241.1, 120, ['Dm', 'Bb', 'Gm', 'A'], esc=.06, pad=.035, baixo=.07, bx='8', spi=.040, sp='8', cresc=(.7, 1.05)); trecho(241.15, 250.55, 120, ['Dm', 'Bb', 'C', 'A'], pad=.055, met=.055, coro=.040, baixo=.10, bx='8', spi=.085, bat='taiko3', bv=.8, alto=1, cresc=(.75, 1.25), sai=.10); M.por(248.3, sobe(2.3, .16, 5), 1, .15)
    tg = P(21, 'primeira'); hit(250.86, .55, 44.); M.por(250.86, prato(.20, 3.4, 1), 1, .25); M.por(250.86, naipe('metal', (41, 48, 53, 57, 60, 65), 1.5, .13, .03, .9, 5, 10, .002, .9, 2, 'metal2', .3), 1, .4); M.por(250.86, naipe('coro', (65, 69, 72, 77), 1.6, .07, .05, 1.0, 5, 12, .003, 1., 2), 1, .5)
    trecho(252.6, 266.2, 104, ['Dm', 'A', 'Dm', 'A'], pz=.085, pzz='espia', baixo=.075, bx='groove', bat='estalo', bv=.9)
    M.por(266.45, sub(7.6, 36.7, .10, .6, .8), 1, 0); M.por(266.45, naipe('escura', (38, 45, 50), 7.3, .055, .8, 1., 5, 10, .002, .9, 8), 1, .35); [M.por(266.9 + .5 * k, tique_m(.036, k % 2 == 0), 1, .4) for k in range(14)]
    hit(P(23, 'um'), .42, 40., 1); M.por(P(23, 'um'), piano(38, .20, 3.6), 1, .5); M.por(275.2, naipe('coro_u', (57, 62, 65), 2.4, .035, .5, .8, 5, 12, .003, 1., 9), 1, .5)
    trecho(278.2, 286.8, 122, ['F', 'C', 'Dm', 'Bb'], arp=.055, ar='dedo', pz=.075, pzz='pah', bat='bossa', bv=1.1, baixo=.045, bx='anda')
    trecho(286.9, 294.1, 92, ['Dm', 'Bb', 'Gm'], esc=.07, pad=.045, baixo=.09, bat='taiko', bv=.55); trecho(294.2, 305.9, 100, ['Dm', 'C', 'Bb', 'A'], arp=.045, ar='marimba', baixo=.065, bx='groove', bat='estalo', bv=.7, pad=.022)
    # ---------------------------------------------------------------- 4. milagre
    hit(306.02, .36, 44., 2); trecho(306.05, 316.7, 100, EP, pad=.05, baixo=.085, bx='8', spi=.045, sp='8', bat='taiko', bv=.65, coro=.02, cresc=(.8, 1.1)); hit(316.85, .44, 46.); M.por(316.85, prato(.13, 3., 2), 1, .2); trecho(316.85, 321.4, 100, GL, pad=.05, coro=.04, met=.03, baixo=.08, bat='taiko', bv=.55, tema='GL', tv=.05)
    trecho(321.5, 331.9, 112, ['F', 'Dm', 'Bb', 'C'], arp=.050, ar='marimba', arr=8, pad=.030, baixo=.055, bx='anda', bat='leve', bv=.5)
    te = P(29, 'destruido') + .25; trecho(332.0, te - .1, 120, ['Dm', 'Bb', 'Gm', 'A'], esc=.055, baixo=.08, bx='8', spi=.050, sp='16', pad=.025, bat='estalo', bv=.6, cresc=(.7, 1.15)); hit(te, .42, 38., 3); M.por(te + .1, naipe('escura', (38, 45, 53), 2.0, .06, .2, 1., 5, 10, .002, .9, 5), 1, .4)
    M.por(343.6, piano(50, .12, 3.), 1, .5); M.por(343.6, piano(57, .10, 3.), 1, .5); trecho(344.85, 354.6, 104, ['Dm', 'C', 'Bb', 'C'], arp=.042, ar='marimba', baixo=.07, bx='groove', bat='leve', bv=.6, pad=.02)
    M.por(354.75, sub(10.3, 36.7, .10, .6, .8), 1, 0); [M.por(355.0 + .5 * k, tique_m(.040, k % 2 == 0), 1, .4) for k in range(17)]; M.por(355.2, naipe('escura', (38, 45, 53), 8.4, .05, 1., 1., 5, 9, .002, .9, 9), 1, .35); hit(P(31, 'um'), .50, 40., 2); M.por(P(31, 'um'), piano(38, .22, 3.8), 1, .5); M.por(P(31, 'um'), braam(38, 1.2, .14), 1, .3)
    # ---------------------------------------------------------------- 5. emocao
    tv = P(32, 'vazamento'); trecho(365.7, tv - .05, 100, ['Dm', 'Bb'], baixo=.08, bx='8', spi=.045, sp='8', pad=.025, bat='estalo', bv=.6, cresc=(.7, 1.1), sai=.05); hit(tv, .30, 40., 1); M.por(tv + .1, naipe('escura', (38, 44, 50), 4.4, .06, .3, 1.2, 5, 10, .002, .9, 11), 1, .35); [M.por(375.7 + q, pizz(m_, .10), 1, .25) for q, m_ in ((0, 57), (.25, 53), (.5, 50))]
    trecho(377.0, 386.6, 76, GL, pad=.055, baixo=.055, tema='GL', tv=.055, corou=.02, rev=.4); trecho(386.75, 395.2, 108, ['Dm', 'C', 'Bb', 'A'], pz=.075, pzz='espia', baixo=.055, bx='p', bat='estalo', bv=.7, cresc=(.8, 1.1)); M.por(393.2, sobe(2.25, .12, 6), 1, .15)
    TL = 398.57; hit(395.45, .45, 38., 1); M.por(395.45, braam(38, 2.6, .28), 1, .25); trecho(395.45, TL, 116, ['Dm'], bat='taiko3', bv=.75, baixo=.09, bx='8', spi=.06, cresc=(.8, 1.2), sai=.05); hit(TL, .60, 40.); M.por(TL, prato(.24, 3.8, 3), 1, .25); trecho(TL, 405.0, 116, EP, pad=.07, met=.085, coro=.065, baixo=.12, bx='8', spi=.085, bat='taiko2', bv=1., tema='EP', tv=.13, tr=0, alto=1)
    trecho(405.05, 419.7, 124, EP, pad=.045, met=.028, baixo=.095, bx='8', spi=.055, bat='taiko2', bv=.55, coro=.015); 
    ts = P(36, 'liga'); trecho(419.85, 429.3, 112, ['Dm', 'Bb', 'Gm', 'A'], esc=.055, baixo=.08, bx='8', spi=.050, sp='16', bat='taiko', bv=.55, pad=.03, cresc=(.75, 1.2)); M.por(ts - 1.6, sobe(1.6, .09, 7), 1, .1); trecho(429.4, 436.2, 112, ['Dm', 'Bb', 'C'], pad=.045, met=.035, baixo=.09, bx='8', spi=.05, bat='taiko2', bv=.55); 
    trecho(436.35, 445.2, 100, GL, pad=.05, coro=.025, baixo=.075, tema='GL', tv=.060, arp=.03, spi=.03, sp='8'); trecho(445.35, 453.55, 108, ['Dm', 'Bb', 'Gm', 'A'], pad=.045, esc=.05, baixo=.09, bx='8', spi=.055, bat='taiko2', bv=.6, cresc=(.8, 1.15))
    tn = P(39, 'nao'); trecho(453.7, tn - .1, 108, ['Dm', 'Bb'], baixo=.085, bx='8', spi=.055, bat='taiko', bv=.6, pad=.03, sai=.05); hit(tn, .42, 38., 1); M.por(tn, sub(465.3 - tn, 36.7, .11, .2, .6), 1, 0); [M.por(tn + .9 + .86 * k, batimento(.24), 1, .15) for k in range(int((465.4 - tn - .9) / .86))]; M.por(tn + .3, naipe('escura', (38, 45, 51), 465.2 - tn - .3, .055, .8, .8, 5, 10, .002, .9, 12), 1, .35)
    trecho(465.4, 475.0, 100, ['Dm', 'Bb', 'C', 'A'], pad=.035, baixo=.075, bx='8', spi=.045, sp='8', bat='estalo', bv=.6, cresc=(.7, 1.1)); TC = 480.28; trecho(475.05, 479.55, 128, ['Dm', 'A'], pad=.055, met=.05, coro=.045, baixo=.11, bx='8', spi=.09, bat='taiko3', bv=.9, alto=1, cresc=(.7, 1.3), sai=.05); M.por(477.1, sobe(2.45, .17, 8), 1, .12)
    TP = 480.86; hit(TP, .55, 44., 2); M.por(TP, prato(.22, 3.8, 4), 1, .25); trecho(TP, 489.6, 104, GL, pad=.06, met=.055, coro=.055, baixo=.10, bx='8', spi=.055, bat='taiko2', bv=.65, tema='GL', tv=.10); 
    M.por(489.8, naipe('corda', (50, 55, 57, 62), 2.4, .06, .4, .9, 5, 10, .003, .9, 13), 1, .4); M.por(489.8, sub(2.9, 36.7, .10, .4, .6), 1, 0); hit(P(42, 'facil', fim=True) - .32, .28, 40., 2)
    # ---------------------------------------------------------------- 6. nordeste
    trecho(492.8, 505.75, 84, MA, pad=.05, corou=.03, arp=.042, ar='dedo', arr=8, baixo=.05, rev=.42, cresc=(.75, 1.15)); M.por(504.3, prato_rev(1.6, .10), 1, .3); M.por(505.9, prato(.12, 4., 5), 1, .3); hit(505.92, .30, 44., 1); trecho(505.92, 522.3, 84, MA, pad=.06, coro=.040, arp=.040, ar='dedo', arr=8, baixo=.065, tema='MA', tv=.055, bat='estalo', bv=.45, rev=.42)
    trecho(522.45, 541.9, 96, ['Bb', 'C', 'Dm', 'F'], arp=.040, ar='marimba', arr=8, pad=.040, baixo=.06, bx='anda', bat='leve', bv=.5, rev=.35); trecho(542.0, 555.6, 138, ['F', 'C', 'Dm', 'Bb', 'Gm', 'C'], bt=3, pz=.070, pzz='valsa', pad=.035, corou=.018, baixo=.035, bat='valsa', bv=.9, rev=.38)
    trecho(555.75, 572.5, 122, ['F', 'Gm', 'C7', 'F'], pz=.080, pzz='bossa', bat='bossa', bv=1.25, baixo=.070, bx='bossa', arp=.022, ar='marimba')
    # ---------------------------------------------------------------- 7. dezoito
    trecho(572.7, 581.3, 88, ['Dm', 'Bb'], esc=.065, pad=.030, baixo=.075, bx='p', corou=.02, bat='estalo', bv=.4); tz = P(48, 'dez', 3); M.por(581.5, sub(7.8, 36.7, .11, .4, .6), 1, 0); M.por(581.5, naipe('escura', (38, 45, 50), 7.2, .06, .5, 1., 5, 10, .002, .9, 14), 1, .35); [M.por(tz + .5 * k, tique_m(.045, k % 2 == 0), 1, .4) for k in range(int((589.2 - tz) / .5))]
    M.por(589.5, naipe('corda', (50, 57, 62, 65), 2.2, .06, .4, 1.4, 5, 10, .003, .9, 15), 1, .45); tq = P(49, 'volta', 2); hit(tq, .40, 38., 2)
    hit(594.75, .45, 40., 3); M.por(594.75, braam(38, 2.2, .20), 1, .25); trecho(594.75, 607.4, 104, MI, pad=.05, coro=.035, met=.032, baixo=.09, bx='8', spi=.055, bat='taiko2', bv=.62); trecho(607.5, 621.9, 104, MI, pad=.038, corou=.018, baixo=.08, bx='8', spi=.040, sp='8', bat='taiko', bv=.55)
    trecho(622.0, P(52, 'dessa') - .1, 96, ['Dm', 'Gm', 'A'], esc=.055, pad=.03, baixo=.07, spi=.035, sp='8', bat='taiko', bv=.4); trecho(P(52, 'dessa'), 634.4, 96, ['Bb', 'F'], pad=.05, corou=.03, baixo=.05, arp=.04, ar='dedo'); trecho(634.55, 647.3, 98, ['Dm', 'Dm', 'Gm', 'A'], pz=.080, pzz='espia', baixo=.075, bx='groove', bat='estalo', bv=.9, pad=.018)
    M.por(647.45, sub(15.6, 36.7, .10, .6, .5), 1, 0); trecho(647.5, 659.2, 66, ['Dm', 'Bb', 'Gm'], esc=.06, corou=.028, pad=.022, rev=.45); [M.por(648. + .95 * k, batimento(.18), 1, .15) for k in range(12)]; [M.por(659.5 + .82 * k, batimento(.30), 1, .15) for k in range(5)]
    A8, TB = 663.2, 681.29; b_ = 120
    trecho(A8, 667.2, b_, ['Dm', 'Dm'], esc=.05, spi=.050, sp='8', baixo=.075, bx='p', cresc=(.8, 1.)); trecho(667.2, 671.2, b_, ['Bb', 'Gm'], esc=.05, pad=.04, spi=.070, sp='16', baixo=.09, bx='8', bat='taiko', bv=.75, cresc=(.9, 1.05)); trecho(671.2, 675.2, b_, ['A', 'Dm'], pad=.055, met=.045, coro=.03, spi=.080, sp='16', alto=1, baixo=.10, bx='8', bat='taiko2', bv=.85); trecho(675.2, 680.45, b_, ['Bb', 'Gm', 'A'], pad=.065, met=.075, coro=.060, spi=.095, sp='16', alto=1, baixo=.115, bx='8', bat='taiko3', bv=1., cresc=(.9, 1.35), sai=.05); M.por(676.6, sobe(3.9, .20, 9), 1, .1); [M.por(A8 + .5 * k, tique_m(.040, k % 2 == 0), 1, .2) for k in range(34)]
    hit(TB + .02, .62, 42., 1); M.por(TB + .02, prato(.26, 4.4, 6), 1, .3); trecho(TB + .02, 688.8, 88, GL, pad=.075, met=.075, coro=.080, baixo=.11, bx='8', spi=.045, sp='16', bat='taiko2', bv=.75, tema='GL', tv=.13, sai=.5)
    trecho(688.95, 696.2, 80, MA, pad=.055, corou=.035, arp=.045, ar='piano', arr=8, baixo=.05, tema='MA', tv=.04, ti='corda', rev=.45); trecho(696.45, 701.5, 116, ['F', 'C7'], pz=.085, pzz='pah', bat='estalo', bv=.6)
    # ---------------------------------------------------------------- 8. agora
    M.por(701.65, prato(.10, 3., 7), 1, .2); trecho(701.7, 726.9, 108, GL, arp=.050, ar='dedo', pad=.038, baixo=.080, bx='groove', bat='leve', bv=.85); trecho(727.0, 737.7, 84, MA, pad=.055, corou=.03, arp=.040, ar='dedo', baixo=.06, rev=.42)
    trecho(737.85, 745.1, 116, EP, pad=.035, baixo=.085, bx='8', spi=.045, sp='8', bat='rock', bv=.55, cresc=(.8, 1.1)); M.por(745.3, sub(6.0, 36.7, .10, .5, .8), 1, 0); M.por(745.3, naipe('escura', (38, 45, 53), 5.4, .05, .6, .8, 5, 9, .002, .9, 17), 1, .4); hit(P(63, 'um'), .50, 40., 1); M.por(P(63, 'um'), piano(38, .22, 3.8), 1, .5)
    trecho(751.4, 758.9, 80, MA, pad=.055, corou=.035, arp=.045, ar='piano', arr=8, baixo=.05, rev=.45); trecho(759.0, 767.0, 104, GL, arp=.050, ar='dedo', pad=.035, baixo=.075, bx='groove', bat='leve', bv=.75)
    M.por(767.1, prato(.14, 3.6, 8), 1, .25); trecho(767.1, 774.9, 100, GL + ['F'], pad=.06, coro=.045, met=.035, baixo=.09, bx='8', bat='taiko', bv=.6, tema='GL', tv=.09, arp=.03, sai=.3); tq = 767.1 + 16 * .6; 
    if tq < 779: hit(tq, .40, 44., 2); M.por(tq, naipe('corda', (41, 53, 57, 60, 65), 1.6, .11, .03, 1.7, 6, 10, .003, 1., 18), 1, .5); M.por(tq, naipe('coro', (65, 69, 72, 77), 1.4, .06, .05, 1.7, 5, 12, .003, 1., 19), 1, .5)
def abertura_():
    sys.path.insert(0, AQ + '/..'); import trilha_jan as J
    tr = J.Trilha(TOTAL); J.abertura(tr, ABRE[0]); i, j = int(ABRE[0] * J.SR) - J.SR // 2, int((ABRE[1] + 1.2) * J.SR); x = tr.x[i:j].astype(np.float32)
    if J.SR != SR: import scipy.signal as ss; from math import gcd; g = gcd(SR, J.SR); x = ss.resample_poly(x, SR // g, J.SR // g).astype(np.float32)
    x = np.stack([x, x], 1) if x.ndim == 1 else x; M.por(i / J.SR, x, .85, .06)
if __name__ == '__main__':
    import time; t_ = time.time(); tudo(); abertura_(); print('notas prontas', round(time.time() - t_), 's', flush=True); M.sala(2.6, 1, 4800); x = M.x[:int(TOTAL * SR)]; x = hp(x, 28); f = int(1.4 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.3
    x = np.tanh(x * 1.05) * .95; sf.write(sys.argv[1], x, SR, subtype='FLOAT'); print('musica:', x.shape, 'pico', round(float(np.abs(x).max()), 2), 'rms dB', round(20 * np.log10(np.sqrt((x ** 2).mean())), 1), round(time.time() - t_), 's')
