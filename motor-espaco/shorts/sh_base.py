"""Base dos Shorts da Starship: tela em pe (1080x1920), legenda grande na area livre, selos, tempos da fala e gravacao."""
import os, sys, json, math, time, functools, re, difflib, subprocess
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../espaco', AQ + '/../m3d', AQ + '/..']
import fs_base as B
B.W, B.H = 1080, 1920; B.RES[:] = [1080, 1920]      # tudo que vem depois ja nasce em pe
from fs_3d import *
from fs_toon import *
from fs_graf2 import *
from fs_graf import _esq, _dir, _larg, _tela, _img
import fs_toon as FT, fs_3d as F3, fs_graf as FG, fs_graf2 as G2
from camadas import pop
from palco import _norm
from PIL import Image, ImageDraw, ImageFont
SH = SD + '/shorts'; CX, YL = 520, 1335               # centro da legenda: longe dos botoes da direita e do rodape
YT = 400                                              # altura dos titulos
# ---------------------------------------------------------------- tempos
class Linha:
    def __init__(s, nome): d = json.load(open(f'{SH}/{nome}/linha.json')); s.nome, s.dur, s.bl = nome, int(round(d['dur'] * FPS)) / FPS, d['blocos']
    def p(s, k, palavra, n=1, fim=False):
        al = _norm(palavra); q = 0
        for w, a, z in s.bl[k]['palavras']:
            if (_norm(w) == al) if len(al) <= 2 else _norm(w).startswith(al):
                q += 1
                if q == n: return z if fim else a
        raise KeyError((k, palavra, n, [w for w, *_ in s.bl[k]['palavras']]))
    def t0(s, k): return s.bl[k]['palavras'][0][1]
    def t1(s, k): return s.bl[k]['palavras'][-1][2]
class QS(Q):
    """plano do Short; t(k, palavra) = hora dentro do plano"""
    def __init__(s, L, a, z): s.L, s.a, s.z, s.dur = L, a, z, z - a
    def t(s, k, w, n=1, fim=False): return s.L.p(k, w, n, fim) - s.a
    def filme(s, k):
        """o mesmo pedaco na hora do filme grande (para a boca dos personagens)"""
        b = s.L.bl[k]; d = b['filme'] - b['t0']; return Q(s.a + d, s.z + d)
    def fala(s, quem='narrador', blocos=None):
        """boca do apresentador na narracao nova: as curvas saem do som original e seguem o tempo acelerado, palavra por palavra"""
        o = []; F = fala_sh(s.L.nome)
        for k, b in enumerate(s.L.bl):
            if b['tipo'] != 'n' or b['t1'] <= s.a or b['t0'] >= s.z or (blocos and k not in blocos): continue
            i = b['bloco']; c = F.curva(i); W0 = F.palavras(i); a0 = F.bl[i]['t0']; x0 = np.array([v - a0 for w in W0 for v in w[1:3]]); x1 = np.array([v for w in b['palavras'] for v in w[1:3]]); m_ = np.r_[True, np.diff(x1) > 1e-4]; x0, x1 = x0[m_], x1[m_]; x0, x1 = np.r_[x0[0] - .3, x0, x0[-1] + .3], np.r_[x1[0] - .28, x1, x1[-1] + .28]
            a, e = max(s.a, b['t0']), min(s.z, b['t1']); n = int(round((e - a) * FPS)); u = np.clip(np.interp(a + np.arange(n) / FPS, x1, x0) * FPS, 0, len(c['V']) - 1.001); j = u.astype(int); f = (u - j)[:, None]; V_ = np.asarray(c['V']); A_ = np.asarray(c['abre']); o.append((a - s.a, dict(V=(V_[j] * (1 - f) + V_[j + 1] * f).astype(np.float32), abre=A_[j] * (1 - f[:, 0]) + A_[j + 1] * f[:, 0], enfase=[(float(np.interp(q, x0, x1)) - a, w) for q, w in c['enfase'] if a <= np.interp(q, x0, x1) < e])))
        return o
