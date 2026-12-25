"""Direção: ator (movimento + rosto), cenário, câmera, raio-X do esqueleto e filmagem."""
import numpy as np, cv2, math, subprocess, time, os, sys, copy, hashlib, shutil
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator
import motor as m, malha as M, movimento as Mv, rosto as Ro, esqueleto as E
from anim import I, qmul, qrot, qmat, eixo
FPS = 60; ss = M.ss

# ---------------------------------------------------------------- rosto ao longo do tempo
CARAS = dict(neutro=dict(), sorriso=dict(sorriso=1., sobe=.15), alegre=dict(feliz=.55, sorriso=1., abre=.30, dentes=1., largo=.35, sobe=.45), gargalhada=dict(feliz=1., fecha=1., sorriso=1., abre=.85, dentes=1., largo=.45, lingua=.7, sobe=.55), surpresa=dict(arregala=1., sobe=1.1, sorriso=.1, abre=.45, bico=.35, pupila=-.10), desconfiado=dict(sobe_e=1.1, sobe_d=-.55, franze=.25, sorriso=.35, lado=.8, fecha=.12), bravo=dict(franze=1.1, sorriso=-.6, fecha=.10), triste=dict(triste=1., sorriso=-.7, fecha=.12), pensativo=dict(sobe_e=.8, sobe_d=.1, sorriso=.15, bico=.35, largo=-.2), confiante=dict(sorriso=.9, sobe_e=.55, sobe_d=.05, fecha=.08), tedio=dict(fecha=.45, sorriso=-.15, sobe=-.2), piscadela=dict(fecha_d=1., feliz=.15, sorriso=1.05, lado=-.5, sobe_e=.55, sobe_d=-.35), atento=dict(sobe=.45, arregala=.25, sorriso=.45), confuso=dict(sobe_e=.95, sobe_d=-.35, franze=.35, sorriso=-.15, lado=-.6))
CAMPOS = ('fecha', 'fecha_e', 'fecha_d', 'feliz', 'arregala', 'pupila', 'sobe', 'sobe_e', 'sobe_d', 'franze', 'triste', 'abre', 'largo', 'bico', 'sorriso', 'dentes', 'lingua', 'lado')
def caras(ks, n, fps=FPS):
    """[(tempo, 'nome' ou {campo: valor}, duração da passagem)] -> curvas. Entra rápido e assenta devagar, com um leve passar do ponto"""
    o = {c: np.zeros(n) for c in CAMPOS}; t = np.arange(n) / fps; prev = None
    for k in ks:
        q, v, *d = k; v = dict(CARAS[v]) if isinstance(v, str) else {**CARAS.get(v.get('base', ''), {}), **{a: b for a, b in v.items() if a != 'base'}}; d = d[0] if d else .20
        for c in CAMPOS:
            a = v.get(c, 0.)
            if prev is None: o[c][:] = a
            else: w = Mv.suav((t - q) / d); sp = .10 * np.exp(-((t - q - d * 1.15) / (d * .45)) ** 2) * (t > q); o[c] = o[c] * (1 - w) + a * w + (a - prev.get(c, 0.)) * sp * (c in ('sobe', 'sobe_e', 'sobe_d', 'arregala'))
        prev = v
    return o
def piscadas(n, seed=0, media=3.4, fps=FPS, evita=(), forca=()):
    """pisca a cada 2 a 6 s, fecha em 0,07 s e abre em 0,14 s; às vezes pisca duas vezes. forca = tempos em que pisca com certeza (virada de olhar, corte)"""
    r = np.random.RandomState(seed); v = np.zeros(n); f = np.r_[Mv.suav(np.linspace(.2, 1, 4)), 1., 1., Mv.suav(np.linspace(.92, 0, 9))]; ts = list(forca); t = r.uniform(.8, 2.2)
    while t * fps < n: ts.append(t); t += .30 if r.rand() < .13 else r.uniform(.6, 1.6) * media
    for t in ts:
        if any(a - .2 < t < b for a, b in evita): continue
        i = int(t * fps); e = min(n, i + len(f));
        if 0 <= i < n: v[i:e] = np.maximum(v[i:e], f[:e - i])
    return v

