"""Teste 3: mesmas cenas e falas, com movimento de bibliotecas profissionais (Rocketbox MIT, Overte Apache 2.0), corpo e dedos, e boca desenhada som por som."""
import sys, json, math, os, functools
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as m, elenco as E, cenas3d as S, direcao as D, anim as A, labial as L, costura as K, pintura as Pt, captura as Cp, filme_teste as F1
from anim import eixo, qmul, euler, qrot, I
import camadas as Cm
from direcao import Ator, Plano, sequencia, olhar, caminho, corta, mao, FPS
D.ANIME['liga'] = 1; Pt.ANIME = 1
VOZ, PAS, BL = F1.VOZ, F1.PAS, F1.BL; boneco, lugar, curva_t, suav = F1.boneco, F1.lugar, F1.curva_t, K.suav
@functools.lru_cache(None)
def fala(b, ini=0., fim=None):
    x = BL[b]; s = L.le(VOZ, x['t0'], x['t1'] - x['t0']); c = L.boca(s, L.sons_do_bloco(PAS, b, s)); d = x['t1'] - x['t0']
    if ini or fim: i, j = int(ini * FPS), int((fim or d) * FPS); c = dict(V=c['V'][i:j], abre=c['abre'][i:j], enfase=[(a - ini, k) for a, k in c['enfase'] if ini <= a < (fim or d)]); d = (fim or d) - ini
    return c, d
def ritmo(a, *ps):
    """[(tempo na captura, tempo na cena)] -> pares relativos ao comeco do trecho a"""
    t0 = ps[0][1]; return [(max(0., x - a), y - t0) for x, y in ps]
def monta(B, partes, dur, pos, vira=0., fade=.32, **k): c = corta(sequencia(B, partes, pos=pos, vira=vira, fade=fade, **k), dur); return c, c.dedos
def sem_rosto(base, cam):
    """qualquer papelzinho que passaria na frente de um rosto some"""
    def fz(t, at):
        L_ = base(t, at)
        if not L_: return L_
        l = L_[0]; o = np.asarray(cam(t)[0], float); p = l['p'].reshape(-1, 4, 3); c = p.mean(1); v = c - o; k = np.ones(len(p))
        for a in at: f = min(int(t * FPS), a.n - 1); u = a.no_mundo(a.B.M.humano['head'], f, (0, .12, .08)) - o; D_ = np.linalg.norm(u); u = u / D_; z = v @ u; q = np.linalg.norm(v - z[:, None] * u, axis=1) / np.maximum(z, 1e-3); k *= np.where((z > 0) & (z < D_ + .1), np.clip((q * D_ - .24) / .06, 0, 1), 1.)
        p = c[:, None] + (p - c[:, None]) * k[:, None, None]; return [dict(l, p=p.reshape(-1, 3).astype(np.float32))] + L_[1:]
    return fz
def confete(seed, zmax, cam=None):
    """confete da rua; os papeizinhos que passariam na frente do rosto somem"""
    base = F1.confete(seed, n=170, area=(-4.5, 4.5, -2.2, zmax))
    def fz(t, at):
        l = base(t, at)[0]; a = at[0]; f = min(int(t * FPS), a.n - 1); r = a.no_mundo(a.B.M.humano['head'], f, (0, .12, .08)); o = np.asarray(cam(t)[0], float); u = r - o; D_ = np.linalg.norm(u); u = u / D_; p = l['p'].reshape(-1, 4, 3); c = p.mean(1); v = c - o; z = v @ u; q = np.linalg.norm(v - z[:, None] * u, axis=1) / np.maximum(z, 1e-3); k = np.where((z > 0) & (z < D_ + .1), np.clip((q * D_ - .30) / .06, 0, 1), 1.); p = c[:, None] + (p - c[:, None]) * k[:, None, None]; return [dict(l, p=p.reshape(-1, 3).astype(np.float32))]
    return fz