_FS = {}
def fala_sh(nome):
    if nome not in _FS: import palco as P_; d = f'{SH}/{nome}'; _FS[nome] = P_.Fala(d + '/orig.wav', d + '/tempos_orig.json', f'{REPO}/narracoes/short-starship-{nome}', f'{REPO}/roteiros/short-starship-{nome}.json')
    return _FS[nome]
# ---------------------------------------------------------------- legenda
F_LEG = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
@functools.lru_cache(None)
def fonte(tam, peso=800): f = ImageFont.truetype(F_LEG, tam); f.set_variation_by_axes([peso]); return f
LIGA = set('a o as os um uma de do da dos das e em no na nos nas ao pelo pela por pra pro para com sem que se nem mais so seu sua era ele ela quando esse essa cada mas'.split())
def _pedacos(T, maxi=27, maxp=6):
    n = len(T); best = [0.] + [1e9] * n; ant = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - maxp), j):
            L_ = len(' '.join(T[i:j]))
            if L_ > maxi and j - i > 1: continue
            c = 5. + ((L_ - 18) / 8.) ** 2; c += 9. if j - i == 1 and L_ < 9 and i > 0 and not re.search(r'[.,!?;:…]["”]?$', T[i - 1]) else 0; f = T[j - 1]; c += 9. * sum(bool(re.search(r'[.!?…]["”]?$', T[k])) for k in range(i, j - 1)) + 3. * sum(bool(re.search(r'[,;:]$', T[k])) for k in range(i, j - 1))
            if j < n:
                c += -4. if re.search(r'[.!?…]["”]?$', f) else -3. if re.search(r'[,;:]$', f) else 2.
                if _norm(f) in LIGA: c += 7.
                if re.match(r'^[0-9]', f) and re.match(r'^[a-z]', T[j]): c += 6.
            if best[i] + c < best[j]: best[j] = best[i] + c; ant[j] = i
    o = []; j = n
    while j: o.append((ant[j], j)); j = ant[j]
    return o[::-1]
def _casa(fala, pal):
    """palavras escritas (com numero em algarismo) x palavras faladas -> [(palavra escrita, ini, fim)]"""
    D_ = [w for w in fala.split()]; sp, mp = [], []
    for i, w in enumerate(D_):
        for q in re.split(r"[\-'’]+", w):
            if _norm(q): sp.append(_norm(q)); mp.append(i)
    fs = [_norm(w) for w, *_ in pal]; t = [None] * len(D_); e = [None] * len(D_)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, sp, fs, autojunk=False).get_opcodes():
        n = a1 - a0
        for k in range(n):
            if op == 'equal': q0 = q1 = b0 + k
            elif b1 > b0: q0 = b0 + (b1 - b0) * k // n; q1 = max(q0, b0 + (b1 - b0) * (k + 1) // n - 1)
            else: continue
            i = mp[a0 + k]; t[i] = pal[q0][1] if t[i] is None else min(t[i], pal[q0][1]); e[i] = pal[q1][2] if e[i] is None else max(e[i], pal[q1][2])
    o = []
    for i, w in enumerate(D_):
        if not _norm(w) and o: o[-1][0] += ' ' + w; continue
        a = t[i] if t[i] is not None else (o[-1][2] if o else pal[0][1]); o.append([w, a, e[i] if e[i] is not None else a + .1])
    return o
