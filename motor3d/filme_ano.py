"""O ano que teve 445 dias, no visual novo (3D com traco de anime). Mesmas vozes e mesmos tempos do roteiro; as imagens sao todas novas."""
import sys, os, json, math, time, functools
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palco as P, motor as m, direcao as D, camadas as Cm, graficos as G, captura as Cp, cenas_ano3d as S, elenco_ano as EA, costura as K, pintura as Pt, filme_teste as F1
from palco import Fala, ator, cam, lugar, gente, Plano, caminho, suav, FPS, NOITE, INTERNO, FESTA, NEVE, VELA, na_mao, no_peito
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); TRAB = os.environ.get('M3D_TRABALHO', '/home/claude/work'); AUD = TRAB + '/ano/audio'; F = Fala(f'{AUD}/voz.wav', f'{AUD}/tempos.json', REPO + '/narracoes/ano-445-dias', REPO + '/roteiros/ano-445-dias.json')   # voz.wav e tempos.json saem do motor/montar_audio_ano.py
SD = TRAB + '/ano3d'; PL = []  # (nome, T0, T1, funcao)
p = F.p; ROT = REPO + '/roteiros/ano-445-dias.json'; ABRE = (37.72, 42.22); TOTAL = 558.834
qd = lambda t: int(round(t * FPS))
def plano(T0, T1):
    def d(f): PL.append((f.__name__, qd(T0) / FPS, qd(T1) / FPS, f)); return f
    return d
class Q:
    """um plano: T0, T1 no video; t(b, palavra) da a hora dentro do plano; fala(quem) da as falas para a boca"""
    def __init__(s, T0, T1): s.a, s.z, s.dur = T0, T1, T1 - T0
    def t(s, b, w, n=1, fim=False): return p(b, w, n, fim) - s.a
    def fala(s, quem='narrador', blocos=None): return F.pedacos(quem, s.a, s.z, blocos)
SOR = dict(MTH_Sorriso=.8, BRW_Fun=.6); RI = dict(FELIZ=1.); SERIO = dict(BRW_Angry=.35, MTH_Sorriso=.1); SUSTO = dict(BRW_Surprised=1.1, EYE_Surprised=.7, MTH_O=.7); ESPANTO = dict(BRW_Surprised=.9, EYE_Surprised=.4, MTH_Sorriso=.4); DUVIDA = dict(BRW_Sorrow=.9, EYE_Surprised=.2, MTH_Sorriso=-.2); IRONIA = dict(BRW_Fun=.9, MTH_Sorriso=1., EYE_Close=.22); BRAVO = dict(BRW_Angry=1.1, MTH_Sorriso=-.4); TRISTE = dict(BRW_Sorrow=1.2, MTH_Sorriso=-.6); CONTENTE = dict(MTH_Sorriso=1., BRW_Fun=1.)
def eu(q, pos=(0, 0), vira=0., camera=None, jeito='animado', seed=1, expr=((0, SOR),), acoes=(), fala=True, **k):
    """o apresentador, com a voz do narrador na boca"""
    return ator('apresentador', pos, q.dur, vira, k.pop('faz', 'fala'), q.fala() if fala else (), jeito, olha=k.pop('olha', P.nas_cam(camera) if camera else None), expr=expr, seed=seed, acoes=acoes, **k)
R_ = lambda t, x=None, y=104, a=.25, b=4.2: Cm.Camadas([(sp := Cm.rotulo(t, 58), (90 + sp.shape[1] / 2) if x is None else x, y, a, b, 'desliza', {})])
PISCA = dict(EYE_Close_L=1., MTH_Sorriso=1., BRW_Fun=.8); MED = lambda **k: k
def quem(q, nome, pos, vira=0., faz='escuta', jeito='neutro', camera=None, seed=1, expr=((0, dict(MTH_Sorriso=.5, BRW_Fun=.4)),), acoes=(), voz=None, **k):
    """qualquer personagem; voz = de quem sao as falas"""
    return ator(nome, pos, q.dur, vira, faz, q.fala(voz) if voz else (), jeito, olha=k.pop('olha', P.nas_cam(camera) if camera else None), expr=expr, seed=seed, acoes=acoes, **k)
no = lambda t, *ps: (lambda x: next((np.asarray(v, float) for a, v in reversed(ps) if x >= a), np.asarray(ps[0][1], float)))  # olhar que muda de alvo no tempo
def olha_em(*ps):
    """[(tempo, alvo)] alvo = ponto ou funcao(t)"""
    def f(t):
        v = [b for a, b in ps if t >= a]; v = v[-1] if v else ps[0][1]; return np.asarray(v(t) if callable(v) else v, float)
    return f
def P_voa(sp, a, b, t0, t1, esc=.42):
    """uma folhinha que voa de um lugar para outro"""
    def fz(im, t):
        if not t0 <= t <= t1: return im
        u = suav((t - t0) / (t1 - t0)); k = im.shape[1] / 1920; im = np.ascontiguousarray(im); return Cm.cola(im, sp, (a[0] + (b[0] - a[0]) * u) * k, (a[1] + (b[1] - a[1]) * u - 190 * math.sin(math.pi * u)) * k, k * esc, -20 + 40 * u)
    return fz
def _sem_rosto(base, cam_):
    from filme2 import sem_rosto
    return sem_rosto(base, cam_)
ET = G.etiqueta; FO = G.folha; J = Cm.Junto; AM, VM, VD, AZ, RX = G.AM, G.VM, G.VD, G.AZ, G.RX
INT = P.interrog if hasattr(P, 'interrog') else None
def duvida(pl, a, t0, t1, dx=.30, dy=.34, esc=1.): sp = Cm.simbolo('?'); return J(Cm.Preso(sp, Cm.projeta(pl, 'head', (dx, dy, 0), a), t0, t1, 14, esc), Cm.Preso(sp, Cm.projeta(pl, 'head', (dx + .11, dy + .20, 0), a), t0 + .35, t1, -10, .6 * esc))
def suor(pl, a, t0, t1, dx=.215, dy=.17, esc=.8): return Cm.Preso(Cm.gota(), Cm.projeta(pl, 'head', (dx, dy, .06), a), t0, t1, -12, esc, 26.)
# ================================================================ ABERTURA
@plano(0, 3.33)
def acorda(q):
    c = P.cam_livre((0, (.95, .74, 3.05), (.05, .80, -.3), 27), (1.4, (.55, .92, 2.55), (.02, .92, .1), 26), (3.4, (.16, 1.04, 2.05), (0, .98, .25), 25))
    a = eu(q, (0, .25), 0, c, 'animado', 2, [(0, CONTENTE), (q.t(0, 'acordar'), ESPANTO), (q.t(0, 'governo'), IRONIA)], anda_=((-.55, -1.75), (0, .25), 1.25))
    b = quem(q, 'povo', (-1.75, -1.35), 40, 'fala', 'neutro', seed=5); d = quem(q, 'cidada', (-1.05, -1.60), -50, 'escuta', 'ela', seed=2); e = quem(q, 'romano', (1.75, -1.7), -20, 'escuta', seed=4)
    return Plano(lugar('roma'), [a, b, d, e], c, q.dur), None
@plano(3.33, 7.07)
def arauto(q):
    t4 = q.t(0, 'quatro'); td = q.t(0, 'dias'); c = P.cam_livre((0, (-.55, 1.18, 3.35), (.22, 1.10, -1.0), 28), (t4, (-.40, 1.12, 2.95), (.30, 1.12, -1.0), 27), (3.8, (-.28, 1.10, 2.70), (.34, 1.12, -1.0), 27))
    a = quem(q, 'romano', (-.42, -1.05), 6, 'fala', 'firme', c, 3, [(0, SERIO), (t4, dict(BRW_Angry=.6, MTH_Sorriso=.2)), (td + .3, IRONIA)], [P.le_papel(-.6, 9, y=-.075, z=.235)], borda='#2f5fa8', cab='#7a5a3a', robe='#dfe6f2', forma='heroi', idade=.1, olho=(1.18, 1.34)); no_peito(a, P.papel(.27, .32), (0, -.075, .275), -26); P.sobe(a, .42)
    s_ = td + .22; g = []
    for k, (n, x, z, v, cr) in enumerate((('povo', -1.32, .20, 158, {}), ('cidada', .42, .10, 200, {}), ('povo', 1.15, .38, 208, dict(cor='#4f7fae', barra='#24456e', cab='#2f2420', ponta='#5a4632')))): g.append(quem(q, n, (x, z), v, 'escuta', 'nervoso' if k != 1 else 'ela', None, 6 + k, [(0, SOR), (s_, SUSTO)], acoes=[P.cabeca(s_ + .05 * k, 9)] if k != 1 else [], pula=((s_ + .06 * k, .10),), olha=np.array([-.4, 1.4, -1.0]), copia=k, **cr))
    return Plano(lugar('roma'), [a] + g, c, q.dur, extras=P.caixa((-.42, -1.05), (1.0, .42, .85))), J(G.Tremor(td + .1), G.Clarao(td + .1, forca=.5), G.Contador(1400, 230, t4 - .05, td + .1 - t4, 355, 445, tam=310), G.Sobe('DIAS', 1400, 418, td + .05, tam=130, co='#ffffff'))
@plano(7.07, 12.02)
def quinze(q):
    t1 = q.t(0, 'nao'); c = P.cam_livre((0, (.62, 1.05, 2.45), (.02, .90, .2), 26), (t1, (.40, 1.08, 2.20), (0, .94, .2), 25.5), (q.dur, (.10, 1.10, 1.85), (0, .99, .2), 25)); tq = q.t(0, 'quinze')
    a = eu(q, (0, .2), 6, c, 'animado', 5, [(0, ESPANTO), (t1, dict(BRW_Angry=.4, MTH_Sorriso=.6)), (q.t(0, 'ganhar'), IRONIA), (q.t(0, 'por'), dict(FELIZ=.7))], [P.dedo(t1 - .12, q.t(0, 'vai', 2) + .2, 'right'), P.ombros(q.t(0, 'salario') - .1, q.dur - .15)])
    return Plano(lugar('roma'), [a], c, q.dur), J(G.BarraAno(tq - .05, ((1, '+1', tq + .22), (10, '+1', tq + .50), (10, '+1', tq + .74)), y=775, t1=t1 + .25), G.P(ET('SALÁRIO: O MESMO', VM, '#ffffff', 66), 1500, 250, q.t(0, 'salario'), giro=5, treme=5))
@plano(12.02, 15.25)
def aluguel(q):
    ta = q.t(1, 'e'); c = cam('busto', .05, .1, q.dur, push=.16, dx=.10); a = quem(q, 'povo', (0, .1), 0, 'fala', 'nervoso', c, 3, [(0, dict(BRW_Surprised=1.2, EYE_Surprised=.8, MTH_Sorriso=-.3)), (ta, dict(BRW_Sorrow=1.3, EYE_Surprised=.35, MTH_Sorriso=-.3))], [P.cabeca(0, ta), P.ombros(ta + .05, 9)], 'povo')
    b = quem(q, 'povo', (-1.05, -1.15), 24, 'escuta', 'nervoso', c, 8, [(0, SUSTO)], [P.cabeca(.1, 9)], cor='#4f7fae', barra='#24456e', cab='#2f2420', ponta='#5a4632'); d = quem(q, 'cidada', (1.05, -1.0), -20, 'escuta', 'ela', c, 4, [(0, SUSTO)])
    pl = Plano(lugar('roma'), [a, b, d], c, q.dur); return pl, J(Cm.Foco(.0, ta + .05, .47, .47, .30, .40), G.P(ET('ALUGUEL', VM, '#ffffff', 76), 1480, 300, q.t(1, 'aluguel') - .05, giro=6, treme=7), suor(pl, 0, ta, 9))
@plano(15.25, 18.28)
def verdade(q):
    c = P.cam_livre((0, (-1.6, 3.3, 6.4), (.1, 1.0, -2.2), 32), (1.6, (-.5, 1.55, 4.1), (.05, .98, -.6), 29), (q.dur, (.05, 1.12, 3.2), (.05, .92, -.2), 27)); a = eu(q, (0, 0), 0, c, 'firme', 4, [(0, CONTENTE), (q.t(2, 'verdade'), dict(BRW_Surprised=.6, MTH_Sorriso=.8))])
    b = quem(q, 'romano', (1.55, -1.5), -30, 'fala', 'neutro', seed=3); d = quem(q, 'povo', (2.15, -1.1), -60, 'escuta', seed=7); e = quem(q, 'cidada', (-1.75, -1.4), 30, 'escuta', 'ela', seed=5)
    return Plano(lugar('roma'), [a, b, d, e], c, q.dur), G.lugar('ROMA ANTIGA', .9)
@plano(18.28, 23.5)
def dez_dias(q):
    td = q.t(2, 'dez'); ts = q.t(2, 'ja'); c = P.cam_livre((0, (.52, .98, 3.0), (.45, 1.06, .15), 28), (q.dur, (.44, 1.02, 2.65), (.40, 1.05, .15), 27)); card = np.array([1.35, 1.35, 1.0])
    a = eu(q, (-.10, .15), 6, c, 'animado', 7, [(0, SOR), (ts, ESPANTO), (td, dict(BRW_Surprised=1., EYE_Surprised=.5, MTH_Sorriso=.6)), (q.t(2, 'uma', 2), IRONIA)], [P.aponta(ts, td + .8, 'left', card, .33)], olha=olha_em((0, P.nas_cam(c)), (ts, card), (td + .7, P.nas_cam(c))))
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.Voando([FO('OUTUBRO', str(d)) for d in range(5, 15)], td - .05, 1.2, 11), G.Vira(FO('OUTUBRO', '4', '1582'), FO('OUTUBRO', '15', '1582'), 1440, 420, ts - .15, td + .25, giro=4), G.P(ET('−10 DIAS', VM, '#ffffff', 74), 1440, 730, td + .62, giro=-4, treme=5))
@plano(23.5, 25.82)
def trinta_fev(q):
    t3 = q.t(2, 'trinta'); c = cam('medio', .12, 0, q.dur, push=.08); k3 = np.array([1.35, 1.3, .9])
    a = quem(q, 'sueco', (-.55, 0), 16, 'escuta', 'neutro', None, 2, [(0, CONTENTE), (t3 + .2, SUSTO)], olha=olha_em((0, (.2, 1.0, .1)), (t3, k3))); b = quem(q, 'sueca', (.02, .06), 4, 'escuta', 'ela', None, 5, [(0, CONTENTE), (t3 + .3, SUSTO)], olha=olha_em((0, (-.5, 1.02, .2)), (t3 + .1, k3)))
    return Plano(lugar('neve'), [a, b], c, q.dur, extras=P.nevando(), **NEVE), J(G.Clarao(t3, forca=.5), G.P(FO('FEVEREIRO', '30', '1712'), 1430, 440, t3 - .02, giro=5, esc=1.08))
@plano(25.82, 30.88)
def guerra_esp(q):
    t1 = q.t(2, 'primeiro'); tg = q.t(2, 'guerra'); c = P.cam_livre((0, (.10, 1.02, 3.35), (.05, 1.02, -.2), 28), (q.dur, (0, 1.06, 2.55), (0, 1.07, 0), 27))
    a = eu(q, (0, .35), 0, c, 'animado', 9, [(0, CONTENTE), (t1, SOR), (tg - .1, dict(BRW_Surprised=.9, MTH_Sorriso=.5, EYE_Surprised=.3)), (q.t(2, 'espanha'), IRONIA)]); b = quem(q, 'br1', (-1.10, -.55), 14, 'escuta', 'animado', c, 3, [(0, RI), (tg, SUSTO)], [P.festa(-.5, tg)], olha=olha_em((0, (-1, 3, 2)), (tg, (0, 1.05, .3)))); d = quem(q, 'br2', (1.10, -.50), -14, 'escuta', 'ela', c, 5, [(0, RI), (tg, SUSTO)], [P.festa(-.5, tg + .1, fase=1.)], olha=olha_em((0, (1, 3, 2)), (tg, (0, 1.05, .3))))
    return Plano(lugar('praia'), [a, b, d], c, q.dur, extras=P.fogos(3), **FESTA), J(G.P(FO('JANEIRO', '1', 'ANO-NOVO'), 1560, 330, t1 - .05, tg - .05, 5, .72), G.Tremor(tg), G.Sobe('UMA GUERRA?!', 960, 135, tg, tam=150, co='#ff5a4a', giro=-2))
@plano(30.88, 37.72)
def hoje(q):
    bora = q.t(3, 'bora'); c = P.cam_livre((0, (.10, .92, 3.10), (0, 1.10, .1), 29), (3.2, (.05, .98, 2.60), (0, 1.06, .1), 27), (bora - .2, (0, 1.06, 2.10), (0, 1.02, .15), 26), (bora + .15, (0, 1.08, 1.66), (0, .985, .15), 26))
    a = eu(q, (0, .15), 0, c, 'animado', 3, [(0, SOR), (q.t(3, 'descobrir'), ESPANTO), (q.t(3, 'usa'), CONTENTE), (bora - .1, dict(FELIZ=.6))], [P.aponta_cam(bora - .25, q.dur + 1)])
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(Cm.Foco(bora - .02, q.dur + .2, .5, .5), G.Clarao(bora, forca=.5))
# ================================================================ ROMA
@plano(42.22, 46.2)
def volta(q):
    tv = q.t(4, 'volta'); c = P.cam_livre((0, (0, 1.0, 3.3), (0, 1.02, .1), 28), (tv, (.05, 1.04, 2.6), (0, 1.0, .1), 26), (q.dur, (0, 1.08, 1.9), (0, 1.0, .1), 25))
    a = eu(q, (0, .1), 0, c, 'animado', 6, [(0, SOR), (tv - .1, CONTENTE), (q.t(4, 'dois'), dict(BRW_Fun=1., MTH_Sorriso=1., EYE_Surprised=.2))], [P.quadris(.1, tv - .1)])
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), G.Portal(q.t(4, 'mil') - .15, q.dur)
@plano(46.2, 48.42)
def centro(q):
    c = P.cam_livre((0, (-1.5, .66, 4.6), (.1, 1.15, -1.0), 33), (q.dur, (.15, .82, 3.9), (.1, 1.10, -.8), 32)); a = eu(q, (0, .1), 0, c, 'firme', 2, [(0, ESPANTO), (.7, CONTENTE)], pula=((.02, .20),), faz=[('rb:m_gestic_presentation_left_02', .9, 4.4)])
    b = quem(q, 'romano', (1.75, -1.0), -30, 'fala', 'firme', seed=5); d = quem(q, 'povo', (2.45, -.8), -70, 'escuta', seed=3); e = quem(q, 'cidada', (-1.7, -.9), 30, 'escuta', 'ela', seed=8); g = quem(q, 'povo', (-2.3, -.6), 60, 'fala', seed=9, cor='#7f9a4a', barra='#42561f', cab='#8a5a34', ponta='#c08a50')
    return Plano(lugar('roma'), [a, b, d, e, g], c, q.dur), J(G.Clarao(0., forca=1., dura=.4), G.lugar('ROMA, UNS 2.000 ANOS ATRÁS', .25))
@plano(48.42, 52.6)
def criativo(q):
    tc = q.t(4, 'criativo'); td = q.t(4, 'digamos'); c = cam('medio', .10, .1, q.dur, push=.20, dx=0); a = eu(q, (-.42, .15), 8, c, 'neutro', 8, [(0, SOR), (td - .1, dict(BRW_Surprised=.5, MTH_Sorriso=.3)), (tc - .05, PISCA), (tc + .75, IRONIA)], [P.queixo(td - .1, tc - .15), P.ombros(tc - .05, tc + .95)])
    b = quem(q, 'povo', (.62, -.25), -8, 'escuta', 'nervoso', None, 4, [(0, DUVIDA)], [P.coca(.5, 9, 'left')], olha=olha_em((0, (.5, .75, .4)), (2.2, (1.2, 1.7, 1.0)), (3.2, (-.4, 1.05, .3)))); pl = Plano(lugar('roma'), [a, b], c, q.dur); return pl, duvida(pl, 1, .6, 9)