class Ator:
    """um boneco em cena: clipe de movimento + olhar + expressões + falas"""
    def __init__(s, B, clip, olhar=None, caras_=((0, 'sorriso'),), falas=(), seed=1, evita_pisca=(), pisca_em=(), dedos_suave=1.2):
        s.B, s.c = B, clip; n = s.n = len(clip); G, P = B.esq.fk(clip.q, clip.raiz, getattr(clip, 'estica', None)); s.G, s.P = G, P; c = caras(caras_, n); r = np.random.RandomState(seed + 40); ol = np.zeros((n, 2)) if olhar is None else np.asarray(olhar, float).copy(); sac = np.zeros((n, 2)); t = 0
        while t < n: d = int(r.uniform(.45, 1.6) * FPS); sac[t:t + d] = r.normal(0, [.050, .030]); t += d  # olho vivo: pequenos saltos
        s.ol = np.clip(ol + gf(sac, .8, axis=0), -1, 1); V = np.zeros((n, 5)); env = np.zeros(n)
        for t0, f in falas:
            i = int(round(t0 * FPS)); e = min(n, i + len(f['V'])); V[i:e] = f['V'][:e - i]; env[i:e] = 1
            for a, k in f['enfase']:  # sobrancelha marca a sílaba forte
                if k > .45: u = np.arange(n) / FPS - (t0 + a); c['sobe'] = c['sobe'] + (k - .25) * .55 * np.exp(-np.where(u < 0, (u / .07) ** 2, (u / .20) ** 2))
        w = np.maximum(gf(env, 2.), env); w = np.where(env > 0, 1., np.clip(w, 0, 1)); so = c['sorriso'] * (1 - .55 * np.clip(V[:, 0] * 1.4, 0, 1) * w) * (1 - .65 * V[:, 2] * w); s.boca = np.stack([c['abre'] * (1 - w) + V[:, 0] * w, c['largo'] * (1 - w) + (V[:, 1] + .12 * c['sorriso']) * w, c['bico'] * (1 - w) + V[:, 2] * w, so, c['dentes'] * (1 - w) + V[:, 3] * w, c['lingua'] * (1 - w) + V[:, 4] * w, c['lado']], 1)
        bl = piscadas(n, seed, evita=evita_pisca, forca=pisca_em); f0 = np.clip(c['fecha'] + .10 * np.maximum(-s.ol[:, 1], 0), 0, 1); s.fecha = np.maximum(f0, bl * (1 - np.clip(c['arregala'], 0, 1) * .2)); s.car = c; q = np.clip(gf(s.boca[:, 0], 1.) * 1.05, 0, 1.1); s.queixo = q; d = gf(clip.dedos, dedos_suave, axis=0, mode='nearest'); s.K = B.matrizes(G, P, Mv.dedos_q(B.esq, d), q)
    def estado(s, f):
        c = s.car; g = lambda k: float(c[k][f]); fe = float(s.fecha[f]); b = s.boca[f]; return dict(fecha_e=max(fe, min(g('fecha_e'), 1.)), fecha_d=max(fe, min(g('fecha_d'), 1.)), feliz=g('feliz'), arregala=g('arregala'), olhar=(float(s.ol[f, 0]), float(s.ol[f, 1])), pupila=g('pupila'), sobe=g('sobe'), sobe_e=g('sobe_e'), sobe_d=g('sobe_d'), franze=g('franze'), triste=g('triste'), boca=dict(abre=float(b[0]), largo=float(b[1]), bico=float(b[2]), sorriso=float(b[3]), dentes=float(b[4]), lingua=float(b[5]), lado=float(b[6])))
    def lote(s, f): f = int(np.clip(f, 0, s.n - 1)); return s.B.quadro(s.K[f], s.estado(f))
    def ponto(s, junta, f, d=(0, 0, 0)): f = int(np.clip(f, 0, s.n - 1)); return (s.P[f, I[junta]] + qrot(s.G[f, I[junta]], np.asarray(d, float))) * s.B.escala

# ---------------------------------------------------------------- esqueleto à vista
_oss = {}
def lote_solto(ms, mats):
    """malhas soltas -> bloco para o motor"""
    ms = [x for x in ms if len(x.p)]; nm = list(dict.fromkeys(x.mat for x in ms)); o = np.cumsum([0] + [len(x.p) for x in ms]); f = lambda a: np.ascontiguousarray(a, np.float32); p, n = f(np.concatenate([x.p for x in ms])), f(np.concatenate([x.n for x in ms])); ao = np.concatenate([np.ones(len(x.p)) if x.ao is None else x.ao for x in ms]); return dict(p=p, n=n, uv=f(np.concatenate([x.uv for x in ms])), cor=f(np.c_[m.lin(np.clip(np.concatenate([x.cor for x in ms]), 0, 1) * 255), ao]), p0=p, n0=n, tri=np.ascontiguousarray(np.concatenate([x.tri + o[i] for i, x in enumerate(ms)]), np.int32), tm=np.concatenate([np.full(len(x.tri), nm.index(x.mat)) for x in ms]).astype(np.int32), mats=[m.material(**mats[k]) for k in nm])