CAM = lambda cam_: (lambda t: np.array(cam_(t)[0]) + [0, -.04, 0])
# ---------------------------------------------------------------- 1. apresentador na rua: chega andando, mostra as datas, aponta e pergunta
def p1():
    dur = 10.75; B = boneco('apresentador'); f, d = fala(0); t0 = .30
    P_ = [('rb:m_walk_stop', 0., 1.40, dict(vira=0)),
          ('rb:m_gestic_presentation_left_01', 1.10, 8.6, dict(ritmo=ritmo(1.10, (1.10, 1.08), (1.80, 1.66), (3.25, 3.30), (4.25, 4.40), (6.00, 5.12), (6.80, 5.62), (7.75, 6.12), (8.30, 6.72)))),
          ('ov:emote_point01_all', .28, 3.2, dict(ritmo=ritmo(.28, (.28, 6.40), (.92, 6.92), (2.3, 7.60), (2.6, 7.80)), rumo=1.)),
          ('rb:m_gestic_shrug_02', .95, 3.0, dict(ritmo=ritmo(.95, (.95, 7.48), (1.62, 8.05), (2.10, 8.62), (2.35, 8.85)))),
          ('rb:m_gestic_talk_neutral_05', 3.30, 9.0, dict(ritmo=ritmo(3.30, (3.30, 8.53), (3.95, 9.10), (4.45, 9.62), (5.35, 10.25), (5.60, 10.9))))]
    c, ded = monta(B, P_, dur, (-.40, -1.62)); n = len(c)
    cam_ = caminho([(0, (.55, .92, 2.75), (-.06, .74, -.6), 26), (1.5, (.42, 1.00, 2.05), (.06, .86, -.6), 26), (5.0, (.26, 1.08, 1.72), (.10, .93, -.6), 26), (7.2, (.06, 1.12, 1.40), (-.10, 1.00, -.6), 25), (10.8, (-.06, 1.15, 1.10), (-.12, 1.03, -.6), 25)])
    # dedo apontado para a camera no 'Agora me diz'
    tt = np.arange(n) / FPS; w = suav((tt - 6.50) / .26) * suav((7.62 - tt) / .24); ded = Cp.mistura(ded, 'right', 'apontar', w); G, P = B.esq.fk(c.q, c.raiz); alvo = P[:, I['rightUpperArm']] + qrot(G[:, 3], np.stack([np.full(n, .035), -.055 - .020 * np.exp(-((tt - 7.24) / .08) ** 2), np.full(n, .335) + .02 * np.exp(-((tt - 6.98) / .08) ** 2)], 1)); c = mao(B, c, 'right', alvo, w * .9, orient=D.orienta((.16, .16, 1.), (.25, -1., .1), 'right'))
    cart = np.array([.60, 1.30, -.5]); vai = lambda t: suav((t - 1.35) / .18) * suav((2.15 - t) / .22) + suav((t - 5.35) / .16) * suav((6.05 - t) / .2)
    c, ol = olhar(B, c, lambda t: CAM(cam_)(t) * (1 - vai(t)) + cart * vai(t), .86, suave=.10); c = D.acentos(c, [(t0, f)]); c = D.acaba(B, c)
    ex = [(0, dict(MTH_Sorriso=.9, BRW_Fun=.8)), (t0 + .9, dict(BRW_Surprised=.4, EYE_Surprised=.2, MTH_Sorriso=.8)), (t0 + 2.9, dict(MTH_Sorriso=1., BRW_Fun=.9)), (t0 + 3.6, dict(BRW_Surprised=.6, MTH_Sorriso=.6)), (t0 + 5.0, dict(FELIZ=.55, BRW_Fun=1.)), (t0 + 6.3, dict(BRW_Angry=.45, EYE_Surprised=.2, MTH_Sorriso=.6)), (t0 + 7.5, dict(BRW_Surprised=.7, EYE_Surprised=.3, MTH_Sorriso=.6)), (t0 + 9.3, dict(BRW_Surprised=1., EYE_Surprised=.45, MTH_Sorriso=.45))]
    a = Ator(B, c, ded, ol, [(t0, f)], ex, seed=3); return Plano(lugar('rua1'), [a], cam_, dur, extras=confete(5, -.95, cam_), dof=(1.4, 8., .9)), [(0, 0., d, t0)]
# ---------------------------------------------------------------- 2. o foliao se enrola: "obvio", mao no queixo, coca a cabeca
def p2():
    dur = 4.95; B = boneco('foliao'); f, d = fala(1); t0 = .18
    P_ = [('rb:m_gestic_listen_deny_03', .12, 2.6, dict(vira=-4, ritmo=ritmo(.12, (.12, 0), (.72, .62), (1.55, 1.22), (2.05, 1.52)))),
          ('rb:m_gestic_thoughtful_01', .55, 4.0, dict(ritmo=ritmo(.55, (.55, 1.25), (1.45, 1.86), (2.6, 2.55), (2.9, 2.72)))),
          ('rb:m_idle_scratch_head_01', .62, 4.2, dict(ritmo=ritmo(.62, (.62, 2.45), (1.20, 2.98), (3.10, 4.95), (3.3, 5.2))))]
    c, ded = monta(B, P_, dur, (.55, .55), fade=.27); n = len(c); tt = np.arange(n) / FPS
    cam_ = caminho([(0, (.92, 1.05, 2.85), (.55, .90, .5), 25), (2.4, (.78, 1.12, 2.55), (.55, .98, .5), 24), (5., (.62, 1.16, 2.25), (.55, 1.03, .5), 23)])
    # mao no queixo e depois na lateral do chapeu
    c = no_rosto(B, c, 'right', suav((tt - 1.62) / .22) * suav((2.62 - tt) / .22), (-.045, -.078, .030), (.35, .80, -.45), (.25, .35, -.95)); c = no_lado(B, c, 'right', suav((tt - 2.74) / .24), tt)
    ded = Cp.mistura(ded, 'right', 'concha', .75 * suav((tt - 1.55) / .25) * suav((2.6 - tt) / .2)); ded = Cp.mistura(ded, 'right', 'concha', .6 * suav((tt - 2.7) / .25))
    c, ol = olhar(B, c, lambda t: CAM(cam_)(t) if t < 1.35 or t > 3.9 else np.array([-1.0 if t < 2.45 else 1.7, 2.1, 3.0]), .85, suave=.12); c = D.acentos(c, [(t0, f)]); c = D.acaba(B, c, livre=False)
    ex = [(0, dict(MTH_Sorriso=1., BRW_Fun=1.)), (.62, dict(MTH_Sorriso=1., BRW_Fun=1., EYE_Surprised=.3)), (1.30, dict(BRW_Surprised=.9, EYE_Surprised=.45)), (2.45, dict(BRW_Sorrow=1., EYE_Surprised=.25)), (3.75, dict(BRW_Sorrow=1.3, MTH_Sorriso=.4))]
    a = Ator(B, c, ded, ol, [(t0, f)], ex, seed=8, olho_aberto=[(1.35, 2.5)]); return Plano(lugar('rua1'), [a], cam_, dur, extras=confete(9, .25, cam_), dof=(1.2, 7., .95)), [(1, 0., d, t0)]