@plano(52.6, 58.58)
def a355(q):
    t1 = q.t(5, 'trezentos'); t2 = q.t(5, 'ano', 2); td = q.t(5, 'dez'); c = cam('medio', -.42, .1, q.dur, push=.09); alvo = np.array([-1.3, 1.25, .9])
    a = eu(q, (.20, .1), -8, c, 'neutro', 11, [(0, SOR), (t1, ESPANTO), (td, dict(BRW_Fun=.9, MTH_Sorriso=.7))], [P.aponta(t1 - .2, t1 + 1.0, 'right', alvo, .32), P.aponta(t2 - .2, t2 + .9, 'right', alvo + [.5, 0, 0], .32)], olha=olha_em((0, P.nas_cam(c)), (t1, alvo), (t1 + .9, P.nas_cam(c)), (t2, alvo), (t2 + .7, P.nas_cam(c))))
    return Plano(lugar('roma'), [a], c, q.dur), J(G.P(FO('ANO ROMANO', '355', 'DIAS', RX), 330, 400, t1 - .05, giro=-4, esc=.92), G.P(ET('−10', VM, '#ffffff', 80), 330, 690, td - .05, giro=-4, treme=6), G.P(FO('ANO DO SOL', '365', 'DIAS', '#e08a1a'), 790, 400, t2 - .05, giro=4, esc=.92))
@plano(58.58, 64.98)
def mercedonio(q):
    te = q.t(5, 'mes'); tm = q.t(5, 'mercedonio'); c = P.cam_livre((0, (-.55, 1.02, 2.65), (.0, .82, .1), 27), (q.dur, (.25, 1.04, 2.15), (0, .86, .1), 26)); alvo = np.array([-1.1, .52, 1.0])
    a = eu(q, (0, .1), 0, c, 'neutro', 12, [(0, SOR), (te, CONTENTE), (tm, dict(BRW_Surprised=.9, MTH_Sorriso=.9))], [P.aperta(q.t(5, 'enfiavam') - .15, te + .45, tf=te)], olha=olha_em((0, P.nas_cam(c)), (te - .1, alvo), (te + .8, P.nas_cam(c)), (tm, alvo), (tm + .55, P.nas_cam(c))))
    return Plano(lugar('roma'), [a], c, q.dur), J(G.BarraAno(.25, ((1, '+1', te),), y=790), G.Clarao(te, forca=.35), G.P(ET('MERCEDÔNIO', '#e0303a', '#ffffff', 66), 470, 625, tm - .05, giro=-3, treme=5))
@plano(64.98, 71.1)
def pont_entra(q):
    tp = q.t(6, 'pontifice'); c = P.cam_livre((0, (.75, .58, 3.6), (0, .95, -1.6), 30), (3.6, (.42, .78, 2.9), (0, .92, -.4), 27), (q.dur, (.12, .98, 2.05), (0, .98, .1), 25)); a = quem(q, 'pontifice', (0, .1), 0, 'escuta', 'neutro', c, 4, [(0, SERIO), (tp, IRONIA)], anda_=((0, -2.9), (0, .1), 4.2), clipe_passo='m_walk_slow_01', peso=.7)
    b = quem(q, 'romano', (-1.25, -.75), 62, 'escuta', seed=3, olha=lambda t: (0, 1.0, min(.1, -2.9 + .72 * t))); d = quem(q, 'romano', (1.25, -.75), -62, 'escuta', seed=6, olha=lambda t: (0, 1.0, min(.1, -2.9 + .72 * t)), borda='#2f6b45', cab='#a89c8c', ponta='#cfc6b8', idade=.9, careca=True)
    return Plano(lugar('curia'), [a, b, d], c, q.dur, **INTERNO), J(G.lugar('PONTÍFICE MÁXIMO', tp - .05, 9), Cm.Foco(tp + .1, tp + .9, .5, .5, forca=.6))
@plano(71.1, 75.8)
def cochicho(q):
    tp = q.t(6, 'politico'); tn = q.t(7, 'ne'); c = cam('medio', .02, .35, q.dur, push=.13, dx=0); a = eu(q, (-.42, .55), 14, c, 'neutro', 6, [(0, IRONIA), (tp, dict(BRW_Fun=1., MTH_Sorriso=.9)), (tn - .08, PISCA), (tn + .45, CONTENTE)], [P.cochicha(.0, tn + .1, 'left')])
    b = quem(q, 'pontifice', (.72, -.95), -10, 'escuta', 'neutro', None, 5, [(0, dict(MTH_Sorriso=.6)), (tp + .1, dict(BRW_Angry=1., EYE_Close=.25, MTH_Sorriso=-.3))], [P.reza(-.5, 9, y=-.10, z=.19)], olha=olha_em((0, (.3, 1.05, 3.)), (tp + .05, (-.42, 1.05, .55)))); return Plano(lugar('curia'), [a, b], c, q.dur, **INTERNO), None
@plano(75.8, 78.85)
def aliado(q):
    tb = q.t(7, 'bota'); c = cam('medio', .10, 0, q.dur, push=.10); a = quem(q, 'pontifice', (-.48, 0), 22, 'escuta', 'neutro', None, 3, [(0, CONTENTE), (tb, dict(FELIZ=.8))], [P.dedo(tb - .15, tb + 1.0, 'right')], olha=olha_em((0, (.6, 1.05, .1)), (tb, (0, 1.1, 3)))); b = quem(q, 'romano', (.62, .05), -26, 'escuta', 'animado', None, 6, [(0, CONTENTE), (tb, RI)], [P.festa(tb, 9, .75)], olha=(-.45, 1.05, .1), borda='#1f9a5b', cab='#8a5a30', ponta='#b9803f', idade=.2, robe='#e4f2ea')
    return Plano(lugar('curia'), [a, b], c, q.dur, **INTERNO), J(G.P(ET('ALIADO', VD, '#ffffff', 60), 1510, 860, .15, giro=0), G.Carimbo('+1 MÊS', 960, 250, tb + .1, tam=150, giro=-6, co='#1f9a5b'), G.Tremor(tb + .22, amp=8))
@plano(78.85, 81.85)
def inimigo(q):
    tc = q.t(7, 'corta'); c = cam('medio', .10, 0, q.dur, push=.12); a = quem(q, 'pontifice', (-.48, 0), 22, 'escuta', 'neutro', None, 8, [(0, dict(BRW_Angry=.6, MTH_Sorriso=.2)), (tc, IRONIA)], [P.tesoura(tc - .15, 9, 'left')], olha=olha_em((0, (.6, 1.05, .1)), (tc + .2, (0, 1.1, 3)))); b = quem(q, 'romano', (.62, .05), -26, 'escuta', 'nervoso', None, 9, [(0, DUVIDA), (tc + .1, SUSTO)], [P.cabeca(tc + .15, 9)], olha=(-.45, 1.05, .1), borda='#c0262f', cab='#3a2f2a', ponta='#5a4a40', idade=.35, robe='#f2e0de')
    return Plano(lugar('curia'), [a, b], c, q.dur, **INTERNO), J(G.P(ET('INIMIGO', VM, '#ffffff', 60), 1510, 860, .15), G.P(ET('MÊS EXTRA', '#ffffff', AZ, 84), 960, 240, .7, giro=-3), G.Risco(660, 285, 1260, 195, tc + .05, w=24), G.Tremor(tc + .1, amp=8))
@plano(81.85, 83.95)
def embora(q):
    X = lambda t: .30 + .62 * t; c = lambda t: (np.array([X(t) * .8 + .1, 1.02, 2.75]), np.array([X(t) * .8 + .05, .86, 0]), 27.); b = quem(q, 'romano', (3.2, .15), 90, 'escuta', 'triste', None, 9, [(0, TRISTE)], anda_=((.30, .12), (.30 + .62 * 4, .12), 4.), clipe_passo='m_walk_slow_01', olha=lambda t: (X(t) + 2.6, .35, .7), borda='#c0262f', cab='#3a2f2a', ponta='#5a4a40', idade=.35, robe='#f2e0de'); a = quem(q, 'pontifice', (-.45, -.10), 42, 'escuta', 'neutro', None, 4, [(0, RI)], [P.acena(-.4, 9)], olha=lambda t: (X(t), 1.0, .1))
    pl = Plano(lugar('curia'), [b, a], c, q.dur, **INTERNO); return pl, suor(pl, 0, .1, 9, .16, .30)
@plano(83.95, 87.55)
def pont_fala(q):
    tn = q.t(8, 'nao'); c = cam('busto', .02, .1, q.dur, push=.22, dx=0); a = quem(q, 'pontifice', (0, .1), 0, 'fala', 'calmo', c, 6, [(0, IRONIA), (tn - .1, dict(BRW_Angry=.5, MTH_Sorriso=.7, EYE_Close=.15)), (q.t(8, 'extra') + .35, dict(MTH_Sorriso=1.1, BRW_Fun=1., EYE_Close=.35))], [P.dedo(tn - .20, q.dur - .4, bate=[tn + .02, q.t(8, 'teremos') + .1, q.t(8, 'extra') + .05])], 'pontifice')
    return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), Cm.Foco(tn, tn + 1.2, .5, .5, forca=.55)
@plano(87.55, 93.5)
def que_dia(q):
    tn = q.t(9, 'nem'); td = q.t(9, 'dia'); c = cam('medio', .05, 0, q.dur, push=.12); a = quem(q, 'povo', (-.45, .05), 18, [('rb:m_idle_look_around_01', .5, 9.)], 'neutro', None, 3, [(0, DUVIDA), (tn, dict(BRW_Sorrow=1., EYE_Surprised=.3))], [P.coca(1.0, tn - .1)], olha=olha_em((0, (1.5, 1.5, 2.)), (2.2, (.55, 1.05, .1)), (td + .3, P.nas_cam(c)))); b = quem(q, 'povo', (.58, -.05), -22, 'escuta', 'nervoso', None, 6, [(0, SOR), (tn - .2, DUVIDA)], [P.ombros(tn, 9)], olha=olha_em((0, (-.45, 1.05, .1)), (td + .5, P.nas_cam(c))), cor='#7f9a4a', barra='#42561f', cab='#8a5a34', ponta='#c08a50', copia=1)
    pl = Plano(lugar('campo', maduro=True), [a, b], c, q.dur); return pl, J(duvida(pl, 0, 1.2, 9, -.265, .22, .8), duvida(pl, 1, tn, 9, .185, .27, .8), G.P(FO('QUE DIA', '?', 'É HOJE?'), 960, 330, td - .05, giro=4, esc=.78))
@plano(93.5, 97.4)
def cesar_entra(q):
    tj = q.t(10, 'julio'); c = P.cam_livre((0, (.6, .52, 3.6), (0, .95, -1.6), 31), (tj - .1, (.28, .62, 2.75), (0, .98, -.2), 28), (tj + .12, (.10, .72, 2.05), (0, .90, .1), 27), (q.dur, (.02, .78, 1.88), (0, .90, .1), 27)); a = quem(q, 'cesar', (0, .1), 0, 'escuta', 'neutro', c, 4, [(0, dict(BRW_Angry=.35, MTH_Sorriso=.5)), (tj, dict(BRW_Angry=.5, MTH_Sorriso=.9))], [P.quadris(tj - .25, 9)], anda_=((0, -2.6), (0, .1), 2.55), clipe_passo='m_walk_neutral_01', vento=lambda t: (.010 * math.sin(t * 3) + .006, 0, -.004))
    b = quem(q, 'povo', (-1.35, -.9), 50, 'escuta', 'animado', None, 3, [(0, RI)], [P.festa(0, 9)], olha=lambda t: (0, 1, min(.1, -2.6 + t))); d = quem(q, 'cidada', (1.35, -.8), -50, 'escuta', 'ela', None, 5, [(0, RI)], [P.festa(.2, 9, fase=1)], olha=lambda t: (0, 1, min(.1, -2.6 + t))); e = quem(q, 'povo', (1.75, -1.5), -40, 'escuta', 'animado', None, 6, [(0, RI)], [P.festa(.1, 9, fase=2)], cor='#4f7fae', barra='#24456e', cab='#2f2420', ponta='#5a4632', copia=1)
    return Plano(lugar('roma'), [a, b, d, e], c, q.dur), J(Cm.Foco(tj, 9, .5, .47, forca=.8), G.Clarao(tj, forca=.7), G.Sobe('JÚLIO CÉSAR', 960, 830, tj + .02, tam=165, giro=-2))
@plano(97.4, 102.35)
def dono(q):
    td = q.t(10, 'dono'); c = cam('medio', -.08, .1, q.dur, push=.20); a = quem(q, 'cesar', (0, .1), -4, [('rb:m_gestic_talk_self_assured_02', 7.6, 14.)], 'firme', c, 5, [(0, dict(MTH_Sorriso=.7, BRW_Fun=.4)), (td - .1, dict(FELIZ=.55, BRW_Fun=1.))], [P.aponta_se(q.t(10, 'ou') - .1, 9)], peso=.8)
    return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.P(FO('CALENDÁRIO', '12', 'MESES', '#b3192f'), 1500, 400, .9, giro=5, esc=.86), G.P(ET('DONO DO CALENDÁRIO', AM, AZ, 62), 960, 850, td - .05, giro=-2, treme=4))
@plano(102.35, 107.75)
def galia(q):
    tg = q.t(11, 'galia'); t2 = q.t(11, 'depois'); v = 1.05; x0 = -3.4; X = lambda t: x0 + v * t; c = lambda t: (np.array([X(t) + 1.02 - .09 * t, 1.04, 2.62]), np.array([X(t) + .06, 1.105, 0.]), 26.)   # da cintura para cima: a perna da passada nao aparece furando a saia
    ex = dict(clipe_passo='m_walk_neutral_01', olha=lambda t: (X(t) + 4., 1.0, .4)); a = quem(q, 'cesar', (9, 0), 90, 'escuta', 'neutro', None, 3, [(0, dict(BRW_Angry=.55, MTH_Sorriso=.2))], anda_=((x0 + .55, .15), (x0 + .55 + v * 9, .15), 9.), arrasto=.18, **ex); g = [quem(q, 'povo', (9, z), 90, 'escuta', 'neutro', None, 4 + k, [(0, SERIO)], anda_=((x0 - .10 - .47 * k, z), (x0 - .10 - .47 * k + v * 9, z), 9.), copia=k, cor='#b3202f', barra='#7a1420', cab=cb, ponta=pt, **ex) for k, (z, cb, pt) in enumerate(((-.28, '#4a3020', '#7a5030'), (.18, '#2f2420', '#5a4632'), (-.25, '#8a5a34', '#c08a50')))]
    return Plano(lugar('aldeia'), [a] + g, c, q.dur, sombra=lambda t: ((X(t), .8, 0), 3.4)), J(G.lugar('GÁLIA', tg - .1, t2 - .05), G.lugar('GUERRA CIVIL', q.t(11, 'guerra') - .1, 9))
@plano(107.75, 112.05)
def sem_ele(q):
    tn = q.t(11, 'ninguem'); c = P.cam_livre((0, (.25, 1.15, -1.2), (0, 1.0, -3.9), 32), (1.5, (.15, 1.12, .6), (0, .98, -2.6), 30), (q.dur, (0, 1.10, 2.9), (0, .92, -.3), 27)); a = quem(q, 'romano', (-.62, 0), 28, 'escuta', 'neutro', None, 2, [(0, DUVIDA)], [P.ombros(tn - .05, 9)], olha=olha_em((0, (0, 1.0, -3.)), (1.4, (.6, 1.05, .1)), (tn + 1.2, P.nas_cam(c)))); b = quem(q, 'romano', (.62, 0), -28, 'escuta', 'nervoso', None, 7, [(0, DUVIDA)], [P.ombros(tn + .3, 9)], olha=olha_em((0, (0, 1.0, -3.)), (1.6, (-.6, 1.05, .1)), (tn + 1.4, P.nas_cam(c))), borda='#2f6b45', cab='#a89c8c', ponta='#cfc6b8', idade=.9, careca=True)
    pl = Plano(lugar('curia'), [a, b], c, q.dur, **INTERNO); return pl, J(duvida(pl, 0, tn, 9, -.34, .32, .8), duvida(pl, 1, tn + .3, 9, .26, .32, .8))
@plano(112.05, 116.8)
def voltou(q):
    tt = q.t(12, 'tres'); c = cam('medio', .02, .1, q.dur, push=.12); a = quem(q, 'cesar', (0, .1), 0, 'escuta', 'neutro', None, 6, [(0, CONTENTE), (tt - .4, ESPANTO), (tt + .5, dict(BRW_Angry=.8, MTH_Sorriso=-.3))], [P.quadris(-.5, tt - .3), P.queixo(tt - .1, 9)], olha=olha_em((0, P.nas_cam(c)), (tt - .9, (-1.4, 1.35, 1.2)), (tt, (1.4, 1.35, 1.2)), (tt + 1.1, (-1.4, 1.35, 1.2)), (tt + 1.9, P.nas_cam(c))))
    pl = Plano(lugar('roma'), [a], c, q.dur); return pl, J(G.P(FO('CALENDÁRIO', 'JAN', 'NO PAPEL', '#b3192f'), 400, 420, q.t(12, 'calendario') - .05, giro=-5, esc=.94), G.P(FO('NATUREZA', 'OUT', 'DE VERDADE', VD), 1520, 420, q.t(12, 'estava') - .02, giro=5, esc=.94), G.P(ET('3 MESES FORA DO LUGAR', VM, '#ffffff', 60), 960, 850, tt - .05, giro=-2, treme=5))
@plano(116.8, 121.63)
def colheita(q):
    ta = q.t(12, 'antes'); tb = q.t(12, 'bagunca'); c = cam('medio', .02, 0, q.dur, push=.12); atras = np.array([0, .75, -4.]); a = quem(q, 'povo', (-.52, 0), 10, 'escuta', 'animado', None, 4, [(0, RI), (ta, SUSTO), (tb, dict(BRW_Sorrow=1.2, MTH_Sorriso=-.4))], [P.festa(-.5, ta), P.vira_corpo((ta + .05, ta + .75, -118), (tb - .45, tb + .15, 118)), P.ombros(tb, 9)], olha=olha_em((0, P.nas_cam(c)), (ta, (-1.6, 1.0, -2.)), (tb - .3, P.nas_cam(c)))); b = quem(q, 'cidada', (.52, .02), -10, 'escuta', 'ela', None, 7, [(0, RI), (ta + .1, SUSTO), (tb, DUVIDA)], [P.festa(-.5, ta + .1, fase=1.3), P.vira_corpo((ta + .15, ta + .85, 118), (tb - .35, tb + .25, -118))], olha=olha_em((0, P.nas_cam(c)), (ta + .1, (1.6, 1.0, -2.)), (tb - .2, P.nas_cam(c))))
    pl = Plano(lugar('campo', maduro=False), [a, b], c, q.dur); return pl, J(G.P(ET('FESTA DA COLHEITA', AM, AZ, 70), 960, 170, .15, giro=-2), G.P(ET('TRIGO AINDA VERDE!', VD, '#ffffff', 60), 960, 850, ta + .55, giro=2, treme=5), suor(pl, 0, tb, 9), suor(pl, 1, tb + .15, 9))
