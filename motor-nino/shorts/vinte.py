"""Short 2: o El Nino que levou um em cada vinte brasileiros. Uso: vinte.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]"""
from pecas_v import *
S = Short('vinte'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur
FOR = (-38.54, -3.73)
c_tic = t0(1) - .12; c_sec = t0(2) - .12; c_tre = p(2, 'Tres') - .06; c_mil = p(2, 'Perto') - .06; c_pe = t0(3) - .12; c_var = p(3, 'La') - .08; c_dia = p(3, 'Num') - .10
c_fal = t0(4) - .12; c_ago = t0(5) - .12; c_mas = p(5, 'Mas') - .08; c_boi = p(5, 'tem') - .06; c_ris = t0(6) - .12; c_cel = p(6, 'A', 1) - .06; c_fim = t0(7) - .16
def terra_(dur, a=(.5, .42, 1.05), b=(.5, .50, 1.18), br=.62): return tom(Foto('c_rachada', dur, a, b, brilho=br), (1.22, .96, .70), 1.)
@S.plano(0, c_tic)
def conta(q):
    u = q.t(0, 'um', 2) - .02; v = u + .06; return terra_(q.dur), J(Vert(.40, .30), Turma(v, 12), T_('EL NIÑO', -.4, u - .05, tam=190, y=290), T_('1 EM CADA 20', u, tam=126, y=295, co='#ffffff'), Pancada(q.t(0, 'matou'), f=.55), Pancada(v, f=.95))
@S.plano(c_tic, c_sec)
def tico(q): return toonV('v_tico', q.a + L.bl[1]['filme'] - L.bl[1]['t0'] - TICO0), Vert(.05, .25)
@S.plano(c_sec, c_tre)
def seca(q): return Foto('m_seca_a', q.dur + .3, (.40, .5, 1.0), (.30, .5, 1.16), brilho=.96), J(Vert(.42, .34), T_('1877', q.t(2, 'mil') - .04, tam=300, y=390, co='#ffd02e'), Pancada(q.t(2, 'mil'), f=.7))
@S.plano(c_tre, c_mil)
def tres(q):
    h = [q.t(2, 'Tres') - .03 + i * .24 for i in range(3)]; return tom(Foto('m_seca_d', q.dur + .3, (.66, .55, 1.0), (.72, .56, 1.10), brilho=.82), (1.14, .95, .70), .42), J(Vert(.30, .34), *[T_(str(1877 + i), h[i], tam=220, y=330 + i * 235, co='#ffd02e' if i < 2 else '#ff7a4a', giro=(-2, 1.5, -1.5)[i]) for i in range(3)])
@S.plano(c_mil, c_pe)
def mil(q):
    a, z = q.t(2, 'Perto') + .05, q.t(2, 'mil', 2) + .25; return terra_(q.dur, (.5, .5, 1.18), (.5, .52, 1.26), .20), J(Vert(.40, .30), Quinhentos(a, z), ContaMil(lambda t: f'{int(round(500 * ease((t - a) / (z - a)) / 5) * 5)} MIL', 540, 265, a - .02, tam=205), EV_('ESTIMATIVA · CADA UM = MIL PESSOAS', q.t(2, 'quinhentos') - .05, y=415, tam=42, co='#ffffff', giro=0), Pancada(z, f=.6))
@S.plano(c_pe, c_var)
def pe(q):
    M_ = Mapa(NEB, (0, -39.6, -6.75, 6.9), (q.dur, -39.2, -6.70, 6.2)); return M_, J(Seco(-1, 0, .35), Vert(.30, .30), Acende(M_, 'Ceará', -1, f=.22), Retirantes(M_, FOR, -.75, q.dur + .45), PinoG(NoMapa(M_), *FOR, 'FORTALEZA', q.t(3, 'Fortaleza') - .60, dx=-110, dy=-190, tam=72), EV_('MAIS DE 100 MIL PESSOAS', q.t(3, 'Fortaleza') - .02, y=1185, tam=60, co=VM, letra='#ffffff'))
@S.plano(c_var, c_dia)
def variola(q): return tom(Foto('m_virus', q.dur + .3, (.38, .62, 1.05), (.36, .66, 1.40), brilho=.95), (.80, 1.0, .72), 1.), J(Vert(.35, .35), T_('VARÍOLA', q.t(3, 'variola') - .03, tam=185, y=400, co='#ff5a45'), Pancada(q.t(3, 'variola'), f=.8))
@S.plano(c_dia, c_fal)
def dia1004(q):
    n = q.t(3, 'mil') - .02; b = tom(Borra(Foto('m_fort_a', q.dur, (.5, .48, 1.75), (.5, .48, 1.95)), 13., .42), (1.05, .96, .82), .4)
    return b, J(Vert(.40, .40), Fica(G.folha('DEZEMBRO', '10', '1878', '#4a4f63'), 540, 470, -.05, 99., esc=1.18), Fica(G.titulo('1.004', 300, '#ffffff', '#120c0c'), 540, 960, n, 99.))
@S.plano(c_fal, c_ago)
def faltou(q):
    a, c_, v = q.t(4, 'aviso'), q.t(4, 'comida'), q.t(4, 'vacina'); f0 = q.t(4, 'Faltou') - .04; return tom(Foto('m_seca_d', q.dur, (.76, .62, 1.45), (.66, .58, 1.05), brilho=.58), (1.14, .95, .70), .42), J(Vert(.40, .25), T_('NÃO FOI', q.t(4, 'nao') - .04, f0 - .06, tam=180, y=430, co='#ffffff', giro=-2), T_('SÓ A SECA', q.t(4, 'sozinha') - .10, f0 - .06, tam=180, y=640, giro=1.5), T_('FALTOU', f0, tam=190, y=305, co='#ffffff'), Falta(sino, 'AVISO', 545, a - .10, a + .34), Falta(saco, 'COMIDA\nGUARDADA', 805, c_ - .10, c_ + .60), Falta(seringa, 'VACINA', 1065, v - .10, v + .42))
MES = [('0415m', 'ABRIL'), ('0515m', 'MAIO'), ('0615m', 'JUNHO'), ('0715m', 'JULHO'), ('0815m', 'AGOSTO'), ('0915m', 'SETEMBRO'), ('1015m', 'OUTUBRO'), ('1115m', 'NOVEMBRO'), ('1224m', 'DEZEMBRO')]
@S.plano(c_ago, c_mas)
def agora(q):
    f = q.t(5, 'forte'); d = (f + .10 - .42) / 8; h = [.0] + [.42 + d * i for i in range(8)]; G_ = Globo((0, -112., -3., 640, 540, 940), (q.dur, -122., -2., 800, 540, 960), calor_=[(m_, x - .10 if x else 0., d * .9 if x else 0.) for (m_, _), x in zip(MES, h)])
    return G_, J(Vert(.45, .30), T_('2026', -.4, tam=200, y=270, co='#ffd02e'), Placas([(a - (.05 if a else 9.), et(n, BR, '#1b2350', 74)) for (_, n), a in zip(MES, h)], 540, 430), EV_('O MAIS FORTE DESDE 1950', q.t(5, 'mais') - .02, y=1160, tam=60, co=VM, letra='#ffffff', giro=-1.5), Pancada(f, f=.7))
@S.plano(c_mas, c_boi)
def chegar(q):
    G_ = Globo((0, -122., -2., 800, 540, 960), (q.dur, -134., -1., 830, 540, 930), pulso=.05); return G_, J(Vert(.30, .30), BoiasG(G_, .05, q.dur - .50, r=12.5))
@S.plano(c_boi, c_ris)
def boia(q):
    m_ = q.t(5, 'medindo'); return Foto('m_boia_a', q.dur, (.63, .55, 1.0), (.62, .60, 1.12), brilho=1.04), J(Vert(.20, .32), Anim(termometro(lambda t: .30 + .56 * sv(m_ - .1, m_ + .8, t) + .012 * math.sin(t * 9), .10, 165, 360, 960)))
@S.plano(c_ris, c_cel)
def risco(q):
    M_ = Mapa(BRA, (0, -52., -15., 27.), (q.dur, -50.5, -15.5, 22.5)); r = [(-46.6, -23.5), (-51.2, -30.0), (-60.0, -3.1), (-38.5, -12.9), (-43.9, -19.9), (-48.5, -1.4), (-54.6, -20.5), (-38.5, -3.7), (-49.3, -25.4), (-47.9, -15.8), (-63.9, -8.8), (-56.1, -15.6), (-34.9, -8.0), (-43.2, -22.9), (-48.3, -10.2), (-67.8, -10.0)]
    def f(c, t):
        for i, (lo, la) in enumerate(r):
            ti = .04 + i * .045
            if t < ti: continue
            x, y = M_.ll(lo, la); k = max(.02, pop(t, ti, 99., .5) * 1.25); c.save(); c.translate(x, y); c.scale(k, k); c.move_to(0, 0); c.curve_to(-8, -26, -30, -38, -30, -62); c.arc(0, -62, 30, math.pi, 0); c.curve_to(30, -38, 8, -26, 0, 0); c.close_path(); c.set_source_rgba(*cor(VM)); c.fill_preserve(); c.set_source_rgba(*cor(BR)); c.set_line_width(6); c.stroke(); c.arc(0, -62, 11, 0, 6.2832); c.set_source_rgba(*cor(BR)); c.fill(); c.restore()
    return tom(M_, (.62, .68, .92), .75), J(Vert(.30, .30), Anim(f))
@S.plano(c_cel, c_fim)
def celular_(q):
    nm = [q.t(6, 'quatro'), q.t(6, 'zero'), q.t(6, 'um'), q.t(6, 'nove', 1), q.t(6, 'nove', 2)]; g = q.t(6, 'graca') - .04; av = q.t(6, 'Defesa') - .02; cp = q.t(6, 'cep') - .30; sm = q.t(6, 'esse') - .04; fim_ = q.t(6, 'nove', 2, True) + .02
    return Mao(sms(av, g, cp, sm, [x - .03 for x in nm], fim_), q.dur), J(Vert(.42, .30), EV_('É DE GRAÇA', g, nm[0] - .22, y=262, tam=96, co=VD, letra='#ffffff', giro=-2), Numerao('40199', [x - .03 for x in nm], 540, 262))
class Numerao:
    """o numero enorme no alto, um algarismo por vez, junto com a voz"""
    def __init__(s, n, ts, x, y, tam=250): s.n, s.ts, s.y = n, ts, y; s.sp = [G.titulo(d, tam, '#ffd02e') for d in n]; s.xs = [x + (i - (len(n) - 1) / 2) * tam * .72 for i in range(len(n))]
    def __call__(s, im, t):
        for sp, x, a in zip(s.sp, s.xs, s.ts):
            if t >= a: im = cola(np.ascontiguousarray(im), sp, x, s.y, pop(t, a, 99., .35))
        return im
@S.plano(c_fim, TOT)
def chance(q):
    n = q.t(7, 'ninguem') - .02; return terra_(q.dur, (.5, .50, 1.18), (.5, .42, 1.05)), J(Vert(.40, .30), Turma(-5., 12, n + .15), T_('1877', q.t(7, 'mil') - .04, tam=205, y=282))
import json as _j
TICO0 = round((_j.load(open(SD + '/audio/tempos.json'))['blocos'][9]['t0'] - .60) * FPS) / FPS     # onde comeca o arquivo v_tico no filme grande
if __name__ == '__main__': roda(S)