def no_rosto(B, c, lado, w, desl, dedos, palma):
    """encosta a mao perto do queixo. desl = (x, y, z) a partir da ponta do queixo, no quadro da cabeca"""
    G, P = B.esq.fk(c.q, c.raiz); q = G[:, I['head']]; h = B.J[B.M.humano['head']]; R_ = B.M.rosto; S_ = np.array([0, R_['queixo'], R_['hz'] + .66 * R_['W0']]) - h; alvo = P[:, I['head']] + qrot(q, np.broadcast_to(S_ + np.asarray(desl), (len(c), 3))); return mao(B, c, lado, alvo, w, orient=D.orienta(dedos, palma, lado, q))
def no_lado(B, c, lado, w, tt):
    """mao na lateral da cabeca, cocando"""
    G, P = B.esq.fk(c.q, c.raiz); q = G[:, I['head']]; W0 = B.M.rosto['W0']; sg = 1 if lado == 'left' else -1; n = len(c); alvo = P[:, I['head']] + qrot(q, np.stack([np.full(n, sg * W0 * 1.24), W0 * .30 + .014 * np.sin(tt * 17), W0 * .42 + .006 * np.sin(tt * 17 + 1)], 1)); return mao(B, c, lado, alvo, w, orient=D.orienta((-sg * .22, .95, .10), (-sg, -.20, -.10), lado, q))
# ---------------------------------------------------------------- 3. a mulher da panqueca
def p3a():
    dur = 5.35; B = boneco('panqueca'); ini = 2.28; f, d = fala(10, ini, 7.46); t0 = .15; px, pz = -1.9, .35
    c, _ = monta(B, [('rb:f_idle_move_01', .3, 5.4, dict(vira=12, no_lugar=1.)), ('rb:f_idle_neutral_02', .2, 3., dict(vira=12, no_lugar=1.))], dur, (px, pz)); n = len(c); t = np.arange(n) / FPS; pul = [(.75, .40, 1), (2.15, .52, 1), (3.55, .32, 1)]; b = np.zeros(n); corpo = np.zeros(n); torso = np.zeros(n)
    for a, h, _ in pul:
        q = 2 * math.sqrt(2 * h / 7.2); b += .085 * np.exp(-((t - a + .02) / .085) ** 2) - .050 * np.exp(-((t - a + .20) / .12) ** 2) - .045 * np.exp(-((t - a - q - .06) / .09) ** 2); corpo += -.030 * np.exp(-((t - a + .20) / .13) ** 2) + .012 * np.exp(-((t - a - .03) / .10) ** 2) - .022 * np.exp(-((t - a - q - .07) / .10) ** 2); torso += 6. * np.exp(-((t - a + .20) / .13) ** 2) - 5. * np.exp(-((t - a - .04) / .13) ** 2) + 4. * np.exp(-((t - a - q - .07) / .10) ** 2)
    c.raiz[:, 1] += corpo; c = D.soma(c, dict(spine=eixo([1, 0, 0], np.radians(torso * .5)), chest=eixo([1, 0, 0], np.radians(torso * .5)))); ru = 38.; dr = np.array([math.sin(math.radians(ru)), 0, math.cos(math.radians(ru))]); G, P = B.esq.fk(c.q, c.raiz); e = B.esq.pos[I['upperChest'], 1] - B.esq.pos[0, 1]
    alvo = P[:, 0] + np.array([-.125, e * .62, .0]) + dr * .125 + np.stack([np.zeros(n), b, np.zeros(n)], 1); c = F1.braco_pan(B, c, alvo, 1., ru); G, P = B.esq.fk(c.q, c.raiz); c = mao(B, c, 'left', P[:, 0] + np.array([.150, e * .30, .060]), .95, orient=D.orienta((-.55, -.60, .55), (-.2, -.5, -.8), 'left')); cam_ = caminho([(0, (-.95, .84, 3.05), (-1.66, .70, .2), 25), (3.9, (-1.15, .88, 2.62), (-1.70, .80, .2), 24.5), (dur, (-1.18, .92, 2.62), (-1.70, .92, .2), 24.5)])
    def al(t):
        for a, h, _ in pul:
            d_ = 2 * math.sqrt(2 * h / 7.2)
            if a - .1 < t < a + d_: u = (t - a) / d_; return np.array([px + .12, .66 + 4 * h * max(0, u) * (1 - max(0, u)), pz + .7])
        return np.array([px + .22, .45, pz + .55]) if t < 4.35 else np.array([1.6, 2.2, 1.6])
    c, ol = olhar(B, c, al, .85, suave=.09); susto = np.exp(-((t - 4.52) / .11) ** 2) * .035; c = D.acaba(B, c, pes=True, s=1.2, livre=False); c.raiz[:, 1] += susto
    ex = [(0, dict(MTH_Sorriso=1., BRW_Fun=1.)), (.9, dict(MTH_Joy=.45, MTH_Sorriso=.8, BRW_Fun=1., EYE_Surprised=.35)), (2.95, dict(FELIZ=1.)), (3.45, dict(MTH_Sorriso=1., BRW_Fun=1.)), (4.38, dict(MTH_O=1.0, BRW_Surprised=1.1, EYE_Surprised=.75))]
    a = F1.PanAtor(B, c, ('punho', 'segurar'), ol, [], ex, seed=5); a.panela(pul, ru, lambda t: -.12 * sum(math.exp(-((t - q + .02) / .10) ** 2) for q, _, _ in pul)); fu = F1.fumaca(px, pz, a); ex_ = F1.exclama()
    def extra(t, at):
        L_ = fu(t, at); k = F1.salta(t, 4.42, 1.2)
        if k > .01: p = a.no_mundo(B.M.humano['head'], int(t * FPS), (.02, .47, .02)); L_.append(F1.move(ex_, A.qmat(eixo([0, 0, 1], -.16)) * k, p + [0, .02 * math.sin(t * 9), 0]))
        return L_
    return Plano(lugar('vila'), [a], cam_, dur, dof=(1.6, 12., .8), extras=extra), [(10, ini, d, t0)]