# ================================================================ O ANO DE 445 DIAS
INIM = dict(borda='#c0262f', cab='#3a2f2a', ponta='#5a4a40', idade=.35, robe='#f2e0de'); ALIA = dict(borda='#1f9a5b', cab='#8a5a30', ponta='#b9803f', idade=.2, robe='#e4f2ea'); VELHO = dict(borda='#2f6b45', cab='#a89c8c', ponta='#cfc6b8', idade=.9, careca=True); AZUL = dict(cor='#4f7fae', barra='#24456e', cab='#2f2420', ponta='#5a4632'); VERDE = dict(cor='#7f9a4a', barra='#42561f', cab='#8a5a34', ponta='#c08a50'); CONSUL = dict(borda='#7a2f8f', cor='#fbf6ff', robe='#8a3fa8', cab='#3f2a22', ponta='#6b4a34', idade=.1, forma='heroi', olho=(1.20, 1.38), iris='#3f8f6a')
@plano(121.63, 127.7)
def alexandria(q):
    ta = q.t(13, 'alexandria'); ts = q.t(13, 'sosigenes'); c = P.cam_livre((0, (-1.5, 1.25, 2.6), (-1.75, 1.85, -8.), 30), (1.7, (-1.0, 1.2, 2.7), (-1.0, 1.45, -5.), 29), (3.4, (.10, 1.08, 2.75), (.02, .98, 0), 27), (q.dur, (.22, 1.10, 2.2), (.14, 1.0, 0), 26))
    a = quem(q, 'sosigenes', (.38, .05), -10, 'escuta', 'neutro', None, 4, [(0, SERIO), (ts, dict(MTH_Sorriso=.6, BRW_Fun=.6))], [P.aponta(.2, ts - .5, 'left', (3.2, 3.2, -6), .32)], olha=olha_em((0, (3., 3.4, -4.)), (ts - .5, P.nas_cam(c)))); b = quem(q, 'cesar', (-.62, -.05), 14, 'escuta', 'neutro', None, 6, [(0, ESPANTO)], [P.queixo(1.2, 9)], olha=olha_em((0, (3., 3.4, -4.)), (ts - .3, (.4, 1.0, .1))))
    return Plano(lugar('alexandria'), [a, b], c, q.dur, **NOITE), J(G.lugar('ALEXANDRIA, EGITO', ta - .1, 9), G.P(ET('SOSÍGENES, O ASTRÔNOMO', AM, AZ, 58), 1240, 860, ts - .02, giro=-2, treme=4))
@plano(127.7, 130.35)
def diagnostico(q):
    c = cam('busto', .0, 0, q.dur, push=.16, dx=0); a = quem(q, 'sosigenes', (.36, .05), -34, 'escuta', 'neutro', None, 8, [(0, dict(BRW_Angry=.7, MTH_Sorriso=-.4))], [P.reza(-.5, 9, y=-.11, z=.20), P.cabeca_gira(1.0, 2.2, 'nao', 9, 1.3)], olha=(-.45, 1.0, .1)); b = quem(q, 'cesar', (-.36, .0), 34, 'escuta', 'nervoso', None, 3, [(0, DUVIDA), (1.2, dict(BRW_Sorrow=1.2, EYE_Surprised=.4, MTH_Sorriso=-.5))], olha=(.42, 1.02, .1))
    pl = Plano(lugar('alexandria'), [a, b], c, q.dur, **NOITE); return pl, suor(pl, 1, 1.1, 9, -.20, .20)
@plano(130.35, 135.05)
def sosi_fala(q):
    tn = q.t(14, 'nao'); t3 = q.t(14, 'tres'); c = P.cam_livre((0, (.12, 1.06, 2.05), (.02, .98, 0), 25), (t3 - .1, (.05, 1.07, 1.80), (0, .98, 0), 25), (t3 + .15, (0, 1.06, 1.52), (0, .965, 0), 25), (q.dur, (0, 1.06, 1.46), (0, .965, 0), 25)); a = quem(q, 'sosigenes', (0, 0), 2, 'fala', 'firme', c, 5, [(0, SERIO), (tn, dict(BRW_Angry=.8)), (t3 - .1, dict(BRW_Surprised=.8, EYE_Surprised=.35))], [P.dedo(.02, q.t(14, 'vamos') - .15, bate=[.18, tn + .05]), P.dedo(t3 - .28, 9, qual='tres', bate=[t3 + .02])], 'sosigenes')
    return Plano(lugar('alexandria'), [a], c, q.dur, **NOITE), J(Cm.Foco(t3, 9, .5, .47, .34, .44), G.Clarao(t3, forca=.35), G.Tremor(t3, amp=9))
@plano(135.05, 138.6)
def quarenta_seis(q):
    te = q.t(15, 'quarenta'); c = P.cam_livre((0, (.75, .72, 3.9), (.0, 1.15, -1.0), 29), (q.dur, (.25, .82, 3.0), (.0, 1.22, -1.0), 27)); a = quem(q, 'cesar', (0, -1.05), 0, 'fala', 'firme', c, 4, [(0, dict(BRW_Angry=.4, MTH_Sorriso=.6)), (te, CONTENTE)], [P.festa(te - .1, 9, .80)]); P.sobe(a, .42); g = [quem(q, 'povo', (-1.25, .1), 158, 'escuta', 'nervoso', None, 4, [(0, DUVIDA)], [P.coca(.5, 9)], olha=(0, 1.45, -1.)), quem(q, 'cidada', (1.10, .0), 205, 'escuta', 'ela', None, 6, [(0, DUVIDA)], olha=(0, 1.45, -1.)), quem(q, 'povo', (1.62, .35), 212, 'escuta', 'nervoso', None, 7, [(0, DUVIDA)], olha=(0, 1.45, -1.), copia=1, **AZUL)]
    return Plano(lugar('roma'), [a] + g, c, q.dur, extras=P.caixa((0, -1.05), (1.0, .42, .85))), G.lugar('ANO 46 a.C.', te - .1, 9)
def _barra(q, tempos, y=790, **k): return G.BarraAno(-1, tuple(tempos), y=y, **k)
@plano(138.6, 142.05)
def vinte_tres(q):
    tm = q.t(15, 'mercedonio'); t2 = q.t(15, 'vinte'); c = P.cam_livre((0, (.35, 1.03, 2.55), (.05, .84, .1), 27), (q.dur, (-.20, 1.05, 2.15), (0, .87, .1), 26)); alvo = np.array([-1.1, .52, 1.0]); a = eu(q, (0, .1), 0, c, 'neutro', 14, [(0, SOR), (tm, CONTENTE), (t2, ESPANTO)], [P.aponta(tm - .15, t2 + .7, 'right', alvo + [.1, .15, 0], .32)], olha=olha_em((0, P.nas_cam(c)), (tm - .1, alvo), (t2 + .5, P.nas_cam(c))))
    return Plano(lugar('roma'), [a], c, q.dur), J(_barra(q, [(1, '+23', tm - .05)]), G.Clarao(tm - .05, forca=.3), G.P(ET('MERCEDÔNIO: 23 DIAS', '#e0303a', '#ffffff', 60), 560, 625, t2 - .1, giro=-3, treme=5))
@plano(142.05, 147.3)
def inventados(q):
    ti = q.t(15, 'inventados'); t33 = q.t(15, 'trinta'); t34 = q.t(15, 'trinta', 2); c = cam('medio', .04, 0, q.dur, push=.13, dx=0); a = quem(q, 'cesar', (-.40, .05), 14, 'escuta', 'neutro', None, 5, [(0, dict(BRW_Surprised=.4, MTH_Sorriso=.2)), (t33 - .15, dict(BRW_Fun=1., MTH_Sorriso=1.)), (t34 - .1, RI)], [P.queixo(-.4, t33 - .35), P.conta([t33, t34], 9)], olha=olha_em((0, (-1.6, 2.2, 2.)), (t33 - .25, P.nas_cam(c)))); b = quem(q, 'sosigenes', (.66, -.05), -22, 'escuta', 'nervoso', None, 7, [(0, SERIO), (t33 + .2, dict(BRW_Surprised=1., EYE_Surprised=.5)), (t34 + .2, dict(BRW_Sorrow=1.2, EYE_Close=.3))], olha=olha_em((0, (-.4, 1.05, .1)), (t34 + .5, P.nas_cam(c))))
    pl = Plano(lugar('curia'), [a, b], c, q.dur, **INTERNO); return pl, J(G.P(FO('INVENTADO', '33', 'DIAS', VM), 760, 250, t33 - .04, giro=-7, esc=.60), G.P(FO('INVENTADO', '34', 'DIAS', RX), 1060, 250, t34 - .04, giro=6, esc=.60), suor(pl, 1, t34 + .25, 9, .14, .26))
@plano(147.3, 150.05)
def enfiados(q):
    tn = q.t(15, 'novembro'); td = q.t(15, 'dezembro'); c = P.cam_livre((0, (-.25, 1.03, 2.45), (0, .84, .1), 27), (q.dur, (.15, 1.05, 2.15), (0, .87, .1), 26)); alvo = np.array([1.2, .52, 1.0]); a = eu(q, (0, .1), 0, c, 'neutro', 15, [(0, CONTENTE), (tn, dict(BRW_Fun=1., MTH_Sorriso=1.)), (td, ESPANTO)], [P.aperta(.02, tn + .45, tf=tn - .15)], olha=olha_em((0, P.nas_cam(c)), (tn - .1, alvo), (td + .25, P.nas_cam(c))))
    return Plano(lugar('roma'), [a], c, q.dur), J(_barra(q, [(1, '+23', -1), (10, '+33', tn - .05), (10, '+34', td - .15)]), G.Clarao(tn - .05, td - .15, forca=.25))
@plano(150.05, 156.1)
def total(q):
    t4 = q.t(16, 'quatro'); td = q.t(16, 'dias'); tm = q.t(16, 'mais'); c = P.cam_livre((0, (.30, 1.0, 2.9), (0, 1.12, 0), 28), (td, (.10, 1.02, 2.65), (0, 1.12, 0), 28), (td + .15, (.05, 1.04, 2.38), (0, 1.12, 0), 28), (q.dur, (0, 1.05, 2.28), (0, 1.12, 0), 28)); a = eu(q, (0, 0), 0, c, 'animado', 16, [(0, ESPANTO), (td - .1, dict(BRW_Surprised=1.1, EYE_Surprised=.5, MTH_Sorriso=.6)), (tm, CONTENTE)], [P.cabeca(td - .15, tm - .35)], pula=((td, .07),))
    return Plano(lugar('vazio', cor_ceu='#ffc93a', baixo='#ff9a2e'), [a], c, q.dur, extras=P.raios('#ffe48a'), **P.LUZ_IMP), J(G.Tremor(td, amp=18), G.Clarao(td, forca=.7), G.Contador(960, 145, t4 - .05, td - t4 + .05, 355, 445, tam=250, co='#ffffff'), G.P(ET('O ANO MAIS LONGO DA HISTÓRIA', AZ, '#ffffff', 60, borda='#ffffff'), 960, 330, tm - .05, giro=-2, treme=4))
@plano(156.1, 160.3)
def ultimo(q):
    tu = q.t(16, 'ultimo'); c = cam('medio', .0, .1, q.dur, push=.18, dx=0); a = quem(q, 'cesar', (0, .1), 0, [('rb:m_gestic_talk_self_assured_02', 3.2, 9.)], 'firme', c, 7, [(0, SOR), (tu, dict(BRW_Fun=1., MTH_Sorriso=1.))], [P.le_papel(-.5, 9, y=-.095, z=.235)]); no_peito(a, P.papel(.29, .33), (0, -.095, .275), -20)
    return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.P(ET('“O ÚLTIMO ANO DA CONFUSÃO”', AM, AZ, 66), 960, 850, tu - .05, giro=-2, treme=4))
@plano(160.3, 163.1)
def promete(q):
    tp = q.t(17, 'promete'); c = cam('busto', .10, .05, q.dur, push=.20, dx=0); a = quem(q, 'povo', (-.05, .05), 6, 'fala', 'calmo', c, 9, [(0, dict(BRW_Angry=.5, BRW_Surprised=.4, EYE_Close=.2, MTH_Sorriso=-.2)), (tp, dict(BRW_Surprised=1., MTH_Sorriso=.2))], [P.cruza(-.5, tp - .10), P.aponta_cam(tp - .05, 9)], 'povo'); b = quem(q, 'cidada', (.88, -.75), -12, 'escuta', 'ela', None, 5, [(0, DUVIDA)], olha=(-.05, 1.0, .1)); d = quem(q, 'povo', (-1.02, -.80), 14, 'escuta', 'bravo', None, 6, [(0, dict(BRW_Angry=.6, MTH_Sorriso=-.3))], [P.cruza(-.5, 9)], olha=(0, 1.0, 3.), copia=1, **AZUL)
    return Plano(lugar('roma'), [a, b, d], c, q.dur), None
@plano(163.1, 170.95)
def cesar_decreta(q):
    t3 = q.t(18, 'trezentos'); tc = q.t(18, 'cada'); tu = q.t(18, 'um'); c = P.cam_livre((0, (.45, .82, 2.75), (.02, 1.0, 0), 27), (tc, (.10, .92, 2.35), (0, 1.0, 0), 27), (q.dur, (-.15, .98, 2.05), (0, 1.01, 0), 26)); a = quem(q, 'cesar', (0, 0), 0, 'fala', 'firme', c, 8, [(0, dict(BRW_Angry=.35, MTH_Sorriso=.5)), (t3, dict(BRW_Angry=.2, MTH_Sorriso=.7)), (tc, CONTENTE)], [P.dedo(tu - .2, 9, bate=[tu + .02])], 'cesar', peso=.8)
    return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.P(FO('O ANO', '365', 'DIAS', '#b3192f'), 400, 420, t3 - .05, giro=-5, esc=.95), G.P(FO('CADA 4 ANOS', '+1', 'DIA', VD), 1520, 420, tc - .05, giro=5, esc=.95))
@plano(170.95, 175.05)
def bissexto_a(q):
    tb = q.t(19, 'bissexto'); c = P.cam_livre((0, (.15, .96, 3.05), (0, 1.10, .1), 28), (q.dur, (0, 1.0, 2.35), (0, 1.09, .1), 27)); a = eu(q, (0, .15), 0, c, 'animado', 17, [(0, SOR), (tb, CONTENTE), (q.t(19, 'sabe'), dict(BRW_Surprised=.6, MTH_Sorriso=.7))]); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.Sobe('ANO\nBISSEXTO', 400, 600, tb, tam=118, giro=-4), G.Clarao(tb, forca=.35))
@plano(175.05, 182.25)
def bissexto_b(q):
    t2 = q.t(19, 'vinte'); tn = q.t(19, 'nao'); tr = q.t(19, 'repetiam'); ts = q.t(19, 'sexto'); c = P.cam_livre((0, (-.52, .99, 2.75), (-.45, 1.04, .15), 27), (q.dur, (-.46, 1.02, 2.45), (-.42, 1.04, .15), 27)); alvo = np.array([-1.3, 1.3, 1.0]); a = eu(q, (.25, .15), -6, c, 'neutro', 18, [(0, SOR), (tr, ESPANTO), (ts, CONTENTE)], [P.dedo(tn - .1, tn + .75), P.aponta(tr - .1, tr + 1.2, 'right', alvo, .32)], olha=olha_em((0, P.nas_cam(c)), (t2, alvo), (t2 + .6, P.nas_cam(c)), (tr, alvo), (tr + 1.2, P.nas_cam(c))))
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.P(FO('FEVEREIRO', '29'), 560, 420, t2 - .5, tr - .05, -3, .98), G.Risco(410, 590, 710, 290, t2 + .30, tr - .05, w=26), G.P(FO('FEVEREIRO', '24', '6º ANTES DE MARÇO', '#b3192f'), 350, 420, tr - .02, 99, -5, .92), G.P(FO('FEVEREIRO', '24', 'DE NOVO!', VD), 790, 420, tr + .48, 99, 5, .92, 5))
@plano(182.25, 185.85)
def bissexto_c(q):
    td = q.t(19, 'duas'); c = P.cam_livre((0, (-.18, 1.06, 2.15), (-.26, 1.03, .15), 27), (td - .05, (-.20, 1.08, 1.90), (-.24, 1.03, .15), 27), (td + .12, (-.22, 1.10, 1.66), (-.20, 1.03, .15), 27), (q.dur, (-.22, 1.10, 1.60), (-.20, 1.03, .15), 27)); a = eu(q, (.08, .15), 0, c, 'neutro', 19, [(0, SOR), (td - .1, dict(BRW_Surprised=.7, MTH_Sorriso=1.))], [P.dedo(td - .25, 9, 'right', qual='dois', bate=[td + .02])]); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.Sobe('BIS SEXTO', 400, 380, .10, tam=112, giro=-4), G.P(ET('O SEXTO, 2 VEZES', AZ, '#ffffff', 52, borda='#ffffff'), 400, 530, td - .05, giro=-4, treme=4))
LIRA = [(0, 6), (.9, 3.9), (3.0, 3.4), (4.4, -2.0), (2.4, -1.6)]
@plano(185.85, 192.0)
def constelacao(q):
    tc = q.t(20, 'constelacao'); ta = q.t(20, 'aparecer'); c = P.cam_livre((0, (.25, .92, 3.2), (.05, .98, 0), 28), (tc - .2, (.20, .92, 3.1), (.05, 1.02, 0), 28), (ta, (.12, .74, 3.3), (-.2, 1.9, -2.0), 31), (q.dur, (.10, .78, 3.2), (-.15, 1.75, -2.0), 31)); ceu_ = np.array([-1.6, 4.2, -9.])
    a = quem(q, 'povo', (-.72, .05), 14, 'escuta', 'animado', None, 4, [(0, SOR), (tc - .1, dict(MTH_Joy=.4, MTH_Sorriso=.8, BRW_Fun=.8))], [P.aponta(tc - .25, 9, 'right', ceu_, .33), P.vira_corpo((tc - .3, tc + .4, -118))], olha=olha_em((0, (.5, 1., .3)), (tc - .3, ceu_)), maxy=70); b = quem(q, 'cidada', (-.05, -.35), 0, 'escuta', 'ela', None, 6, [(0, SOR), (tc + .3, ESPANTO)], [P.vira_corpo((tc, tc + .8, -150))], olha=olha_em((0, (-.7, 1., .3)), (tc, ceu_)), maxy=70); d = quem(q, 'cicero', (.88, .10), -20, 'escuta', 'bravo', None, 3, [(0, dict(BRW_Angry=.6, MTH_Sorriso=-.4)), (ta, dict(BRW_Angry=.4, EYE_Close=.3, MTH_Sorriso=.1))], [P.cruza(-.5, 9)], olha=olha_em((0, (-.5, 1., .3)), (ta - .2, ceu_), (q.dur - .6, (-.4, 1.0, 1.4))))
    return Plano(lugar('alexandria', tema='roma'), [a, b, d], c, q.dur, extras=P.ceu_ligado(LIRA, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 1)], tc - .05, .20, az=-12, el=17.5, esc=1.35), **NOITE), G.lugar('ROMA, À NOITE', .3, tc - .1)
@plano(192.0, 194.55)
def cicero_olha(q):
    tc = q.t(20, 'cicero'); c = cam('busto', .0, 0, q.dur, push=.18, dx=0); a = quem(q, 'cicero', (0, 0), -8, 'escuta', 'bravo', None, 5, [(0, dict(BRW_Angry=.4, EYE_Close=.25)), (tc + .3, IRONIA)], [P.cruza(-.5, 9)], olha=olha_em((0, (-1.4, 3.0, 1.0)), (tc - .1, P.nas_cam(c)))); return Plano(lugar('alexandria', tema='roma'), [a], c, q.dur, **NOITE), J(G.lugar('CÍCERO, O ORADOR', tc - .05, 9))
