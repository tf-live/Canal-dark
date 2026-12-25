"""Short 3: o foguete que quase se jogou no chao e o videogame que contou. 0 abre, 1 outubro de 2024, 2 pega, 3 o video do jogo, 4 soltou essa, 5 engenheiro (fala real traduzida), 6 um segundo."""
from sh_base import *
from sh_base import _tela, _img, _esq
S = Short('videogame'); L = S.L; p, t0, t1 = L.p, L.t0, L.t1; TOT = L.dur
TOAL, JURV, BUNN = 'voo 5 · Anne Toal · CC BY 3.0', 'voo 5 · Steve Jurvetson · CC BY 2.0', 'voo 5 · TimBunning1 · CC0'
BUN = SH + '/midia/v05_bunning_hd.webm'
def zoomt(a, b, d): return lambda t: tuple(x + (y - x) * suav(t / d) for x, y in zip(a, b))
class Trecho(Video):
    """pedaco retangular (x0, y0, w0, h0) de um video real, no tamanho w x h"""
    def __init__(s, arq, ini, dur, reg, w, h, vel=1.): super().__init__(arq, ini, dur, vel); s.reg, s.lw, s.lh = reg, w, h
    def _abre(s, t): s.pr and (s.pr.stdout.close(), s.pr.wait()); x0, y0, w0, h0 = s.reg; s.k0 = int(t * s.vel * s.fps); s.k = s.k0 - 1; s.pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s.ini + s.k0 / s.fps:.4f}', '-i', s.arq, '-an', '-vf', f'crop={w0}:{h0}:{x0}:{y0},scale={s.lw}:{s.lh}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 24)
    def __call__(s, t):
        t = max(0., t); k = int(math.floor(t * s.vel * s.fps + 1e-6))
        if s.pr is None or k < s.k or k > s.k + 90: s.arq_fim = False; s._abre(t)
        while s.k < k and not s.arq_fim: s._um()
        return s.q
def _masc(w, h, r):
    s_, c = _tela(w, h); redondo(c, 0, 0, w, h, r); c.set_source_rgba(1, 1, 1, 1); c.fill(); return _img(s_)[..., 3]
class Quadro:
    """janela com moldura mostrando fonte(t) (ja no tamanho w x h); desce de cima em t0"""
    def __init__(s, fonte, x, y, w, h, t0=-1., t1=99., r=26, borda='#ffffff', graf=None): s.f, s.p, s.g = fonte, (x, y, w, h, t0, t1), graf; s.m = _masc(w, h, r); s_, c = _tela(w + 60, h + 60); redondo(c, 30, 30, w, h, r); c.set_source_rgba(*cor('#0b1026')); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgba(*cor(borda)); c.set_line_width(9); c.stroke(); s.b = _img(s_)
    def __call__(s, im, t):
        x, y, w, h, t0, t1 = s.p
        if not t0 <= t <= t1: return im
        u = 1. if t0 < 0 else 1 - (1 - min(1., (t - t0) / .30)) ** 3; X, Y = int(x - w / 2), int(y - h / 2 - (1 - u) * (y + h)); q = s.f(t - max(t0, 0.)); q = s.g(np.ascontiguousarray(q.copy()), t) if s.g else q; im = np.ascontiguousarray(im); a, b = max(0, -Y), min(h, H - Y)
        if b > a: m_ = cv2.merge([s.m[a:b]] * 3); d = im[Y + a:Y + b, X:X + w]; im[Y + a:Y + b, X:X + w] = cv2.add(cv2.multiply(d, 255 - m_, scale=1 / 255.), cv2.multiply(q[a:b], m_, scale=1 / 255.))
        return cola(im, s.b, X + w / 2, Y + h / 2, 1.)
JW, JH = 1000, 600
class JogoTV:
    """o jogo inventado, recortado para caber num monitor deitado"""
    def __init__(s): s.j = Jogo()
    def __call__(s, t): q = s.j(t)[640:640 + 648]; return cv2.resize(q, (JW, JH), interpolation=cv2.INTER_AREA)
