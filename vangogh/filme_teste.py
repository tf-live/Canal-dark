"""Teste do VanGogh: os dois principais e o elenco de apoio andando, falando, mostrando o esqueleto e acenando.
Uso: python3 filme_teste.py folha [plano]     -> folha de quadros em baixa para conferir
     python3 filme_teste.py laudo             -> números do movimento de cada ator
     python3 filme_teste.py filma [plano ...] -> um arquivo por plano, 1080p a 60 quadros
     python3 som_teste.py                     -> junta os planos e põe o som"""
import os, sys, math, functools, subprocess, time
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import motor as m, movimento as Mv, direcao as D, fala as Fa, personagens as Pe, confere as Cf, esqueleto as E
from anim import I, qrot
SAI = os.environ.get('SAI', '/tmp/vangogh'); NAR = os.environ.get('NARRACOES', next((p for p in (os.path.join(AQ, '..', 'narracoes'), '/home/claude/canal-dark/narracoes') if os.path.isdir(p)), '')); os.makedirs(SAI, exist_ok=True); J = Mv.janela; suav = Mv.suav
LINHAS = dict(pergunta=('carnaval-data/parte_01', 6.38, 10.35, 'narrador'), duvida=('carnaval-data/parte_02', .0, 4.65, 'foliao'), especie=('bichos-sumidos/parte_14', .0, 3.35, 'cientista_a'), nada=('bichos-sumidos/parte_16', .0, 4.75, 'cientista_b'))
@functools.lru_cache(None)
def fala(n): a, i, f, v = LINHAS[n]; return Fa.boca(f'{NAR}/{a}.mp3', i, f, v)
@functools.lru_cache(None)
def estudio(z): return D.Estudio(z=z, larg=7. if z > -2 else 11.)
def T_(c): return np.arange(len(c)) / 60
def cam3(B, c, junta='head'): return B.esq.fk(c.q, c.raiz)[1][:, I[junta]] * B.escala
def pra_camera(cam, B): return lambda t: np.asarray(cam(t)[0]) / B.escala

# ---------------------------------------------------------------- 1. TiCo entra andando, para e cruza os braços como na imagem
def p1():
    B = Pe.tico(); dur = 5.5; cam = D.caminho([(0, (1.75, .62, 2.85), (.06, .60, -.95), 25), (2.7, (1.25, .70, 3.55), (.02, .625, -.10), 23.5), (3.3, (1.05, .74, 3.45), (.01, .65, -.02), 23.5), (5.5, (.55, .88, 2.85), (0, .75, 0), 22.5)])
    c = Mv.sequencia(B, Mv.passos(7) + [('rb:m_gestic_listen_neutral_02', .2, 4.5)], pos=(0, -1.66), fade=.45); c = Mv.corta(c, dur + .1); c = Mv.acaba(B, c); t = T_(c); w = suav((t - 3.35) / .80); c = Mv.cruza_bracos(B, c, w); c, ol = Mv.olhar(B, c, pra_camera(cam, B), peso=lambda x: .35 + .65 * float(suav((x - 2.6) / .5)))
    a = D.Ator(B, c, ol, [(0, dict(sorriso=.55)), (2.9, 'sorriso', .3), (4.1, 'confiante', .25)], seed=3, pisca_em=(2.75,)); return D.Plano(estudio(-2.6), [a], cam, dur, nome='p1')