@plano(194.55, 197.1)
def cicero_fala(q):
    td = q.t(21, 'decreto'); c = P.cam_livre((0, (.05, 1.06, 1.85), (0, .98, 0), 25), (td - .1, (.03, 1.06, 1.70), (0, .98, 0), 25), (td + .1, (0, 1.06, 1.42), (0, .975, 0), 25), (q.dur, (0, 1.06, 1.36), (0, .975, 0), 25)); a = quem(q, 'cicero', (0, 0), 0, 'fala', 'calmo', c, 6, [(0, dict(BRW_Fun=.6, EYE_Close=.35, MTH_Sorriso=.5)), (td - .08, dict(BRW_Surprised=.9, EYE_Close=.15, MTH_Sorriso=.9)), (td + .75, dict(BRW_Fun=1., EYE_Close=.4, MTH_Sorriso=1.2))], [P.ombros(td - .12, 9)], 'cicero'); return Plano(lugar('alexandria', tema='roma'), [a], c, q.dur, **NOITE), J(G.Clarao(td, forca=.3), Cm.Foco(td, td + .9, .5, .48, .34, .44, forca=.7))
@plano(197.1, 202.55)
def novo_cal(q):
    t1 = q.t(22, 'primeiro'); tq = q.t(22, 'quarenta'); c = P.cam_livre((0, (-.7, .80, 3.9), (.1, 1.18, -1.0), 29), (q.dur, (-.2, .88, 3.2), (.1, 1.20, -1.0), 28)); a = quem(q, 'cesar', (0, -1.05), 0, 'escuta', 'animado', c, 9, [(0, CONTENTE), (t1, RI)], [P.festa(t1 - .1, 9, .85)]); P.sobe(a, .42)
    g = [quem(q, n, (x, z), v, 'escuta', 'animado' if n == 'povo' else 'ela', None, 5 + k, [(0, SOR), (t1, RI)], [P.festa(t1 + .1 * k, 9, .8, fase=k)], olha=(0, 1.45, -1.), pula=((t1 + .15 + .1 * k, .09), (t1 + .85 + .1 * k, .09)), copia=k % 2, **cr) for k, (n, x, z, v, cr) in enumerate((('povo', -1.25, -.05, 150, {}), ('cidada', -1.75, .25, 150, {}), ('povo', 1.15, .02, 205, AZUL), ('povo', 1.65, .35, 212, VERDE)))]
    base = F1.confete(5, n=150, area=(-3.5, 3.5, -2.5, .9)); cai = P.caixa((0, -1.05), (1.0, .42, .85)); voa = _sem_rosto(base, c); return Plano(lugar('roma'), [a] + g, c, q.dur, extras=lambda t, at: cai(t, at) + voa(t, at)), J(G.P(FO('JANEIRO', '1', '45 a.C.', '#b3192f'), 1500, 330, t1 - .05, giro=5, esc=.86), G.P(ET('CALENDÁRIO NOVO!', AM, AZ, 62), 960, 860, tq - .05, giro=-2, treme=4))
@plano(202.55, 205.25)
def pouco(q):
    tp = q.t(22, 'pouco'); c = P.cam_livre((0, (.35, 1.0, 2.6), (.05, .98, -.4), 27), (q.dur, (.10, 1.04, 2.15), (0, 1.0, -.4), 27)); a = quem(q, 'cesar', (0, -.45), 0, 'escuta', 'neutro', c, 11, [(0, CONTENTE), (tp + .2, dict(BRW_Fun=.6, MTH_Sorriso=.8))], [P.acena(.0, 9)]); return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), G.Escurece(q.dur - .40, q.dur - .02)
@plano(205.25, 207.95)
def assassinado(q):
    c = P.cam_livre((0, (.30, 1.15, -1.2), (0, .78, -3.75), 27), (q.dur, (.18, 1.10, -1.55), (0, .76, -3.75), 27)); cr = P.coroa((0, .665, -3.80)); return Plano(lugar('curia'), [], c, q.dur, extras=lambda t, at: [cr], luz=dict(dire=(-.55, .75, .60), cor=(1.02, .80, .62), ceu=(.56, .54, .78), chao=(.40, .34, .44)), tinta=(1., .97, .98), vin=.34), J(G.Escurece(0., .40, 0., 1.), G.lugar('IDOS DE MARÇO, 44 a.C.', .55, 9))
@plano(207.95, 215.75)
def julho(q):
    tq = q.t(23, 'quintilis'); tj = q.t(23, 'julius'); tl = q.t(23, 'julho'); c = P.cam_livre((0, (.55, .74, 3.7), (.20, 1.28, -1.0), 29), (tq, (.35, .86, 3.15), (.10, 1.22, -.8), 28), (q.dur, (.10, .92, 2.75), (.05, 1.18, -.7), 28)); e = P.estatua('cesar'); a = ator(e, (.42, -1.35), q.dur, -8, congela=('m_gestic_talk_self_assured_02', 7.8), acoes=[P.quadris(-1, 99)], expr=[(0, dict(MTH_Sorriso=.6, BRW_Angry=.2))]); P.sobe(a, .62); b = eu(q, (-.48, -.05), 10, c, 'firme', 21, [(0, SOR), (q.t(23, 'homenagem'), CONTENTE), (tj, ESPANTO), (tl, CONTENTE)], [P.aponta(q.t(23, 'homenagem') - .1, q.t(23, 'eterna') + .5, 'left', (.42, 1.7, -1.3), .33)], olha=olha_em((0, P.nas_cam(c)), (q.t(23, 'homenagem'), (.42, 1.75, -1.3)), (q.t(23, 'mes'), P.nas_cam(c))))
    return Plano(lugar('roma'), [b, a], c, q.dur, extras=P.caixa((.42, -1.35), (.92, .62, .80), '#f3eee2', '#cdb98f')), J(G.Folhas([(0, FO('MÊS', 'QUINTÍLIS', '', '#b3192f')), (tj - .05, FO('MÊS', 'JULIUS', '', '#b3192f')), (tl - .05, FO('MÊS', 'JULHO', '', '#e08a1a'))], 1590, 400, tq - .05, giro=4), G.Clarao(tl, forca=.3))
@plano(215.75, 221.6)
def agosto(q):
    ta = q.t(23, 'augusto'); ts = q.t(23, 'sextilis'); tg = q.t(23, 'agosto'); c = P.cam_livre((0, (-.55, .76, 3.2), (.05, 1.0, 0), 28), (ta, (-.30, .84, 2.7), (.08, 1.0, 0), 27), (q.dur, (.05, .98, 2.25), (.14, 1.0, 0), 26)); a = quem(q, 'augusto', (-.12, 0), 6, 'escuta', 'neutro', c, 8, [(0, SOR), (ta, CONTENTE), (tg, dict(FELIZ=.7))], [P.quadris(-.5, tg - .15), P.aponta_se(tg - .1, 9)], vento=lambda t: (.006 + .006 * math.sin(t * 3), 0, -.003)); return Plano(lugar('roma'), [a], c, q.dur), J(G.lugar('IMPERADOR AUGUSTO', ta - .05, 9), G.Folhas([(0, FO('MÊS', 'SEXTÍLIS', '', '#2f5fa8')), (tg - .05, FO('MÊS', 'AGOSTO', '', '#e08a1a'))], 1500, 430, ts - .05, giro=4), G.Clarao(tg, forca=.3))
@plano(221.6, 229.15)
def mito(q):
    tr = q.t(24, 'roubou'); tp = q.t(24, 'pro'); tc = q.t(24, 'cesar'); tm = q.t(24, 'mito'); c = P.cam_livre((0, (.15, 1.04, 2.75), (.05, .98, 0), 27), (tr, (.10, 1.05, 2.55), (.02, 1.0, 0), 27), (q.dur, (.02, 1.06, 2.35), (0, 1.0, 0), 27)); a = quem(q, 'augusto', (0, .05), 0, 'escuta', 'nervoso', None, 4, [(0, dict(BRW_Fun=.7, MTH_Sorriso=.9, EYE_Close=.15)), (tr, dict(BRW_Angry=.5, MTH_Sorriso=1.2, EYE_Close=.2)), (tc, dict(BRW_Surprised=.8, MTH_Sorriso=.8))], [P.reza(tm, tr - .2, y=-.06, z=.20), P.aperta(tr - .15, tp + .6, .16, .06, tr + .1), P.inclina(tr - .5, tp + .5, 12)], olha=olha_em((0, (-1.5, 1.0, 2.0)), (1.0, (1.5, 1.0, 2.0)), (tr - .8, (-1.4, 1.1, 1.6)), (tp, (1.4, 1.1, 1.6)), (tc, P.nas_cam(c))))
    return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.Folhas([(0, FO('FEVEREIRO', '29', 'DIAS', '#2f5fa8')), (tr + .05, FO('FEVEREIRO', '28', 'DIAS', '#2f5fa8'))], 400, 420, q.t(24, 'augusto') - .05, giro=-5), G.Folhas([(0, FO('AGOSTO', '30', 'DIAS', '#e08a1a')), (tp + .05, FO('AGOSTO', '31', 'DIAS', '#e08a1a'))], 1520, 420, q.t(24, 'augusto') + .15, giro=5), P_voa(FO('1 DIA', '+1'), (560, 420), (1380, 420), tr + .10, tp + .08))
@plano(229.15, 232.12)
def lenda(q):
    tl = q.t(24, 'lenda'); ti = q.t(24, 'idade'); c = P.cam_livre((0, (0, 1.06, 2.35), (0, 1.02, 0), 27), (q.dur, (0, 1.08, 1.95), (0, 1.03, 0), 26)); a = eu(q, (0, 0), 0, c, 'firme', 23, [(0, dict(BRW_Angry=.5, MTH_Sorriso=.5)), (ti, IRONIA)], [P.dedo(tl - .12, tl + .95, bate=[tl + .05, tl + .4]), P.cabeca_gira(tl, tl + .9, 'nao', 13, 1.8)]); return Plano(lugar('vazio', cor_ceu='#e8443c', baixo='#a81f3f'), [a], c, q.dur, extras=P.raios('#ff7a5a'), **P.LUZ_IMP), J(G.Carimbo('LENDA!', 1420, 330, tl + .02, tam=170, giro=-10), G.Tremor(tl + .15, amp=14), G.P(ET('INVENTADA NA IDADE MÉDIA', AZ, '#ffffff', 58, borda='#ffffff'), 960, 860, ti - .3, giro=2))
# ================================================================ POR QUE JANEIRO
@plano(232.12, 238.1)
def por_que_jan(q):
    tj = q.t(25, 'janeiro'); tn = q.t(25, 'nem'); c = P.cam_livre((0, (-.10, .97, 3.0), (-.10, 1.09, .1), 28), (q.t(25, 'mas'), (.16, .98, 2.9), (.24, 1.08, .1), 28), (q.dur, (.26, 1.0, 2.5), (.28, 1.06, .1), 27)); alvo = np.array([1.2, 1.3, 1.0]); a = eu(q, (-.08, .15), 4, c, 'animado', 24, [(0, SOR), (q.t(25, 'por'), dict(BRW_Surprised=.6, MTH_Sorriso=.6)), (tn, IRONIA)], [P.quadris(-.5, q.t(25, 'mas')), P.dedo(tn - .1, tn + .8, 'right')], olha=olha_em((0, P.nas_cam(c)), (tj - .1, alvo), (tj + .7, P.nas_cam(c))))
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.P(FO('JANEIRO', '1', 'COMEÇO DO ANO?'), 1500, 430, tj - .05, giro=5, treme=3), G.Risco(1360, 620, 1640, 260, tn + .05, w=26), G.Tremor(tn + .1, amp=6))
@plano(238.1, 240.65)
def marco(q):
    tm = q.t(25, 'marco'); c = P.cam_livre((0, (.30, 1.02, 2.45), (.28, 1.05, .1), 27), (q.dur, (.26, 1.04, 2.05), (.26, 1.04, .1), 27)); alvo = np.array([1.2, 1.3, 1.0]); a = eu(q, (-.08, .15), 4, c, 'neutro', 25, [(0, SOR), (tm - .1, ESPANTO)], [P.aponta(tm - .45, 9, 'left', alvo, .33)], olha=olha_em((0, P.nas_cam(c)), (tm - .4, alvo), (tm + .5, P.nas_cam(c)))); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.Folhas([(0, FO('JANEIRO', '1', 'COMEÇO DO ANO?', riscado=True)), (tm - .1, FO('MARÇO', '1', 'COMEÇO DO ANO!', VD))], 1500, 430, -1, giro=5), G.Clarao(tm, forca=.3))
@plano(240.65, 247.4)
def sete(q):
    ts = [q.t(26, 'sete'), q.t(26, 'oito'), q.t(26, 'nove'), q.t(26, 'dez', 2)]; tn = [q.t(26, 'setembro'), q.t(26, 'outubro'), q.t(26, 'novembro'), q.t(26, 'dezembro')]; c = P.cam_livre((0, (-.55, .99, 3.0), (-.42, 1.04, .1), 28), (q.dur, (-.44, 1.02, 2.72), (-.34, 1.04, .1), 28)); alvo = np.array([-1.2, 1.25, 1.0]); a = eu(q, (.36, .15), -8, c, 'animado', 26, [(0, SOR), (ts[0], ESPANTO), (ts[3], CONTENTE)], [P.aponta(tn[0] - .1, tn[0] + 1.1, 'right', alvo, .33)], olha=olha_em((0, P.nas_cam(c)), (tn[0], alvo), (tn[0] + 1.0, P.nas_cam(c)), (tn[2], alvo), (tn[2] + .7, P.nas_cam(c)))); cs = ('#c9508a', '#9a5fd0', '#6a6fd9', '#4a7fd9'); xy = ((330, 250), (760, 250), (330, 640), (760, 640)); L_ = []
    for k, n in enumerate(('SETEMBRO', 'OUTUBRO', 'NOVEMBRO', 'DEZEMBRO')): L_.append(G.Folhas([(0, FO(n, '?', '', cs[k])), (ts[k] - .12, FO(n, str(7 + k), '', cs[k]))], *xy[k], tn[k] - .05, esc=.80, giro=(-3, 3, 2, -3)[k]))
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(*L_)
@plano(247.4, 251.85)
def setimo(q):
    tt = [q.t(26, 'setimo'), q.t(26, 'oitavo'), q.t(26, 'nono'), q.t(26, 'decimo')]; ms = ('MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ', 'JAN', 'FEV'); u = 1620 / 12; c = P.cam_livre((0, (.12, 1.02, 2.45), (.02, .88, .1), 27), (q.dur, (-.05, 1.04, 2.15), (0, .90, .1), 27)); alvo = np.array([.65, .82, 1.6]); a = eu(q, (0, .15), 0, c, 'neutro', 27, [(0, SOR), (tt[3], CONTENTE)], [P.aponta(tt[0] - .2, tt[3] + .4, 'left', alvo, .32)], olha=olha_em((0, P.nas_cam(c)), (tt[0] - .1, alvo), (tt[1] - .1, P.nas_cam(c)), (tt[2] - .1, alvo), (tt[3], P.nas_cam(c))))
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.BarraAno(.02, (), y=790, meses=ms), *[G.P(ET(f'{7 + k}º', AM, AZ, 58), 150 + u * (6.5 + k), 650, tt[k] - .05, treme=5) for k in range(4)], G.P(ET('1º', '#ffffff', AZ, 50), 150 + u * .5, 655, .25))
@plano(251.85, 254.95)
def mudou(q):
    tg = q.t(27, 'guerra'); c = P.cam_livre((0, (.25, 1.02, 2.7), (.04, .98, 0), 27), (tg, (.10, 1.04, 2.35), (.02, 1.0, 0), 27), (tg + .15, (.05, 1.05, 2.0), (0, 1.01, 0), 27), (q.dur, (.04, 1.06, 1.9), (0, 1.01, 0), 27)); a = eu(q, (0, 0), 0, c, 'animado', 28, [(0, dict(BRW_Surprised=.6, MTH_Sorriso=.6)), (tg - .1, dict(BRW_Angry=.6, EYE_Surprised=.25, MTH_Sorriso=.3))]); return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.Tremor(tg, amp=10), Cm.Foco(tg, 9, .5, .48, forca=.7))
@plano(254.95, 260.6)
def rebeliao(q):
    te = q.t(27, 'estourou'); tl = q.t(27, 'espanha'); c = P.cam_livre((0, (-1.0, .80, 4.0), (0, .95, -.3), 29), (te, (-.55, .84, 3.5), (0, .96, -.2), 28), (q.dur, (.15, .90, 2.8), (0, .98, -.1), 28)); g = []
    for k, (n, x, z, v, cr) in enumerate((('povo', -.95, .05, 14, dict(cor='#a8703f', barra='#5a3520', cab='#3a2820', ponta='#6b4a34')), ('povo', -.05, .15, 0, dict(cor='#8f4a38', barra='#4a241c', cab='#5a3822', ponta='#8a5a30', pele='morena')), ('povo', .90, .02, -14, dict(cor='#5f7a4a', barra='#36482a', cab='#2a201c', ponta='#4a3830')), ('cidada', -1.65, -.65, 24, dict(cor='#8a6a4a', xale='#d9c39a', borda='#5a3f2a')), ('povo', 1.55, -.70, -22, dict(cor='#6b5a7a', barra='#3f3450', cab='#6a4630', ponta='#9a6a40')))): g.append(quem(q, n, (x, z), v, 'escuta', 'bravo' if n == 'povo' else 'ela', c, 5 + 2 * k, P.grito(te + .08 * k, q.dur, k, dict(BRW_Angry=1., EYE_Surprised=.1)) if True else (), [P.punhos(te - .15 + .07 * k, 9, 2.0, k * 1.1, ('left', 'right') if k % 2 else ('right',))], copia=k + 2, **cr)); g[-1].morf['BRW_Angry'][:] = 1.
    return Plano(lugar('aldeia', tema='hispania'), g, c, q.dur), J(G.lugar('HISPÂNIA, 153 a.C.', .15, 9), G.Tremor(te, amp=12), Cm.Foco(te, te + 1.6, .5, .5, forca=.6), G.P(ET('HOJE: ESPANHA', AM, AZ, 58), 960, 860, tl - .1, giro=-2, treme=4))
@plano(260.6, 264.15)
def consul(q):
    tr = q.t(28, 'rapidinho'); X = lambda t: -2.4 + 1.75 * t; c = lambda t: (np.array([X(t) * .92 + .5, .84, 3.6]), np.array([X(t) * .92 + .15, .84, 0]), 27.5); a = quem(q, 'romano', (9, 0), 90, 'escuta', 'nervoso', None, 6, [(0, dict(BRW_Sorrow=.8, MTH_O=.45, EYE_Surprised=.3)), (tr, dict(BRW_Angry=.4, MTH_A=.6, EYE_Surprised=.4))], anda_=((-2.4, .1), (-2.4 + 1.75 * 6, .1), 6.), clipe_passo='m_run_neutral', arrasto=.12, olha=lambda t: (X(t) + 4, 1.0, .5), **CONSUL)
    return Plano(lugar('roma'), [a], c, q.dur, sombra=lambda t: ((X(t), .8, 0), 3.4)), J(Cm.Velocidade(tr - .1, 9), G.lugar('O NOVO CÔNSUL', q.t(28, 'consul') - .1, 9))
@plano(264.15, 266.95)
def so_marco(q):
    tm = q.t(28, 'marco'); c = cam('medio', .30, 0, q.dur, push=.10); alvo = np.array([1.3, 1.3, .9]); a = quem(q, 'romano', (-.12, 0), 14, [('rb:m_idle_waiting_01', 1.0, 6.)], 'bravo', None, 7, [(0, dict(BRW_Angry=.5, MTH_Sorriso=-.4)), (tm, dict(BRW_Sorrow=1.2, EYE_Close=.2, MTH_Sorriso=-.6))], [P.cruza(-.5, 9)], olha=olha_em((0, alvo), (tm + .1, P.nas_cam(c))), **CONSUL); return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.P(FO('MARÇO', '15', 'POSSE', '#7a2f8f'), 1430, 420, .25, giro=5), G.P(ET('FALTA MUITO!', VM, '#ffffff', 60), 1430, 740, tm + .02, giro=-4, treme=6))
