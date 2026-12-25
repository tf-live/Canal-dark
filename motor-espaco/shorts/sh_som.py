"""Som dos Shorts da Starship: musica composta para cada um, efeitos na hora exata da imagem e mistura com a voz na frente.
Nada parecido com moeda. Som real: so a torcida do voo 5 (TimBunning1, CC0).
uso: sh_som.py luz|perna|videogame   -> <nome>/final.wav"""
import sys, os, json, math, importlib, subprocess
import numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../espaco', AQ + '/..']; os.makedirs('/tmp/f', exist_ok=True)
import trilha_star as TR, som_star as SS, mix_star as MX
from inst_star import *
SH = '/home/claude/work/starship/shorts'; BUN = '/home/claude/work/starship/midia/v05_bunning.webm'
J, j48, F, EP, GL, MA, MI = SS.J, SS.j48, SS.foguete, TR.EP, TR.GL, TR.MA, TR.MI; trecho = TR.trecho; hit = TR.hit
por = SS.por; passa = SS.passa_ar; mad = SS.madeira
def mus(t, x, g=1., rev=.25): TR.M.por(t, x, g, rev)
# ---------------------------------------------------------------- o que aparece escrito na tela, medido no proprio codigo das cenas
def eventos(mod):
    arq = f'{SH}/{mod.S.nome}/eventos.json'; fonte = mod.__file__
    if os.path.exists(arq) and os.path.getmtime(arq) > os.path.getmtime(fonte): return json.load(open(arq))
    ev = []; cur = {}; guarda = {}
    def liga(nome, onde):
        f = getattr(mod, nome, None)
        if f is None: return
        guarda[nome] = f
        def g(*a, **k):
            for t in onde(a, k):
                if isinstance(t, (int, float)) and t >= -.04: ev.append((nome, cur['n'], round(cur['a'] + float(t), 3), str(a[0])[:30] if isinstance(a[0], (str, bool)) else ''))
            return f(*a, **k)
        setattr(mod, nome, g)
    liga('T_', lambda a, k: [k.get('t0', a[1] if len(a) > 1 else 0)]); liga('EV_', lambda a, k: [k.get('t0', a[1] if len(a) > 1 else 0)]); liga('MarcaV', lambda a, k: [a[3]] if len(a) > 3 else []); liga('Pancada', lambda a, k: list(a)); liga('Mira', lambda a, k: [a[2]]); liga('Quadro', lambda a, k: [k.get('t0', a[5] if len(a) > 5 else -1)]); liga('Voa', lambda a, k: [a[3]] if len(a) > 3 else [])
    for n, a, z, f, fps in mod.S.pl: cur.update(n=n, a=a); f(mod.QS(mod.S.L, a, z))
    for n, f in guarda.items(): setattr(mod, n, f)
    json.dump(ev, open(arq, 'w')); return ev
def grafismos(ev):
    for k, (tipo, plano, t, tx) in enumerate(ev):
        pn = .3 * (-1) ** k
        if tipo == 'T_' and t > .1: por(t - .05, passa(.26, .12, pn - .3, pn, k % 5)); por(t + .04, j48(J.thump(.15)), 1, pn * .4)
        elif tipo == 'EV_' and t > .1: por(t - .03, passa(.20, .08, pn - .2, pn + .1, k % 5)); por(t + .02, mad(270 + 34 * (k % 4), .060), 1, pn)
        elif tipo == 'MarcaV': por(t, SS.errado(.10))
        elif tipo == 'Mira': por(t, mad(320, .09)); por(t + .09, mad(270, .06))
        elif tipo == 'Quadro' and t > .1: por(t, passa(.34, .13, .1, -.1, 4))
def torcida(t, ini, dur, vol, ent=.1, sai=.6): por(t, SS.real(BUN, ini, dur, vol, ent, sai), 1, 0, .06)
def metais(t, v=1., d=1.3):
    """acorde grande na hora da pegada"""
    mus(t, naipe('metal', (41, 48, 53, 57, 60, 65), d, .125 * v, .03, .9, 5, 10, .002, .9, 2, 'metal2', .3), 1, .4); mus(t, naipe('coro', (65, 69, 72, 77), d + .1, .066 * v, .05, 1.0, 5, 12, .003, 1., 2), 1, .5); mus(t, prato(.20 * v, 3.4, 1), 1, .25)