# ---------------------------------------------------------------- 2. raio-x: os ossos trabalhando por dentro
def p2():
    B = Pe.tico(); dur = 7.4; cam = D.caminho([(0, (.12, .74, 4.05), (0, .655, 0), 21), (1.5, (.08, .74, 4.0), (0, .655, 0), 21), (2.7, (-.06, .82, 2.95), (-.03, .79, 0), 20), (5.3, (-.16, .82, 2.85), (-.03, .79, 0), 20), (6.6, (-.12, .76, 3.95), (0, .66, 0), 21), (7.4, (-.12, .76, 3.90), (0, .66, 0), 21)]); c = Mv.parado(B, dur + .1); t = T_(c); w = 1 - suav((t - 1.05) / .75); c = Mv.cruza_bracos(B, c, w)
    sobe = J(t, 1.75, 5.75, .55, .60); vira = suav((t - 3.55) / .75); giro = .10 * np.sin(2 * np.pi * 1.9 * (t - 4.2)) * J(t, 4.25, 5.65, .25, .25); pt = Mv.no_peito(B, c, (-.215, -.055, .175)) + np.stack([giro * .45, 0 * t, 0 * t], 1); d0 = Mv.orienta(np.stack([-.12 + giro * 2.2, np.ones_like(t), .05 + 0 * t], 1), np.stack([.35 * (1 - vira) - .05 * vira, 0 * t, -(1 - vira) * .9 + vira * 1.], 1), 'right'); mexe = J(t, 2.0, 4.0, .3, .3); alto = Mv.reparte_giro(Mv.mao(B, c, 'right', pt, 1., cot=(-1., -.75, -.25), orient=d0)); alto.dedos = Mv.mexe_dedos(Mv.mistura_mao(c.dedos, 'right', 'aberto', 1.), 'right', mexe); c = Mv.limita(B, Mv.alisa(Mv.mistura(c, alto, sobe, 'right'), 3.))
    mao = lambda x: Mv.no_peito(B, c, (-.215, .02, .175))[min(int(x * 60), len(c) - 1)]; alvo = lambda x: np.asarray(cam(x)[0]) / B.escala * (1 - float(J(x, 1.75, 3.75, .3, .3))) + mao(x) * float(J(x, 1.75, 3.75, .3, .3)); c, ol = Mv.olhar(B, c, alvo); c = Mv.vida(B, c, 5)
    a = D.Ator(B, c, ol, [(0, 'confiante'), (.75, 'surpresa', .16), (1.9, 'atento', .3), (3.9, 'alegre', .3), (6.0, 'confiante', .3)], seed=11, pisca_em=(1.72, 3.72))
    def rx(x):
        if x < .45 or x > 6.95: return None
        desce, volta = suav((x - .45) / 1.25), suav((x - 5.75) / 1.15); return (float(desce) * 1.06 - .03, 1., 1) if volta <= 0 else (1.03 - float(volta) * 1.06, 1., 1)
    def letras(im, T, x, at):
        k = T.h / 1080; P = lambda j, d=(0, 0, 0): T.projeta(at[0].ponto(j, int(x * 60), d))[0, :2]; f = lambda t0: float(J(x, t0, 5.55, .25, .25)); W = T.w
        for t0, tx, j, d, lado, dy in ((2.45, 'coluna', 'spine', (0, .03, .02), 1, 60), (2.75, 'ombro', 'leftUpperArm', (0, 0, 0), 1, -70), (3.05, 'cotovelo', 'leftLowerArm', (0, 0, 0), 1, 0), (3.35, '15 juntas em cada mão', 'rightHand', (-.05, 0, 0), -1, -120)):
            a = f(t0)
            if a <= 0: continue
            q = P(j, d); p = np.array([W * (.5 + .185 * lado), q[1] + dy * k]); im = D.seta(im, p, q, a, k=k); im = D.texto(im, tx, p[0] + lado * 14 * k, p[1] - 27 * k, 36 * k, alfa=a, ancora=0. if lado > 0 else 1.)
        return im
    p = D.Plano(estudio(-1.6), [a], cam, dur, raiox=rx, nome='p2'); p.letreiro = letras; return p

