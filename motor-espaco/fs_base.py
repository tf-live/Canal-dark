"""Base do filme da Starship: tempos da voz, planos, telas dos dois motores, composicao e ferramentas de sobreposicao."""
import os, sys, math, time, functools, subprocess, json
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../m3d', AQ + '/..']
import espaco as E, palcos as Pa, modelos as Mo, cenas_voo as V, mapas as Mp
from cenas_voo import *
SD = '/home/claude/work/starship'; VID = SD + '/video'; MID = SD + '/midia'; REPO = '/home/claude/canal-dark'
FPS = 60; W, H = 1920, 1080
TEMPOS = json.load(open(SD + '/audio/tempos.json')); BL = TEMPOS['blocos']; TOTAL = TEMPOS['dur']
ABRE = (round((BL[6]['t1'] + .42) * FPS) / FPS, round((BL[6]['t1'] + .42 + 4.5) * FPS) / FPS)
import unicodedata, re
def _norm(t): t = unicodedata.normalize('NFD', str(t).lower()); return re.sub(r'[^a-z0-9]', '', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))
_F = []
def fala():
    if not _F:
        import palco as P; _F.append(P.Fala(SD + '/audio/voz.wav', SD + '/audio/tempos.json', REPO + '/narracoes/starship-16', SD + '/starship-16.json'))
    return _F[0]
_CP = SD + '/audio/palavras.json'; _PAL = {}
def palavras():
    """tempo medido no som de cada palavra falada, guardado em arquivo (rapido de abrir)"""
    if not _PAL:
        k = os.path.getmtime(SD + '/audio/voz.wav')
        if not os.path.exists(_CP) or os.path.getmtime(_CP) < k: F = fala(); json.dump([[(w, round(float(a), 3), round(float(b), 3)) for w, a, b in F.palavras(i)] for i in range(len(F.bl))], open(_CP, 'w'), ensure_ascii=False)
        _PAL['p'] = json.load(open(_CP))
    return _PAL['p']
def p(b, palavra, n=1, fim=False):
    """hora no video em que comeca (ou acaba) a n-esima palavra do bloco b que inicia por `palavra`"""
    al = _norm(palavra); k = 0
    for w, a, z in palavras()[b]:
        if (_norm(w) == al) if len(al) <= 2 else _norm(w).startswith(al):   # palavrinha: tem de ser igual
            k += 1
            if k == n: return z if fim else a
    raise KeyError((b, palavra, n, [w for w, *_ in palavras()[b]]))
t0 = lambda b: BL[b]['t0']; t1 = lambda b: BL[b]['t1']
qd = lambda t: int(round(t * FPS))
PL = []  # (nome, T0, T1, funcao, fps do 3D)
def plano(T0, T1, fps=30):
    def d(f): PL.append((f.__name__, qd(T0) / FPS, qd(T1) / FPS, f, fps)); return f
    return d
class Q:
    """um plano: a, z = hora no video; dur; t(b, palavra) = hora dentro do plano"""
    def __init__(s, T0, T1): s.a, s.z, s.dur = T0, T1, T1 - T0
    def t(s, b, w, n=1, fim=False): return p(b, w, n, fim) - s.a
    def i(s, b): return BL[b]['t0'] - s.a
    def f(s, b): return BL[b]['t1'] - s.a
    def fala(s, quem='narrador', blocos=None): return fala().pedacos(quem, s.a, s.z, blocos)
# ---------------------------------------------------------------- telas dos motores
_T = {}
def tela(w=None, h=None):
    w, h = w or RES[0], h or RES[1]
    if _T.get('e') is None or (_T['e'].w, _T['e'].h) != (w, h): _T['e'] = E.Tela(w, h)
    return _T['e']
RES = [W, H]     # resolucao em que o 3D e desenhado (muda na folha de contato)
def tela_m():
    import motor as m, direcao as D
    if _T.get('m') is None or (_T['m'].w, _T['m'].h) != tuple(RES): _T['m'] = m.Tela(RES[0], RES[1], 4, 4096); D.ANIME['traco'] = 2.3 if RES[0] == W else 2.3 * max(.45, RES[0] / 1920 * 1.3)
    return _T['m']