def ciclo_ator(B, nome, vira=90., passo=1.):
    """ciclo de corrida da biblioteca de atores -> (clipe de 1 ciclo, deslocamento), pronto para o repete"""
    R = Cp.pega(nome); c = A.levar(R, B.esq, 0, None, FPS, cabeca=.6); q, r = c.q.copy(), c.raiz.copy(); n = len(q); v = (r[-1] - r[0]) * [1, 0, 1]; ang = math.atan2(v[0], v[2]); dd = eixo([0, 1, 0], math.radians(vira) - ang); q[:, 0] = qmul(np.broadcast_to(dd, q[:, 0].shape), q[:, 0]); r = qrot(dd, r - r[0] * [1, 0, 1]); des = qrot(dd, v); w = np.linspace(0, 1, n); e = qmul(A.qinv(q[-1]), q[0]); q = A.slerp(q, qmul(q, np.broadcast_to(e, q.shape)), np.repeat(w[:, None], 22, 1)); r[:, 1] += (r[0, 1] - r[-1, 1]) * w; return A.Clip(q[:-1], r[:-1], FPS), des
def p3c():
    ini = 8.94; f, d = fala(10, ini, 11.28); dur = 3.55; B = boneco('panqueca'); cic = ciclo_ator(B, 'rb:f_run_neutral'); v = 1.02; x0 = -3.0; c = D.repete(cic, dur + .1, v, (x0, .45), 1.); c = D.passo_curto(B, c, .74); n = len(c); t = np.arange(n) / FPS; T = len(cic[0]) / FPS / v; vx = (c.raiz[-1, 0] - c.raiz[0, 0]) / (n / FPS); G, P = B.esq.fk(c.q, c.raiz); bob = D.gf(P[:, 0, 1] - P[:, 0, 1].mean(), 2); ru = 90.
    alvo = P[:, 3] + np.stack([np.full(n, .230), -.080 - bob * 1.1 + .010 * np.sin(t * 4 * np.pi / T), np.full(n, .105)], 1); c = F1.braco_pan(B, c, alvo, 1., ru); cam_ = lambda t_: (np.array([x0 + vx * t_ + 1.00 - .28 * t_, .84, 3.05 - .12 * t_]), np.array([x0 + vx * t_ + .24, .66, .45]), 24.5); pul = [(k * T / 2 + .06, .100 + .05 * (k % 3 == 1), 0 if k % 3 != 1 else 1) for k in range(int(dur / (T / 2)) + 1)]
    c, ol = olhar(B, c, lambda t_: np.array([x0 + vx * t_ + 2.4, 1.0, 1.3]) if t_ < 1.2 or t_ > 2.45 else np.array([x0 + vx * t_ + 1.0, 1.0, 4.0]), .75, suave=.12); c = D.alisa_bracos(c, 1.5); ex = [(0, dict(MTH_O=.9, BRW_Sorrow=.8, EYE_Surprised=.6)), (1.25, dict(MTH_A=.95, MTH_Sorriso=.6, BRW_Sorrow=1., EYE_Surprised=.6)), (2.35, dict(MTH_E=.9, BRW_Sorrow=1.1, EYE_Surprised=.4))]
    a = F1.PanAtor(B, c, ('punho', 'segurar'), ol, [], ex, seed=6, esteira=(vx, 0), vento=lambda t_: (-.012, 0, 0), olho_aberto=[(1.1, 2.6)]); a.panela(pul, ru); yf = P[:, [I['leftFoot'], I['rightFoot']], 1]; ps = [(i / FPS, (P[i, I[('leftFoot', 'rightFoot')[j]], 0] - .06, .0, .55 - .16 * j)) for j in (0, 1) for i in range(3, n - 3) if yf[i, j] == yf[max(0, i - 9):i + 10, j].min()]; a.passos = ps
    return Plano(lugar('vila'), [a], cam_, dur, extras=F1.poeira(ps), dof=(1.5, 10., .9), sombra=lambda t_: ((x0 + vx * t_ + .3, .8, 0), 3.4)), [(10, ini, d, .0)]