# ---------------------------------------------------------------- 3. conversa: TiCo pergunta, Téo se enrola
def _dupla(dur, quem):
    A, B = Pe.tico(), Pe.teo(); f1, f2 = fala('pergunta'), fala('duvida')
    if quem == 'a':
        cam = D.caminho([(0, (.02, .84, 3.05), (0, .795, 0), 22.4), (dur, (-.10, .86, 2.80), (-.04, .828, 0), 22.4)]); ca = Mv.sequencia(A, [('rb:m_gestic_presentation_left_01', .3, 5.2, dict(ritmo=Mv.ritmo((.3, 0), (1.5, 1.35), (2.6, 2.5), (5.2, 4.8))))], pos=(-.335 / A.escala, 0), vira=2); cb = Mv.sequencia(B, [('rb:m_gestic_listen_neutral_02', .5, 6.)], pos=(.335 / B.escala, .02), vira=-24)
    else:
        cam = D.caminho([(0, (-1.50, .95, 2.55), (.05, .79, 0), 21.5), (dur, (-1.40, .96, 2.32), (.08, .805, 0), 21.5)]); ca = Mv.sequencia(A, [('rb:m_gestic_listen_neutral_02', 1.0, 7.)], pos=(-.335 / A.escala, 0), vira=22); cb = Mv.sequencia(B, [('rb:m_gestic_shrug_02', .15, 3.2, dict(ritmo=Mv.ritmo((.15, 0), (1.1, 1.0), (2.0, 2.2), (3.2, 2.9)))), ('rb:m_gestic_listen_nervous_01', .4, 3.5)], pos=(.335 / B.escala, .02), vira=-24, fade=.5)
    ca, cb = Mv.acaba(A, Mv.corta(ca, dur + .1), seed=2), Mv.acaba(B, Mv.corta(cb, dur + .1), seed=7); ha, hb = cam3(A, ca), cam3(B, cb); oa, ob = A.cab.r['olho'][1] - .772, B.cab.r['olho'][1] - .772; i = lambda x, h: h[min(int(x * 60), len(h) - 1)]
    if quem == 'a': la = lambda x: (lambda k: (np.asarray(cam(x)[0]) * k + (i(x, hb) + [0, oa, .1]) * (1 - k)) / A.escala)(float(1 - suav((x - 1.9) / .4))); lb = lambda x: (i(x, ha) + [0, ob, .1]) / B.escala; cw = lambda E_: (lambda x: np.asarray(cam(x)[0]) / E_.escala); ca, ola = Mv.olhar(A, ca, la, camera=cw(A), abre=40); cb, olb = Mv.olhar(B, cb, lb, cabeca=.8, camera=cw(B), abre=50); return cam, [D.Ator(A, ca, ola, [(0, 'sorriso'), (1.1, 'confiante', .2), (3.95, 'atento', .25)], [(.12, f1)], seed=21, pisca_em=(1.92,)), D.Ator(B, cb, olb, [(0, dict(sorriso=.35)), (2.6, 'atento', .3), (3.9, 'confuso', .2)], seed=31, evita_pisca=((1.7, 2.3),))]
    def lb(x):  # olha para o TiCo, depois para o alto tentando lembrar
        k = float(J(x, 1.45, 2.55, .22, .22)); u = float(J(x, 2.85, 4.2, .3, .3)); q = i(x, ha) + [0, ob, .1]; alto = np.array([-.30, 1.80, 1.7]); cm = np.asarray(cam(x)[0]); return (q * (1 - k) * (1 - u) + alto * k + cm * u * (1 - k)) / B.escala
    cw = lambda E_: (lambda x: np.asarray(cam(x)[0]) / E_.escala); ca, ola = Mv.olhar(A, ca, lambda x: (i(x, hb) + [0, oa, .1]) / A.escala, camera=cw(A), abre=56); cb, olb = Mv.olhar(B, cb, lb, camera=cw(B), abre=38); return cam, [D.Ator(A, ca, ola, [(0, 'atento'), (2.6, 'alegre', .3)], seed=22), D.Ator(B, cb, olb, [(0, 'confuso'), (.62, dict(sobe=.9, sorriso=.2, arregala=.3), .15), (1.45, 'pensativo', .2), (2.55, dict(base='confuso', sobe=.5), .2), (4.25, dict(base='triste', sorriso=.25, sobe=.4), .25)], [(.14, f2)], seed=33, pisca_em=(1.42, 2.6))]
def p3(): dur = 4.35; cam, at = _dupla(dur, 'a'); return D.Plano(estudio(-1.6), at, cam, dur, nome='p3')
def p4(): dur = 5.0; cam, at = _dupla(dur, 'b'); return D.Plano(estudio(-1.6), at, cam, dur, nome='p4')  # contraplano: a câmera dá a volta e os dois continuam na marca