@plano(266.95, 270.8)
def antecipa(q):
    tp = q.t(28, 'primeiro'); c = cam('medio', .28, 0, q.dur, push=.12); alvo = np.array([1.3, 1.3, .9]); a = quem(q, 'romano', (-.12, 0), 12, 'escuta', 'animado', None, 8, [(0, DUVIDA), (tp, RI)], [P.festa(tp + .05, 9, .8)], olha=olha_em((0, alvo), (tp + .35, P.nas_cam(c))), pula=((tp + .12, .10), (tp + .75, .10)), **CONSUL); return Plano(lugar('curia'), [a], c, q.dur, **INTERNO), J(G.Folhas([(0, FO('MARÇO', '15', 'POSSE', '#7a2f8f')), (tp - .05, FO('JANEIRO', '1', 'POSSE', VD))], 1430, 430, -1, giro=5), G.Clarao(tp, forca=.4))
@plano(270.8, 275.3)
def junto(q):
    tj = q.t(29, 'junto'); tr = q.t(29, 'reveillon'); c = P.cam_livre((0, (-.45, .92, 3.2), (.10, 1.06, 0), 29), (q.dur, (.05, 1.0, 2.45), (.12, 1.04, 0), 28)); a = eu(q, (-.10, .1), 2, c, 'animado', 29, [(0, SOR), (tj, CONTENTE), (tr, dict(BRW_Surprised=.6, MTH_Sorriso=1.))]); return Plano(lugar('praia'), [a], c, q.dur, extras=P.fogos(7, 1.2), **FESTA), J(G.P(FO('JANEIRO', '1', 'ANO-NOVO', VD), 1480, 420, tj - .3, giro=5, esc=.95))
@plano(275.3, 280.25)
def burocracia(q):
    tb = q.t(29, 'burocracia'); td = q.t(29, 'dois'); c = P.cam_livre((0, (.25, .96, 3.4), (0, .98, 0), 28), (q.dur, (0, 1.0, 2.75), (0, 1.0, 0), 27)); b = quem(q, 'romano', (0, .15), 0, 'escuta', 'neutro', c, 4, [(0, dict(MTH_Sorriso=.4, BRW_Angry=.3)), (tb, CONTENTE)], [P.le_papel(-.5, 9, y=-.10, z=.235)], **CONSUL); no_peito(b, P.papel(.25, .30), (0, -.10, .275), -22); a = quem(q, 'br1', (-.98, -.15), 24, 'escuta', 'nervoso', None, 6, [(0, SOR), (tb - .2, dict(BRW_Surprised=1., EYE_Surprised=.4, MTH_Sorriso=.3))], olha=(0, .95, .3)); d = quem(q, 'br2', (.98, -.10), -24, 'escuta', 'ela', None, 5, [(0, SOR), (tb, dict(BRW_Surprised=1., EYE_Surprised=.4, MTH_Sorriso=.3))], olha=(0, .95, .3))
    return Plano(lugar('praia'), [b, a, d], c, q.dur, extras=P.fogos(11, 1.2), **FESTA), J(G.Carimbo('BUROCRACIA DE GUERRA', 960, 205, tb + .05, tam=92, giro=-3), G.Tremor(tb + .18, amp=9), G.P(ET('+ DE 2.000 ANOS ATRÁS', AM, AZ, 60), 960, 860, td - .1, giro=2, treme=4))
def _jano(q, z=-1.0, y=.62, x=0.):
    a = ator(P.estatua('sosigenes', copia=21), (x - .125, z), q.dur, -60, congela=('m_gestic_listen_neutral_02', 6.0), expr=[(0, dict(BRW_Angry=.2))]); b = ator(P.estatua('augusto', copia=22), (x + .125, z + .01), q.dur, 60, congela=('m_gestic_listen_neutral_02', 6.0), expr=[(0, dict(MTH_Sorriso=.4))]); return [P.sobe(a, y), P.sobe(b, y)]
@plano(280.25, 285.45)
def jano(q):
    tj = q.t(30, 'jano'); c = P.cam_livre((0, (.45, .92, 3.4), (.05, 1.12, -.4), 29), (tj, (.30, .98, 3.0), (.05, 1.18, -.5), 29), (q.dur, (.15, 1.05, 2.7), (.08, 1.20, -.5), 28)); al = np.array([.45, 1.62, -.9]); a = eu(q, (-.72, .15), 12, c, 'neutro', 30, [(0, SOR), (tj, ESPANTO)], [P.aponta(q.t(30, 'vem') - .2, tj + .8, 'left', al, .33)], olha=olha_em((0, P.nas_cam(c)), (q.t(30, 'vem') - .1, al), (tj + .8, P.nas_cam(c)))); return Plano(lugar('curia'), [a] + _jano(q, x=.45), c, q.dur, extras=P.caixa((.45, -1.0), (.86, .62, .74), '#f3eee2', '#cdb98f'), **INTERNO), J(G.P(ET('JANO, O DEUS DOS COMEÇOS', AM, AZ, 56), 1230, 812, tj - .02, giro=-2, treme=4))
@plano(285.45, 290.88)
def jano2(q):
    t1 = q.t(30, 'uma'); t2 = q.t(30, 'outra'); c = P.cam_livre((0, (.0, 1.50, 1.30), (0, 1.56, -1.0), 27), (t1 - .1, (0, 1.52, 1.15), (0, 1.57, -1.0), 27), (t1 + .35, (-.22, 1.53, .95), (-.10, 1.58, -1.0), 27), (t2 - .15, (-.20, 1.53, .90), (-.10, 1.58, -1.0), 27), (t2 + .35, (.24, 1.53, .90), (.10, 1.58, -1.0), 27), (q.dur, (.22, 1.53, .82), (.10, 1.58, -1.0), 27)); return Plano(lugar('curia'), _jano(q), c, q.dur, extras=P.caixa((0, -1.0), (.86, .62, .74), '#f3eee2', '#cdb98f'), sombra=((0, 1.4, -1.0), 2.2), **INTERNO), J(G.P(ET('DUAS CARAS', AM, AZ, 60), 960, 130, q.t(30, 'duas') - .05, t1 - .05, giro=-2), G.P(ET('← ANO QUE PASSOU', AZ, '#ffffff', 56, borda='#ffffff'), 400, 830, t1 - .02, giro=-2, treme=4), G.P(ET('ANO QUE VEM →', VD, '#ffffff', 56, borda='#ffffff'), 1530, 830, t2 - .02, giro=2, treme=4))
# ================================================================ 1582
AST1 = dict(); AST2 = dict(cab='#8a8078', ponta='#c9c0b4', barba_='#a89e92', cor='#5a2f3a', careca=True, iris='#5a6a8a')
@plano(290.88, 295.65)
def quase(q):
    tp = q.t(31, 'pronto'); tq = q.t(31, 'quase'); c = P.cam_livre((0, (.12, .97, 3.0), (0, 1.09, .1), 28), (tq - .1, (.05, 1.0, 2.5), (0, 1.07, .1), 27), (tq + .12, (0, 1.05, 1.9), (0, 1.04, .1), 27), (q.dur, (0, 1.06, 1.8), (0, 1.04, .1), 27)); a = eu(q, (0, .15), 0, c, 'neutro', 31, [(0, CONTENTE), (tp, dict(FELIZ=.6)), (tq - .08, dict(BRW_Sorrow=1., EYE_Close=.3, MTH_E=.2, MTH_Sorriso=.5))], [P.cruza(-.5, tq - .25), P.dedo(tq - .15, 9, 'right', 'pinca')]); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.P(G.marca(True, 200), 1480, 430, q.t(31, 'consertado'), tq - .05, giro=6), G.P(ET('QUASE...', VM, '#ffffff', 80), 1480, 430, tq - .02, giro=5, treme=6))
def _espaco(ang0=.6, vel=.55, cx=1.05, cy=1.30, cz=-3.2, rs=.82, rx=2.0, rz=1.3, rt=.30):
    """o Sol e a Terra dando a volta"""
    def fz(t, at):
        s_, h_ = P.sol(rs); a = ang0 + vel * t; e = np.array([cx + math.cos(a) * rx, cy + math.sin(a) * rx * .30, cz + math.sin(a) * rz]); return [P.orbita((cx, cy, cz), rx, rz, .30 * rx / rx), P.move_lote(h_, np.eye(3), (cx, cy, cz - .05)), P.move_lote(s_, P.giro_y(t * .3), (cx, cy, cz)), P.move_lote(P.terra(rt), P.giro_z(-.35) @ P.giro_y(t * 2.2), e)]
    return fz
LUZ_ESP = dict(luz=dict(dire=(.62, .48, .85), cor=(1.18, 1.05, .88), ceu=(.90, .90, 1.10), chao=(.66, .64, .92)), tinta=(1., .99, 1.03), vin=.16)
@plano(295.65, 302.3)
def onze_min(q):
    tn = q.t(31, 'nao'); tq = q.t(31, 'quarto', fim=True); to = q.t(31, 'onze'); c = P.cam_livre((0, (.35, 1.05, 3.9), (.45, 1.25, 0), 30), (q.dur, (.15, 1.10, 3.1), (.35, 1.24, 0), 30)); a = eu(q, (-.55, 0), 10, c, 'neutro', 32, [(0, ESPANTO), (tn, dict(BRW_Angry=.3, MTH_Sorriso=.6)), (to, CONTENTE)], [P.dedo(tn - .1, tn + .7)], pes=False); P.flutua(a, .05, .33, .22)
    return Plano(lugar('espaco'), [a], c, q.dur, extras=_espaco(), sombra=((-.5, 1., 0), 3.0), **LUZ_ESP), J(G.P(ET('365 DIAS E 1/4', '#ffffff', AZ, 74), 1310, 200, q.t(31, 'trezentos') - .05, giro=-2), G.Risco(1000, 225, 1620, 175, tq + .02, w=20), G.Sobe('−11 MINUTOS', 1330, 830, to - .03, tam=120, co='#ff6a5a', giro=-3))
@plano(302.3, 309.35)
def cento28(q):
    tc = q.t(32, 'cento'); ta = q.t(32, 'anos'); td = q.t(32, 'dia'); c = P.cam_livre((0, (-.25, 1.05, 3.3), (.35, 1.20, 0), 30), (q.dur, (.10, 1.08, 2.95), (.42, 1.18, 0), 30)); a = eu(q, (-.40, 0), 8, c, 'animado', 33, [(0, IRONIA), (q.t(32, 'mas'), SOR), (td - .1, dict(BRW_Surprised=1., EYE_Surprised=.4, MTH_Sorriso=.7))], [P.ombros(q.t(32, 'parece') - .1, q.t(32, 'mas') - .05)], pes=False); P.flutua(a, .05, .33, .20, fase=2.)
    return Plano(lugar('espaco'), [a], c, q.dur, extras=_espaco(2.4, 1.6, 1.25, 1.45), sombra=((-.4, 1., 0), 3.0), **LUZ_ESP), J(G.P(ET('+11 MIN POR ANO', '#ffffff', AZ, 58), 1380, 170, q.t(32, 'onze') + .05, giro=-2), G.Progresso(430, 1500, 800, tc - .3, tc - .05, td - .15, 128, 'ANO ', '= 1 DIA INTEIRO', cheio=td - .10), G.Tremor(td - .05, amp=9))
@plano(309.35, 314.35)
def atrasado(q):
    td = q.t(33, 'dez'); c = cam('medio', -.10, 0, q.dur, push=.12, dx=0); a = quem(q, 'astronomo', (-.62, 0), 22, [('rb:m_documents_check', 1.4, 9.)], 'neutro', None, 4, [(0, SERIO), (td, SUSTO)], [P.cabeca(td + .05, 9)], olha=olha_em((0, (.2, .9, .6)), (td, P.nas_cam(c)))); b = quem(q, 'astronomo', (.42, -.05), -16, 'escuta', 'nervoso', None, 7, [(0, DUVIDA), (td + .1, SUSTO)], [P.queixo(.2, td)], olha=olha_em((0, (-.6, 1.0, .1)), (td + .1, P.nas_cam(c))), copia=1, **AST2); return Plano(lugar('curia', tema='vaticano'), [a, b], c, q.dur, **INTERNO), J(G.lugar('VATICANO, 1582', .2, td - .1), G.P(ET('10 DIAS ATRASADO!', VM, '#ffffff', 72), 960, 150, td - .02, giro=4, treme=6), G.Tremor(td, amp=8))
@plano(314.35, 321.75)
def equinocio(q):
    t21 = q.t(33, 'vinte'); t11 = q.t(33, 'onze'); tp = q.t(33, 'pascoa'); c = cam('medio', .30, 0, q.dur, push=.08); alvo = np.array([1.4, 1.3, .9]); a = eu(q, (-.28, .05), 8, c, 'neutro', 34, [(0, SOR), (t11 - .1, ESPANTO), (tp, dict(BRW_Sorrow=.8, MTH_Sorriso=.4))], [P.aponta(t21 - .2, t21 + 1.0, 'left', alvo, .33)], olha=olha_em((0, P.nas_cam(c)), (t21 - .1, alvo), (t21 + .8, P.nas_cam(c)), (t11 - .1, alvo), (t11 + .7, P.nas_cam(c)))); return Plano(lugar('curia', tema='vaticano'), [a], c, q.dur, **INTERNO), J(G.P(ET('EQUINÓCIO', AM, AZ, 58), 1440, 150, q.t(33, 'equinocio') - .05, giro=-2), G.Folhas([(0, FO('MARÇO', '21', 'ESPERADO', VD)), (t11 - .1, FO('MARÇO', '11', 'NO CALENDÁRIO', VM))], 1440, 460, t21 - .05, giro=4), G.Clarao(t11, forca=.25), G.P(ET('PÁSCOA NO DIA ERRADO', RX, '#ffffff', 52), 1400, 790, tp - .55, giro=-3, treme=6))
@plano(321.75, 324.5)
def papa_entra(q):
    tp = q.t(34, 'papa'); c = P.cam_livre((0, (.55, .55, 3.7), (0, 1.0, -.8), 31), (q.dur, (.12, .80, 2.55), (0, 1.12, .1), 30)); a = quem(q, 'papa', (0, .2), 0, 'escuta', 'neutro', c, 4, [(0, SERIO), (tp + .3, dict(MTH_Sorriso=.6, BRW_Fun=.4))], anda_=((0, -1.35), (0, .2), 2.2), clipe_passo='m_walk_slow_01', peso=.7); b = quem(q, 'astronomo', (-1.20, -.55), 60, 'escuta', seed=5, olha=(0, 1.1, 0)); d = quem(q, 'astronomo', (1.20, -.55), -60, 'escuta', seed=6, olha=(0, 1.1, 0), copia=1, **AST2); return Plano(lugar('curia', tema='vaticano'), [a, b, d], c, q.dur, **INTERNO), J(G.lugar('PAPA GREGÓRIO XIII', tp - .02, 9), Cm.Foco(tp + .5, 9, .5, .5, forca=.55))
@plano(324.5, 330.3)
def assinou(q):
    ts = q.t(34, 'assinou'); tm = q.t(34, 'mudou'); tt = q.t(34, 'tempo'); c = P.cam_livre((0, (.40, 1.08, 2.9), (0, 1.02, 0), 28), (ts, (.20, 1.08, 2.6), (0, 1.02, 0), 28), (q.dur, (0, 1.08, 2.2), (0, 1.04, 0), 28)); a = quem(q, 'papa', (0, .05), 0, 'escuta', 'neutro', None, 8, [(0, SERIO), (ts, dict(MTH_Sorriso=.4)), (tm, CONTENTE)], [P.le_papel(-.5, 9, y=-.135, z=.245)], olha=olha_em((0, (0, .55, .9)), (ts + .6, P.nas_cam(c)))); no_peito(a, P.papel(.30, .34), (0, -.150, .285), -24); b = quem(q, 'astronomo', (-.92, -.10), 36, 'escuta', 'neutro', None, 5, [(0, SERIO), (tm, CONTENTE)], olha=(0, .85, .3)); d = quem(q, 'astronomo', (.92, -.10), -36, 'escuta', 'neutro', None, 7, [(0, SERIO), (tm, CONTENTE)], olha=(0, .85, .3), copia=1, **AST2)
    return Plano(lugar('curia', tema='vaticano'), [a, b, d], c, q.dur, **INTERNO), J(G.P(ET('BULA INTER GRAVISSIMAS, 1582', AM, AZ, 52), 960, 800, q.t(34, 'documento') - .05, giro=-1), G.Clarao(tm, forca=.35), Cm.Foco(tm, tm + 1.0, .5, .5, forca=.6))
@plano(330.3, 334.45)
def papa_fala(q):
    tq = q.t(35, 'quinze'); t4 = q.t(35, 'quatro'); c = P.cam_livre((0, (.10, .98, 2.35), (0, 1.10, 0), 27), (tq - .1, (.05, 1.0, 2.05), (0, 1.10, 0), 27), (tq + .12, (0, 1.02, 1.72), (0, 1.09, 0), 27), (q.dur, (0, 1.02, 1.66), (0, 1.09, 0), 27)); a = quem(q, 'papa', (0, 0), 0, 'fala', 'firme', c, 5, [(0, SERIO), (tq - .08, dict(BRW_Angry=.4, MTH_Sorriso=.6))], [P.dedo(q.t(35, 'seguira') - .1, 9, bate=[q.t(35, 'seguira') + .1, tq + .03])], 'papa'); return Plano(lugar('curia', tema='vaticano'), [a], c, q.dur, **INTERNO), J(G.P(FO('OUTUBRO', '4', '1582'), 380, 430, t4 - .05, giro=-5, esc=.86), G.P(FO('OUTUBRO', '15', '1582', VD), 1540, 430, tq - .03, giro=5, esc=.86), Cm.Foco(tq, 9, .5, .47, .34, .44, forca=.7), G.Tremor(tq, amp=10))
@plano(334.45, 338.45)
def paises(q):
    ts = [q.t(36, w) for w in ('italia', 'espanha', 'portugal', 'polonia')]; c = cam('medio', 0, 0, q.dur, push=.10, dx=0); a = eu(q, (0, .05), 0, c, 'neutro', 36, [(0, SOR), (ts[3], CONTENTE)], [P.conta(ts, q.dur - .1)]); xy = ((340, 330), (1580, 330), (340, 600), (1580, 600)); return Plano(lugar('curia', tema='vaticano'), [a], c, q.dur, **INTERNO), J(*[G.P(ET(n, co, le, 72), *xy[k], ts[k] - .05, giro=(-4, 4, 3, -3)[k], treme=5) for k, (n, co, le) in enumerate((('ITÁLIA', VD, '#ffffff'), ('ESPANHA', '#e0a21a', AZ), ('PORTUGAL', '#c0262f', '#ffffff'), ('POLÔNIA', '#ffffff', '#c0262f')))])
@plano(338.45, 344.55)
def dormir(q):
    td = q.t(36, 'dormir'); tq = q.t(36, 'quinta'); ap = q.t(36, 'dois') - .1; c = P.cam_livre((0, (.45, 1.75, 2.0), (-.50, .72, -1.2), 32), (q.dur, (-.42, 2.05, .75), (-.92, .72, -1.25), 32)); b = ator('dorminhoca', (0, 0), q.dur, 0, [('rb:f_idle_neutral_02', .5, 8.)], expr=[(0, dict(EYE_Close=1., MTH_Sorriso=.5, BRW_Fun=.4))], seed=3, pes=False, livre=False, olha=(-2.4, 1.25, 1.5)); P.deitado(b, (-1.02, .555, -1.35)); luz = lugar('quarto').vela; ch = P.chama(luz, ap); co = P.cobertor(x0=-1.26, y=.493); pl = Plano(lugar('quarto'), [b], c, q.dur, extras=lambda t, at: co(t, at) + ch(t, at), **VELA)
    z = [Cm.simbolo('z', 150, '#cfe4ff', w=18), Cm.simbolo('Z', 170, '#ffffff', w=18)]; an = Cm.projeta(pl, 'head', (.05, .42, .1)); zs = lambda im, t: functools.reduce(lambda I_, k: (lambda u: I_ if t < .5 + k * .8 or not 0 < u < 1 else Cm.cola(I_, z[k % 2], (an(t)[0] + 120 * u + 26 * math.sin(u * 7 + k)) * I_.shape[1] / 1920, (an(t)[1] - 270 * u) * I_.shape[1] / 1920, (.45 + .55 * u) * I_.shape[1] / 1920, -10 + 20 * u, min(1, u * 6) * min(1, (1 - u) * 3)))(((t - .5 - k * .8) / 2.4) % 1.0 if t >= .5 + k * .8 else 0), range(3), np.ascontiguousarray(im)); return pl, J(zs, G.P(FO('OUTUBRO', '4', 'QUINTA-FEIRA'), 1500, 400, tq - .05, giro=5, esc=.92), G.Escurece(ap + .02, ap + .35, 1., .42))