# ---------------------------------------------------------------- 4. o concilio
def p4():
    dur = 5.75; f, d = fala(20); t0 = .35; tj = 4.50; B = boneco('bispo')
    P_ = [('rb:m_gestic_talk_self_assured_02', 3.30, 6.0, dict(vira=0, no_lugar=1., ritmo=ritmo(3.30, (3.30, 0), (4.05, .78), (4.70, 1.30), (5.4, 1.95)))),
          ('rb:m_gestic_talk_self_assured_02', 7.60, 10., dict(no_lugar=1., rumo=1., ritmo=ritmo(7.60, (7.60, 1.63), (8.12, 2.02), (8.9, 2.85), (9.5, 3.45)))),
          ('rb:m_cheer_04', .15, 5., dict(no_lugar=1., rumo=1., ritmo=ritmo(.15, (.15, 3.13), (.55, 3.92), (1.05, 4.52), (2.6, 5.9))))]
    c, ded = monta(B, P_, dur, (0, .1)); c = D.passo_curto(B, c, .45); n = len(c); tt = np.arange(n) / FPS; w = suav((tt - 1.80) / .2) * suav((3.30 - tt) / .25); ded = Cp.mistura(ded, 'right', 'apontar', w); G, P = B.esq.fk(c.q, c.raiz); r = G[:, 3]
    c = mao(B, c, 'right', P[:, 3] + qrot(r, np.stack([np.full(n, -.300), .105 + .016 * np.sin(tt * 9), np.full(n, .15)], 1)), w * .85, orient=D.orienta((-.10, 1., .05), (.30, .0, 1.), 'right', r)); c = D.v_alto(B, c, .85 * suav((tt - tj + .32) / .34), balanco=np.sin((tt - tj) * 14)); c.raiz[:, 1] += .045 * np.abs(np.sin((tt - tj) * 7.)) * suav((tt - tj) / .1) * np.exp(-np.maximum(tt - tj, 0) * 1.2)
    cam_ = caminho([(0, (.42, 1.06, 3.25), (.02, .93, 0), 26), (2.6, (.18, 1.12, 2.62), (0, 1.00, 0), 25.5), (3.5, (.08, 1.12, 2.75), (0, 1.0, 0), 25.5), (4.7, (0, 1.10, 3.25), (0, .96, 0), 26.5), (dur, (-.05, 1.10, 3.35), (0, .96, 0), 26.5)]); c, ol = olhar(B, c, CAM(cam_), .85, suave=.18); c = D.acentos(c, [(t0, f)]); c = D.acaba(B, c)
    ex = [(0, dict(BRW_Angry=.6)), (t0 + 1.4, dict(BRW_Surprised=.7, MTH_Sorriso=.4)), (t0 + 3.0, dict(BRW_Fun=1., MTH_Sorriso=.8)), (tj + .55, dict(FELIZ=1.))]; ats = [Ator(B, c, ded, ol, [(t0, f)], ex, seed=4)]
    esc = ([('rb:m_gestic_listen_accept_04', .3, 3.8, dict(no_lugar=1., vira=22, vel=.95)), ('rb:m_claphands_01', .18, 4.5, dict(no_lugar=1., rumo=1., ritmo=ritmo(.18, (.18, 3.40), (.60, 4.30), (2.6, 6.3))))], [('rb:m_gestic_listen_neutral_02', 6.0, 9.6, dict(no_lugar=1., vira=-22, rumo=1.)), ('rb:m_wave_02', .55, 5., dict(no_lugar=1., rumo=1., ritmo=ritmo(.55, (.55, 3.30), (.80, 4.10), (1.35, 4.62), (2.7, 6.2))))])
    for k, (arg, x, z) in enumerate(((('#efe9dc', '#2f3f8f', '#2f3f8f', '#cfcac2', 'morena', 9, True, .20), -1.06, -.55), (('#f4efe2', '#2f6b45', '#2f6b45', '#8a7f78', 'clara', 12, False, .24), 1.06, -.55))):
        B2 = boneco('bispo', *arg); q, d2 = monta(B2, esc[k], dur, (x, z)); q = D.passo_curto(B2, q, .45); n = len(q); tt = np.arange(n) / FPS; tk = tj + .10 + .06 * k; q.raiz[:, 1] += .040 * np.abs(np.sin((tt - tk) * 7.)) * suav((tt - tk) / .1) * np.exp(-np.maximum(tt - tk, 0) * 1.2) * (k == 1); q = D.v_alto(B2, q, .80 * suav((tt - tk + .30) / .34), balanco=np.sin((tt - tk) * 13 + 1)) if k else D.desloca_maos(B2, q, (0, -.055, .03), suav((tt - 3.6) / .4))
        q, o2 = olhar(B2, q, lambda t: np.array([0, 1.05, .3]) if t < tj - .1 else CAM(cam_)(t), .80, maxy=46); q = D.acaba(B2, q, livre=k == 1); ats.append(Ator(B2, q, d2, o2, [], [(0, dict(BRW_Fun=.4, MTH_Sorriso=.4)), (1.8 + .2 * k, dict(MTH_Sorriso=1., BRW_Fun=1.)), (tk, dict(FELIZ=1.))], seed=20 + k))
    return Plano(lugar('salao'), ats, cam_, dur, luz=dict(dire=(-.55, .75, .80), cor=(1.14, 1.03, .88), ceu=(1.0, .98, 1.10), chao=(.86, .74, .64)), dof=(1.6, 7., .9), tinta=(1.04, 1., .94)), [(20, 0., d, t0)]