# ---------------------------------------------------------------- 5. Dra. Nara, Mel e Vô Nino
def _trio(dur, quem):
    N, L, V = Pe.nara(), Pe.mel(), Pe.nino(); xs = (-.68, .0, .64); f1, f2 = fala('especie'), fala('nada')
    if quem == 'a':
        cam = D.caminho([(0, (-.08, .84, 3.70), (-.02, .74, 0), 22), (dur, (-.18, .86, 3.40), (-.08, .77, 0), 21)]); cn = Mv.sequencia(N, [('rb:m_gestic_talk_excited_01', .3, 5.)], pos=(xs[0] / N.escala, 0), vira=20); cl = Mv.sequencia(L, [('rb:f_gestic_listen_excited_01', .4, 5.)], pos=(xs[1] / L.escala, .10), vira=-12); cv = Mv.sequencia(V, [('rb:m_gestic_listen_neutral_02', .3, 5.)], pos=(xs[2] / V.escala, 0), vira=-22)
    else:
        # enquadra só a Mel e o Nino
        cam = D.caminho([(0, (.50, .90, 3.05), (.405, .80, 0), 16.6), (dur, (.56, .90, 2.90), (.420, .815, 0), 16.4)]); cn = Mv.sequencia(N, [('rb:m_gestic_listen_neutral_02', 1., 7.)], pos=(xs[0] / N.escala, 0), vira=20); cl = Mv.sequencia(L, [('rb:f_gestic_listen_excited_01', 2.5, 8.5)], pos=(xs[1] / L.escala, .10), vira=-2); cv = Mv.sequencia(V, [('rb:m_gestic_laugh_loud', .2, 1.7), ('rb:m_gestic_listen_deny_05', .1, 1.5), ('rb:m_gestic_talk_self_assured_02', .4, 4.)], pos=(xs[2] / V.escala, 0), vira=-22, fade=.4)
    at = []; cl_ = [Mv.acaba(B, Mv.corta(c, dur + .1), seed=s) for B, c, s in ((N, cn, 3), (L, cl, 8), (V, cv, 12))]; h = [cam3(B, c) for B, c in zip((N, L, V), cl_)]; ol = lambda B: B.cab.r['olho'][1] - .772; pt = lambda k, x, B: (h[k][min(int(x * 60), len(h[k]) - 1)] + [0, .14, .08])
    def alvo(k):
        def f(x):
            C_ = np.asarray(cam(x)[0]); B = (N, L, V)[k]
            if quem == 'a': q = {0: pt(1, x, B) * float(J(x, .9, 2.2, .25, .3)) + pt(2, x, B) * (1 - float(J(x, .9, 2.2, .25, .3))), 1: pt(0, x, B), 2: pt(0, x, B)}[k]
            else: u = float(J(x, 2.1, 3.4, .3, .3)); v = float(suav((x - .10) / .45)); q = {0: pt(2, x, B), 1: pt(0, x, B) * (1 - v) + pt(2, x, B) * v, 2: pt(0, x, B) * (1 - u) + C_ * u}[k]
            return q / B.escala
        return f
    r = [Mv.olhar(B, c, alvo(k), camera=pra_camera(cam, B), abre=38 if k == (0 if quem == 'a' else 2) else 50) for k, (B, c) in enumerate(zip((N, L, V), cl_))]
    if quem == 'a': cr = ([(0, 'alegre'), (.7, dict(base='surpresa', sorriso=.6, abre=.2), .15), (2.2, 'alegre', .2)], [(0, 'atento'), (.9, 'surpresa', .18), (1.5, dict(base='atento', sorriso=.45, sobe=.55), .25), (2.6, 'alegre', .25)], [(0, dict(sorriso=.6)), (2.2, 'desconfiado', .3)]); fs = ([(.14, f1)], [], [])
    else: cr = ([(0, 'atento'), (1.4, 'surpresa', .2), (3.2, 'desconfiado', .3)], [(0, 'atento'), (1.6, 'surpresa', .2), (2.2, dict(base='atento', sorriso=.40, sobe=.60), .25), (3.3, 'gargalhada', .3), (4.4, 'alegre', .3)], [(0, 'desconfiado'), (.12, 'gargalhada', .16), (.95, 'confiante', .2), (2.2, dict(base='confiante', sobe=.5), .2), (4.55, 'sorriso', .2)]); fs = ([], [], [(.14, f2)])
    return cam, [D.Ator(B, c, o, k, f, seed=40 + i * 7) for i, (B, (c, o), k, f) in enumerate(zip((N, L, V), r, cr, fs))]
def p5(): dur = 3.6; cam, at = _trio(dur, 'a'); return D.Plano(estudio(-1.6), at, cam, dur, nome='p5')
def p6(): dur = 5.0; cam, at = _trio(dur, 'b'); return D.Plano(estudio(-1.6), at[1:], cam, dur, nome='p6', ausentes=at[:1])  # a Nara continua na marca, fora do quadro

# ---------------------------------------------------------------- 7. Polly acena e pisca: cabelo e brinco reagem
def p7():
    B = Pe.polly(); dur = 4.7; cam = D.caminho([(0, (.34, .90, 2.95), (0, .80, 0), 21.5), (dur, (.12, .90, 2.70), (0, .815, 0), 21)]); c = Mv.sequencia(B, [('rb:f_idle_move_01', 1.0, 6.2)], vira=-6, fade=.4); c = Mv.acaba(B, Mv.corta(c, dur + .1), seed=4); c = Mv.acena(B, c, 'right', J(T_(c), .65, 3.45, .80, .75), pra_camera(cam, B)); c, ol = Mv.olhar(B, c, pra_camera(cam, B)); return D.Plano(estudio(-1.6), [D.Ator(B, c, ol, [(0, 'sorriso'), (.9, 'alegre', .25), (3.05, 'piscadela', .13), (3.55, 'sorriso', .22)], seed=52, evita_pisca=((2.8, 3.8),))], cam, dur, nome='p7')

