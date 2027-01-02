"""Short 2 de EUA vs IRA: 47 ou 73 anos. Fotos de epoca com a data delas; nenhum retrato de lider."""
from ira_v import *
S = Short('datas'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur
AZ47, VD73 = '#4a86e8', '#21a086'
d1 = L.corte(p(0, 'Estados')); d2 = t0(1) - .14; d3 = L.corte(p(1, 'estudantes')); d4 = L.corte(p(1, 'cinquenta')); d5 = t0(2) - .14; d6 = L.corte(p(2, 'Em')); d7 = L.corte(p(2, 'tinha')); d8 = t0(3) - .14; d9 = p(3, 'CIA') - .20; d10 = t0(4) - .14; d11 = t0(5) - .14; d12 = t0(6) - .14; d13 = t0(7) - .14
def AP(arq, q, de, para, **k): f = FF(arq, q, de, para, **k); return f
def barras(t47, t73, vivo=0., x0=150, x1=930, y=620):
    """os dois prazos, na mesma escala e terminando juntos em 2027: 73 anos desde 1953/54 e 47 desde 1979 (como cada lado conta)"""
    def f(c, t):
        esc = (x1 - x0) / 74.
        for n, ta, yy, co in ((73, t73, y, VD73), (47, t47, y + 170, AZ47)):
            u = ease((t - ta) / .7) if t > ta else 0.
            if u <= 0: continue
            L_ = n * esc * u; redondo(c, x1 - L_ - 6, yy - 6, L_ + 12, 92, 14); c.set_source_rgba(*cor('#0e0d0c')); c.fill(); redondo(c, x1 - L_, yy, L_, 80, 10); c.set_source_rgba(*cor(co)); c.fill()
    return f
@S.plano(0, d1)
def abre(q):
    a = q.t(0, 'Quarenta') - .05; b = q.t(0, 'setenta') - .1
    return MESA('noite'), J(SELO(180), TV('47', 470, max(.02, a - .05), tam=250, co=AZ47, x=255), TV('OU', 490, b - .35, tam=84, x=500), TV('73?', 470, b, tam=250, co=VD73, x=795), TV('ANOS', 700, .3, tam=120))
@S.plano(d1, d2)
def discorda(q):
    return BO('f_79a', q, .38, 9.), J(SELO(180), TV('ESTADOS UNIDOS E IRÃ\nNÃO CONCORDAM', 400, .1, tam=84), TV('QUANDO COMEÇOU\nA BRIGA?', 740, q.t(0, 'quando') - .15, tam=128, co=AMB))
@S.plano(d2, d3)
def trump(q):
    b = q.t(1, 'mil') - .1
    return MESA('noite'), J(DIA('JANEIRO', 1, '2027', 540, 420, .1, esc=1.35, giro=-3., t1=q.t(1, 'citou') - .15), LV('O PRESIDENTE DOS EUA CITOU', 260, q.t(1, 'citou') - .1, tam=50, co=GOV), TV('47 ANOS', 520, q.t(1, 'quarenta') - .08, tam=250, co=AZ47), TV('DESDE 1979', 800, b, tam=130))
@S.plano(d3, d4)
def embaixada(q):
    return FF('f_79a', q, (.30, .45, 1.10), (.27, .40, 1.28), y0=420, y1=1180), J(CARI(quando='NOVEMBRO DE 1979', sub='embaixada dos Estados Unidos em Teerã', co=CIN), TV('ESTUDANTES IRANIANOS\nINVADEM A EMBAIXADA', 1090, .35, tam=72))
@S.plano(d4, d5)
def refens(q):
    a = q.t(1, 'cinquenta') - .1; b = q.t(1, 'quatrocentos') - .1
    return BO('f_79c', q, .36, 9.), J(Num(lambda t: 52, 540, 430, a, tam=300, sub='AMERICANOS REFÉNS', subtam=.19), Num(lambda t: 444 * ease((t - b) / .7), 540, 880, b, tam=300, sub='DIAS', subtam=.20))
@S.plano(d5, d6)
def antes(q):
    return MESA('noite'), J(LV('O GOVERNO DO IRÃ', 330, .15, tam=64, co=IRA_), TV('COMEÇA A CONTA\nANTES', 620, q.t(2, 'começa') - .15, tam=130, co=AMB))
@S.plano(d6, d7)
def moss(q):
    return FF('f_53a', q, (.5, .5, 1.0), (.42, .42, 1.18), y0=420, y1=1180), J(CARI(quando='AGOSTO DE 1953', sub='manifestação em Teerã', co=CIN), LV('MOHAMMAD MOSSADEGH', 1100, q.t(2, 'Mohammad') - .15, sub='primeiro-ministro do Irã', tam=58, co=IRA_))
@S.plano(d7, d8)
def oleo(q):
    return FF('f_abadan', q, (.5, .5, 1.0), (.6, .5, 1.18), y0=420, y1=1180), J(CARI(quando='1951', sub='refinaria de Abadan, no Irã', co=CIN), TV('O PETRÓLEO SAI DA MÃO\nDOS BRITÂNICOS', 1090, .25, tam=72))
@S.plano(d8, d9)
def golpe(q):
    return FF('f_53b', q, (.62, .5, 1.02), (.66, .5, 1.12), y0=420, y1=1180), J(CARI(quando='19 AGOSTO 1953', sub='tanques em Teerã', co=CIN), CV('DERRUBADO', 1080, q.t(3, 'derrubado') - .05, tam=130, giro=-4.))
@S.plano(d9, d10)
def cia(q):
    a = .05; b = q.t(3, 'serviço') - .1
    return BO('f_53c', q, .36, 9.), J(TV('COM AJUDA DE', 290, .02, tam=70), FI('CIA', 540, 490, a, ('serviço secreto americano',), co=GOV, w=800, tam=110, tl=52, letra='#ffffff', giro=-1.5), FI('MI6', 540, 890, b, ('serviço secreto britânico',), co=CIN, w=800, tam=110, tl=52, giro=1.5))
@S.plano(d10, d11)
def teoria(q):
    a = q.t(4, 'Não') - .05; b = q.t(4, 'reconheceu') - .15
    return BO('f_53c', q, .30, 9.), J(TV('TEORIA DA\nCONSPIRAÇÃO?', 430, .1, tam=120), CV('NÃO', 720, a, tam=190, giro=-5.), LV('A PRÓPRIA CIA RECONHECEU', 960, b, sub='em 2013, sessenta anos depois', tam=52, co=GOV))
@S.plano(d11, d12)
def conta(q):
    a = .15; b = q.t(5, 'governo') - .1; c = q.t(5, 'mil') - .1; d = q.t(5, 'mil', 2) - .1
    return MESA('noite'), J(Anim(barras(a, b)), TV('DESDE 1979', 830, c, tam=58, x=640), TV('DESDE 1953', 660, d, tam=58, x=540), LV('TRUMP', 950, a, tam=56, co=AZ47), LV('GOVERNO DO IRÃ', 520, b, tam=56, co=VD73), TV('2027', 400, .1, tam=84, x=840))
@S.plano(d12, d13)
def espelho(q):
    a = q.t(6, 'resposta') - .15; b = q.t(6, 'agressão') - .15
    return VF('v_tomahawk2027', 1.0, q, .55, 1.5, yc=800), J(CARI(quando='1º JAN 2027', sub='navio dos EUA na abertura do ataque'), TV('RESPOSTA,\nPRA QUEM ATIRA', 500, a, tam=84), TV('AGRESSÃO,\nPRA QUEM RECEBE', 1080, b, tam=84, co='#ff6a55'))
@S.plano(d13, TOT)
def fim(q):
    a = q.t(7, 'quando') - .2
    return MESA('noite'), J(SELO(180), TV('ESSA GUERRA\nCOMEÇOU QUANDO?', 560, .25, tam=118, co=AMB), TV('1953', 860, a, tam=130, co=VD73, x=250), TV('OU 1979?', 860, a + .25, tam=130, co=AZ47, x=745, wmax=560), LV('COMENTE AQUI EMBAIXO', 1130, a + .6, tam=50, co=CIN))
if __name__ == '__main__': roda(S)