# ---------------------------------------------------------------- 5. chefe e foliao
def p5():
    f1, d1 = fala(34); f2, d2 = fala(35); t0, t1 = .30, .30 + d1 + .34; dur = t1 + d2 + .55; B = boneco('chefe')
    P_ = [('rb:m_gestic_listen_deny_05', .10, 3., dict(vira=26, no_lugar=1., ritmo=ritmo(.10, (.10, .15), (.62, .95), (1.85, 1.95), (2.25, 2.35)))),
          ('rb:m_gestic_presentation_left_01', 1.15, 4.4, dict(no_lugar=1., rumo=1., ritmo=ritmo(1.15, (1.15, 2.05), (1.80, 2.62), (2.90, 3.55), (3.30, 4.05), (4.0, 4.55)))),
          ('rb:m_gestic_laugh_loud', 1.1, 6., dict(no_lugar=1., rumo=1.))]
    c, ded = monta(B, P_, dur, (-.56, .15)); n = len(c); tt = np.arange(n) / FPS; w = curva_t(n, .72, 2.05, .22); ded = Cp.mistura(ded, 'right', 'apontar', w); w2 = curva_t(n, 2.35, 4.10, .22); ded = Cp.mistura(ded, 'left', 'apontar', w2); bt = sum(k * np.exp(-((tt - q) / .075) ** 2) for q, k in ((2.90, .8), (3.42, 1.), (3.98, 1.))) - .5 * sum(np.exp(-((tt - q) / .09) ** 2) for q in (2.72, 3.24, 3.80)); G, P = B.esq.fk(c.q, c.raiz); r = G[:, 3]; ba = 14 * np.sin((tt - t0) * 14.5) * w
    c = mao(B, c, 'right', P[:, 3] + qrot(r, np.stack([-.265 - .024 * np.sin((tt - t0) * 14.5) * w, np.full(n, .020), np.full(n, .275)], 1)), w * .95, orient=qmul(qmul(r, eixo([0, 0, 1], np.radians(ba))), np.broadcast_to(D.orienta((.08, 1., .12), (.15, -.1, 1.), 'right'), (n, 4))))
    G, P = B.esq.fk(c.q, c.raiz); r = G[:, 3]; c = mao(B, c, 'left', P[:, I['leftUpperArm']] + qrot(r, np.stack([np.full(n, .165), -.045 - .040 * bt, .255 + .030 * bt], 1)), w2 * .85, orient=D.orienta((.50, .06, .86), (-.25, -.95, .20), 'left', r))
    c, ol = olhar(B, c, lambda t: np.array([.95, 1.02, 1.45]), .85, suave=.14, maxy=24); c = D.acentos(c, [(t0, f1)], 1.2); c = D.acaba(B, c); ex = [(0, dict(BRW_Surprised=.8, MTH_Sorriso=.4)), (t0 + .5, dict(BRW_Angry=.8)), (t0 + 1.9, dict(BRW_Fun=1., MTH_Sorriso=.8)), (t0 + 3.45, dict(BRW_Surprised=1.2, MTH_Sorriso=1., EYE_Surprised=.4)), (t1, dict(FELIZ=.8))]
    a1 = Ator(B, c, ded, ol, [(t0, f1)], ex, seed=2)
    B2 = boneco('foliao'); q, d_2 = monta(B2, [('rb:m_gestic_listen_nervous_01', 2.6, 2.6 + t0 + 2.55, dict(vira=-28, no_lugar=1., rumo=1.)), ('rb:m_gestic_shrug_02', .95, 3.2, dict(no_lugar=1., rumo=1., ritmo=ritmo(.95, (.95, 2.53), (1.60, 2.98), (2.10, 3.75), (2.6, 4.35)))), ('rb:m_gestic_talk_nervous_01', 6.0, 11., dict(no_lugar=1., rumo=1.))], dur, (.60, .25), fade=.28); n = len(q); tt = np.arange(n) / FPS
    u = suav((tt - t1 + .14) / .30); q.raiz[:, 1] -= .055 * u - .016 * u * np.sin(tt * 10); q = D.soma(q, dict(spine=eixo([1, 0, 0], np.radians(7 * u)))); G, P = B2.esq.fk(q.q, q.raiz); r = G[:, 3]; ce = P[:, 3] + qrot(r, np.stack([0 * tt, -.030 + .024 * np.sin(tt * 10), np.full(n, .215)], 1))
    for sd, sg in (('left', 1), ('right', -1)): q = mao(B2, q, sd, ce + qrot(r, np.broadcast_to([sg * .026, 0, 0], (n, 3))), u * .98, orient=D.orienta((sg * -.10, 1., .30), (-sg, 0, 0), sd, r)); d_2 = Cp.mistura(d_2, sd, 'espalmado', u)
    q, o2 = olhar(B2, q, lambda t: np.array([-.95, 1.10, 1.3]) if t < t1 - .2 else np.array([-.75, 1.30, 1.7]), .85, suave=.12, maxy=22); q = D.acentos(q, [(t1, f2)], 1.2); q = D.acaba(B2, q); e2 = [(0, dict(MTH_Sorriso=1., BRW_Fun=.8)), (t0 + 1.0, dict(BRW_Surprised=.9, EYE_Surprised=.5)), (t0 + 2.35, dict(BRW_Sorrow=1.2, MTH_A=.80, EYE_Surprised=.6)), (t1 - .05, dict(BRW_Sorrow=1.5, EYE_Surprised=.35, MTH_Sorriso=-.5)), (t1 + 1.55, dict(BRW_Sorrow=1.5, EYE_Close=1., MTH_Sorriso=-.5))]; a2 = Ator(B2, q, d_2, o2, [(t1, f2)], e2, seed=9)
    cam_ = caminho([(0, (-.12, 1.06, 2.62), (-.28, .95, .1), 26), (1.95, (-.08, 1.07, 2.45), (-.26, .96, .1), 26), (2.75, (.04, 1.06, 2.98), (.02, .91, 0), 26), (t0 + 3.9, (.06, 1.06, 2.90), (.05, .92, 0), 25.5), (t1 + .30, (.30, 1.12, 2.30), (.54, 1.0, .15), 25), (dur, (.42, 1.15, 1.98), (.61, 1.02, .2), 24)]); return Plano(lugar('escritorio'), [a1, a2], cam_, dur, luz=dict(dire=(-.40, .72, .85), cor=(1.10, 1.05, .98)), dof=(1.3, 6., .75)), [(34, 0., d1, t0), (35, 0., d2, t1)]