def pegada(t, v=1.): por(t, SS.garra(.66 * v, 6)); por(t + .05, SS.explosao_s(.16 * v, 1.6, 17, .8)); por(t + .22, SS.gas(2.6, .050 * v, 8, 900, 5200, .15, 1.6))
def ticos(a, z, passo=.5, v=.042):
    k = 0
    while a + k * passo < z: mus(a + k * passo, tique_m(v, k % 2 == 0), 1, .35); k += 1
# ---------------------------------------------------------------- 1. a luz
def luz(L):
    p, t0, t1 = L.p, L.t0, L.t1; T = L.dur; TP = p(7, 'pego') - .07
    hit(.0, .30, 46.); trecho(.04, 7.10, 116, ['Dm', 'A'], pz=.085, pzz='espia', baixo=.040, bx='p', bat='estalo', bv=.55, pad=.018)
    trecho(7.20, 13.35, 116, ['Dm', 'Bb', 'C', 'A'], pad=.036, baixo=.075, bx='8', spi=.042, sp='8', bat='taiko', bv=.5, cresc=(.75, 1.1)); trecho(13.40, 16.20, 116, ['Dm', 'A'], pz=.085, pzz='espia', baixo=.045, bx='p', bat='estalo', bv=.65, sai=.05); mus(14.95, sobe(1.40, .13, 1), 1, .15)
    tf = p(4, 'foguete', fim=True) + .02; mus(16.33, sub(1.0, 41., .20, .01, .5), 1, .05); hit(tf, .48, 42.); mus(tf, braam(38, 1.9, .20), 1, .25); trecho(16.40, 25.42, 92, EP, pad=.046, coro=.032, esc=.04, baixo=.068, spi=.046, sp='8', bat='taiko', bv=.5, cresc=(.85, 1.1)); ta = p(5, 'acendeu'); trecho(25.45, 29.62, 92, ['Bb', 'F'], pad=.055, corou=.035, arp=.040, ar='dedo', baixo=.055, rev=.4); mus(ta - 1.45, prato_rev(1.5, .10), 1, .3); mus(ta + .05, prato(.10, 3.2, 1), 1, .3)
    mus(29.70, sub(1.75, 36.7, .10, .15, .15), 1, 0); ticos(29.78, 31.2, .42)
    hit(31.40, .46, 40., 1); trecho(31.42, 40.15, 116, EP, pad=.045, met=.036, coro=.022, baixo=.088, bx='8', spi=.072, bat='taiko2', bv=.6, cresc=(.65, 1.2), sai=.06); trecho(40.28, TP - .40, 116, ['Dm'], esc=.05, baixo=.075, bx='8', spi=.05, sp='8', bat='estalo', bv=.6, sai=.05); mus(TP - 1.6, sobe(1.58, .15, 2), 1, .12)
    hit(TP, .56, 42., 1); metais(TP, .95, .9); trecho(43.74, T - .28, 84, ['Bb', 'F', 'C', 'Dm'], pad=.050, corou=.032, arp=.044, ar='dedo', arr=8, baixo=.052, bat='estalo', bv=.4, rev=.36, sai=.4)
    # efeitos
    for a, d in ((0, 7.15), (43.72, T - 43.72)): por(a, SS.grilos(d, .0070, 5)); por(a, SS.burburinho(d, .022, 8))
    to, tc, tr = p(3, 'ovni'), p(3, 'cometa'), p(3, 'treno'); por(to - .55, SS.disco_voador(1.25, .042)); por(tc - .42, passa(1.0, .15, .8, -.3, 2)); por(tr - .42, passa(1.0, .14, .8, -.3, 5))
    por(16.35, F(5.10, .20, [(0, .9), (2.1, .7), (5.1, .5)], .5, True, 1)); por(16.35, SS.gas(5.1, .030, 1)); por(ta - .30, passa(1.3, .12, -.5, .5, 3)); por(31.38, SS.plasma_s(3.40, .36, 1, .06, .15)); por(34.68, SS.vento_s(2.3, .25, 1, treme=.3, ent=.08, sai=.15)); por(36.88, F(3.42, .46, [(0, .30), (3.38, 1), (3.42, .9)], .30, False, 2)); por(40.27, SS.vento_s(1.9, .04, 2)); por(TP - .46, F(.62, .62, [(0, .8), (.46, 1), (.52, .4), (.62, 0)], .05, False, 3)); pegada(TP, .95); torcida(TP + .45, 41.3, 3.0, .24, .25, 2.0)