def cheio(im): return im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR)
class E3:
    """cena do motor 'espaco': f(tela, t) arruma tudo; aqui desenha e guarda o quadro (30 por segundo, repetido)"""
    def __init__(s, f, fps=30, **ac): s.f, s.fps, s.ac, s.k, s.im = f, fps, ac, None, None
    def __call__(s, t):
        k = int(math.floor(t * s.fps + 1e-6))
        if k != s.k: T_ = tela(); T_.zera(); s.f(T_, k / s.fps); s.im = cheio(T_.desenha(**s.ac)); s.k = k
        return s.im.copy()
class Toon:
    """plano do motor de personagens"""
    def __init__(s, pl): s.pl = pl
    def __call__(s, t): return cheio(s.pl.desenha(tela_m(), t)).copy()
class Sobre:
    """personagem desenhado por cima de outra imagem. sombra: escurece um pouco atras dele"""
    def __init__(s, fundo, pl, ini=-1, fim=1e9, entra=.0, halo=.0): s.fundo, s.pl, s.ini, s.fim, s.entra, s.halo = fundo, pl, ini, fim, entra, halo
    def __call__(s, t):
        b = s.fundo(t)
        if not s.ini <= t <= s.fim: return b
        T_ = tela_m(); im = s.pl.desenha(T_, t); al = np.clip(T_.cor[..., 3] * 255, 0, 255).astype(np.uint8); al = cv2.dilate(al, np.ones((3, 3), np.uint8)); im, al = cheio(im), (al if al.shape[1] == W else cv2.resize(al, (W, H))); u = 1.
        if s.entra: u = min(1., max(0., (t - s.ini) / s.entra)) * min(1., max(0., (s.fim - t) / s.entra)) if s.fim < 1e8 else min(1., max(0., (t - s.ini) / s.entra))
        e = 1 - (1 - u) ** 3
        if e < 1: dy = int((1 - e) * 700); M_ = np.float32([[1, 0, 0], [0, 1, dy]]); im = cv2.warpAffine(im, M_, (W, H)); al = cv2.warpAffine(al, M_, (W, H))
        if s.halo: q = cv2.GaussianBlur(cv2.resize(al, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 9); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR); b = cv2.multiply(b, cv2.merge([255 - (q * s.halo).astype(np.uint8)] * 3), scale=1 / 255.)
        k = 255 - al; return cv2.add(cv2.multiply(b, cv2.merge([k, k, k]), scale=1 / 255.), im)
class Corta:
    """varias imagens em sequencia: [(inicio, fonte)]"""
    def __init__(s, *ps): s.ps = ps
    def __call__(s, t):
        k = max([i for i, (a, _) in enumerate(s.ps) if t >= a - 1e-6] or [0]); return s.ps[k][1](t - s.ps[k][0])
class Solido:
    def __init__(s, cor=(10, 14, 34), cor2=None): y = np.linspace(0, 1, H)[:, None, None]; s.im = np.broadcast_to((np.array(cor, float) + (np.array(cor2 or cor, float) - np.array(cor, float)) * y), (H, W, 3)).astype(np.uint8)
    def __call__(s, t): return s.im.copy()
# ---------------------------------------------------------------- midia real
CRED = {}
def creditos():
    if not CRED and os.path.exists(MID + '/creditos.json'):
        d = json.load(open(MID + '/creditos.json')); [CRED.__setitem__(x['id'], x) for x in (d if isinstance(d, list) else d.get('itens', d.values() if isinstance(d, dict) else []))]
    return CRED
def acha_midia(i):
    for e in ('.jpg', '.png', '.jpeg', '.webp', '.mp4', '.webm', '.ogv', '.mov', '.gif', '.tif', '.tiff'):
        if os.path.exists(f'{MID}/{i}{e}'): return f'{MID}/{i}{e}'
    raise FileNotFoundError(i)
def _cobre(im, w=W, h=H):
    k = max(w / im.shape[1], h / im.shape[0]); return k