# ---------------------------------------------------------------- 6. todo mundo junto
def p6():
    dur = 5.0; tj = 1.75; cam_ = caminho([(0, (-.62, .98, 4.15), (-.05, .74, 0), 26), (dur, (.22, 1.04, 3.80), (.0, .78, 0), 27)]); ats = []
    L_ = [('panqueca', -1.34, .12, 12, [('rb:f_gestic_listen_excited_01', 2., 4.3, {}), ('rb:f_cheer_01', .55, 5., dict(ritmo=ritmo(.55, (.55, 1.25), (1.35, 1.95), (2.9, 3.05)))), ('rb:f_wave_01', .80, 3., dict(ritmo=ritmo(.80, (.80, 2.75), (1.50, 3.35), (2.35, 5.3))))]),
          ('bispo', -.70, -.22, 6, [('rb:m_gestic_listen_accept_04', .3, 2.2, {}), ('rb:m_cheer_04', .20, 3., dict(ritmo=ritmo(.20, (.20, 1.35), (.95, 1.95), (1.9, 3.1)))), ('rb:m_wave_01', .30, 2.6, dict(ritmo=ritmo(.30, (.30, 2.80), (1.0, 3.45), (1.7, 5.3))))]),
          ('apresentador', 0, .30, 0, [('rb:m_gestic_talk_excited_01', 1.6, 3.6, {}), ('rb:m_wave_02', .55, 3.6, dict(ritmo=ritmo(.55, (.55, 1.22), (1.30, 1.82), (2.9, 3.25)))), ('rb:m_gestic_talk_neutral_05', 1.25, 4.4, dict(ritmo=ritmo(1.25, (1.25, 2.95), (1.9, 3.5), (3.7, 5.3))))]),
          ('foliao', .70, -.12, -6, [('rb:m_gestic_talk_excited_02', 7.0, 8.8, {}), ('rb:m_cheer_04', .20, 4.2, dict(espelha=True, ritmo=ritmo(.20, (.20, 1.30), (.95, 1.88), (3.4, 5.3))))]),
          ('chefe', 1.34, .10, -12, [('rb:m_gestic_talk_cool', 9.8, 11.6, {}), ('rb:m_claphands_01', .20, 4.6, dict(ritmo=ritmo(.20, (.20, 1.35), (.55, 1.95), (3.9, 5.3))))])]
    for i, (nm, x, z, vi, ps) in enumerate(L_):
        B = boneco(nm); ps = [(a, b, c_, dict(k, no_lugar=1., rumo=1., **(dict(vira=vi) if j == 0 else {}))) for j, (a, b, c_, k) in enumerate(ps)]; q, ded = monta(B, ps, dur, (x, z), fade=.34); q = D.passo_curto(B, q, .45) if nm in ('bispo', 'panqueca') else q; n = len(q); tt = np.arange(n) / FPS; at = tj + (0, .10, .0, .05, .16)[i]
        y = (tt - at - .02) / .46; pulo = np.where((y > 0) & (y < 1), 4 * y * (1 - y), 0) * dict(chefe=0, bispo=.06).get(nm, .15); q = D.v_alto(B, q, .82 * suav((tt - at + .26) / .32) * (suav((3.15 - tt) / .35) if nm in ('bispo', 'apresentador') else 1.), balanco=np.sin((tt - at) * 12.5 + i)) if nm in ('bispo', 'foliao', 'apresentador') else D.desloca_maos(B, q, (0, -.065, .035), suav((tt - 1.5) / .35)) if nm == 'chefe' else q; q = D.tchau(B, q, .95 * suav((tt - 3.05 - .05 * i) / .32), fase=i * .8) if nm in ('bispo', 'apresentador') else q; ded = Cp.mistura(ded, 'right', 'aberto', .8 * suav((tt - 3.05) / .3)) if nm in ('bispo', 'apresentador') else ded; q, ol = olhar(B, q, CAM(cam_), .85, suave=.18); q.raiz[:, 1] -= (.034 * np.exp(-((tt - at + .10) / .08) ** 2) + .026 * np.exp(-((tt - at - .55) / .07) ** 2)) * (pulo.max() > 0); q = D.acaba(B, q, livre=nm not in ('chefe',)); q.raiz[:, 1] += pulo
        ats.append(Ator(B, q, ded, ol, [], [(0, dict(MTH_Sorriso=1., BRW_Fun=.8)), (at, dict(FELIZ=1.)), (at + 1.5, dict(MTH_Sorriso=1., BRW_Fun=1., MTH_Joy=.35))], seed=30 + i))
    return Plano(lugar('vila'), ats, cam_, dur, extras=sem_rosto(F1.confete2(at=tj), cam_), dof=(1.8, 12., .75)), []