MAT_OSSO = dict(osso=dict(cor='#d2c8b2', rug=.60, f0=.04, pele=.35, rel='couro', relevo=.05, relesc=300., manchas=.10), junta=dict(cor='#ff7a1a', rug=.35, f0=.05, emi=.35), disco=dict(cor='#7fc4ff', rug=.5, emi=.25), olho_osso=dict(cor='#17171a', rug=.8))
def ossada(B):
    """ossos do boneco na pose de descanso, cada um preso à sua junta: crânio, mandíbula, vértebras, costelas, bacia, braços, mãos, pernas e pés"""
    if B.nome in _oss: return _oss[B.nome]
    e = B.esq; J = e.J; ix = e.idx; ps = []
    def add(x, nome): x.j, x.w = e.rigido(nome, len(x.p)); ps.append(x)
    def osso(a, b, r, nome, cab=1.5, mat='osso'):
        """osso comprido: fino no meio, cabeças largas nas pontas"""
        a, b = np.asarray(a, float), np.asarray(b, float); L_ = np.linalg.norm(b - a)
        if L_ < 1e-4: return
        t = np.linspace(0, 1, 15); w = r * (1 + (cab - 1) * (np.exp(-(t / .13) ** 2) + np.exp(-((1 - t) / .13) ** 2))) * np.sqrt(np.clip(np.minimum(t, 1 - t) / .035, .05, 1)); add(M.varre(a + (b - a) * t[:, None], M.elipse(12), None, larg=w, alt=w, mat=mat), nome)
    # crânio visto por dentro da cabeça: caixa, órbitas, nariz, dentes e mandíbula
    c = B.cab; oy = c.r['olho'][1]
    def fc(p):
        d = np.linalg.norm(p - c.C, axis=1); v = p - c.C; u = v / np.maximum(d, 1e-9)[:, None]; r = c.raio(u) - .031 - .020 * ss(oy + .03, oy - .07, p[:, 1]) * np.abs(u[:, 0]); q = d - r; q = np.maximum(q, .808 - p[:, 1] - .10 * np.clip(.06 - p[:, 2], 0, 1)); ax = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); f = c.C[2] + c.raio(M.un(np.array([[0, oy, .165]]) - c.C))[0] - .031
        q = M.funde(q, M.d_caps(ax, (.052, oy - .056, f - .012), (.150, oy - .036, .055), .015, .011), .016); q = M.funde(q, M.d_elip(p, (0, .822, f - .040), (.056, .026, .034)), .014)
        for sg in (1, -1): q = M.tira(q, M.d_elip(p, (sg * .080, oy + .002, f + .004), (.047, .044, .062)), .010); q = M.tira(q, M.d_elip(p, (sg * .172, .852, .090), (.026, .034, .060)), .018)
        return M.tira(q, M.funde(M.d_elip(p, (-.0085, .862, f + .008), (.0105, .021, .050)), M.d_elip(p, (.0085, .862, f + .008), (.0105, .021, .050)), .003), .005)
    cr = M.iso(fc, (-.21, .775, -.215), (.21, 1.27, .205), .0044, 'osso', None, 2); f = c.C[2] + c.raio(M.un(np.array([[0, oy, .165]]) - c.C))[0] - .031; ax = np.stack([np.abs(cr.p[:, 0]), cr.p[:, 1], cr.p[:, 2]], 1); e1 = 1 - ss(1.03, 1.20, np.linalg.norm((ax - [.080, oy + .002, f + .004]) / [.047, .044, .062], axis=1)); e2 = 1 - ss(1.03, 1.30, np.linalg.norm((ax - [.0085, .862, f + .008]) / [.0125, .023, .050], axis=1)); cr.cor = cr.cor * (1 - .90 * np.clip(np.maximum(e1 * ss(.002, .024, f + .004 - ax[:, 2]), e2), 0, 1))[:, None]; add(cr, 'head')
    def fm(p): q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); a = M.d_caps(q, (0, .772, .125), (.085, .785, .085), .017, .016); b = M.d_caps(q, (.085, .785, .085), (.130, .835, .000), .016, .013); return M.funde(M.funde(a, b, .02), M.d_caps(q, (.130, .835, 0), (.132, .885, -.012), .013, .012), .012)
    add(M.iso(fm, (-.165, .740, -.045), (.165, .915, .160), .0055, 'osso', None, 2), 'jaw'); xs = np.linspace(-.040, .040, 10)
    for yy, nm in ((.8075, 'head'), (.7905, 'jaw')): zz = f - .012 - 5.0 * xs ** 2; add(M.caixinhas(np.stack([xs, np.full(10, yy), zz], 1), [1, 0, 0], [0, 1, 0], [0, 0, 1], (.0040, .0065, .0040), 'osso', (1.1, 1.1, 1.08)), nm)
    # coluna: vértebras e discos
    ks = ['hips', 'spine', 'chest', 'upperChest', 'neck', 'head']; cam = M.spline(np.array([J[ix[k]] + [0, 0, -.020 - .012 * math.sin(i * 1.25)] for i, k in enumerate(ks)]), 60); s = np.linspace(.02, .97, 17)
    for i, t in enumerate(s):
        q = np.array([np.interp(t, np.linspace(0, 1, 60), cam[:, k]) for k in range(3)]); nm = ks[int(np.searchsorted([J[ix[k]][1] for k in ks], q[1], 'right') - 1)] if q[1] > J[0][1] else 'hips'; r = .0165 - .0060 * t; add(M.varre(q + np.array([0, 1, 0]) * np.linspace(-.0078, .0078, 7)[:, None], M.elipse(14), np.array([0, 0, 1.]), larg=r * np.array([.9, 1.06, .98, .95, .98, 1.06, .9]), alt=r * np.array([.9, 1.06, .98, .95, .98, 1.06, .9]) * .9, mat='osso'), nm); osso(q + [0, -.001, -r * .7], q + [0, -.009, -r * 2.2], .0032, nm, 1.2)
        for sg in (1, -1): osso(q + [0, 0, -r * .5], q + [sg * r * 1.9, .002, -r * .9], .0030, nm, 1.2)
        if i < 16: add(M.esfera(q + [0, .0128, 0], (r * .92, .0040, r * .82), 14, 'disco'), nm)
    # costelas e esterno
    for i, y in enumerate(np.linspace(.500, .640, 8)):
        w = .092 * (1 - .42 * ((y - .555) / .11) ** 2) * e.prop['ombro']; d = .066 * (1 - .30 * ((y - .555) / .11) ** 2); nm = 'upperChest' if y > .560 else 'chest'; a = np.linspace(math.pi * .98, .32 if i > 1 else .95, 22)
        for sg in (1, -1): add(M.varre(np.stack([sg * w * np.sin(a), y + .012 - .030 * (1 + np.cos(a)) * .8, -.022 + d * -np.cos(a) * -1 * -1 + .0], 1) * [1, 1, 1] if False else np.stack([sg * w * np.sin(a), y + .016 - .017 * (1 + np.cos(a)), -.016 + d * np.cos(a)], 1), M.elipse(8), None, larg=.0042, alt=.0042, mat='osso'), nm)
    add(M.varre(np.stack([np.zeros(12), np.linspace(.500, .632, 12), np.linspace(.056, .044, 12)], 1), M.elipse(12), np.array([0, 0, 1.]), larg=np.linspace(.006, .013, 12), alt=.0045, mat='osso'), 'upperChest')
    # bacia
    hy = J[ix['leftUpperLeg']][1]; hx = J[ix['leftUpperLeg']][0]
    def fb(p): q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); a = M.d_elip(q, (hx * .86, hy + .036, -.012), (.050, .044, .030)); a = M.tira(a, M.d_elip(q, (hx * .80, hy + .052, .012), (.040, .036, .026)), .010); b = M.d_caps(q, (hx, hy + .008, 0), (.006, hy - .016, .034), .012, .010); c_ = M.d_caps(q, (hx * .9, hy, -.012), (.030, hy - .032, -.006), .011); return M.funde(M.funde(M.funde(a, b, .012), c_, .012), M.d_elip(q, (0, hy + .038, -.034), (.026, .036, .014)), .012)
    add(M.iso(fb, (-.145, hy - .060, -.065), (.145, hy + .095, .060), .0050, 'osso', None, 2), 'hips')
    jt = []
    for sd, sg in E.LADOS:
        g = lambda n: J[ix[sd + n]]; osso(g('Shoulder') * [.35, 1, 1] + [0, .012, .040], g('UpperArm') + [0, .010, 0], .0062, sd + 'Shoulder', 1.35); add(M.iso(lambda p, c_=g('UpperArm'), sg=sg: np.maximum(M.d_elip(p, c_ + np.array([-sg * .038, -.040, -.040]), (.030, .045, .007)), -1), g('UpperArm') + [-.080, -.095, -.060], g('UpperArm') + [.080, .020, -.018], .0045, 'osso', None, 1), sd + 'Shoulder'); osso(g('UpperArm'), g('LowerArm'), .0092, sd + 'UpperArm', 1.75); a, b = g('LowerArm'), g('Hand'); osso(a + [0, .0055, 0], b + [0, .0040, .0050], .0058, sd + 'LowerArm', 1.5); osso(a + [0, -.0055, -.002], b + [0, -.0040, -.0055], .0052, sd + 'LowerArm', 1.5); osso(g('UpperLeg'), g('LowerLeg'), .0125, sd + 'UpperLeg', 1.75); a, b = g('LowerLeg'), g('Foot'); osso(a, b, .0100, sd + 'LowerLeg', 1.7); osso(a + [sg * .013, -.012, -.004], b + [sg * .012, .004, -.004], .0048, sd + 'LowerLeg', 1.4); add(M.esfera(g('LowerLeg') + [0, .004, .020], (.0125, .0140, .0070), 16, 'osso'), sd + 'LowerLeg'); f = g('Foot'); t = g('Toes'); add(M.iso(lambda p, f=f: M.funde(M.funde(M.d_caps(p, (f[0], .026, f[2] - .036), (f[0], .046, f[2] + .002), .0165, .0150), M.d_caps(p, (f[0], .050, f[2] + .002), (f[0], .040, f[2] + .026), .0170, .0140), .010), M.d_caps(p, (f[0] - .010, .036, f[2] + .026), (f[0] + .010, .036, f[2] + .026), .0110), .008), (f[0] - .036, 0, f[2] - .062), (f[0] + .036, .078, f[2] + .050), .0040, 'osso', None, 2), sd + 'Foot')
        for k in range(5): x = f[0] + (k - 2) * .0135; osso([f[0] + (k - 2) * .0070, .046, f[2] + .020], [x, .022, t[2] - .004], .0044, sd + 'Foot', 1.5); osso([x, .021, t[2] + .001], [x * 1.0, .017, t[2] + (.034 if k != (4 if sg > 0 else 0) else .026)], .0040, sd + 'Toes', 1.4)
        h = g('Hand'); mk = e.prop['mao']
        for q in range(4): add(M.esfera(h + np.array([sg * .010, 0, (q - 1.5) * .0092]) * mk, (.0062, .0058, .0052), 12, 'osso'), sd + 'Hand')
        for d in E.DEDOS:
            p = [h + np.array(v) * [sg, 1, 1] * mk for v in E.MAO[d]]; osso(h + np.array([sg * .017, 0, (p[0] - h)[2] * .62]) if d != 'Thumb' else h + np.array([sg * .008, -.002, .012]) * mk, p[0], .0032, sd + 'Hand', 1.5)
            for k in range(3): osso(p[k], p[k + 1], .0032 - .0004 * k, sd + d + E.FAL[k], 1.5)
        for n, r in (('UpperArm', .0165), ('LowerArm', .0140), ('Hand', .0115), ('UpperLeg', .0190), ('LowerLeg', .0175), ('Foot', .0140)): jt.append((sd + n, r))
    for n, r in jt + [('neck', .0125), ('head', .0125), ('hips', .0150)]: x = M.esfera((e.cab0 if n == 'head' else J[ix[n]]) + ([0, 0, -.020] if n in ('neck', 'head', 'hips') else [0, 0, 0]), (r * 1.06,) * 3, 18, 'junta'); add(x, n)
    r = M.une([x for x in ps], 'osso') if False else ps; L = lote_solto(ps, MAT_OSSO); ao = m.oclui(L['p'], L['n'], L['tri'], .07, 40); L['cor'][:, 3] = np.clip((ao - .05) / .75, 0, 1); L['j'] = np.ascontiguousarray(np.concatenate([x.j for x in ps]), np.uint16); L['w'] = np.ascontiguousarray(np.concatenate([x.w for x in ps]), np.float32); _oss[B.nome] = L; return L