class Legenda:
    def __init__(s, L, y=YL, tam=74, larg=850):
        s.y, s.tam, s.larg = y, tam, larg; s.it = []
        for b in L.bl:
            W_ = _casa(b['fala'], b['palavras'])
            for i, j in _pedacos([w[0] for w in W_]): q = W_[i:j]; s.it.append([q[0][1] - .06, q[-1][2] + .30, tuple(w[0] for w in q), [w[1] for w in q]])
        for a, b in zip(s.it, s.it[1:]): a[1] = b[0] - .001 if b[0] - a[1] < .22 else a[1]
        s.fora = []          # intervalos em que a legenda some (quando o texto ja esta grande na tela)
    @functools.lru_cache(600)
    def _sp(s, ws, at):
        f = fonte(s.tam); es = f.getlength(' ') * .92; lw = [f.getlength(w) for w in ws]; n = len(ws); cor_ = range(1, n); best = (sum(lw) + es * (n - 1), None)
        if best[0] > s.larg: best = min(((max(sum(lw[:k]) + es * (k - 1), sum(lw[k:]) + es * (n - k - 1)) - (60 if re.search(r'[.,!?;:…]$', ws[k - 1]) else 0), k) for k in cor_), default=best)
        li = [range(n)] if best[1] is None else [range(best[1]), range(best[1], n)]; lg = [sum(lw[i] for i in l) + es * (len(l) - 1) for l in li]; k_ = min(1., s.larg / max(lg)); lh = int(s.tam * 1.20); bw, bh = int(max(lg)) + 90, lh * len(li) + 80; im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); so = Image.new('L', (bw, bh), 0); d, ds = ImageDraw.Draw(im), ImageDraw.Draw(so)
        for m_, l in enumerate(li):
            x = bw / 2 - lg[m_] / 2; y = 40 + lh * m_ + lh / 2
            for i in l: ds.text((x, y + 7), ws[i], font=f, fill=255, anchor='lm', stroke_width=11, stroke_fill=255); x += lw[i] + es
        for m_, l in enumerate(li):
            x = bw / 2 - lg[m_] / 2; y = 40 + lh * m_ + lh / 2
            for i in l: d.text((x, y), ws[i], font=f, fill=(20, 16, 44, 255), anchor='lm', stroke_width=10, stroke_fill=(20, 16, 44, 255)); x += lw[i] + es
            x = bw / 2 - lg[m_] / 2
            for i in l: d.text((x, y), ws[i], font=f, fill=(255, 214, 46, 255) if i == at else (255, 255, 255, 255), anchor='lm'); x += lw[i] + es
        a = np.array(im).astype(np.float32); sh = cv2.GaussianBlur(np.array(so).astype(np.float32), (0, 0), 7) * .45; al = a[..., 3:4] / 255; a[..., :3] *= al; k = 1 - al; a[..., 3:4] += sh[..., None] * k; a = np.clip(a, 0, 255).astype(np.uint8)
        if k_ < 1: a = cv2.resize(a, None, fx=k_, fy=k_, interpolation=cv2.INTER_AREA)
        return a
    def __call__(s, im, t):
        for a, z, ws, ts in s.it:
            if a <= t < z:
                if any(f0 <= t < f1 for f0, f1 in s.fora): return im
                at = max([i for i, x in enumerate(ts) if t >= x - .03] or [0]); u = min(1., (t - a) / .11); e = .84 + .16 * (1 - (1 - u) ** 3); return cola(np.ascontiguousarray(im), s._sp(ws, at), CX, s.y, e, 0, min(1., .35 + u))
        return im
# ---------------------------------------------------------------- selos e textos
@functools.lru_cache(None)
def _seloV(t, tipo):
    tam = 29; s, c = _tela(10, 10); w = _larg(c, t, tam) + 76; s, c = _tela(int(w) + 20, 72); f, b, p_ = dict(real=('#0d3b22', '#3dea8a', '#3dea8a'), rec=('#141b3c', '#8fa6d8', NE_), dra=('#3a2708', '#ffc72e', '#ffc72e'))[tipo]; redondo(c, 10, 10, w, 50, 25); c.set_source_rgba(*cor(f, .82)); c.fill_preserve(); c.set_source_rgba(*cor(b, .85)); c.set_line_width(2.6); c.stroke(); c.arc(38, 35, 9, 0, 6.2832); c.set_source_rgba(*cor(p_)); c.fill(); _esq(c, t, 60, 35, tam, '#ffffff'); return _img(s)
class SeloV:
    def __init__(s, t, tipo='rec', t0=-1., t1=99., y=222): s.sp = _seloV(t, tipo); s.p = (t0, t1, y)
    def __call__(s, im, t):
        t0, t1, y = s.p
        if not t0 <= t <= t1: return im
        return cola(np.ascontiguousarray(im), s.sp, 34 + s.sp.shape[1] / 2, y, 1., 0, min(1., (t - t0) / .15 + (1 if t0 < 0 else 0)))