def p3b():
    pl, v = F1.p3b(); return pl, v
PLANOS = [p1, p2, p3a, p3b, p3c, p4, p5, p6]
def camadas(i, pl):
    n = PLANOS[i].__name__; t0 = .30
    if n == 'p1': return Cm.Junto(Cm.Foco(6.74, 7.60), Cm.Camadas([(Cm.cartao('DEZ', '25'), 1330, 400, t0 + .93, t0 + 7.35, 'pop', dict(giro=-5)), (Cm.cartao('OUT', '12', '#1f9a5b'), 1660, 530, t0 + 5.10, t0 + 7.35, 'pop', dict(giro=6)), (Cm.cartao('CARNAVAL', '?', '#7b2fbf', '#e8307a', 230, 370, 370), 1500, 480, t0 + 8.22, 99, 'pop', dict(giro=-3, treme=7))]))
    if n == 'p2': sp = Cm.simbolo('?'); return Cm.Junto(Cm.Preso(sp, Cm.projeta(pl, 'head', (.47, .30, 0)), 2.62, 4.9, 14), Cm.Preso(sp, Cm.projeta(pl, 'head', (.57, .52, 0)), 3.0, 4.9, -10, .62))
    if n == 'p3a': sp = Cm.rotulo('INGLATERRA, 1445'); return Cm.Junto(Cm.Camadas([(sp, 90 + sp.shape[1] / 2, 110, .35, 3.7, 'desliza', {})]))
    if n == 'p3c': return Cm.Junto(Cm.Velocidade(.0, 3.6))
    if n == 'p4': return Cm.Junto(Cm.Foco(4.46, 5.70, .5, .50, .52, .56, 80, .80))
    if n == 'p5': return Cm.Junto(Cm.Preso(Cm.gota(), Cm.projeta(pl, 'head', (.215, .17, .06), 1), t0 + 2.35, 4.55, -12, .80, 26.))
    return None
if __name__ == '__main__':
    sd = '/home/claude/work/novo3d/teste3'; os.makedirs(sd, exist_ok=True); qual = sys.argv[1]
    if qual == 'folha':  # folha <plano> <ini> <fim> <passo> [w] [corte]
        i = int(sys.argv[2]); pl, _ = PLANOS[i](); a, b, ps = (float(x) for x in sys.argv[3:6]); W = int(sys.argv[6]) if len(sys.argv) > 6 else 480; T = m.Tela(W, W * 9 // 16, 4, 4096); D.ANIME['traco'] = 2.3 * max(.45, W / 1920 * 1.3); ims = []
        for t in np.arange(a, min(b, pl.dur - .02) + 1e-6, ps): im = pl.desenha(T, float(t)).copy(); cv2.putText(im, f'{t:.2f}', (5, im.shape[0] - 7), 0, .5, (255, 255, 255), 3); cv2.putText(im, f'{t:.2f}', (5, im.shape[0] - 7), 0, .5, (0, 0, 0), 1); ims.append(im)
        co = 1900 // W
        while len(ims) % co: ims.append(np.full_like(ims[0], 90))
        o = np.vstack([np.hstack(ims[j:j + co]) for j in range(0, len(ims), co)]); cv2.imwrite(f'/tmp/folha_{i}.jpg', o[..., ::-1], [1, 88]); print(o.shape)
    if qual == 'foto':  # foto <plano> <t1,t2,..> [w]
        W = int(sys.argv[4]) if len(sys.argv) > 4 else 1920; T = m.Tela(W, W * 9 // 16, 4, 4096); pl, _ = PLANOS[int(sys.argv[2])](); cm = camadas(int(sys.argv[2]), pl)
        for t in sys.argv[3].split(','): im = pl.desenha(T, float(t)); im = cm(im, float(t)) if cm else im; cv2.imwrite(f'/tmp/ft_{sys.argv[2]}_{t}.jpg', im[..., ::-1], [1, 93])
    if qual == 'tempos':
        o = []; T0 = 0
        for i, p in enumerate(PLANOS): pl, vz = p(); n = int(round(pl.dur * FPS)); a = pl.at[0] if pl.at else None; o.append(dict(nome=p.__name__, ini=T0 / FPS, n=n, voz=[list(v) for v in vz], pulos=[list(x) for x in getattr(a, 'pulos', [])], passos=[float(x[0]) for x in getattr(a, 'passos', [])])); T0 += n
        json.dump(o, open(f'{sd}/tempos.json', 'w'), indent=1); print('total', T0 / FPS, [(x['nome'], round(x['ini'], 2)) for x in o])
    if qual == 'render':   # render <plano,..> <fps> [w]
        fps = int(sys.argv[3]); W = int(sys.argv[4]) if len(sys.argv) > 4 else 1920; D.ANIME['traco'] = 2.3 * W / 1920 if W < 1920 else 2.3
        for i in [int(x) for x in sys.argv[2].split(',')]: pl, _ = PLANOS[i](); pl.dur = int(round(pl.dur * FPS)) / FPS; D.filma(pl, f'{sd}/p_{W}_{fps}_{i}.mp4', fps, W, W * 9 // 16, pos=camadas(i, pl))