def lote_ossos(at, f):
    """esqueleto na pose do quadro"""
    L = ossada(at.B); f = int(np.clip(f, 0, at.n - 1)); K = np.ascontiguousarray(at.K[f] * at.B.escala, np.float32); K = np.concatenate([K, np.zeros((1, 12), np.float32)]); p, n = np.empty_like(L['p']), np.empty_like(L['n']); m.L.pele(len(p), m.P(L['p']), m.P(L['n']), m.P(L['j']), m.P(L['w']), m.P(K), m.P(p), m.P(n)); return dict(L, p=p, n=n)

# ---------------------------------------------------------------- cenário de estúdio, como o fundo das imagens
def tijolos(larg=7., alto=3.4, z=-1.15, cor='#1b1b20', semente=4, halo=(0., .85, 1.5, .85, 1.1)):
    """halo = mancha de luz na parede: (x, y, meia largura, meia altura, força)"""
    r = np.random.RandomState(semente); bw, bh = .230, .078; C_, X, Y, Z_, co = [], [], [], [], []
    for j in range(int(alto / bh) + 1):
        for i in range(int(larg / bw) + 2):
            x = -larg / 2 + (i + (.5 if j % 2 else 0)) * bw; C_.append([x + r.normal(0, .0015), .055 + j * bh, z + r.normal(0, .004)]); a = r.normal(0, .010); X.append([math.cos(a), math.sin(a) * .4, 0]); Y.append([-math.sin(a) * .4, math.cos(a), 0]); Z_.append([0, 0, 1]); lz = 1 + halo[4] * math.exp(-((x - halo[0]) / halo[2]) ** 2 - ((.055 + j * bh - halo[1]) / halo[3]) ** 2); co.append(M.cor(cor) * r.uniform(.62, 1.35) * (1 + r.normal(0, .03, 3)) * lz ** .6)
    b = M.caixinhas(C_, np.array(X, float), np.array(Y, float), np.array(Z_, float), (bw / 2 - .0065, bh / 2 - .0060, .030), 'tijolo'); b.cor = np.repeat(np.clip(np.array(co), 0, 1), 24, 0); f = M.grade(np.array([[[-larg, -.2, z + .012], [larg, -.2, z + .012]], [[-larg, alto + .4, z + .012], [larg, alto + .4, z + .012]]]), mat='massa', cor=M.cor('#0d0d10')); f = f.vira() if f.n[0, 2] < 0 else f; return [b, f]