RECV = lambda t0=-1., t1=99., n='RECRIAÇÃO EM 3D': SeloV(n, 'rec', t0, t1)
REALV = lambda t, t0=-1., t1=99.: SeloV('IMAGEM REAL · ' + t, 'real', t0, t1)
FOTOV = lambda t, t0=-1., t1=99.: SeloV('FOTO REAL · ' + t, 'real', t0, t1)
ILUV = lambda t0=-1., t1=99.: SeloV('ILUSTRAÇÃO', 'dra', t0, t1)
def T_(t, t0, t1=99., tam=130, y=YT, co='#ffd02e', x=540, giro=0.): return grande(t, x, y, t0, t1, tam, co, giro=giro)
def EV_(t, t0, t1=99., y=YT, tam=62, co=AM, letra='#1b2350', borda='#1b2350', giro=-1.5, x=540): return ET(t, x, y, t0, t1, co, letra, tam, borda, giro)
class Pancada:
    """tranco curto da tela (zoom e tremor) na hora de uma batida"""
    def __init__(s, *ts, f=1.): s.ts, s.f = ts, f
    def __call__(s, im, t):
        for a in s.ts:
            d = t - a
            if 0 <= d < .42: k = math.exp(-d * 9) * s.f; z = 1 + .055 * k; dx, dy = 13 * k * math.sin(d * 78), 17 * k * math.cos(d * 66); return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return im
class Vert:
    """escurece um pouco o alto e o pe da tela, para o texto ler bem"""
    def __init__(s, topo=.34, pe=.30): y = np.arange(H) / H; k = 1 - topo * np.clip((.24 - y) / .24, 0, 1) ** 1.2 - pe * np.clip((y - .60) / .30, 0, 1) ** 1.3; s.k = np.repeat((k * 255).astype(np.uint8)[:, None, None], 3, 2); s.k = np.broadcast_to(s.k, (H, W, 3)).copy()
    def __call__(s, im, t): return cv2.multiply(im, s.k, scale=1 / 255.)
def barrigaV(q, ini, vel, cam, luz=MEIODIA, nuv=(3, (0, 0)), soltas=1):
    """queda de barriga com a camera caindo junto. cam(u) -> (afastamento, alvo, abertura, giro)"""
    def f(t, x):
        tau = ini + x * vel; dia(t, luz, (3600, 9000, .30, .20, 0, 0, .8, 14000, .35, 9000, 0, 0)); t.tempo = x + 9; M, n, ab = nave_cai(tau); Pa.nave(t, M, abas=ab, fuligem=.35, soltas=soltas); c = (M @ np.array([0, 24, 0, 1.]))[:3]; t.sombra(c, 34); nuvens_baixas(t, nuv[0], c=nuv[1]); a, al, fv, ro = cam(min(1., x / q.dur)); tr = np.array([sn(x * 13) * .05, sn(x * 17 + 1) * .05, 0]); t.camera(c + np.array(a, float) + tr, c + np.array(al, float), fv, ro)
    return E3(f)