class QuartoEscuro:
    """fundo de quarto escuro com a luz do monitor piscando"""
    def __init__(s, c1=(12, 12, 34), c2=(38, 22, 70), y=640): yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); s.b = Fundo(c1, c2)(0); g = np.exp(-(((xx * 8 - W / 2) / 620) ** 2 + ((yy * 8 - y) / 520) ** 2)); s.g = cv2.resize((g[..., None] * np.array([70, 90, 170.])).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    def __call__(s, t): k = .80 + .10 * math.sin(t * 7.1) + .06 * math.sin(t * 17.3); return cv2.add(s.b, np.clip(s.g * k, 0, 255).astype(np.uint8))
@S.plano(0, p(0, 'e') - .08)
def quase(q): return Video('v05_toal', 40.1, q.dur, 1., zoomt((.578, .55, 1.22), (.592, .60, 1.45), q.dur)), J(Vert(.30, .28), Pancada(q.t(0, 'chao') + .06, f=.8), REALV(TOAL), T_('QUASE NO CHÃO!', -.2, 99, 98, 335))
def camV(d, y=1.13, z=3.3, z1=3.1, fov=50, dx=0.): return cl((0, (dx, y - .23, z), (dx, y, 0), fov), (d + .1, (dx, y - .21, z1), (dx, y, 0), fov))
@S.plano(p(0, 'e') - .08, t0(1) - .10)
def vgame(q):
    tv = q.t(0, 'videogame'); td = q.t(0, 'descobriu'); c = camV(q.dur, 1.11, 3.2, 3.0); a = eu(q, (.0, 0), 0, c, 'animado', 12, [(0, SOR), (td - .1, dict(BRW_Surprised=.6, MTH_Sorriso=.5)), (tv - .05, ESPANTO)], [P.ombros(td - .15, tv - .05), P.aponta(tv - .05, 99, 'right', (-.9, 2.0, -1.2))])
    return Sobre(J2(QuartoEscuro(), Quadro(JogoTV(), 540, 720, JW, JH, borda='#8fa6d8')), Plano(None, [a], c, q.dur, **INTERNO), halo=.35), J(ILUV(), T_('VIDEOGAME?!', tv - .06, 99, 118, 335))
class J2:
    """fonte com desenhos por cima, usada como fundo"""
    def __init__(s, f, *g): s.f, s.g = f, g
    def __call__(s, t):
        im = s.f(t)
        for g in s.g: im = g(im, t)
        return im
@S.plano(t0(1) - .10, p(1, 'pegar') - .10)
def outubro(q): return Video('v05_toal', 9.7, q.dur, 1., zoomt((.525, .5, 1.0), (.515, .44, 1.12), q.dur)), J(Vert(.25, .25), REALV(TOAL), EV_('OUTUBRO DE 2024', q.t(1, 'outubro') - .05, q.t(1, 'pela') - .08, 340, 72), T_('1ª TENTATIVA', q.t(1, 'primeira') - .06, 99, 118, 345))
TP = t0(2) - .34             # hora em que a torre pega (antes de 'E pega')
@S.plano(p(1, 'pegar') - .10, TP - .05)
def desce(q): return Video('v05_toal', 39.1, q.dur, 1., zoomt((.555, .5, 1.0), (.592, .62, 1.42), q.dur)), J(Vert(.25, .25), REALV(TOAL), EV_('24 ANDARES', q.t(1, 'vinte', 2) - .03, q.t(1, 'andares', fim=True) + .12, 340, 84))
@S.plano(TP - .05, p(2, 'foi') - .10)
def pegou(q): tp = q.t(2, 'primeira') - .02; return Corta((0, Foto('f05_mechazilla', 1.6, (.49, .45, 1.10), (.49, .45, 1.26))), (tp - .28, Foto('f05_pousa', q.dur - tp + .3, (.33, .30, 1.42), (.33, .32, 1.26)))), J(Pancada(.05, f=1.4), Vert(.30, .25), FOTOV(JURV), T_('PEGOU!', q.t(2, 'pega') - .05, tp - .29, 180, 370), T_('DE PRIMEIRA!', tp - .26, 99, 124, 360))
@S.plano(p(2, 'foi') - .10, t0(3) - .12)
def festa(q): return Video(BUN, 45.42 - q.dur, q.dur, 1., zoomt((.375, .70, 1.0), (.33, .80, 1.14), q.dur)), J(Vert(.25, .25), REALV(BUNN), T_('AQUELA FESTA', q.t(2, 'aquela') - .05, 99, 112, 345))
class CelularV:
    """celular em pe mostrando um video de jogo, com coracoezinhos subindo"""
    def __init__(s): s.j = Jogo(); s.w, s.h = 500, 800; s.m = _masc(s.w, s.h, 40); s_, c = _tela(s.w + 110, s.h + 170); redondo(c, 10, 10, s.w + 90, s.h + 150, 74); c.set_source_rgba(*cor('#0d1020')); c.fill_preserve(); c.set_source_rgba(*cor('#8fa6d8')); c.set_line_width(7); c.stroke(); redondo(c, s.w / 2 - 15, 36, 140, 24, 12); c.set_source_rgba(*cor('#2a3150')); c.fill(); s.c = _img(s_); r = np.random.RandomState(6); s.co = [(r.uniform(0, 1.6), r.uniform(-60, 60), r.uniform(.7, 1.2), r.uniform(0, 6)) for _ in range(9)]
    def __call__(s, im, t):
        x, y = 540, 760; im = cola(np.ascontiguousarray(im), s.c, x, y, 1.); q = s.j(t + 3); q = q[96:96 + 1728]; q = cv2.resize(q, (s.w, s.h), interpolation=cv2.INTER_AREA); X, Y = x - s.w // 2, y - s.h // 2; m_ = cv2.merge([s.m] * 3); d = im[Y:Y + s.h, X:X + s.w]; im[Y:Y + s.h, X:X + s.w] = cv2.add(cv2.multiply(d, 255 - m_, scale=1 / 255.), cv2.multiply(q, m_, scale=1 / 255.))
        def f(c, t_):
            c.rectangle(X + 34, Y + s.h - 46, s.w - 68, 9); c.set_source_rgba(1, 1, 1, .35); c.fill(); c.rectangle(X + 34, Y + s.h - 46, (s.w - 68) * min(1, .12 + t * .09), 9); c.set_source_rgba(*cor('#ff4a4a')); c.fill()
            for a, dx, e, fa in s.co:
                u = (t - .25 - a) / 1.5
                if not 0 < u < 1: continue
                px, py = X + s.w - 60 + dx * u + 14 * math.sin(fa + t * 5), Y + s.h - 120 - 520 * u; r = 24 * e * min(1, u * 6); c.move_to(px, py + r); c.curve_to(px - r * 1.7, py - r * .3, px - r * .8, py - r * 1.35, px, py - r * .45); c.curve_to(px + r * .8, py - r * 1.35, px + r * 1.7, py - r * .3, px, py + r); c.set_source_rgba(*cor('#ff4a6a', min(1, 3 * (1 - u)))); c.fill()
        return Anim(f)(im, t)
@S.plano(t0(3) - .12, p(3, 'dele') - .10)
def posta(q): return QuartoEscuro((14, 14, 40), (52, 24, 78), 760), J(CelularV(), ILUV(), EV_('DIAS DEPOIS', q.t(3, 'dias') - .05, 99, 318, 76, giro=-2))
@S.plano(p(3, 'dele') - .10, p(3, 'e') - .08)
def jogando(q): return Zoom(Jogo(), 1.0, 1.10, q.dur), J(ILUV(), T_('ELE JOGANDO', q.t(3, 'jogando') - .06, 99, 122, 340))
class Zoom:
    def __init__(s, f, a, b, d, cx=.5, cy=.52): s.f, s.p = f, (a, b, d, cx, cy)
    def __call__(s, t): a, b, d, cx, cy = s.p; e = a + (b - a) * min(1, t / d); im = s.f(t); return cv2.warpAffine(im, np.float32([[e, 0, W * .5 - cx * W * e], [0, e, H * .5 - cy * H * e]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
class OndaV:
    """faixa em pe com a onda do audio que vazou"""
    def __init__(s, env, t0, t1=99., tx='ÁUDIO DA REUNIÃO', y=560): s.e, s.p = env, (t0, t1, tx, y)
    def __call__(s, im, t):
        t0, t1, tx, y = s.p
        if not t0 <= t <= t1: return im
        u = suav((t - t0) / .22) * min(1, max(0, (t1 - t) / .15))
        def f(c, t_):
            painel(c, 70, y - 120, 940, 240, 30, '#0f1738', .94 * u, NE_, 5); c.arc(158, y - 62, 34, 0, 6.2832); c.set_source_rgba(*cor('#e5403c', u)); c.fill(); redondo(c, 149, y - 82, 18, 28, 9); c.set_source_rgba(1, 1, 1, u); c.fill(); c.set_line_width(4.4); c.arc(158, y - 62, 16, .1, 3.04); c.set_source_rgba(1, 1, 1, u); c.stroke(); c.move_to(158, y - 46); c.line_to(158, y - 38); c.stroke(); _esq(c, tx, 212, y - 62, 44, AM)
            n = 44
            for k in range(n): v = s.e(t - (n - 1 - k) * .036); h = 7 + 118 * min(1., v); redondo(c, 112 + k * 19.6, y + 42 - h / 2, 11, h, 5.4); c.set_source_rgba(*cor(NE_, .95 * u)); c.fill()
        return Anim(f)(im, t)
def _fundo_reuniao():
    r = np.random.RandomState(3); v = np.abs(np.convolve(r.randn(6000), np.ones(3) / 3, 'same')) * (.35 + .65 * (np.sin(np.arange(6000) * .13) > -.3)) * .62; return lambda t: float(v[int((t + 20) * 26) % 6000])
@S.plano(p(3, 'e') - .08, t0(4) - .10)
def esquece(q):
    te = q.t(3, 'esquece'); to = q.t(3, 'ouvir'); tr = q.t(3, 'reuniao'); c = camV(q.dur, 1.13, 3.2, 2.9); a = eu(q, (.0, 0), 4, c, 'neutro', 17, [(0, IRONIA), (te - .05, DUVIDA), (te + .75, IRONIA), (tr, ESPANTO)], [P.cochicha(te - .30, 99, 'right')])
    return Sobre(Escuro(Zoom(Jogo(), 1.0, 1.06, q.dur), .62), Plano(None, [a], c, q.dur, **INTERNO), halo=.45), J(ILUV(), OndaV(_fundo_reuniao(), to - .12, 99, 'ÁUDIO DA REUNIÃO', 560))
class Escuro:
    def __init__(s, f, k): s.f, s.k = f, k
    def __call__(s, t): return cv2.convertScaleAbs(s.f(t), alpha=s.k)
@S.plano(t0(4) - .10, t0(5) - .12)
def soltou(q):
    te = q.t(4, 'engenheiro'); ts = q.t(4, 'soltou'); c = cl((0, (0, .98, 3.1), (0, 1.10, 0), 50), (q.dur + .1, (0, 1.02, 2.45), (0, 1.10, 0), 50)); a = eu(q, (0, 0), -4, c, 'firme', 23, [(0, SERIO), (te, dict(BRW_Surprised=.5, MTH_Sorriso=.4)), (ts, IRONIA)], [P.dedo(te - .1, 99, 'right', 'apontar', bate=[te + .05, ts + .05])])
    return Sobre(Fundo((16, 10, 40), (66, 24, 78)), Plano(None, [a], c, q.dur, **INTERNO), halo=.25), J(OndaV(_fundo_reuniao(), -1, 99, 'ÁUDIO DA REUNIÃO', 590), EV_('O QUE ELE DISSE:', ts - .05, 99, 372, 84, giro=-2))
def seta_chao(t0_):
    """seta tracejada: do foguete ate o chao, ao lado da torre (coordenadas da janela)"""
    def g(im, t):
        def f(c, t_):
            u = suav((t - t0_) / .40)
            if u <= 0: return
            P0, P1, P2 = SETA; q = lambda v: ((1 - v) ** 2 * P0[0] + 2 * v * (1 - v) * P1[0] + v * v * P2[0], (1 - v) ** 2 * P0[1] + 2 * v * (1 - v) * P1[1] + v * v * P2[1])
            for wd, co, da in ((26, '#ffffff', []), (15, '#e5403c', [])):
                c.set_line_width(wd); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgba(*cor(co)); c.move_to(*q(0)); [c.line_to(*q(v)) for v in np.linspace(0, u, 24)[1:]]; c.stroke(); x, y = q(u); x_, y_ = q(max(0, u - .06)); a = math.atan2(y - y_, x - x_); c.move_to(x + math.cos(a + 2.5) * 44, y + math.sin(a + 2.5) * 44); c.line_to(x, y); c.line_to(x + math.cos(a - 2.5) * 44, y + math.sin(a - 2.5) * 44); c.stroke()
        h, w = im.shape[:2]; s_, c = _tela(w, h); f(c, t); sp = _img(s_); return cola(im, sp, w / 2, h / 2, 1.)
    return g
RT, WT, HT = (610, 350, 900, 570), 980, 620      # pedaco do video e tamanho da janela
SETA = ((250, 300), (225, 430), (330, 500))
@S.plano(t0(5) - .12, t0(6) - .14)
def engenheiro(q):
    qf = q.filme(5); tu = qf.t(22, 'um'); tj = qf.t(22, 'jogar'); ab = qf.t(22, 'abortar'); d = q.dur; c = cl((0, (.10, .90, 2.95), (.0, 1.13, 0), 50), (d + .1, (.02, .90, 2.70), (.0, 1.125, 0), 50)); a = quem(qf, 'engenheiro16', (0, 0), 6, 'fala', 'nervoso', c, 5, [(0, DUVIDA), (tu, dict(BRW_Sorrow=.8, EYE_Surprised=.35)), (tj, SUSTO)], voz='engenheiro'); pl = Plano(None, [a], c, d, luz=dict(dire=(-.7, .5, .6), cor=(.72, .88, 1.14), ceu=(.62, .72, .98), chao=(.40, .40, .56)), tinta=(.97, 1., 1.05)); env_ = FT._onda(qf.a, qf.dur); env = lambda t: min(1., 2.3 * env_(t)); tw = ab + .62
    return Sobre(Fundo((6, 10, 24), (18, 40, 78)), pl, halo=.2), J(SeloV('FALA REAL, TRADUZIDA · CENA DRAMATIZADA', 'dra', -1, tw), OndaV(env, -1, tw + .1, 'ÁUDIO VAZADO', 590), EV_('A 1 SEGUNDO!', tu - .05, tw, 372, 92, VM, '#ffffff', '#ffffff'), Quadro(Trecho('v05_toal', 40.3, d, RT, WT, HT, .72), 540, 602, WT, HT, tw, 99, graf=seta_chao(tj + .12)), SeloV('FALA TRADUZIDA · IMAGEM REAL: Anne Toal · CC BY 3.0', 'real', tw + .2), EV_('PLANO B: O CHÃO', tj + .30, 99, 330, 66, VM, '#ffffff', '#ffffff', giro=-2))
@S.plano(t0(6) - .14, p(6, 'e') - .10)
def segundo(q): return Escuro(Foto('f05_aproxima', q.dur, (.55, .30, 1.25), (.55, .30, 1.45)), .50), J(FOTOV(JURV), Crono(540, 700, lambda t: 1.0, .04, 99, 330, 2, rot='SEGUNDO', borda=VM))
@S.plano(p(6, 'e') - .10, TOT)
def palmas(q): return Video(BUN, 45.40 - q.dur, q.dur, 1., zoomt((.625, .60, 1.0), (.56, .84, 1.36), q.dur)), J(Vert(.25, .25), REALV(BUNN), T_('TODO MUNDO\nAPLAUDINDO', q.t(6, 'todo') - .05, 99, 104, 400))
if __name__ == '__main__':
    a = sys.argv; S.confere()
    if a[1] == 'tempos': [print(f'{x[1]:6.2f} {x[2]:6.2f} {x[2] - x[1]:5.2f} {x[0]}') for x in S.pl]
    if a[1] == 'folha': S.folha(a[2].split(',') if len(a) > 2 and a[2] != '-' else None, a[3], int(a[4]) if len(a) > 4 else 3)
    if a[1] == 'foto': S.foto(a[2], [float(x) for x in a[3].split(',')], a[4])
    if a[1] == 'render': S.render(a[2].split(',') if len(a) > 2 else None)