@plano(344.55, 347.3)
def acordou(q):
    ts = q.t(36, 'sexta'); tq = q.t(36, 'quinze'); c = P.cam_livre((0, (.70, 1.0, 2.5), (.30, .92, -.3), 28), (q.dur, (.62, 1.04, 2.2), (.32, .96, -.3), 28)); a = quem(q, 'dorminhoca', (-.12, -.25), 10, [('rb:f_idle_stretch_arms_01', 1.0, 6.)], 'ela', None, 5, [(0, dict(EYE_Close=.8, MTH_O=.8, BRW_Fun=.4)), (1.1, SOR), (tq, SUSTO)], olha=olha_em((0, (0, 2.0, 1.5)), (ts, (1.4, 1.3, .8)))); return Plano(lugar('quarto', dia=True), [a], c, q.dur, luz=dict(dire=(.45, .70, .80), cor=(1.14, 1.06, .92), ceu=(1.02, 1.02, 1.08), chao=(.86, .78, .70))), J(G.Clarao(0, forca=.9, dura=.45), G.Folhas([(0, FO('OUTUBRO', '4', 'QUINTA-FEIRA')), (tq - .12, FO('OUTUBRO', '15', 'SEXTA-FEIRA', VD))], 1480, 420, -1, giro=5), G.Voando([FO('OUTUBRO', str(d)) for d in range(5, 15)], ts - .1, .9, 10, 5))
@plano(347.3, 350.6)
def dorm_fala(q):
    td = q.t(37, 'dez'); c = cam('busto', .05, -.05, q.dur, push=.20, dx=0); a = quem(q, 'dorminhoca', (0, -.05), 0, 'fala', 'ela', c, 6, [(0, dict(BRW_Sorrow=.9, EYE_Surprised=.4)), (td - .1, dict(BRW_Surprised=1.1, EYE_Surprised=.7, MTH_Sorriso=-.2))], [P.coca(-.3, q.t(37, 'eu') - .05), P.ombros(td - .05, 9)], 'dorminhoca'); pl = Plano(lugar('quarto', dia=True), [a], c, q.dur, luz=dict(dire=(.45, .70, .80), cor=(1.14, 1.06, .92), ceu=(1.02, 1.02, 1.08), chao=(.86, .78, .70))); return pl, J(duvida(pl, 0, .25, 9, .30, .34), Cm.Foco(td, td + .9, .47, .48, .34, .44, forca=.55))
DIA_Q = dict(luz=dict(dire=(.45, .70, .80), cor=(1.14, 1.06, .92), ceu=(1.02, 1.02, 1.08), chao=(.86, .78, .70)))
@plano(350.6, 355.05)
def semana(q):
    ts = q.t(38, 'semana'); td = q.t(38, 'datas'); c = P.cam_livre((0, (.10, 1.0, 2.75), (.0, 1.14, -.1), 29), (q.dur, (0, 1.02, 2.45), (0, 1.12, -.1), 29)); a = eu(q, (.42, .0), -6, c, 'neutro', 38, [(0, SOR), (td, ESPANTO)]); b = quem(q, 'dorminhoca', (-.48, -.10), 16, 'escuta', 'ela', None, 4, [(0, DUVIDA), (td + .1, dict(BRW_Surprised=.8, MTH_Sorriso=.5))], olha=olha_em((0, (.42, 1.02, .0)), (ts, (-.4, 2.0, 1.4)), (td - .3, (.42, 1.02, .0)))); X = (330, 750, 1170, 1590)
    return Plano(lugar('quarto', dia=True), [a, b], c, q.dur, **DIA_Q), J(*[G.P(FO(n, d, 'OUTUBRO', co), X[k], 215, ts - .05 + .16 * k, giro=(-2, 2, -2, 2)[k], esc=.68) for k, (n, d, co) in enumerate((('QUINTA', '4', '#2f5fa8'), ('SEXTA', '15', VD), ('SÁBADO', '16', '#2f5fa8'), ('DOMINGO', '17', '#2f5fa8')))], G.P(ET('PULOU!', VM, '#ffffff', 54), 540, 395, td + .10, giro=-5, treme=7))
@plano(355.05, 360.55)
def brasil(q):
    tb = q.t(38, 'brasil'); c = P.cam_livre((0, (-1.0, 1.15, 4.0), (.55, 1.25, -2.0), 31), (tb - .3, (-.30, 1.02, 3.0), (.12, 1.10, -.3), 29), (q.dur, (-.05, 1.02, 2.55), (.20, 1.06, 0), 28)); a = eu(q, (-.28, .05), 6, c, 'animado', 39, [(0, SOR), (tb, dict(FELIZ=.55)), (tb + .7, CONTENTE)], [P.aponta(q.t(38, 'portugal') - .1, q.t(38, 'colonias') + .3, 'left', (2.6, 1.6, -9.), .33)], olha=olha_em((0, P.nas_cam(c)), (q.t(38, 'portugal'), (2.6, 1.6, -9.)), (q.t(38, 'colonias') + .2, P.nas_cam(c)))); return Plano(lugar('costa'), [a], c, q.dur), J(G.lugar('BRASIL COLÔNIA', tb - .1, 9), G.P(FO('CALENDÁRIO', 'NOVO', '1582', VD), 1530, 420, q.t(38, 'calendario') - .1, giro=5, esc=.84))
@plano(360.55, 367.3)
def teresa(q):
    ts = q.t(39, 'santa'); tn = q.t(39, 'noite'); c = P.cam_livre((0, (.75, 1.10, 2.7), (.05, 1.0, -.7), 28), (q.dur, (.25, 1.12, 1.75), (.0, 1.05, -.7), 28)); a = quem(q, 'teresa', (.05, -.65), 8, 'escuta', 'neutro', None, 4, [(0, dict(MTH_Sorriso=.5, EYE_Close=.35)), (tn, dict(MTH_Sorriso=.8, EYE_Close=1.))], [P.reza(-.5, 99, y=-.045, z=.215)], olha=olha_em((0, (-.5, 1.9, .8)), (tn - .4, (.1, .9, 2.)))); ch = P.chama(lugar('quarto', tema='cela').vela, tn + .35); return Plano(lugar('quarto', tema='cela'), [a], c, q.dur, extras=ch, **VELA), J(G.lugar("SANTA TERESA D'ÁVILA", ts - .05, 9), G.Escurece(tn + .30, q.dur, 1., .38))
@plano(367.3, 371.0)
def teresa2(q):
    t4 = q.t(39, 'quatro'); tj = q.t(39, 'quinze'); c = P.cam_livre((0, (.55, 1.12, 1.15), (.85, 1.18, -2.2), 32), (q.dur, (.62, 1.15, .75), (.92, 1.22, -2.2), 32)); return Plano(lugar('quarto', dia=True, tema='cela'), [], c, q.dur, extras=P.chama(lugar('quarto', dia=True, tema='cela').vela, -.2), luz=dict(dire=(.35, .60, .75), cor=(1.16, .98, .78), ceu=(.94, .92, 1.08), chao=(.74, .66, .66)), tinta=(1.03, .99, .95)), J(G.Escurece(0, .5, .38, 1.), G.Folhas([(0, FO('OUTUBRO', '4', 'QUINTA-FEIRA')), (tj - .12, FO('OUTUBRO', '15', 'SEXTA-FEIRA', VD))], 520, 440, t4 - .1, giro=-4))
@plano(371.0, 374.3)
def teresa3(q):
    tq = q.t(39, 'quinze', 2); c = cam('busto', 0, 0, q.dur, push=.10, dx=0); a = quem(q, 'teresa', (0, 0), 0, 'escuta', 'neutro', c, 6, [(0, dict(MTH_Sorriso=.9, BRW_Fun=.6))], [P.reza(-.5, 99, y=-.045, z=.215)], peso=.7); return Plano(lugar('vazio', cor_ceu='#5f9ae8', baixo='#cfe6fb'), [a], c, q.dur, extras=P.raios('#fff3c4', 20, .10), **P.LUZ_IMP), J(G.P(FO('OUTUBRO', '15', 'FESTA DELA', '#e08a1a'), 1500, 420, tq - .3, giro=4, esc=.90))
@plano(374.3, 384.2)
def regra(q):
    ta = q.t(40, 'anos'); tz = q.t(40, 'dois'); ts = q.t(40, 'so'); td = q.t(40, 'dividir'); tq = q.t(40, 'quatrocentos'); c = P.cam_livre((0, (-.30, .98, 3.0), (-.10, 1.08, .1), 28), (ta - .1, (-.50, 1.0, 2.75), (-.44, 1.05, .1), 28), (q.dur, (-.46, 1.02, 2.4), (-.40, 1.04, .1), 28)); alvo = np.array([-1.2, 1.25, 1.0]); a = eu(q, (.24, .15), -6, c, 'neutro', 40, [(0, SOR), (q.t(40, 'regra'), CONTENTE), (ts, dict(BRW_Angry=.3, MTH_Sorriso=.6)), (tq, CONTENTE)], [P.dedo(ts - .1, ts + .9), P.aponta(tz - .15, tz + .8, 'right', alvo, .33)], olha=olha_em((0, P.nas_cam(c)), (tz - .1, alvo), (tz + .7, P.nas_cam(c)))); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.P(ET('REGRA NOVA', AM, AZ, 72), 560, 300, q.t(40, 'regra') - .05, giro=-3), G.P(ET('ANO TERMINADO EM 00', '#ffffff', AZ, 56), 560, 470, tz - .1, giro=1), G.P(ET('SÓ SE DIVIDIR POR 400', VM, '#ffffff', 56), 560, 640, td - .05, giro=-1, treme=4))
@plano(384.2, 391.04)
def regra2(q):
    ts = [q.t(40, 'setecentos'), q.t(40, 'oitocentos'), q.t(40, 'novecentos')]; tn = q.t(40, 'nao', 2); t2 = q.t(40, 'dois', 2); tf = q.t(40, 'foi'); c = P.cam_livre((0, (-.55, 1.0, 2.75), (-.44, 1.05, .1), 28), (q.dur, (-.46, 1.02, 2.45), (-.40, 1.04, .1), 28)); a = eu(q, (.24, .15), -6, c, 'animado', 41, [(0, SOR), (tn, dict(BRW_Angry=.3, MTH_Sorriso=.6)), (t2, CONTENTE), (tf, dict(FELIZ=.6))], [P.dedo(tn - .1, tn + .7), P.festa(tf - .05, 9, .8)]); xy = ((330, 250), (740, 250), (330, 640), (740, 640)); cs = (VM, VM, VM, VD); L_ = [G.P(FO('ANO', n, '', cs[k]), *xy[k], (ts + [t2])[k] - .3, giro=(-3, 3, 2, -3)[k], esc=.80) for k, n in enumerate(('1700', '1800', '1900', '2000'))]; L_ += [G.P(G.marca(False, 112), xy[k][0] + 150, xy[k][1] + 150, tn + .10 * k, giro=8) for k in range(3)] + [G.P(G.marca(True, 124), xy[3][0] + 150, xy[3][1] + 150, tf - .02, giro=-6), G.Clarao(tf, forca=.3)]
    return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(*L_)
# ================================================================ OS REBELDES
ING2 = dict(cor='#2f5a8c', colete='#d9c39a', cab='#7a4a2a', ponta='#a8703f', iris='#5a4a2a', chapeu=True); ING3 = dict(cor='#3f6b45', colete='#e9c46a', cab='#2f2420', ponta='#5a4632', iris='#3a6fae', chapeu=False); ING4 = dict(cor='#6b4a7a', colete='#d9d3c4', cab='#c98a3a', ponta='#efc06a', iris='#4a8a5a', chapeu=True, idade=0)
@plano(391.04, 397.6)
def obedeceu(q):
    tp = q.t(41, 'papa'); tc = q.t(41, 'claro'); tn = q.t(41, 'nao'); c = P.cam_livre((0, (.10, 1.02, 2.95), (.02, 1.02, 0), 28), (tc, (.05, 1.03, 2.70), (0, 1.03, 0), 28), (tc + .15, (.0, 1.04, 2.45), (0, 1.03, 0), 28), (q.dur, (0, 1.04, 2.35), (0, 1.03, 0), 28)); a = eu(q, (-.46, .15), 10, c, 'neutro', 42, [(0, SOR), (q.t(41, 'mundo'), dict(BRW_Surprised=.6, MTH_Sorriso=.7)), (tc - .05, IRONIA), (tn, dict(FELIZ=.6))], [P.quadris(-.5, q.t(41, 'agora') - .1), P.dedo(tc - .05, tn + .5, bate=[tn + .02]), P.cabeca_gira(tn - .1, tn + .7, 'nao', 12, 1.8)]); b = quem(q, 'papa', (.62, -.15), -10, 'escuta', 'neutro', None, 5, [(0, CONTENTE), (tn + .05, dict(BRW_Sorrow=1.2, EYE_Surprised=.4, MTH_Sorriso=-.5))], [P.le_papel(-.5, 9, y=-.135, z=.245)], olha=olha_em((0, P.nas_cam(c)), (tn + .05, (-.46, 1.02, .2)))); no_peito(b, P.papel(.28, .32), (0, -.150, .285), -24)
    pl = Plano(lugar('curia', tema='vaticano'), [a, b], c, q.dur, **INTERNO); return pl, J(suor(pl, 1, tn + .15, 9, .16, .14), G.Tremor(tn, amp=7))
@plano(397.6, 404.05)
def inglaterra(q):
    to = q.t(42, 'olhou'); tt = q.t(42, 'torceu'); c = P.cam_livre((0, (-1.1, 1.02, 4.0), (.1, 1.0, -.6), 30), (to - .2, (-.35, 1.02, 2.95), (.02, .98, 0), 27), (q.dur, (.05, 1.05, 2.25), (0, 1.0, 0), 26)); a = quem(q, 'ingles', (0, 0), 0, 'escuta', 'neutro', None, 4, [(0, SERIO), (to, dict(BRW_Surprised=.5, MTH_Sorriso=-.1)), (tt, dict(BRW_Angry=.9, EYE_Close=.45, MTH_Sorriso=-.9))], [P.le_papel(to - .55, tt - .05, y=-.12, z=.235), P.cruza(tt + .10, 9)], olha=olha_em((0, P.nas_cam(c)), (to - .3, (0, .60, .8)), (tt, (-1.3, 1.65, 1.1)))); no_peito(a, P.papel(.27, .31, '#fdf3d8'), (0, -.130, .275), -24, (to - .35, tt + .05))
    b = quem(q, 'ingles', (-1.35, -.95), 40, 'escuta', seed=6, olha=(0, 1., 0), copia=1, **ING2); d = quem(q, 'ingles', (1.35, -.90), -40, 'escuta', seed=9, olha=(0, 1., 0), copia=2, **ING3); return Plano(lugar('vila'), [a, b, d], c, q.dur), J(G.lugar('INGLATERRA', .35, 9))
@plano(404.05, 407.0)
def la_nao(q):
    tl = q.t(42, 'la'); tn = q.t(42, 'nao'); c = cam('busto', .02, 0, q.dur, push=.20, dx=0); a = quem(q, 'ingles', (0, 0), 0, 'escuta', 'bravo', None, 7, [(0, dict(BRW_Angry=.7, EYE_Close=.35, MTH_Sorriso=-.7)), (tl, dict(BRW_Angry=.9, EYE_Close=.9, MTH_Sorriso=-.4))], [P.cruza(-.5, tl - .1), P.dedo(tl - .05, 9, bate=[tn + .02, tn + .35]), P.cabeca_gira(tl, 9, 'nao', 15, 1.7)], olha=olha_em((0, (-.9, 1.4, 1.6)), (tl - .1, P.nas_cam(c)))); return Plano(lugar('vila'), [a], c, q.dur), J(G.P(G.marca(False, 200), 1480, 400, tn - .02, giro=8, treme=6), G.Tremor(tn, amp=7))
@plano(407.0, 411.1)
def mais170(q):
    tc = q.t(43, 'cento'); ta = q.t(43, 'anos'); c = cam('medio', .30, 0, q.dur, push=.10); a = quem(q, 'ingles', (-.10, 0), 6, 'escuta', 'bravo', c, 3, [(0, dict(BRW_Angry=.5, MTH_Sorriso=-.4)), (ta, IRONIA)], [P.cruza(-.9, 9)]); pl = Plano(lugar('vila'), [a], c, q.dur); vo = G.Voando([FO('ANO', str(d)) for d in range(1583, 1752, 12)], .2, 2.6, 22, 4)
    def dia_noite(im, t): k = .5 + .5 * math.cos(2 * math.pi * 1.5 * max(0, t - .3)); return im if t < .3 or t > ta else cv2.addWeighted(im, .55 + .45 * k, np.full_like(im, (18, 26, 74)), .45 * (1 - k), 0)
    return pl, J(dia_noite, vo, G.Contador(1430, 330, .15, ta - .15, 1582, 1752, tam=230), G.P(ET('+170 ANOS TEIMANDO', VM, '#ffffff', 58), 1430, 560, ta - .05, giro=-3, treme=5))
@plano(411.1, 418.0)
def marco25(q):
    tl = q.t(43, 'la'); tj = q.t(43, 'janeiro'); tv = q.t(43, 'vinte'); c = P.cam_livre((0, (.32, 1.05, 3.15), (.30, .98, 0), 26), (q.dur, (.30, 1.06, 2.85), (.32, .98, 0), 26)); alvo = np.array([1.5, 1.35, 1.0]); a = eu(q, (-.50, .15), 10, c, 'neutro', 43, [(0, SOR), (tl, ESPANTO), (tj, dict(BRW_Surprised=.8, MTH_Sorriso=.6)), (tv, CONTENTE)], [P.dedo(.1, tl - .1)], olha=olha_em((0, P.nas_cam(c)), (tv - .2, alvo), (tv + .6, P.nas_cam(c)))); b = quem(q, 'ingles', (.42, -.10), -8, 'escuta', 'neutro', None, 8, [(0, SERIO), (tv, CONTENTE)], [P.quadris(-.5, 9), P.cabeca_gira(tv + .2, tv + 1.4, 'sim', 8, 1.6)], olha=olha_em((0, (-.5, 1.02, .2)), (tj, P.nas_cam(c)))); return Plano(lugar('vila'), [a, b], c, q.dur), J(G.Folhas([(0, FO('JANEIRO', '1', 'ANO-NOVO?')), (tj + .15, FO('JANEIRO', '1', 'ANO-NOVO?', riscado=True)), (tv - .1, FO('MARÇO', '25', 'ANO-NOVO INGLÊS', VD))], 1610, 400, q.t(43, 'comecava') - .1, giro=5, esc=.92), G.Clarao(tv, forca=.25))
