"""Short 1: por que o El Nino se chama Menino. Uso: menino.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]"""
from pecas_v import *
S = Short('menino'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur
INI = (0., -122., -3., 900., 560., 1010.)                                    # camera do primeiro e do ultimo quadro: o video emenda nele mesmo
PAITA = (-81.11, -5.09)
c_jes = p(0, 'E') - .03; c_pai = t0(1) - .12; c_cos = p(1, 'Paita') - .10; c_pei = p(2, 'E', 2) - .06; c_ceu = t0(3) - .10; c_ind = p(3, 'querendo') - .04
c_qua = t0(4) - .12; c_nar = t0(5) - .12; c_man = t0(6) - .20; c_chu = p(6, 'Ela') - .10; c_nat = t0(7) - .14; c_onu = p(7, 'Segundo') - .06; c_rec = p(7, 'mais') - .10; c_cri = t0(8) - .14; c_tam = p(8, 'O', 2) - .06
S.leg.fora = [(0, p(0, 'E') - .02)]
@S.plano(0, c_jes)
def abre(q):
    G_ = Globo(INI, (q.dur, -112., -2., 690., 540., 1040.), pulso=.05)
    return G_, J(Vert(.42, .10), T_('EL NIÑO', -.4, tam=208, y=300), T_('QUER DIZER', q.t(0, 'quer') - .03, tam=88, y=462, co='#ffffff'), T_('O MENINO', q.t(0, 'O', 1) - .03, tam=172, y=612, giro=-3), Pancada(q.t(0, 'Menino'), f=.9))
@S.plano(c_jes, c_pai)
def jesus(q): return Foto(natal_pe(), q.dur, (.55, .50, 1.06), (.59, .535, 1.62), brilho=1.14), Vert(.20, .20)
@S.plano(c_pai, c_cos)
def porto(q): return tom(FotoF(acha_midia('m_paita_a'), q.dur + .4, (.34, .62, 1.22), (.66, .64, 1.34), y0=60, y1=1600, pena=220, brilho=1.04, fundo=.86), (1.07, .99, .84), 1.), Vert(.20, .42)
@S.plano(c_cos, c_pei)
def costa(q):
    aq = q.t(2, 'agua') - .05; G_ = Globo((0, -82.6, -6.6, 1500, 540, 900), (.75, -82.2, -6.0, 3150, 540, 900), (q.dur, -82.0, -5.8, 3650, 540, 900), calor_=[('1224', aq, 1.35)], pulso=.06)
    n = q.t(2, 'Natal') - .06; m0 = q.t(2, 'alguns') - .04; ms = 'JANEIRO FEVEREIRO MARÇO ABRIL MAIO JUNHO JULHO AGOSTO SETEMBRO OUTUBRO NOVEMBRO'.split(); pg = [(m0 + (n - .10 - m0) * i / 11, x, 25, '') for i, x in enumerate(ms)] + [(n, 'DEZEMBRO', 25, '')] + [(aq + .30 * i, 'DEZEMBRO', 26 + i, '') for i in range(5)]
    return G_, J(Vert(.30, .30), PinoG(G_, *PAITA, 'PAITA', q.t(1, 'Paita') - .05, dx=-215, dy=95, tam=66), Folheia(285, 450, pg, 1.04), Anim(termometro(lambda t: .22 + .66 * sv(aq, aq + 1.4, t) + .012 * math.sin(t * 9), aq - .75, 905, 390, 1010)))
@S.plano(c_pei, c_ceu)
def peixe(q): return Cardume('m_anchova', q.dur, q.t(2, 'sumia') + .02, (.55, .48, 1.06), (.47, .50, 1.16)), Vert(.22, .30)
@S.plano(c_ceu, c_ind)
def ceu(q): return Foto('m_nuvem_b', q.dur, (.45, .58, 1.34), (.47, .37, 1.34), brilho=1.0), J(Vert(.10, .35), barometro(lambda t: -52 + 26 * math.sin(t * 2.6) * math.exp(-t * .5) + 5 * math.sin(t * 7), .25, y=760, R=270))
@S.plano(c_ind, c_qua)
def india(q):
    f = q.t(3, 'falhava') - .02; G_ = Globo((0, -95., -4., 760, 540, 860), (1.05, -278., 18., 900, 540, 860), (q.dur, -281.5, 21., 1330, 540, 860), calor_=()); ch = ChuvaG(G_, 1.25, .16, t0=.75, t1=f + .05)
    return G_, J(Seco(f, f + .55, .72), Vert(.30, .32), ch, PinoG(G_, 79., 22., 'ÍNDIA', .85, dx=0, dy=-190, tam=76), Anim(nada_chove(f, 540, 425)))
def nada_chove(f_, x, y):
    """nuvem que seca: chove ate f_, depois para e leva um risco"""
    def f(c, t):
        k = pop(t, .95, 99., .25) if t >= .95 else 0
        if k <= 0: return
        c.save(); c.translate(x, y - 40); c.scale(k, k); nuvem(c, 0, 0, 1.75, 1 - sv(f_, f_ + .12, t), t); u = ease((t - f_ - .05) / .22)
        if t > f_ + .05:
            for w, co in ((40, BR), (24, VM)): c.move_to(-150, 130); c.line_to(-150 + 300 * u, 130 - 260 * u); c.set_line_cap(C.LINE_CAP_ROUND); c.set_source_rgba(*cor(co)); c.set_line_width(w); c.stroke()
        c.restore()
    return f
@S.plano(c_qua, c_nar)
def pontos(q):
    a, z = q.t(4, 'mil') - .05, q.t(4, 'nove', 2) + .20; l = q.t(4, 'ligou') + .02; Q_ = Quadro([(0, .735, 780, 1310, -1.5), (l - .15, .80, 800, 1325, .5), (l + .75, .96, 890, 1405, 1.5), (q.dur, .98, 895, 1410, 1.7)], l)
    return Q_, J(Vert(.46, .30), ContaAno(lambda t: 1892 + 77 * (1 - (1 - lp(a, z, t)) ** 2.2), 540, 285, .02, tam=172, w=560), Pancada(z, f=.5), Pancada(l + .82, f=.8))
@S.plano(c_nar, c_man)
def nara(q): return toonV('v_nara', q.a + L.bl[5]['filme'] - L.bl[5]['t0'] - NARA0), Vert(.10, .25)
@S.plano(c_man, c_chu)
def mancha(q):
    s_ = q.t(6, 'A', 2) - .12; z = s_ + 1.35; G_ = Globo((0, -82.2, -5.6, 3300, 500, 860), (s_, -82.6, -5.4, 3000, 500, 860), (z, -122., -2., 700, 540, 900), (q.dur, -128., -1., 640, 540, 900), pulso=.06); a, b = q.t(6, 'Peru') - .05, q.t(6, 'Pacifico') + .10
    return G_, J(Vert(.30, .30), RodaG(G_, -81.6, -5.2, 3.4, q.t(6, 'quente') - .10), PinoG(G_, *PAITA, 'PERU', a, dx=-120, dy=235, tam=66), LinhaG(G_, (-83., -1.), (-171., -1.), a + .15, b, curva=7.), PinoG(G_, -172., 0., 'MEIO DO PACÍFICO', b - .20, dx=285, dy=-300, tam=58))
@S.plano(c_chu, c_nat)
def chuva(q):
    i, b = q.t(6, 'India'), q.t(6, 'Brasil'); G_ = Globo((0, -128., -1., 640, 540, 900), (i - .12, -279., 16., 880, 540, 900), (i + .10, -281., 16., 890, 540, 900), (b + .12, -411., -14., 1010, 540, 900), (q.dur, -413., -14., 1060, 540, 900), pulso=.05); ch = ChuvaG(G_, 1.2, .16)
    return G_, J(Vert(.30, .32), ch, PinoG(G_, 79., 22., 'ÍNDIA', i - .45, b - .30, dx=0, dy=-190, tam=76), PinoG(G_, -52., -14., 'BRASIL', b - .12, dx=0, dy=-230, tam=84))
@S.plano(c_nat, c_onu)
def natal(q):
    n, a = q.t(7, 'Natal') - .06, q.t(7, 'ta') - .02; G_ = Globo((0, -96., -8., 760, 540, 1010), (q.dur, -116., -3., 1010, 540, 1010), calor_=[('0615m', a - .5, .35), ('0815m', a - .2, .35), ('1015m', a + .1, .35), ('1224', a + .4, .4)], pulso=.06)
    return G_, J(Vert(.36, .28), dia('DEZEMBRO', 25, '', 540, 400, n, 99., 1.36, -4), EV_('2026', n + .22, tam=116, y=745, co=VM, letra='#ffffff', giro=3), Pancada(n, f=.6))
@S.plano(c_onu, c_rec)
def onu(q): return FotoF(acha_midia('m_omm'), q.dur + .3, (.46, .47, 1.0), (.46, .44, 1.13), y0=130, y1=1230, pena=190, brilho=1.04, fundo=.7), Vert(.15, .35)
@S.plano(c_rec, c_cri)
def recorde(q):
    m = q.t(7, 'moderna') - .02; f_ = q.t(7, 'forte') + .12; G_ = Globo((0, -112., -2., 720, 540, 960), (q.dur, -122., -1., 1240, 540, 960), pulso=.08)
    return G_, J(Vert(.42, .28), ContaAno(lambda t: 1950 + 76 * lp(.06, f_ - .06, t) ** .8, 540, 330, .02, tam=215, w=700), EV_('O MAIS FORTE', f_, tam=78, y=555), EV_('DESDE 1950', m, tam=78, y=690, co=VM, letra='#ffffff', giro=2), Pancada(f_, f=.5), Pancada(m, f=.9))
@S.plano(c_cri, c_tam)
def crianca(q): return Foto(natal_pe(), q.dur, (.60, .54, 2.05), (.605, .55, 2.45), brilho=1.16), Vert(.20, .25)
@S.plano(c_tam, TOT)
def tamanho(q):
    n = q.t(8, 'nao'); G_ = Globo((0, -112., -1., 3000, 540, 960), (n + .15, -120., -2., 1180, 555, 990), (q.dur, *INI[1:]), pulso=.08); return G_, J(Vert(.30, .22), Pancada(n, f=1.))
import json as _j
NARA0 = round((_j.load(open(SD + '/audio/tempos.json'))['blocos'][50]['t0'] - .60) * FPS) / FPS     # onde comeca o arquivo v_nara no filme grande
if __name__ == '__main__': roda(S)