# ---------------------------------------------------------------- 8. o elenco inteiro
ORDEM = (('nino', -1.52, -.06), ('nara', -.91, .0), ('tico', -.31, .10), ('polly', .25, .10), ('mel', .82, .14), ('teo', 1.48, -.02)); NOMES = dict(nino='Vô Nino', nara='Dra. Nara', tico='TiCo', polly='Polly', mel='Mel', teo='Téo')
def p8():
    dur = 6.6; cam = D.caminho([(0, (.0, .92, 4.80), (-.02, .715, 0), 24), (2.4, (0, .94, 5.10), (-.02, .600, 0), 24), (dur, (0, .96, 5.25), (-.02, .585, 0), 24)]); mv = dict(nino=[('rb:m_gestic_listen_accept_04', .2, 2.2), ('rb:m_wave_01', 0., 2.8), ('rb:m_gestic_listen_neutral_02', 0, 4)], nara=[('rb:f_idle_neutral_02', .5, 2.0), ('rb:m_claphands_01', .2, 4.), ('rb:f_idle_neutral_02', 0, 4)], mel=[('rb:f_cheer_01', .1, 5.0), ('rb:f_idle_neutral_02', 0, 3)], teo=[('rb:m_gestic_listen_neutral_02', .5, 8.)], tico=[('rb:m_gestic_listen_neutral_02', .2, 8.)], polly=[('rb:f_idle_move_01', .3, 8.)]); at = []
    for k, (n, x, z) in enumerate(ORDEM):
        B = Pe.ELENCO[n](); c = Mv.sequencia(B, mv[n], pos=(x / B.escala, z / B.escala), vira=-x * 9, fade=.45, no_lugar=.6 if n == 'mel' else .8); c = Mv.acaba(B, Mv.corta(c, dur + .1), seed=60 + k); t = T_(c)
        if n in ('tico', 'polly'): c = Mv.cruza_bracos(B, c, suav((t - (1.2 if n == 'tico' else 1.6)) / .80))
        if n == 'teo': c = Mv.acena(B, c, 'left', J(t, 1.9, 4.7, .75, .75), pra_camera(cam, B))  # a mão do lado de fora, para não alcançar a Mel
        c, ol = Mv.olhar(B, c, pra_camera(cam, B)); cr = dict(tico=[(0, 'sorriso'), (1.9, 'confiante', .25)], polly=[(0, 'alegre'), (2.3, 'sorriso', .3)], mel=[(0, 'alegre'), (1.0, 'gargalhada', .3), (3.6, 'alegre', .3)], teo=[(0, 'desconfiado'), (2.0, 'alegre', .3)], nara=[(0, 'sorriso'), (1.4, 'alegre', .3)], nino=[(0, 'sorriso'), (1.9, 'alegre', .3)])[n]; at.append(D.Ator(B, c, ol, cr, seed=70 + k * 5))
    def letras(im, T, x, at):
        k = T.h / 1080
        for i, (n, a) in enumerate(zip([q[0] for q in ORDEM], at)): f = int(x * 60); pe = (a.ponto('leftFoot', f) + a.ponto('rightFoot', f)) / 2; q = T.projeta([[pe[0], 0, pe[2] + .12]])[0]; al = float(J(x, 2.3 + .12 * i, dur + 1, .3, .3)); im = D.texto(im, NOMES[n], q[0], T.h * .885 + (1 - al) * 14 * k, 38 * k, alfa=al)
        return im
    p = D.Plano(estudio(-1.6), at, cam, dur, nome='p8'); p.letreiro = letras; return p
PLANOS = dict(p1=p1, p2=p2, p3=p3, p4=p4, p5=p5, p6=p6, p7=p7, p8=p8)

if __name__ == '__main__':
    q = sys.argv[1]; al = sys.argv[2:] or list(PLANOS)
    if q == 'folha':
        for n in al:
            t0 = time.time(); p = PLANOS[n](); T = m.Tela(640, 360); T1 = time.time(); o = []; k = 12
            for i in range(k): t = (i + .5) / k * p.dur; im = p.quadro(T, t)[..., ::-1].copy(); cv2.putText(im, f'{n} {t:.2f}s', (8, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); o.append(im)
            cv2.imwrite(f'{SAI}/folha_{n}.jpg', cv2.vconcat([cv2.hconcat(o[i:i + 4]) for i in range(0, k, 4)]), [1, 88]); print(n, 'pronto', round(T1 - t0, 1), round(time.time() - T1, 1), flush=True)
    if q == 'laudo':
        for n in al:
            p = PLANOS[n](); [Cf.laudo(a.B, a.c, n, ator=a) for a in p.at]; Cf.quadro(p, nome=n)
    if q == 'filma':
        for n in al: D.filma(PLANOS[n](), f'{SAI}/{n}.mp4')