# ---------------------------------------------------------------- planos e gravacao
class Short:
    def __init__(s, nome): s.L = Linha(nome); s.nome = nome; s.pl = []; s.leg = Legenda(s.L)
    def plano(s, a, z, fps=60):
        def d(f): s.pl.append((f.__name__, qd(a) / FPS, qd(z) / FPS, f, fps)); return f
        return d
    def confere(s):
        s.pl.sort(key=lambda x: x[1]); assert s.pl[0][1] == 0 and abs(s.pl[-1][2] - s.L.dur) < .02, (s.pl[0][1], s.pl[-1][2], s.L.dur)
        for a, b in zip(s.pl, s.pl[1:]): assert abs(a[2] - b[1]) < .5 / FPS, (a[0], a[2], b[0], b[1])
    def monta(s, i): n, a, z, f, fps = s.pl[i]; q = QS(s.L, a, z); r = f(q); return (*(r if isinstance(r, tuple) else (r, None)), q)
    def quadro(s, src, ov, a, t, leg=True): im = src(t); im = ov(im, t) if ov else im; return s.leg(im, a + t) if leg else im
    def folha(s, nomes, saida, n=4, w=270, leg=True):
        B.RES[:] = [540, 960]; o = []; nomes = nomes or [x[0] for x in s.pl]
        for x in nomes:
            i = [k for k, q in enumerate(s.pl) if q[0] == x][0]; tt = time.time(); src, ov, q = s.monta(i); fs = []
            for t in np.linspace(.05, q.dur - .05, n): im = cv2.resize(s.quadro(src, ov, q.a, float(t), leg), (w, w * 16 // 9), interpolation=cv2.INTER_AREA); k = f'{x} {q.a + t:.1f}'; cv2.putText(im, k, (5, 13), 0, .40, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, k, (5, 13), 0, .40, (255, 255, 0), 1, cv2.LINE_AA); fs.append(im)
            o.append(np.hstack(fs)); print(x, round(time.time() - tt, 1), 's', flush=True)
        col = max(1, len(o) // 3 if len(o) > 5 else 1); lin = [np.hstack(o[k:k + col] + [np.zeros_like(o[0])] * (col - len(o[k:k + col]))) for k in range(0, len(o), col)]; cv2.imwrite(saida, np.vstack(lin)[..., ::-1], [1, 88])
    def foto(s, nome, ts, pasta):
        i = [k for k, q in enumerate(s.pl) if q[0] == nome][0]; src, ov, q = s.monta(i)
        for t in ts: cv2.imwrite(f'{pasta}/{s.nome}_{nome}_{t}.jpg', s.quadro(src, ov, q.a, float(t))[..., ::-1], [1, 93])
    def filma(s, i, crf=17):
        n, a, z, f, fps = s.pl[i]; d = f'{SH}/{s.nome}/planos'; os.makedirs(d, exist_ok=True); arq = f'{d}/{i:02d}_{n}.mp4'; tmp = arq.replace('.mp4', '.tmp.mp4'); src, ov, q = s.monta(i); N = qd(z) - qd(a)
        for x in e3(src): x.fps = fps
        p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE); t0_ = time.time()
        for k in range(N): p_.stdin.write(np.ascontiguousarray(s.quadro(src, ov, a, k / FPS)).tobytes())
        p_.stdin.close(); assert p_.wait() == 0; os.replace(tmp, arq); print(f'{s.nome}/{n}: {N} quadros, {(time.time() - t0_) / max(N, 1):.3f} s/quadro, {time.strftime("%H:%M:%S")}', flush=True)
    def render(s, nomes=None):
        s.confere()
        for i, x in enumerate(s.pl):
            arq = f'{SH}/{s.nome}/planos/{i:02d}_{x[0]}.mp4'; tr = arq.replace('.mp4', '.fazendo')
            if nomes and x[0] not in nomes or (not nomes and os.path.exists(arq)): continue
            os.makedirs(os.path.dirname(arq), exist_ok=True)
            try: f_ = os.open(tr, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f_, str(os.getpid()).encode()); os.close(f_)
            except FileExistsError:
                dono = open(tr).read().strip()
                if not dono.isdigit() or os.path.exists(f'/proc/{dono}') and dono != str(os.getpid()): continue
                open(tr, 'w').write(str(os.getpid()))
            s.filma(i); os.path.exists(tr) and os.remove(tr)
            if int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6 > 1700 and not nomes: os.execv(sys.executable, [sys.executable] + sys.argv)
def e3(s, v=None):
    v = v if v is not None else []
    if isinstance(s, E3): v.append(s)
    elif isinstance(s, Globo): v.append(s.src)
    elif hasattr(s, '__dict__'):
        for x in vars(s).values():
            if isinstance(x, (E3, Globo)) or type(x).__module__ in ('sh_base', 'sh_cenas', 'fs_graf2', 'fs_base', 'filme_star', '__main__') and hasattr(x, '__dict__'): e3(x, v)
            elif isinstance(x, (list, tuple)): [e3(y, v) for w in x for y in (w if isinstance(w, (list, tuple)) else (w,)) if isinstance(y, (E3, Globo)) or type(y).__module__ in ('sh_base', 'sh_cenas', 'fs_graf2', 'fs_base', '__main__') and hasattr(y, '__dict__')]
    return v