# ---------------------------------------------------------------- 2. sem perna
def buzina(vol=.10):
    """bi-bi curto e abafado"""
    n = int(.13 * SR); t = np.arange(n) / SR; x = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (311., 392.)); x = lp(x.astype(np.float32), 1500) * env(n, .008, .03); o = np.zeros(int(.34 * SR), np.float32); o[:n] += x; o[int(.18 * SR):int(.18 * SR) + n] += x; return o * vol / np.abs(o).max()
def lataria(vol=.20, sem=0):
    """encostada de para-choque: baque fofo com plastico rangendo"""
    n = int(.30 * SR); t = np.arange(n, dtype=np.float32) / SR; r = ruido(n, 900 + sem); x = np.sin(2 * np.pi * np.cumsum(62 + 70 * np.exp(-t * 40)) / SR) * np.exp(-t * 17) + .55 * bp(r, 250, 1500) * np.exp(-t * 26) + .22 * bp(r, 1500, 3600) * np.exp(-t * 60); return (x * vol).astype(np.float32)
def perna(L):
    p, t0, t1 = L.p, L.t0, L.t1; T = L.dur; TA = p(1, 'pega', fim=True) + .01; TC = t0(3) - .36; TB = t0(6) - .34
    hit(.0, .34, 44.); trecho(.03, 2.44, 120, ['Dm'], pz=.090, pzz='espia', baixo=.075, bx='groove', bat='estalo', bv=.8, sai=.05); trecho(2.62, TA - .10, 120, ['Dm', 'C', 'Bb', 'A'], arp=.050, ar='marimba', baixo=.078, bx='groove', bat='leve', bv=.75, pad=.022, sai=.06); hit(TA, .46, 42.)
    trecho(t0(2), 15.46, 124, ['Dm', 'Bb', 'Gm', 'A'], esc=.05, baixo=.082, bx='8', spi=.052, sp='16', pad=.026, bat='taiko', bv=.6, cresc=(.72, 1.1), sai=.06); trecho(15.50, TC - .42, 124, ['Dm', 'A'], pad=.050, met=.045, coro=.032, baixo=.10, bx='8', spi=.085, bat='taiko3', bv=.85, alto=1, cresc=(.8, 1.25), sai=.05); mus(TC - 1.95, sobe(1.93, .17, 2), 1, .12)
    hit(TC, .58, 42.); metais(TC, 1., .9); trecho(20.10, 23.76, 104, ['F', 'C'], arp=.050, ar='dedo', pad=.036, baixo=.072, bx='groove', bat='leve', bv=.7); trecho(23.80, 28.62, 104, ['Dm', 'Bb', 'Gm'], esc=.058, corou=.022, pad=.020, baixo=.072, spi=.036, sp='8', bat='taiko', bv=.45)
    b = 120; ti = p(5, 'acendem') + .10; ticos(28.80, TB - .3, .5, .036); trecho(28.80, 30.78, b, ['Dm'], esc=.05, spi=.050, sp='8', baixo=.075, bx='p', sai=.05); trecho(30.80, 34.78, b, ['Bb', 'Gm'], esc=.045, pad=.045, met=.028, spi=.072, sp='16', baixo=.092, bx='8', bat='taiko2', bv=.75, cresc=(.85, 1.1), sai=.05); trecho(34.80, TB - .42, b, ['Dm', 'A'], pad=.062, met=.070, coro=.058, spi=.095, sp='16', alto=1, baixo=.112, bx='8', bat='taiko3', bv=.95, cresc=(.9, 1.35), sai=.05); mus(TB - 3.0, sobe(2.98, .20, 9), 1, .1)
    hit(TB, .62, 42., 1); metais(TB, 1.1, 1.2); trecho(TB + .02, 43.02, 92, GL, pad=.064, met=.060, coro=.066, baixo=.105, bx='8', spi=.044, sp='16', bat='taiko2', bv=.70, tema='GL', tv=.105, sai=.30); trecho(43.16, T - .10, 116, ['F', 'C7'], pz=.092, pzz='pah', bat='estalo', bv=.5, sai=.2)
    # efeitos
    por(0, SS.vento_s(1.9, .06, 3)); por(1.82, SS.vento_s(4.1, .040, 5)); por(1.82 + .55, SS.errado(.07)); por(TA - 1.5, SS.hidraulico(1.45, .085, 3)); por(TA, SS.garra(.30, 1)); por(t0(2) - .02, SS.explosao_s(.18, 1.6, 1, .6)); por(t0(2), F(1.55, .22, [(0, .6), (1.5, .8)], .5, True, 4)); por(11.33, SS.vento_s(4.2, .24, 10, 160, 1300, .35, .10, .12))
    a = 15.48; tm = p(2, 'motor'); por(a - .02, SS.explosao_s(.22, 1.7, 16, .4)); por(a, F(TC - a + .16, .66, [(0, .45), (.30, .62), (tm - a, .60), (tm - a + .12, .40), (p(2, 'outro') - a, .44), (p(2, 'outro') - a + .25, .72), (TC - a - .02, 1), (TC - a + .06, .45), (TC - a + .16, 0)], .16, False, 31, 1.1)); por(tm, SS.desliga_s(.18)); pegada(TC, 1.); torcida(TC + 1.0, 41.3, 3.4, .30, .3, 2.0)
    por(21.92, SS.plasma_s(1.95, .36, 6, .06, .15)); por(23.78, SS.vento_s(30.43 - 23.78 + .1, .24, 14, 130, 1050, .30, .10, .15)); por(ti - .02, SS.explosao_s(.32, 2.2, 18, .3)); por(ti, F(TB - ti + .16, .84, [(0, .20), (.35, .62), (1.7, .50), (1.95, .62), (4.4, .74), (TB - ti - .02, 1), (TB - ti + .06, .45), (TB - ti + .16, 0)], .10, False, 35, 1.15)); pegada(TB, 1.15); torcida(TB + 1.0, 41.3, 3.9, .22, .4, 2.4); por(39.63, passa(.40, .16, .6, -.6, 3))
    B0 = p(7, 'e') - .16; q = __import__('perna_bate'); por(B0, SS.vento_s(T - B0, .012, 7)); [por(B0 + t, lataria(.26, k), 1, .25) for k, t in enumerate(q.BATE)]; por(B0 + q.BATE[1] + .22, buzina(.050), 1, .4)