@plano(418.0, 421.85)
def cedeu(q):
    tb = q.t(44, 'bagunca'); c = cam('medio', .02, 0, q.dur, push=.18, dx=0); a = quem(q, 'ingles', (0, 0), 0, 'escuta', 'nervoso', None, 5, [(0, dict(BRW_Sorrow=.9, EYE_Close=.4, MTH_Sorriso=-.6)), (tb, SUSTO)], [P.ombros(.4, tb - .1), P.cabeca(tb - .02, 9)], olha=olha_em((0, (.3, .6, 1.4)), (tb - .1, P.nas_cam(c)))); pl = Plano(lugar('vila'), [a], c, q.dur); return pl, J(G.P(ET('BAGUNÇA EM DOBRO', VM, '#ffffff', 74), 960, 795, tb + .02, giro=-2, treme=6), G.Tremor(tb, amp=10), suor(pl, 0, tb, 9), G.Voando([FO('SETEMBRO', str(d)) for d in range(3, 14)], tb, 1.2, 10, 8))
@plano(421.85, 431.05)
def d282(q):
    tj = q.t(44, 'janeiro'); tm = q.t(44, 'mil'); td = q.t(44, 'duzentos'); te = q.t(44, 'durou'); c = P.cam_livre((0, (-.35, 1.02, 2.75), (0, .92, .1), 28), (q.dur, (.20, 1.04, 2.25), (0, .93, .1), 27)); a = eu(q, (0, .15), 0, c, 'neutro', 44, [(0, SOR), (te, ESPANTO), (td + .3, dict(BRW_Fun=.9, MTH_Sorriso=.9))], [P.aperta(te - .1, td + .5, .20, .07, te + .25)]); ms = [('MAR', .23, '#3fae7a'), ('ABR', 1, '#7bc05a'), ('MAI', 1, '#c9c93f'), ('JUN', 1, '#f0b83a'), ('JUL', 1, '#f08a3a'), ('AGO', 1, '#e8603a'), ('SET', 1, '#c9508a'), ('OUT', 1, '#9a5fd0'), ('NOV', 1, '#6a6fd9'), ('DEZ', 1, '#4a7fd9')]
    return Plano(lugar('vila'), [a], c, q.dur), J(G.P(ET('INGLATERRA, 1751', AZ, '#ffffff', 52, borda='#ffffff'), 400, 640, tm - .1, giro=0), G.AnoCurto(ms, [('JAN', 1), ('FEV', 1), ('MAR', .77)], tm - .1, te + .15, y=790), G.Contador(1500, 330, td - .1, 1.0, 365, 282, tam=250), G.Sobe('DIAS', 1500, 500, td + .9, tam=110, co='#ffffff'))
@plano(431.05, 439.65)
def onze_dias(q):
    to = q.t(45, 'onze'); td = q.t(45, 'dois'); tq = q.t(45, 'quatorze'); tf = q.t(45, 'direto'); c = P.cam_livre((0, (.24, 1.05, 3.1), (.24, .97, 0), 26), (q.dur, (.22, 1.07, 2.75), (.24, .98, 0), 26)); alvo = np.array([1.45, 1.3, .9]); a = quem(q, 'ingles', (-.52, .02), 14, 'escuta', 'neutro', None, 4, [(0, SERIO), (to, DUVIDA), (tf + .1, SUSTO)], [P.cabeca(tq - .05, 9)], olha=olha_em((0, P.nas_cam(c)), (td, alvo), (tq + .5, P.nas_cam(c)))); b = quem(q, 'ingles', (.24, -.12), 4, 'escuta', 'nervoso', None, 7, [(0, SOR), (to, DUVIDA), (tf + .2, SUSTO)], olha=olha_em((0, (-.5, 1.0, .1)), (td + .2, alvo)), copia=1, **ING2); return Plano(lugar('vila'), [a, b], c, q.dur), J(G.P(ET('−11 DIAS', VM, '#ffffff', 76), 1500, 170, to - .03, td - .1, giro=4, treme=5), G.Folhas([(0, FO('SETEMBRO', '2', '1752')), (tq - .15, FO('SETEMBRO', '14', '1752', VD))], 1500, 430, td - .1, giro=5), G.Voando([FO('SETEMBRO', str(d)) for d in range(3, 14)], tf - .1, 1.1, 13, 6), G.Tremor(tq, amp=10))
def _multidao(q, c, t0, seed=1):
    g = []
    for k, (x, z, v, cr) in enumerate(((-.92, .05, 12, ING2), (.0, .20, 0, {}), (.95, .02, -12, ING3), (-.48, -.75, 6, ING4), (.52, -.80, -6, ING2))): g.append(quem(q, 'ingles', (x, z), v, 'escuta', 'bravo', c, 5 + 2 * k, P.grito(t0 + .07 * k, q.dur + .5, seed + k, dict(BRW_Angry=1.)), [P.punhos(t0 - .2 + .06 * k, 99, 2.1, k * 1.2, ('left', 'right') if k in (1, 3) else ('right',) if k % 2 else ('left',))], copia=k, **cr))
    return g
@plano(439.65, 443.35)
def protesto(q):
    tg = q.t(46, 'gritando'); c = P.cam_livre((0, (-.9, .80, 4.2), (.05, 1.08, -.2), 29), (q.dur, (.15, .88, 3.1), (0, 1.06, -.1), 29)); g = _multidao(q, c, .35); pr = P.placas([('CADÊ\nNOSSOS\n11 DIAS?', (-1.35, 0, -.55), -6), ('DEVOLVE\nSETEMBRO!', (1.42, 0, -.60), 7), ('11 DIAS\nJÁ!', (.05, 0, -1.25), 0)]); return Plano(lugar('vila'), g, c, q.dur, extras=pr), J(Cm.Foco(tg, 9, .5, .5, forca=.5))
@plano(443.35, 445.85)
def grita(q):
    td = q.t(47, 'dias'); c = P.cam_livre((0, (.12, .86, 1.95), (0, 1.01, 0), 27), (td, (.02, .92, 1.54), (0, 1.02, 0), 27), (q.dur, (0, .93, 1.46), (0, 1.02, 0), 27)); a = quem(q, 'ingles', (0, 0), 0, 'fala', 'bravo', c, 6, [(0, dict(BRW_Angry=1.2)), (td, dict(BRW_Angry=1.3, EYE_Surprised=.2))], [P.punhos(-.4, 9, 2.0, .5, ('right',))], 'ingles'); g = [quem(q, 'ingles', (x, z), v, 'escuta', 'bravo', c, 5 + k, P.grito(.05, 9, k), [P.punhos(-.4, 9, 2.2, k * 1.4, ('left',) if k % 2 else ('right',))], copia=k + 1, **cr) for k, (x, z, v, cr) in enumerate(((-.92, -.70, 12, ING2), (.92, -.75, -12, ING3)))]; pr = P.placas([('CADÊ\nNOSSOS\n11 DIAS?', (-1.35, 0, -1.25), -6), ('DEVOLVE\nSETEMBRO!', (1.40, 0, -1.25), 7)]); return Plano(lugar('vila'), [a] + g, c, q.dur, extras=pr), J(Cm.Foco(0, 9, .5, .5, .34, .44), G.Tremor(q.t(47, 'devolvam'), q.t(47, 'onze'), td, amp=9, dura=.35))
@plano(445.85, 453.1)
def quadro(q):
    tl = q.t(48, 'lenda'); tq = q.t(48, 'quadro'); c = P.cam_livre((0, (.20, 1.02, 3.0), (.22, 1.05, .0), 28), (tq - .2, (.28, 1.04, 2.75), (.30, 1.05, 0), 28), (q.dur, (.36, 1.06, 2.35), (.40, 1.07, 0), 28)); al = np.array([.95, 1.2, -.4]); a = eu(q, (-.38, .10), 10, c, 'neutro', 47, [(0, DUVIDA), (tl, IRONIA), (tq, ESPANTO)], [P.queixo(.1, q.t(48, 'desconfiam') + .3), P.aponta(tq - .2, tq + 1.1, 'left', al, .33)], olha=olha_em((0, al), (q.t(48, 'desconfiam'), P.nas_cam(c)), (tq - .1, al), (tq + .9, P.nas_cam(c)))); return Plano(lugar('estudio'), [a], c, q.dur, extras=P.pintura_no_cavalete((.98, -.45), -14), **INTERNO), J(G.Carimbo('LENDA?', 1430, 330, tl, tam=130, giro=-9), G.Tremor(tl + .13, amp=8), G.P(ET('QUADRO SATÍRICO DE 1755', AM, AZ, 52), 1360, 870, tq - .05, giro=-1))
@plano(453.1, 461.55)
def suecia(q):
    tt = q.t(49, 'ideia'); tv = q.t(49, 'em'); tb = q.t(49, 'bissextos'); c = P.cam_livre((0, (-.95, 1.05, 3.9), (.0, 1.02, -.6), 30), (tt, (-.15, 1.05, 2.8), (.02, 1.0, 0), 28), (q.dur, (.10, 1.06, 2.4), (.04, 1.0, 0), 28)); a = quem(q, 'sueco', (-.42, .05), 12, 'escuta', 'animado', None, 4, [(0, SOR), (tt - .1, dict(FELIZ=.8)), (tv, CONTENTE)], [P.queixo(-.4, tt - .3), P.dedo(tt - .15, tt + 1.6, bate=[tt, tt + .3]), P.conta([q.t(49, 'onze'), tb, tb + .55], 9)], olha=olha_em((0, (-1.2, 1.9, 1.5)), (tt - .1, P.nas_cam(c)), (tv, (.5, 1.02, .1)), (tb, P.nas_cam(c)))); b = quem(q, 'sueca', (.50, -.02), -16, 'escuta', 'ela', None, 7, [(0, SOR), (tb, dict(BRW_Surprised=.5, MTH_Sorriso=.2))], olha=(-.42, 1.05, .1)); pl = Plano(lugar('neve'), [a, b], c, q.dur, extras=P.nevando(3), **NEVE)
    return pl, J(G.lugar('SUÉCIA, 1700', .3, tv - .2), Cm.Preso(Cm.simbolo('!', 210), Cm.projeta(pl, 'head', (-.02, .46, 0)), tt - .05, tt + 1.5, 8), G.P(ET('IDEIA “GENIAL”', AM, AZ, 62), 1380, 170, tt, tv + .1, giro=3, treme=4), G.P(ET('PULAR OS BISSEXTOS, UM POR UM', AZ, '#ffffff', 54, borda='#ffffff'), 960, 850, q.t(49, 'pular') - .05, giro=-1))
@plano(461.55, 465.05)
def esqueceu(q):
    t1 = q.t(49, 'pulou'); te = q.t(49, 'esqueceu'); ts = q.t(49, 'seguintes'); c = cam('medio', -.22, 0, q.dur, push=.12, dx=0); a = quem(q, 'sueco', (.22, 0), -4, 'escuta', 'nervoso', None, 9, [(0, CONTENTE), (te - .1, dict(BRW_Surprised=.8, EYE_Surprised=.3, MTH_U=.4)), (ts, dict(BRW_Sorrow=1., MTH_U=.5))], [P.coca(te - .05, 9, 'left')], olha=olha_em((0, P.nas_cam(c)), (te, (1.5, 1.9, 1.6)))); pl = Plano(lugar('neve'), [a], c, q.dur, extras=P.nevando(5), **NEVE); return pl, J(G.P(FO('ANO', '1700', 'PULOU!', VD), 280, 300, t1 - .05, giro=-4, esc=.74), G.P(FO('ANO', '1704', 'ESQUECEU', VM), 640, 300, te - .05, giro=3, esc=.74), G.P(FO('ANO', '1708', 'ESQUECEU', VM), 460, 660, ts - .05, giro=-2, esc=.74), suor(pl, 0, te + .1, 9))
@plano(465.05, 469.55)
def so_dela(q):
    tb = q.t(49, 'batia'); c = P.cam_livre((0, (.10, 1.04, 3.45), (0, .98, 0), 28), (q.dur, (0, 1.05, 3.15), (0, .99, 0), 28)); a = quem(q, 'sueco', (0, .10), 0, 'escuta', 'nervoso', c, 5, [(0, dict(BRW_Fun=.6, MTH_Sorriso=.9)), (tb, dict(BRW_Sorrow=1.2, MTH_Sorriso=.6))], [P.ombros(tb - .1, 9)]); b = quem(q, 'russo', (-.98, -.12), 26, 'escuta', 'bravo', None, 3, [(0, dict(BRW_Angry=.5, EYE_Close=.2))], [P.cruza(-.5, 9)], olha=(0, 1.02, .1)); d = quem(q, 'ingles', (.98, -.12), -26, 'escuta', 'bravo', None, 6, [(0, dict(BRW_Angry=.5, EYE_Close=.2))], [P.cruza(-.5, 9)], olha=(0, 1.02, .1), copia=2, **ING3); pl = Plano(lugar('neve'), [a, b, d], c, q.dur, extras=P.nevando(7), **NEVE); return pl, J(G.P(FO('ANTIGO', '10', 'MARÇO', '#7a4a2a'), 330, 215, tb - .35, giro=-3, esc=.66), G.P(FO('SÓ A SUÉCIA', '11', 'MARÇO', '#2f5aa8'), 960, 215, q.t(49, 'so') - .05, giro=2, esc=.66), G.P(FO('NOVO', '21', 'MARÇO', VD), 1590, 215, tb - .10, giro=3, esc=.66), suor(pl, 0, tb, 9))
@plano(469.55, 477.8)
def volta_antigo(q):
    ts = q.t(50, 'solucao'); tf = q.t(50, 'fevereiro'); td = q.t(50, 'dois'); te = q.t(50, 'extras'); c = P.cam_livre((0, (-.20, 1.02, 2.85), (-.10, 1.0, 0), 28), (q.dur, (.10, 1.05, 2.62), (.09, .99, 0), 28)); alvo = np.array([1.2, 1.35, 1.0]); a = quem(q, 'sueco', (-.72, .02), 16, 'escuta', 'neutro', None, 8, [(0, DUVIDA), (tf, ESPANTO), (te, SUSTO)], olha=olha_em((0, P.nas_cam(c)), (tf, alvo), (te + .5, P.nas_cam(c)))); b = quem(q, 'sueca', (-.06, -.02), 8, 'escuta', 'ela', None, 4, [(0, DUVIDA), (tf, ESPANTO), (te, SUSTO)], olha=olha_em((0, (-.7, 1.03, .1)), (tf + .1, alvo))); return Plano(lugar('neve'), [a, b], c, q.dur, extras=P.nevando(9), **NEVE), J(G.lugar('SUÉCIA, 1712', q.t(50, 'mil') - .1, 9), G.P(FO('FEVEREIRO', '28'), 1130, 330, tf - .05, giro=-3, esc=.62), G.P(FO('FEVEREIRO', '29', 'EXTRA!', '#e08a1a'), 1420, 330, td - .02, giro=2, esc=.62), G.P(FO('FEVEREIRO', '30', 'EXTRA!!', VM), 1710, 330, te - .02, giro=4, esc=.62, treme=6))
@plano(477.8, 480.45)
def trinta_s(q):
    tt = q.t(50, 'trinta'); c = cam('medio', .05, 0, q.dur, push=.12, dx=0); a = eu(q, (-.38, .05), 8, c, 'animado', 50, [(0, CONTENTE), (tt, ESPANTO)], [P.aponta(tt - .15, 9, 'left', (1.2, 1.35, .9), .33)]); return Plano(lugar('neve'), [a], c, q.dur, extras=P.nevando(11), **NEVE), J(G.Clarao(tt, forca=.4), G.Tremor(tt, amp=12), G.P(FO('FEVEREIRO', '30', '1712', VM), 1440, 430, tt - .05, giro=5, esc=1.08, treme=4))
@plano(480.45, 483.2)
def casou(q):
    tc = q.t(50, 'casou'); c = cam('medio', .02, .05, q.dur, push=.12, dx=0); a = quem(q, 'sueco', (-.30, .05), 16, 'escuta', 'animado', None, 6, [(0, CONTENTE), (tc, RI)], [P.festa(tc - .1, 9, .75, ('right',))], olha=olha_em((0, (.35, 1.04, .1)), (tc, P.nas_cam(c)))); b = quem(q, 'sueca', (.32, .03), -14, 'escuta', 'ela', None, 5, [(0, CONTENTE), (tc, RI)], [P.festa(tc, 9, .75, ('left',), fase=1)], olha=olha_em((0, (-.3, 1.04, .1)), (tc + .1, P.nas_cam(c)))); cf = _sem_rosto(F1.confete2(at=tc), c); nv = P.nevando(12); return Plano(lugar('neve'), [a, b], c, q.dur, extras=lambda t, at: nv(t, at) + cf(t, at), **NEVE), J(G.P(ET('CASARAM EM 30 DE FEVEREIRO', RX, '#ffffff', 60), 960, 850, tc - .05, giro=-2, treme=4))
@plano(483.2, 486.55)
def sueca_fala(q):
    te = q.t(51, 'e'); tc = q.t(51, 'comemora'); c = P.cam_livre((0, (.05, 1.06, 2.15), (.06, 1.0, 0), 27), (q.dur, (.0, 1.08, 1.85), (.02, 1.01, 0), 26)); b = quem(q, 'sueca', (.30, .05), -26, 'fala', 'ela', None, 6, [(0, dict(MTH_Sorriso=.6)), (te, dict(BRW_Sorrow=1.1, EYE_Surprised=.25))], [P.queixo(-.3, te - .1, 'left')], 'sueca', olha=olha_em((0, (-.35, 1.06, .1)), (tc, (-.25, 1.04, .6)))); a = quem(q, 'sueco', (-.36, .02), 22, 'escuta', 'nervoso', None, 8, [(0, CONTENTE), (te + .3, dict(BRW_Surprised=.9, EYE_Surprised=.6, MTH_Sorriso=.5)), (tc + .2, dict(BRW_Sorrow=1.4, EYE_Surprised=.6, MTH_Sorriso=.6))], [P.coca(tc + .05, 9, 'right')], olha=olha_em((0, (.32, 1.03, .1)), (tc + .3, P.nas_cam(c)))); pl = Plano(lugar('neve'), [b, a], c, q.dur, extras=P.nevando(13), **NEVE); return pl, J(suor(pl, 1, te + .4, 9, -.18, .22), duvida(pl, 0, tc, 9, .22, .40, .8))
@plano(486.55, 492.95)
def russia(q):
    ts = q.t(52, 'so'); td = q.t(52, 'dezoito'); c = P.cam_livre((0, (-1.1, 1.05, 4.1), (.0, 1.15, -1.2), 31), (ts, (-.2, 1.04, 2.9), (.0, 1.0, 0), 28), (q.dur, (.05, 1.05, 2.35), (0, 1.0, 0), 27)); a = quem(q, 'russo', (0, 0), 0, [('rb:m_idle_waiting_02', 1., 9.)], 'neutro', None, 5, [(0, dict(BRW_Angry=.2, MTH_Sorriso=.1)), (ts, dict(EYE_Close=.3, MTH_Sorriso=.4))], [P.cruza(.4, ts + .6), P.ombros(td - .1, 9)], olha=olha_em((0, (-1.4, 1.2, 1.8)), (ts, P.nas_cam(c)))); return Plano(lugar('neve', tema='russia'), [a], c, q.dur, extras=P.nevando(15, 340), **NEVE), J(G.lugar('RÚSSIA', q.t(52, 'russia') - .1, td - .2), G.P(ET('SÓ EM 1918!', VM, '#ffffff', 78), 960, 850, td - .1, giro=-2, treme=5))