class Foto:
    """foto com movimento lento: de/para = (cx, cy, zoom) com cx, cy em fracao da foto e zoom 1 = cobre a tela"""
    def __init__(s, arq, dur, de=(.5, .5, 1.), para=(.5, .5, 1.12), brilho=1., liso=True, ajusta=False):
        im = cv2.imread(arq if '/' in arq else acha_midia(arq)); assert im is not None, arq; s.a, s.b, s.dur, s.liso = de, para, dur, liso; k = _cobre(im) if not ajusta else min(W / im.shape[1], H / im.shape[0]); zm = max(de[2], para[2]) * k
        if zm < .62: f = max(.05, zm * 1.35); im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        s.im = im[..., ::-1].copy(); s.im = cv2.convertScaleAbs(s.im, alpha=brilho) if brilho != 1 else s.im; s.k = _cobre(s.im) if not ajusta else min(W / s.im.shape[1], H / s.im.shape[0]); s.aj = ajusta
        if ajusta: q = cv2.resize(s.im, (W, H), interpolation=cv2.INTER_AREA); s.bg = cv2.convertScaleAbs(cv2.GaussianBlur(q, (0, 0), 40), alpha=.45)
    def __call__(s, t):
        u = min(1., max(0., t / s.dur)); u = u * u * (3 - 2 * u) * .5 + u * .5 if s.liso else u; cx, cy, z = [a + (b - a) * u for a, b in zip(s.a, s.b)]; k = s.k * z; h, w = s.im.shape[:2]
        if not s.aj: cx = min(max(cx, W / 2 / k / w), 1 - W / 2 / k / w); cy = min(max(cy, H / 2 / k / h), 1 - H / 2 / k / h)
        M_ = np.float32([[k, 0, W / 2 - cx * w * k], [0, k, H / 2 - cy * h * k]])
        if s.aj: o = s.bg.copy(); return cv2.warpAffine(s.im, M_, (W, H), o, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        return cv2.warpAffine(s.im, M_, (W, H), flags=cv2.INTER_LINEAR if k > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
class Video:
    """trecho de video real. ini = segundo do arquivo; vel = velocidade; recorte = (cx, cy, zoom) ou funcao de t"""
    def __init__(s, arq, ini, dur, vel=1., recorte=(.5, .5, 1.), brilho=1., ajusta=False, larg=None, con=1.):
        s.arq = arq if '/' in arq else acha_midia(arq); q = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,duration:stream_tags=rotate:format=duration', '-of', 'json', s.arq], capture_output=True, text=True).stdout); st = q['streams'][0]; a, b = st['r_frame_rate'].split('/'); s.fps = float(a) / float(b); s.w, s.h = st['width'], st['height']; s.lim = float(q['format'].get('duration', 0) or 0)
        s.ini, s.dur, s.vel, s.rec, s.br, s.con, s.aj = ini, dur, vel, recorte, brilho, con, ajusta; z = recorte[2] if not callable(recorte) else 1.; L_ = larg or min(s.w, int(math.ceil(W * z * 1.0 / 2) * 2)); s.lw = min(s.w, L_); s.lh = int(round(s.h * s.lw / s.w / 2)) * 2; s.pr = None; s.k = -1; s.q = None; s.arq_fim = False
    def _abre(s, t): s.pr and (s.pr.stdout.close(), s.pr.wait()); s.k0 = int(t * s.vel * s.fps); s.k = s.k0 - 1; s.pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s.ini + s.k0 / s.fps:.4f}', '-i', s.arq, '-an', '-vf', f'scale={s.lw}:{s.lh}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 24)
    def _um(s):
        b = s.pr.stdout.read(s.lw * s.lh * 3)
        if len(b) < s.lw * s.lh * 3: s.arq_fim = True; return False
        s.q = np.frombuffer(b, np.uint8).reshape(s.lh, s.lw, 3); s.k += 1; return True
    def __call__(s, t):
        t = max(0., t); k = int(math.floor(t * s.vel * s.fps + 1e-6))
        if s.pr is None or k < s.k or k > s.k + 90: s.arq_fim = False; s._abre(t)
        while s.k < k and not s.arq_fim: s._um()
        im = s.q; cx, cy, z = s.rec(t) if callable(s.rec) else s.rec; e = (max if not s.aj else min)(W / s.lw, H / s.lh) * z
        if not s.aj: cx = min(max(cx, W / 2 / e / s.lw), 1 - W / 2 / e / s.lw); cy = min(max(cy, H / 2 / e / s.lh), 1 - H / 2 / e / s.lh)
        M_ = np.float32([[e, 0, W / 2 - cx * s.lw * e], [0, e, H / 2 - cy * s.lh * e]])
        if s.aj: o = cv2.convertScaleAbs(cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7), alpha=.5); o = cv2.resize(o, (W, H), interpolation=cv2.INTER_LINEAR); o = cv2.warpAffine(im, M_, (W, H), o, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        else: o = im.copy() if (s.lw, s.lh, z) == (W, H, 1.) else cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_LINEAR if e < 1.4 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return cv2.convertScaleAbs(o, alpha=s.br * s.con, beta=128 * (1 - s.con) * s.br) if (s.br != 1 or s.con != 1) else o