def chao(larg=9., z0=-1.16, z1=5., cor='#17171b', n=110):
    x = np.linspace(-larg / 2, larg / 2, n); z = np.linspace(z0, z1, n); X, Z_ = np.meshgrid(x, z); P = np.stack([X, 0 * X, Z_], -1); g = M.grade(P, mat='chao', cor=M.cor(cor)); g = g.vira() if g.n[0, 1] < 0 else g; q = M.ruido3(g.p, 2.3, 3) * .30 + M.ruido3(g.p, 7., 8) * .18; g.cor = np.clip(g.cor * (1 + q[:, None]), 0, 1); return g
class Estudio:
    """parede de tijolo escuro e chão de pedra, como o fundo das imagens. z = distância da parede"""
    mats = dict(tijolo=dict(cor=(1., 1., 1.), rug=.82, f0=.035, rel='camurca', relevo=.35, relesc=60., manchas=.35), massa=dict(cor=(1., 1., 1.), rug=.95), chao=dict(cor=(1., 1., 1.), rug=.46, f0=.045, rel='couro', relevo=.10, relesc=16., manchas=.30))
    luz = dict(nome='estudio')
    def __init__(s, z=-1.15, larg=7., **k): p = tijolos(z=z, larg=larg, **k); c = chao(larg=larg + 2, z0=z - .01); s.l = lote_solto(p + [c], s.mats); q = s.l['p']; d = np.minimum(np.clip((q[:, 2] - z - .02) / .35, 0, 1) + (q[:, 1] > .01) * 1., 1); h = np.clip(q[:, 1] / .30, 0, 1); s.l['cor'][:, 3] = np.where(q[:, 1] > .001, .45 + .55 * h, .40 + .60 * d)