# ---------------------------------------------------------------- 3. o videogame
def pulso(m, dur=.10, vol=.05, larg=.25, corte=1500, p_=0.):
    """nota curta de videogame antigo, abafada (nada de agudo de moeda)"""
    n = int((dur + .05) * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); x = np.zeros(n, np.float32)
    for h in range(1, int(min(24, 6000 / f)) + 1): x += np.sin(np.pi * h * larg) * 2 / (np.pi * h) * np.cos(2 * np.pi * h * f * t) * np.exp(-(h * f / corte) ** 1.2 * .7)
    e = np.minimum(1, t / .004) * np.exp(-t * 7); i = int(dur * SR); e[i:] *= np.exp(-(t[i:] - t[i]) * 90); return pan(x * e * vol, p_)
def triang(m, dur, vol=.12): n = int((dur + .04) * SR); t = np.arange(n, dtype=np.float32) / SR; ph = (hz(m) * t) % 1; x = lp((4 * np.abs(ph - .5) - 1).astype(np.float32), 900); e = np.minimum(1, t / .004) * (.5 + .5 * np.exp(-t * 6)); i = int(dur * SR); e[i:] *= np.exp(-(t[i:] - t[i]) * 90); return pan(x * e * vol)
def joguinho(a, z, bpm=126, vol=1., prog=('Dm', 'Bb', 'C', 'A'), cresc=(1., 1.)):
    """tema de masmorra: baixo triangular, arpejo descendo e bateria miuda"""
    b = 60 / bpm; k = 0; t = a
    while t < z - .06:
        n = prog[k % len(prog)]; ch = TR.meio(n, 60); r = TR.baixa(n) + 12
        for i in range(16):
            tt = t + i * b / 4
            if tt > z - .07: break
            g = vol * (cresc[0] + (cresc[1] - cresc[0]) * (tt - a) / (z - a)); no = (ch[2], ch[1], ch[0], ch[1] - 12)[i % 4]; mus(tt, pulso(no, b / 4 * .72, .050 * g * (1.2 if i % 4 == 0 else .85), p_=.35 * (-1) ** (i // 2)), 1, .16)
            if i in (0, 3, 6, 8, 11, 14): mus(tt, triang(r + (7 if i in (6, 14) else 0), b / 4 * 1.2, .15 * g), 1, .04)
            if i in (0, 8, 10): mus(tt, bumbo(.26), g, .04)
            if i in (4, 12): mus(tt, caixa(.085, i % 3), g, .12)
            if i % 2 == 0: mus(tt, chimbal(.016, False, i % 4), g, .04)
        t += 4 * b; k += 1
def videogame(L):
    p, t0, t1 = L.p, L.t0, L.t1; T = L.dur; TP = t0(2) - .34; CH = p(0, 'chao', fim=True)
    hit(.0, .36, 42.); trecho(.02, CH - .02, 126, ['Dm'], esc=.05, baixo=.085, bx='8', spi=.058, sp='16', bat='taiko', bv=.65, cresc=(.8, 1.15), sai=.05); hit(CH + .03, .34, 40., 1); joguinho(CH + .20, 5.62, 126, 1.05)
    trecho(5.72, 10.0, 132, ['Dm', 'Bb', 'F', 'C'], baixo=.085, bx='8', bat='rock', bv=.62, spi=.034, sp='8', pad=.026, met=.012); trecho(10.05, TP - .42, 132, ['Gm', 'A'], pad=.045, met=.045, coro=.030, baixo=.10, bx='8', spi=.080, bat='taiko3', bv=.8, alto=1, cresc=(.75, 1.25), sai=.05); mus(TP - 2.3, sobe(2.28, .17, 5), 1, .12)
    hit(TP, .56, 44.); metais(TP, 1., 1.2); trecho(TP + .02, 18.46, 112, GL, pad=.050, met=.036, coro=.042, baixo=.085, bx='8', spi=.034, sp='8', bat='rock', bv=.5, tema='GL', tv=.060, sai=.12)
    to = p(3, 'ouvir'); joguinho(18.60, to - .15, 126, 1.); joguinho(to - .12, 26.92, 126, .45, ('Gm', 'A')); trecho(27.02, 29.62, 104, ['Dm', 'A'], pz=.088, pzz='espia', baixo=.055, bat='estalo', bv=.65, sai=.05)
    a, z = t0(5) - .1, t1(5) + .06; mus(a, sub(z - a, 36.7, .10, .4, .2), 1, 0); mus(a + .1, naipe('escura', (38, 45, 50), z - a - .2, .055, .5, .5, 5, 10, .002, .9, 8), 1, .35); ticos(a + .1, z - .1, .5, .038); [mus(p(5, 'e') + .86 * k, batimento(.20), 1, .1) for k in range(3)]; hit(z + .02, .36, 40., 2)
    ts = p(6, 'segundo', fim=True); hit(ts + .03, .46, 40., 1); mus(ts + .03, piano(38, .18, 3.), 1, .5); trecho(37.55, T - .12, 100, ['Bb', 'F'], pad=.056, coro=.046, met=.036, baixo=.088, bx='8', bat='taiko', bv=.6, tema='GL', tv=.055, cresc=(.8, 1.15), sai=.22)
    # efeitos
    por(0, F(CH + .12, .58, [(0, .7), (CH - .05, 1), (CH + .12, 0)], .25, False, 16)); x = np.random.default_rng(5)
    for a, z in ((CH + .30, 5.6), (18.7, to - .2)): [por(t, passa(.22, .050, x.uniform(-.6, .2), x.uniform(-.2, .6), k % 5)) for k, t in enumerate(np.arange(a, z, .62))]
    [por(t, j48(J.grr(.022))) for t in (4.0, 20.2, 22.6)]; por(5.70, SS.explosao_s(.30, 2.4, 12, .2)); por(5.70, F(4.45, .62, [(0, .5), (.5, 1), (3.2, .85), (4.45, .25)], .18, False, 15, 1.1)); por(10.05, F(TP - 10.05 + .16, .60, [(0, .35), (2.4, .7), (TP - 10.07, 1), (TP - 10.0, .5), (TP - 9.89, 0)], .28, False, 17)); pegada(TP, .85); torcida(TP + .30, 41.3, 4.0, .46, .15, 1.6); torcida(16.28, 45.42 - 2.25, 2.25, .60, .10, .25)
    [por(t0(3) + .55 + .30 * k, SS.bolhas(.34, .05, 40 + k)) for k in range(6)]; por(to - .12, SS.burburinho(26.95 - to + .2, .085, 23)); por(26.97, SS.burburinho(2.85, .050, 24)); por(29.77, SS.burburinho(6.95, .018, 25)); por(p(5, 'jogar') + .12, passa(.45, .11, -.3, .2, 6)); torcida(37.47, 45.40 - (T - 37.47), T - 37.47, .66, .06, .16)
# ---------------------------------------------------------------- mistura
def lufs(a): return MX.lufs(a)
def mistura(nome, L):
    d = f'{SH}/{nome}'; T = L.dur; n = int(round(T * SR)); w = d + '/voz48.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/voz.wav', '-af', 'aresample=48000,highpass=f=75,equalizer=f=3200:t=q:w=1.1:g=1.5,acompressor=threshold=-24dB:ratio=2.6:attack=6:release=140:makeup=2', '-ac', '1', '-c:a', 'pcm_f32le', w], check=True); v = sf.read(w, dtype='float32')[0]; v = np.pad(v, (0, max(0, n - len(v))))[:n]
    TR.M.sala(2.0, 1, 4800); m = hp(TR.M.x[:n], 28); m = np.tanh(m * 1.05) * .95; SS.X.sala(1.7, 3, 5200); x = hp(SS.X.x[:n], 24); x = np.tanh(x * 1.02); sf.write(d + '/musica.wav', m, SR, subtype='FLOAT'); sf.write(d + '/efeitos.wav', x, SR, subtype='FLOAT'); e = MX.abaixa(v, n); resto = np.zeros((n, 2), np.float32); meio = np.zeros((n, 2), np.float32)
    for f, gt, (b0, b1, b2) in ((m, 1.0, (.62, .40, .58)), (x, 1.0, (.58, .48, .55))):
        g_ = lambda q: (gt * (1 - (1 - q) * e))[:, None].astype(np.float32); lo = lp(f, 240); resto += lo * g_(b0); f = f - lo; hi = hp(f, 5200); resto += hi * g_(b2); meio += (f - hi) * g_(b1)
    MX.ALVOS.clear(); MX.ALVOS.update(dict(luz={0: 14., 1: 14.5, 2: 16., 3: 13., 4: 14.5}, perna={2: 12.5}, videogame={}).get(nome, {})); B = [dict(t0=b['t0'], t1=b['t1']) for b in L.bl]; g, Lg = MX.folga(v, meio, e, B); print('abaixou o fundo nestas falas (folga, bloco, dB):', [q for q in sorted(Lg) if q[2] < 0]); meio *= g[:, None]; meio *= MX.silaba(v, meio)[:, None]; _, Lg = MX.folga(v, meio, e, B); print('folga final: menores', sorted(Lg)[:4], 'media', round(float(np.mean([q[0] for q in Lg])), 1)); y = meio + resto + v[:, None]; k = int(.05 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; y[:240] *= np.linspace(0, 1, 240)[:, None]; pm = d + '/premix.wav'; sf.write(pm, y, SR, subtype='FLOAT'); l0 = lufs(pm)[0]; g = -14. - l0; out = d + '/final.wav'
    for _ in range(3):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pm, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=4:release=80:latency=1', '-c:a', 'pcm_s24le', out], check=True); l, lra, pk = lufs(out)
        if abs(l + 14) < .15: break
        g += -14. - l
    print(f'{nome}: antes {l0:.1f} LUFS, final {l:.1f} LUFS, faixa {lra:.1f} LU, pico {pk:.1f} dBFS')
if __name__ == '__main__':
    for nome in sys.argv[1].split(','):
        mod = importlib.import_module(nome); L = mod.S.L; TR.M = Pista(L.dur + 1); SS.X = Pista(L.dur + 1); ev = eventos(mod); grafismos(ev); globals()[nome](L); mistura(nome, L)