@plano(492.95, 498.3)
def russia2(q):
    t1 = q.t(52, 'trinta'); tq = q.t(52, 'quatorze'); c = cam('medio', .34, 0, q.dur, push=.10); alvo = np.array([1.45, 1.3, .9]); a = quem(q, 'russo', (-.18, 0), 10, 'escuta', 'nervoso', None, 7, [(0, SOR), (tq, SUSTO)], [P.cabeca(tq + .02, 9)], olha=olha_em((0, P.nas_cam(c)), (t1, alvo), (tq + .5, P.nas_cam(c)))); return Plano(lugar('neve', tema='russia'), [a], c, q.dur, extras=P.nevando(17, 340), **NEVE), J(G.Folhas([(0, FO('JANEIRO', '31', '1918')), (tq - .12, FO('FEVEREIRO', '14', '1918', VD))], 1470, 420, t1 - .1, giro=5), G.Voando([FO('FEVEREIRO', str(d)) for d in range(1, 14)], tq - .25, 1.0, 12, 9), G.Tremor(tq, amp=8))
@plano(498.3, 504.4)
def outubro(q):
    tr = q.t(53, 'revolucao'); tn = q.t(53, 'nosso'); tv = q.t(53, 'novembro'); c = P.cam_livre((0, (.08, 1.04, 3.45), (0, .99, 0), 27), (q.dur, (0, 1.05, 3.05), (0, 1.0, 0), 27)); a = eu(q, (-.40, .12), 8, c, 'neutro', 51, [(0, SOR), (tn, dict(BRW_Fun=.8, MTH_Sorriso=.7)), (tv, ESPANTO)], [P.ombros(tv - .1, 9)]); b = quem(q, 'russo', (.48, -.10), -10, 'escuta', 'neutro', None, 6, [(0, SOR), (tv, dict(BRW_Surprised=.7, MTH_Sorriso=.4))], [P.queixo(tn, 9, 'left')], olha=olha_em((0, (-.4, 1.03, .2)), (tv, P.nas_cam(c)))); return Plano(lugar('neve', tema='russia'), [a, b], c, q.dur, extras=P.nevando(19, 340), **NEVE), J(G.P(FO('OUTUBRO', '25', '1917, ANTIGO', '#7a4a2a'), 250, 350, tr - .05, giro=-4, esc=.80), G.P(FO('NOVEMBRO', '7', '1917, NOSSO', VD), 1670, 350, tn - .05, giro=4, esc=.80))
# ================================================================ FINAL
@plano(504.4, 509.25)
def perfeito(q):
    tp = q.t(54, 'perfeito'); tq = q.t(54, 'quase'); c = P.cam_livre((0, (.12, .97, 3.0), (0, 1.09, .1), 28), (tp, (.05, 1.0, 2.55), (0, 1.07, .1), 28), (q.dur, (0, 1.04, 2.0), (0, 1.04, .1), 27)); a = eu(q, (0, .15), 0, c, 'animado', 52, [(0, SOR), (tp, dict(BRW_Surprised=.6, MTH_Sorriso=.8)), (tq - .08, PISCA), (tq + .5, IRONIA)], [P.quadris(-.5, q.t(54, 'e') - .05), P.dedo(tq - .15, 9, 'right', 'pinca')]); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), None
@plano(509.25, 512.6)
def s26(q):
    tv = q.t(54, 'vinte'); c = P.cam_livre((0, (.35, 1.05, 3.6), (.45, 1.25, 0), 30), (q.dur, (.20, 1.08, 3.1), (.40, 1.24, 0), 30)); a = eu(q, (-.55, 0), 10, c, 'neutro', 53, [(0, SOR), (tv, ESPANTO)], [P.dedo(tv - .1, 9, 'right', 'pinca')], pes=False); P.flutua(a, .05, .33, .22); return Plano(lugar('espaco'), [a], c, q.dur, extras=_espaco(.2, .7), sombra=((-.5, 1., 0), 3.0), **LUZ_ESP), J(G.Sobe('26 SEGUNDOS', 1330, 700, tv - .02, tam=120, giro=-2), G.P(ET('A MAIS POR ANO', '#ffffff', AZ, 54), 1330, 795, q.t(54, 'segundos') + .1, giro=1))
@plano(512.6, 517.6)
def ano4900(q):
    t4 = q.t(55, 'quatro'); td = q.t(55, 'dia'); c = P.cam_livre((0, (.10, 1.05, 3.6), (.0, 1.06, 0), 30), (q.dur, (0, 1.08, 3.1), (.0, 1.06, 0), 30)); a = eu(q, (0, 0), 0, c, 'neutro', 54, [(0, SOR), (td, ESPANTO)], pes=False); P.flutua(a, .05, .33, .26, fase=1.); return Plano(lugar('espaco'), [a], c, q.dur, extras=_espaco(1.0, .5, 1.9, 1.9, -5.2, .75, 1.9, 1.2, .30), sombra=((0, 1., 0), 3.0), **LUZ_ESP), J(G.LinhaTempo([('46 a.C.', '445 dias', .12, '#b3192f'), ('1582', '−10 dias', .30, '#e08a1a'), ('1752', '−11 dias', .48, '#1f9a5b'), ('1918', '−13 dias', .66, '#2f6fe0'), ('4900', '+1 dia?', t4, '#e0303a')], 0., y=770))
@plano(517.6, 522.5)
def relaxa(q):
    c = P.cam_livre((0, (.55, .95, 3.1), (.02, .70, 0), 28), (q.dur, (.20, 1.0, 2.5), (.0, .76, 0), 27)); a = ator('apresentador', (0, .1), q.dur, 14, [('rb:m_sit_chair_idle_relaxed_01', 1.0, 9.)], q.fala(), 'neutro', olha=P.nas_cam(c), expr=[(0, dict(FELIZ=.6)), (q.t(55, 'esse'), IRONIA), (q.t(55, 'depois'), CONTENTE)], seed=4, acoes=[P.nuca(-.6, 99)], pes=False); return Plano(lugar('costa'), [a], c, q.dur, extras=P.espreguicadeira((0, .1), 14)), None
@plano(522.5, 527.9)
def meianoite(q):
    tm = q.t(56, 'meia'); tc = q.t(56, 'comemorar'); c = P.cam_livre((0, (-.55, .92, 3.3), (.05, 1.06, 0), 29), (q.dur, (.05, .98, 2.5), (.02, 1.04, 0), 28)); a = eu(q, (0, .1), 0, c, 'animado', 55, [(0, SOR), (tm, CONTENTE), (q.t(56, 'lembra'), dict(BRW_Surprised=.5, MTH_Sorriso=.9))], [P.dedo(q.t(56, 'lembra') - .1, tc)]); return Plano(lugar('praia'), [a], c, q.dur, extras=P.fogos(21, 1.9, ini=tm + .1), **FESTA), J(G.Relogio(1500, 380, .15, tm + .15), G.Clarao(tm + .15, forca=.45))
@plano(527.9, 536.1)
def recap(q):
    t1 = q.t(56, 'guerra'); t2 = q.t(56, 'papa'); t3 = q.t(56, 'inglaterra'); tf = q.t(56, 'aceitar'); c = P.cam_livre((0, (.0, 1.0, 4.0), (-.12, 1.05, 0), 28), (q.dur, (-.12, 1.02, 3.55), (-.22, 1.05, 0), 28)); G_ = []
    def chega(at, t0, de): n = at.K.shape[0]; u = np.clip((np.arange(n) / FPS - t0 + .30) / .34, 0, 1); e = 1 - (1 - u) ** 3; y = .16 * np.sin(np.pi * np.clip(u, 0, 1)); at.K[:, :, 3] += ((1 - e) * de)[:, None].astype(np.float32); at.K[:, :, 7] += y[:, None].astype(np.float32); return at
    a = eu(q, (0, .25), 0, c, 'neutro', 56, [(0, SOR), (t1, CONTENTE), (t2, SOR), (tf, dict(FELIZ=.7))], olha=olha_em((0, P.nas_cam(c)), (t1, (-.75, 1., .1)), (t1 + .6, P.nas_cam(c)), (t2, (.85, 1.1, .1)), (t2 + .7, P.nas_cam(c)), (t3, (-1.45, 1., .0)), (t3 + .7, P.nas_cam(c))))
    x1 = chega(quem(q, 'romano', (-.74, .02), 8, 'escuta', 'neutro', c, 4, [(0, CONTENTE)], [P.acena(t1 + .1, t1 + 1.6, 'left')], **CONSUL), t1, -2.8); x2 = chega(quem(q, 'papa', (.80, .0), -8, 'escuta', 'neutro', c, 6, [(0, CONTENTE)], [P.dedo(t2 + .1, t2 + 1.4, 'right')]), t2, 3.2); x3 = chega(quem(q, 'ingles', (-1.42, .02), 14, 'escuta', 'bravo', c, 7, [(0, dict(BRW_Angry=.7, MTH_Sorriso=-.5)), (tf, dict(BRW_Fun=.5, MTH_Sorriso=.6))], [P.cruza(-.5, tf - .1), P.ombros(tf - .05, 9)]), t3, -3.0)
    return Plano(lugar('praia'), [a, x1, x2, x3], c, q.dur, extras=P.fogos(23, 1.3), **FESTA), J(G.P(ET('GUERRA NA ESPANHA', VM, '#ffffff', 50), 590, 170, t1 - .02, giro=-3), G.P(ET('CONSERTADA POR UM PAPA', AM, AZ, 50), 1400, 170, t2 - .02, giro=3), G.P(ET('INGLATERRA: +170 ANOS', AZ, '#ffffff', 50, borda='#ffffff'), 960, 300, q.t(56, 'cento') - .02, giro=0))
@plano(536.1, 542.35)
def duas_vezes(q):
    td = q.t(57, 'duas'); tm = q.t(57, 'mas'); c = P.cam_livre((0, (.12, 1.02, 3.1), (.04, 1.06, 0), 27), (q.dur, (.0, 1.04, 2.75), (.04, 1.06, 0), 27)); a = eu(q, (-.42, .15), 8, c, 'animado', 57, [(0, SOR), (td, ESPANTO), (tm, PISCA), (tm + .5, IRONIA)], [P.dedo(td - .12, td + .9, 'right', 'dois', bate=[td])]); b = quem(q, 'russo', (.50, -.08), -8, 'escuta', 'animado', c, 5, [(0, SOR), (td, RI), (td + 1.4, CONTENTE)], [P.festa(td - .1, td + .55, .85), P.festa(td + .75, td + 1.5, .85)], pula=((td, .10), (td + .85, .10))); return Plano(lugar('praia'), [a, b], c, q.dur, extras=P.fogos(25, 1.5), **FESTA), J(G.P(ET('ANO-NOVO 2 VEZES?!', RX, '#ffffff', 74), 960, 110, td - .05, tm + .1, giro=-2, treme=5), G.P(ET('NO PRÓXIMO VÍDEO...', AZ, '#ffffff', 66, borda='#ffffff'), 960, 110, q.t(57, 'proximo') - .1, giro=2))
@plano(542.35, 550.05)
def inscreve(q):
    ti = q.t(58, 'inscreve'); tc = q.t(58, 'conta'); tq = q.t(58, 'qual'); c = P.cam_livre((0, (.10, .98, 2.95), (.0, 1.02, .1), 28), (ti, (.05, 1.0, 2.6), (0, .99, .1), 28), (tq, (.0, 1.02, 2.4), (0, 1.0, .1), 28), (q.dur, (0, 1.03, 2.2), (0, 1.0, .1), 28)); a = eu(q, (0, .15), 0, c, 'animado', 58, [(0, CONTENTE), (ti, dict(FELIZ=.5)), (tc, SOR), (tq, dict(BRW_Surprised=.6, MTH_Sorriso=.9))], [P.dedo(ti - .1, ti + 1.5, 'right', 'joinha'), P.aponta(tc - .1, tc + 1.3, 'left', (.35, .25, 1.4), .33)]); return Plano(lugar('estudio'), [a], c, q.dur, **INTERNO), J(G.Botao(960, 830, ti - .05, ti + 1.05, tq - .05), G.P(ET('QUAL TE SURPREENDEU MAIS?', AM, AZ, 64), 960, 850, tq + .02, giro=-2, treme=4))
@plano(550.05, 558.834)
def feliz(q):
    tf = q.t(59, 'feliz'); te = q.t(59, 'e'); t3 = q.t(59, 'trezentos'); c = P.cam_livre((0, (-.35, .98, 5.6), (0, 1.0, -.2), 32), (te, (.10, 1.0, 5.2), (0, 1.02, -.2), 32), (q.dur, (0, 1.05, 4.55), (0, 1.05, -.2), 32)); a = eu(q, (0, .45), 0, c, 'animado', 59, [(0, RI), (te, CONTENTE), (t3, PISCA), (t3 + 1.6, RI)], [P.festa(tf - .2, te - .1, .8), P.acena(q.dur - 3.1, 99)], pula=((tf, .10),)); G_ = [a]
    for k, (n, x, z, v, cr) in enumerate((('cesar', -.72, .12, 6, {}), ('papa', .74, .08, -6, {}), ('ingles', 1.46, .02, -9, {}), ('povo', -1.44, .02, 9, {}), ('sueca', 2.16, -.12, -12, {}), ('cidada', -2.14, -.12, 12, {}), ('sosigenes', -1.08, -.72, 6, {}), ('dorminhoca', 1.10, -.72, -6, {}), ('russo', .38, -.80, -2, {}), ('cicero', -.36, -.82, 2, {}))): j = P.festa(tf - .1 + .05 * k, te + .4, .8, fase=k) if n not in ('cicero',) else P.cruza(-.5, q.dur - 3.2); G_.append(quem(q, n, (x, z), v, 'escuta', 'animado' if n not in ('sueca', 'cidada', 'dorminhoca') else 'ela', c, 3 + k, [(0, RI if n != 'cicero' else IRONIA), (te, CONTENTE), (q.dur - 3.2, RI)], [j, P.acena(q.dur - 3.1 + .06 * k, 99, 'left' if k % 2 else 'right', k * .7)], pula=((tf + .05 * k, .09), (tf + .75 + .04 * k, .08)) if n not in ('papa', 'sosigenes', 'cicero') else (), **cr))
    cf = _sem_rosto(F1.confete2(at=tf), c); fg = P.fogos(31, 2.0); return Plano(lugar('praia'), G_, c, q.dur, extras=lambda t, at: fg(t, at) + cf(t, at), sombra=((0, .8, -.1), 4.2), **FESTA), J(G.Clarao(tf, forca=.5), G.Sobe('FELIZ ANO-NOVO!', 960, 165, tf, tam=170, giro=-2), G.P(ET('E QUE O SEU TENHA SÓ 365 DIAS', AZ, '#ffffff', 52, borda='#ffffff'), 960, 330, t3 - .1, giro=1), G.Escurece(q.dur - .55, q.dur - .05))
# ================================================================ ferramentas
def monta(i): n, a, z, f = PL[i]; q = Q(a, z); pl, cm = f(q); pl.dur = q.dur; return pl, cm
_tx = []
def texto():
    if not _tx: import legenda_ano as LA; _tx.append(LA.Texto(F, ROT, ABRE))
    return _tx[0]
def fecho(i, cm):
    """tudo que vai por cima do 3D: graficos do plano, capitulo e legenda"""
    T0 = PL[i][1]; tx = texto(); return lambda im, t: tx(cm(im, t) if cm else im, T0 + t)
def confere_tempos():
    """os planos cobrem o video inteiro, sem buraco e sem sobreposicao"""
    L_ = sorted([(a, z, n) for n, a, z, f in PL] + [(ABRE[0], ABRE[1], 'ABERTURA')]); e = [(x, y) for x, y in zip(L_[:-1], L_[1:]) if abs(x[1] - y[0]) > .5 / FPS]; assert not e, e; assert L_[0][0] == 0 and abs(L_[-1][1] - TOTAL) < .02, L_[-1]; return L_
def memoria(): return int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6
def acha(x): return [i for i, q in enumerate(PL) if q[0] == x][0] if not str(x).isdigit() else int(x)
if __name__ == '__main__':
    os.makedirs(SD, exist_ok=True); qual = sys.argv[1]
    if qual == 'folha':   # folha <plano,plano..> [n quadros] [w]
        N = int(sys.argv[3]) if len(sys.argv) > 3 else 8; W = int(sys.argv[4]) if len(sys.argv) > 4 else 480; T = m.Tela(W, W * 9 // 16, 4, 4096); D.ANIME['traco'] = 2.3 * max(.45, W / 1920 * 1.3)
        todos = []; nomes = [q[0] for q in PL]; lista = sys.argv[2].split(',') if '..' not in sys.argv[2] else nomes[nomes.index(sys.argv[2].split('..')[0]):nomes.index(sys.argv[2].split('..')[1]) + 1]
        for x in lista:
            i = acha(x); t0 = time.time(); pl, cm = monta(i); t1 = time.time(); ims = []
            for t in np.linspace(.05, pl.dur - .06, N):
                im = pl.desenha(T, float(t)).copy()
                if cm: im = cv2.resize(cm(cv2.resize(im, (1920, 1080)), float(t)), (W, W * 9 // 16), interpolation=cv2.INTER_AREA)
                cv2.putText(im, f'{PL[i][0]} {t:.2f}', (5, im.shape[0] - 7), 0, .45, (255, 255, 255), 3); cv2.putText(im, f'{PL[i][0]} {t:.2f}', (5, im.shape[0] - 7), 0, .45, (0, 0, 0), 1); ims.append(im)
            co = max(1, 1920 // W)
            while len(ims) % co: ims.append(np.full_like(ims[0], 90))
            o = np.vstack([np.hstack(ims[j:j + co]) for j in range(0, len(ims), co)]); todos.append(o); cv2.imwrite(f'{SD}/f_{PL[i][0]}.jpg', o[..., ::-1], [1, 86]); print(PL[i][0], 'montar', round(t1 - t0, 1), 's; desenhar', round((time.time() - t1) / N, 2), 's/quadro', flush=True)
        if len(todos) > 1: cv2.imwrite(f'{SD}/grupo.jpg', np.vstack(todos)[..., ::-1], [1, 86])
    if qual == 'foto':  # foto <plano> <t1,t2> [w]
        W = int(sys.argv[4]) if len(sys.argv) > 4 else 1920; T = m.Tela(W, W * 9 // 16, 4, 4096); D.ANIME['traco'] = 2.3 * W / 1920 if W < 1920 else 2.3; i = acha(sys.argv[2]); pl, cm = monta(i)
        for t in sys.argv[3].split(','): im = pl.desenha(T, float(t)); im = fecho(i, cm)(im, float(t)) if W == 1920 else (cm(im, float(t)) if cm else im); cv2.imwrite(f'{SD}/ft_{PL[i][0]}_{t}.jpg', im[..., ::-1], [1, 92])
    if qual == 'render':   # render <fps> <parte> <de quantas> : planos inteiros, um arquivo por plano
        fps, k, n = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); confere_tempos(); pasta = f'{SD}/v{fps}'; os.makedirs(pasta, exist_ok=True); so = sys.argv[5].split(',') if len(sys.argv) > 5 else None
        ordem = sorted(range(len(PL)), key=lambda i: -(PL[i][2] - PL[i][1])); D.ANIME['traco'] = 2.3; t0 = time.time(); m.L.omp_set_num_threads(1) if hasattr(m.L, 'omp_set_num_threads') else None
        for i in (range(len(PL)) if so is None else [acha(x) for x in so]):
            arq = f'{pasta}/{i:03d}_{PL[i][0]}.mp4'; tr = arq.replace('.mp4', '.fazendo')
            if os.path.exists(arq) and so is None: continue
            try: fd = os.open(tr, os.O_CREAT | os.O_EXCL)
            except FileExistsError:
                if so is None: continue
            pl, cm = monta(i); D.filma(pl, arq, fps, 1920, 1080, pos=fecho(i, cm), crf=18, log=False); os.path.exists(tr) and os.remove(tr); print(f'{PL[i][0]} pronto ({qd(pl.dur) * fps // FPS} quadros), {time.strftime("%H:%M:%S")}, {memoria():.0f} MB', flush=True)
            if so is None and memoria() > 1700: os.execv(sys.executable, [sys.executable] + sys.argv)   # comeca de novo com a memoria limpa