def caminho(ks):
    """câmera por quadros-chave: [(t, olho, alvo, abertura)] com curva macia"""
    T = np.array([k[0] for k in ks], float); V = np.array([[*k[1], *k[2], k[3]] for k in ks], float)
    if len(ks) == 1: return lambda t: (V[0, :3], V[0, 3:6], V[0, 6])
    p = PchipInterpolator(T, V, axis=0); return lambda t: (lambda v: (v[:3], v[3:6], v[6]))(p(np.clip(t, T[0], T[-1])))
class Plano:
    def __init__(s, cen, atores, cam, dur, raiox=None, dof=(.9, 5., 1.), treme=.0025, brilho=.35, vin=.30, sat=1.10, exp=None, luz=None, nome='', extra=None, ausentes=()):
        """raiox = função (t) -> (linha da varredura em 0..1 da altura do quadro, força) ou None. ausentes = atores que estão na cena, na marca deles, e ficaram fora do desenho: o laudo do quadro confere se algum deles devia aparecer"""
        s.ausentes = tuple(ausentes); s.cen, s.at, s.cam, s.dur, s.raiox, s.dof, s.treme, s.brilho, s.vin, s.sat, s.exp, s.luz, s.nome, s.extra = cen, atores, cam, dur, raiox, dof, treme, brilho, vin, sat, exp, luz, nome, extra
    def desenha(s, T, t):
        f = int(round(t * FPS)); T.luz(**{**dict(nome='estudio'), **(s.cen.luz if s.cen else {}), **(s.luz or {})}); o, al, fv = s.cam(t); nz = lambda k: math.sin(t * 1.3 + k) * .6 + math.sin(t * 2.7 + k * 2.1) * .4; o = np.array(o, float) + s.treme * np.array([nz(0), nz(2), 0]); T.camera(o, al, fv); lo = [a.lote(f) for a in s.at]; ex = s.extra(t, s.at) if s.extra else []; P_ = np.concatenate([l['p'][::50] for l in lo]); ce = (P_.min(0) + P_.max(0)) / 2; ra = float(np.linalg.norm(P_.max(0) - P_.min(0)) / 2) + .10; T.area_sombra(ce + [0, -.05, 0], ra); per = m.junta(lo + ex); T.projeta_sombra(per); fundo = None
        if s.cen:  # fundo a meia resolução: vai sair de foco mesmo
            W, H = T.w, T.h; T.tamanho(W // 2, H // 2); T.camera(o, al, fv); T.desenha(s.cen.l); T.oclusao(.10, .8, .7); fundo = s._desfoca(T, np.linalg.norm(np.asarray(al) - o), W, H); T.tamanho(W, H); T.camera(o, al, fv); s._contato(T, fundo, f)
        x = s.raiox(t) if s.raiox else None
        if x is None or x[1] <= 0: T.desenha(per); T.oclusao(); return T.acaba(fundo, s.brilho, s.vin, s.sat, exp=s.exp)
        return s._raiox(T, per, fundo, f, x)
    letreiro = None  # função (imagem, tela, tempo, atores) -> imagem
    def _contato(s, T, fundo, f):
        """o chão escurece onde a sola encosta: sem isso o boneco parece colado por cima do cenário"""
        w, h = T.w // 2, T.h // 2; k = np.zeros((h, w), np.float32); an = np.linspace(0, 2 * np.pi, 28, endpoint=False)
        for a in s.at:
            g = int(np.clip(f, 0, a.n - 1)); e = a.B.esq
            for sd in ('left', 'right'):
                j = I[sd + 'Foot']; pt = np.stack([.047 * np.sin(an), np.full(28, -e.tz), .024 + .082 * np.cos(an)], 1); p = (a.P[g, j] + qrot(a.G[g, j], pt)) * a.B.escala; y = max(float(p[:, 1].min()), 0.); q = T.projeta(p * [1, 0, 1]); m1 = T.projeta(np.stack([p.mean(0) * [1, 0, 1], p.mean(0) * [1, 0, 1] + [.01, 0, 0]])); px = np.linalg.norm(m1[1, :2] - m1[0, :2]) * 50  # pontos por metro, em meia resolução
                if q[:, 2].min() <= .05 or (q[:, 1] < 0).all() or (q[:, 1] > T.h + 200).all(): continue
                l = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(l, np.round(q[:, :2] * 8).astype(np.int32), 255, cv2.LINE_AA, 4); l = l.astype(np.float32) / 255; fo = math.exp(-y / .020); c1 = cv2.GaussianBlur(l, (0, 0), max(.007 * px, .6)); c2 = cv2.GaussianBlur(l, (0, 0), max(.034 * px, 1.6)); k = 1 - (1 - k) * (1 - fo * np.clip(.66 * c1 + .74 * c2, 0, .90))
        if k.max() > 0: fundo[..., :3] *= (1 - cv2.resize(k, (T.w, T.h), interpolation=cv2.INTER_LINEAR))[..., None]
    def quadro(s, T, t): im = s.desenha(T, t); return s.letreiro(im, T, t, s.at) if s.letreiro else im
    def _desfoca(s, T, zf, W, H):
        """fundo fora de foco, mais longe = mais borrado"""
        a, b, k = s.dof; c = T.cor[..., :3].copy(); z = 1 / np.maximum(T.prof, 1e-3); w = (np.clip((z - zf - a * .35) / (b - a), 0, 1) ** .7 * k)[..., None].astype(np.float32); h = H / 1080; g = lambda x, sg: cv2.resize(cv2.GaussianBlur(cv2.resize(x, (T.w // 2, T.h // 2), interpolation=cv2.INTER_AREA), (0, 0), sg), (T.w, T.h)); b1 = cv2.GaussianBlur(c, (0, 0), 2.2 * h); b2 = g(c, 3.0 * h); r = np.where(w < .5, c + (b1 - c) * w * 2, b1 + (b2 - b1) * (w * 2 - 1)); r = cv2.resize(r, (W, H), interpolation=cv2.INTER_LINEAR); return np.ascontiguousarray(np.dstack([r, np.ones((H, W), np.float32)]))
    def _raiox(s, T, per, fundo, f, x):
        """corpo translúcido com os ossos por dentro, da linha de varredura para baixo (ou para cima)"""
        y, k = x[0], x[1]; T.desenha(per); T.oclusao(); normal = T.acaba(fundo, s.brilho, s.vin, s.sat, exp=s.exp).astype(np.float32); alfa = T.cor[..., 3].copy(); nor = T.nor.copy(); oss = m.junta([lote_ossos(a, f) for a in s.at]); T.projeta_sombra(oss); T.desenha(oss); T.oclusao(.03, .8, .7); r, u, fr = T.eixos; vz = np.clip(-(nor @ fr), 0, 1); bor = (1 - vz) ** 2.2 * alfa; base = fundo.copy() if fundo is not None else np.zeros((T.h, T.w, 4), np.float32); base[..., :3] = base[..., :3] * (1 - .35 * alfa[..., None]) + np.array([.030, .085, .150]) * (.45 * alfa + 1.35 * bor)[..., None]; rx = T.acaba(np.ascontiguousarray(base.astype(np.float32)), .30, s.vin, 1.05, exp=.74).astype(np.float32); yy = (np.arange(T.h, dtype=np.float32) + .5)[:, None] / T.h; w = np.clip((y - yy) * T.h / 6 + .5, 0, 1) if x[2] > 0 else np.clip((yy - y) * T.h / 6 + .5, 0, 1); w = np.broadcast_to(w, (T.h, T.w))[..., None] * k; o = normal * (1 - w) + rx * w; li = np.exp(-np.abs(yy - y) * T.h / (3.5 * T.h / 1080)) * (0 < y < 1); gl = np.exp(-np.abs(yy - y) * T.h / (30 * T.h / 1080)) * (0 < y < 1); o = o + (np.array([90, 190, 255.]) * .85 * li[..., None] + np.array([30, 90, 150.]) * .45 * gl[..., None]) * (.35 + .65 * alfa[..., None]); return np.clip(o, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- letreiros
_fo = {}
def _fonte(peso, tam):
    from PIL import ImageFont
    k = (peso, int(tam))
    if k not in _fo:
        c = [f'/usr/share/fonts/truetype/google-fonts/Poppins-{peso}.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']; _fo[k] = ImageFont.truetype(next(p for p in c if os.path.exists(p)), int(tam))
    return _fo[k]
@__import__('functools').lru_cache(256)
def _letra(txt, tam, cor, peso, sombra):
    from PIL import Image, ImageDraw, ImageFilter
    f = _fonte(peso, tam); x0, y0, x1, y1 = f.getbbox(txt); m_ = int(tam * .6); w, h = x1 - x0 + 2 * m_, int(tam * 1.5) + 2 * m_; a = Image.new('L', (w, h), 0); ImageDraw.Draw(a).text((m_ - x0, m_), txt, 255, font=f); s = np.asarray(a.filter(ImageFilter.GaussianBlur(tam * .16)), np.float32) / 255 * sombra; a = np.asarray(a, np.float32) / 255; return a, np.clip(s * 1.6, 0, 1), m_
def texto(im, txt, x, y, tam=34, cor=(255, 255, 255), alfa=1., peso='Medium', ancora=.5, sombra=.75):
    """escreve na imagem RGB uint8. (x, y) = topo do texto; ancora 0 = esquerda, .5 = meio, 1 = direita"""
    if alfa <= .01: return im
    a, s, m_ = _letra(txt, int(tam), cor, peso, sombra); h, w = a.shape; x0, y0 = int(round(x - m_ - (w - 2 * m_) * ancora)), int(round(y - m_)); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, im.shape[1]), min(y0 + h, im.shape[0])
    if X1 <= X0 or Y1 <= Y0: return im
    c = slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0); q = im[Y0:Y1, X0:X1].astype(np.float32); q = q * (1 - s[c][..., None] * alfa); q = q * (1 - a[c][..., None] * alfa) + np.array(cor, np.float32) * a[c][..., None] * alfa; im[Y0:Y1, X0:X1] = np.clip(q, 0, 255).astype(np.uint8); return im
def seta(im, p, q, alfa=1., cor=(255, 170, 70), k=1.):
    """linha fina da letra até a junta, com uma bolinha na ponta"""
    if alfa <= .01: return im
    c = im.copy(); f = lambda a: (int(a[0] * 16), int(a[1] * 16)); cv2.line(c, f(p), f(q), cor, max(1, int(round(2 * k))), cv2.LINE_AA, 4); cv2.circle(c, f(q), int(5.5 * k * 16), cor, -1, cv2.LINE_AA, 4); return cv2.addWeighted(c, alfa, im, 1 - alfa, 0)
def _marca(plano, *k):
    """impressão digital do plano: muda se mudar o movimento, o rosto, a câmera ou o código, para não reaproveitar pedaço velho"""
    h = hashlib.sha1(repr(k).encode()); aq = os.path.dirname(os.path.abspath(__file__)); [h.update(open(os.path.join(aq, f), 'rb').read()) for f in sorted(os.listdir(aq)) if f.endswith(('.py', '.c')) and f != 'som_teste.py']
    if os.path.isfile(sys.argv[0]): h.update(open(sys.argv[0], 'rb').read())
    for a in plano.at: [h.update(np.ascontiguousarray(x).tobytes()) for x in (a.K, a.ol, a.fecha, a.boca, *(a.car[c] for c in CAMPOS))]
    for t in np.linspace(0, plano.dur, 25): h.update(repr([np.round(np.asarray(v, float), 5).tolist() for v in plano.cam(t)]).encode())
    return h.hexdigest()[:12]
def filma(plano, arq, fps=60, w=1920, h=1080, ini=0., fim=None, pos=None, crf=16, log=True, parte=1.):
    """desenha e grava o plano em pedaços de `parte` segundos. Se a máquina cair, chame de novo: ele continua de onde parou"""
    fim = plano.dur if fim is None else fim; n = int(round((fim - ini) * fps)); k = max(int(round(parte * fps)), 1); pasta = f'{arq[:-4]}.{_marca(plano, fps, w, h, ini, fim, crf, k)}'; os.makedirs(pasta, exist_ok=True); T = None; ps = []; t0 = time.time(); novos = 0
    for a in range(0, n, k):
        p = f'{pasta}/{a:06d}.mp4'; tmp = p.replace('.mp4', '.fazendo.mp4'); ps.append(p); b = min(a + k, n)
        if os.path.exists(p): continue
        T = T or m.Tela(w, h, 2048); f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-video_track_timescale', str(fps * 256), tmp], stdin=subprocess.PIPE)
        for i in range(a, b): t = ini + i / fps; im = plano.quadro(T, t); im = pos(im, t) if pos else im; f.stdin.write(im.tobytes())
        f.stdin.close()
        if f.wait(): raise RuntimeError(f'o ffmpeg parou no pedaço {p}')
        os.rename(tmp, p); novos += b - a; log and print(f'{os.path.basename(arq)}: {b} de {n} quadros, {(time.time() - t0) / novos:.2f} s por quadro', flush=True)
    li = f'{pasta}/lista.txt'; open(li, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in ps)); tmp = arq.replace('.mp4', '.fazendo.mp4'); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', li, '-c', 'copy', '-movflags', '+faststart', tmp]); os.rename(tmp, arq); shutil.rmtree(pasta)
