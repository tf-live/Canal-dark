"""Short 3 de EUA vs IRA: Ormuz e o preco da comida no Brasil. Sem foto de pessoa reconhecivel."""
from ira_v import *
S = Short('bolso'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur
d1 = t0(1) - .14; d2 = L.corte(p(1, 'Por')); d3 = t0(2) - .14; d4 = L.corte(p(2, 'No')); d5 = t0(3) - .14; d6 = t0(4) - .14; d7 = L.corte(p(4, 'E', 3)); d8 = t0(5) - .14; d9 = t0(6) - .14; d10 = t0(7) - .14; d11 = L.corte(p(7, 'E', 2)) ; d12 = L.corte(p(7, 'quanto'))
ORM = (56.4, 26.5)
@S.plano(0, d1)
def abre(q):
    a = q.t(0, 'preço') - .2
    return Pas((0, VC('v_tomahawk2027', .95, q, .8, (.50, .5, 1.))), (a, FF('f_posto', q, (.42, .5, 1.02), (.34, .5, 1.16), y0=420, y1=1180))), J(SELO(180), TV('ESTA GUERRA', 620, .1, tam=130, t1=a - .04), LV('1º JAN 2027', 1130, .05, a - .05, sub='navio dos EUA na abertura do ataque', tam=50), LV('foto: posto em Mato Grosso, 2023', 330, a + .1, tam=34, co=CIN), TV('PODE MEXER NO PREÇO\nDA SUA COMIDA', 1060, a + .1, tam=104, co=AMB))
@S.plano(d1, d2)
def ormuz(q):
    m = MAPA(ORI, q, (54.5, 25.0, 15), (56.2, 25.0, 9), .18)
    return m, J(LV('ESTREITO DE ORMUZ', 300, q.t(1, 'Estreito') - .15, tam=76, co=AMB), PinoMapa(m, ORM, 'ORMUZ', .3, dx=-150, dy=170), PinoMapa(m, (54.6, 28.6), 'IRÃ', q.t(1, 'Irã') - .2, dx=40, dy=-90))
@S.plano(d2, d3)
def quinto(q):
    a = q.t(1, 'quinto') - .2
    def b(c, t):
        for i in range(5):
            u = sv(a - .5 + i * .08, a - .25 + i * .08, t)
            if u > 0: c.save(); c.translate(170 + i * 185, 720); c.scale(u, u); redondo(c, -70, -110, 140, 220, 22); c.set_source_rgba(*cor('#0e0d0c')); c.fill(); redondo(c, -62, -102, 124, 204, 18); c.set_source_rgba(*cor('#ffb42e' if i == 0 and t > a else '#6f6a5f')); c.fill(); [(c.rectangle(-62, y_, 124, 10), c.set_source_rgba(*cor('#0e0d0c', .55)), c.fill()) for y_ in (-45, 35)]; c.restore()
    return BO('f_petro2', q, .36, 9.), J(TV('1 EM CADA 5', 430, a, tam=150, co=AMB), Anim(b), TV('BARRIS DO MUNDO\nPASSAVA AQUI', 1010, q.t(1, 'petróleo') - .15, tam=88))
@S.plano(d3, d4)
def trava(q):
    m = MAPA(ORI, q, (56.2, 25.0, 9), (56.4, 25.4, 7.6), .22)
    return m, J(TV('2026', 270, .1, tam=160), PinoMapa(m, ORM, 'ORMUZ', -1., dx=-150, dy=170), CV('TRAVADO', 480, q.t(2, 'travou') - .05, tam=150, giro=-5.))
@S.plano(d4, d5)
def barril(q):
    a = q.t(2, 'cento') - .3
    return BO('f_petro2', q, .42, 7.), J(LV('NO PICO, EM 2026', 330, .1, tam=58), TV('MAIS DE', 480, a + .5, tam=90), Num(lambda t: 70 + 50 * ease((t - a) / .8), 540, 740, a - .1, tam=330, sub='DÓLARES O BARRIL', subtam=.18, fmt=lambda n: f'{int(round(n))}'))
@S.plano(d5, d6)
def diesel(q):
    a = q.t(3, 'vinte') - .3
    return FF('f_posto', q, (.40, .5, 1.02), (.32, .5, 1.2), y0=420, y1=1180), J(CARI(quando='DIESEL NO BRASIL', sub='nas 3 primeiras semanas de guerra, segundo a ANP', t0=.1), Num(lambda t: 20 * ease((t - a) / .7), 540, 700, a, tam=300, sub='NOS POSTOS', subtam=.18, fmt=lambda n: f'+{int(round(n))}%'), LV('foto: posto em Mato Grosso, 2023', 1160, .2, tam=34, co=CIN))
@S.plano(d6, d7)
def frete(q):
    return FF('f_caminhao', q, (.5, .5, 1.02), (.56, .55, 1.2), y0=420, y1=1180), J(CARI(quando='2014', sub='estrada entre o DF e Goiás', co=CIN), TV('DIESEL É CAMINHÃO', 500, .1, tam=96), TV('CAMINHÃO É FRETE', 1090, q.t(4, 'Caminhão') - .05, tam=96, co=AMB))
@S.plano(d7, d8)
def mercado(q):
    its = (('FEIJÃO', 0), ('ARROZ', 1), ('CARNE', 2), ('LEITE', 3)); a = q.t(4, 'preço') - .3
    return FF('f_soja2', q, (.5, .5, 1.02), (.45, .5, 1.16), y0=420, y1=1180), J(CARI(quando='2009', sub='colheita em Rondonópolis, MT', co=CIN), TV('O FRETE ESTÁ NO PREÇO', 480, a, tam=84), TV('DE QUASE TUDO', 1090, q.t(4, 'quase') - .1, tam=130, co=AMB))
@S.plano(d8, d9)
def adubo(q):
    a = q.t(5, 'oitenta') - .25; b = q.t(5, 'Golfo') - .9
    return FF('f_soja', q, (.5, .5, 1.02), (.58, .5, 1.18), y0=420, y1=1180), J(CARI(quando='ADUBO', sub='foto: lavoura em Mato Grosso, 2009', t0=.1), Num(lambda t: 80 * ease((t - a) / .7), 540, 660, a, tam=300, sub='OU MAIS DO ADUBO VEM DE FORA', subtam=.17, fmt=lambda n: f'{int(round(n))}%'), TV('PARTE VEM DO GOLFO', 1110, b, tam=82, co=AMB))
@S.plano(d9, d10)
def petro(q):
    return FF('f_refinaria', q, (.5, .5, 1.02), (.55, .5, 1.16), y0=420, y1=1180), J(CARI(quando='O OUTRO LADO', sub='foto: refinaria da Petrobras, 2014', t0=.05, co='#2f8f5b'), TV('PETRÓLEO CARO', 500, q.t(6, 'petróleo') - .1, tam=110), TV('ENGORDA O CAIXA DA\nPETROBRAS E DO GOVERNO', 1070, q.t(6, 'engorda') - .1, tam=74, co='#7be0a4'))
@S.plano(d10, d11)
def bolsos(q):
    a = q.t(7, 'ganha') - .1; b = q.t(7, 'perde') - .1
    return MESA('noite'), J(FI('UM BOLSO GANHA', 540, 400, a, ('Petrobras e governo',), co='#2f8f5b', w=860, tam=92, tl=56, letra='#ffffff', giro=-1.5), FI('O OUTRO PERDE', 540, 820, b, ('quem abastece', 'e quem vai ao mercado'), co=VRM, w=860, tam=92, tl=56, letra='#ffffff', giro=1.5))
@S.plano(d11, d12)
def novo(q):
    return VC('v_moab2027', 16.80, q, 2.65 / max(q.dur, 2.65), (.385, .54, 1.16)), J(CARI(), TV('NOVO ATAQUE AO IRÃ', 1110, .3, tam=96))
@S.plano(d12, TOT)
def fim(q):
    return FF('f_posto', q, (.36, .5, 1.1), (.34, .5, 1.24), y0=420, y1=1180), J(SELO(180), LV('foto: posto em Mato Grosso, 2023', 330, .05, tam=34, co=CIN), TV('QUANTO VAI\nCUSTAR?', 1050, .1, tam=150, co=AMB))
if __name__ == '__main__': roda(S)
