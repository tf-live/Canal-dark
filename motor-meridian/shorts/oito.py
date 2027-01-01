"""Short 1 do Projeto Meridian: os oito dias entre o acordo da SpaceX e Musk de pe em Quantico.
Uso: oito.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]
Sem foto de pessoa. A data nunca vai em cima de foto de arquivo: vai na mesa, na folhinha."""
from meridian_v import *
S = Short('oito'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur

d1 = L.corte(p(0, 'um'))         # um acordo que pode chegar
d2 = t0(1) - .14                 # Sem concorrencia
d3 = t0(2) - .14                 # Isso em 22 de setembro
d4 = t0(3) - .14                 # Oito dias depois
d5 = L.corte(p(3, 'que'))        # que Musk ficasse de pe (o "pediu" fica no plano anterior: sozinho na legenda, piscava 0,2 s)
d6 = L.corte(p(4, 'ele'))        # ele seria um dos lideres (o 'E anunciou:' fica em cima da plateia, com ele de pe)
d7 = L.corte(p(4, 'O'))          # O Projeto Meridian
d8 = t0(5) - .14                 # O acordo so veio a publico
d9 = t0(6) - .14                 # Mas atencao
d10 = t0(7) - .14                # Um funcionario do Pentagono
d11 = t0(8) - .14                # E que tudo pode ser encerrado
d12 = t0(9) - .14                # A SpaceX nao respondeu
d13 = t0(10) - .14               # Oito dias.
S.leg.parte(L, 0, 'a', 2)                           # o valor so acende junto com a voz (quebra antes do 'a': a letra sozinha piscava 8 quadros)
S.leg.parte(L, 3, 'que')
S.leg.parte(L, 10, 'nenhum')                       # o fecho acende em cima da fala
DOC = lambda: doc('ACORDO', 'compras experimentais', ('Pentágono e SpaceX', '', ''))
F22 = lambda x, y, e=1., g=-3., pe='2026': DIAF('SETEMBRO', 22, pe, x, y, e, g)
F30 = lambda x, y, e=1., g=3., pe='2026': DIAF('SETEMBRO', 30, pe, x, y, e, g)
def DOCC(y, e, x=540):
    """o papel do acordo ja com o carimbo SEM CONCORRENCIA que levou no plano `sem`: papel carimbado nao volta limpo"""
    return J(Cola(DOC(), x, y, -1., -2., e), CVF('SEM CONCORRÊNCIA', y + 50 * e / 1.22, tam=116, giro=-5., esc=e / 1.22, ref=480))

@S.plano(0, d1)
def abre(q):
    return FF('m_pentagono', q, (.50, .50, 1.0), (.50, .50, 1.07)), J(SELO(150), LV('O PENTÁGONO', 480, .12, sub='em foto de 2008', co=GOV, ts=.58, tam=50),
                 LV('SPACEX', 1120, q.t(0, 'Spêice') - .12, sub='empresa de Elon Musk', co=AMB, tam=64, ts=.56))

@S.plano(d1, d2)
def acordo(q):
    a = q.t(0, 'dois') - .10; b = q.t(0, 'pode') - .10
    return MESA(), J(Pousa(DOC(), 540, 430, .06, giro=-2., vivo=0., esc=1.22), TV('PODE CHEGAR A', 760, b, tam=84),
                     Num(lambda t: 2.84 * ease((t - a) / .9), 520, 960, a, tam=250, sub='BILHÕES DE DÓLARES', fmt=lambda n: f'{n:.2f}'.replace('.', ',')))

@S.plano(d2, d3)
def sem(q):
    a = q.t(1, 'Sem') - .05; b = q.t(1, 'sem', 2) - .05
    return MESA(), J(Cola(DOC(), 540, 430, -1., -2., 1.22), CV('SEM CONCORRÊNCIA', 480, a, tam=116, giro=-5.), CV('SEM ANÚNCIO', 860, b, tam=124, giro=4.))

@S.plano(d3, d4)
def dia22(q):
    a = q.t(2, 'vinte') - .10
    return MESA(), J(DIA('SETEMBRO', 22, '2026', 540, 640, .08, esc=1.9, giro=-2.), TV('O DIA DO ACORDO', 1110, a + .5, tam=76, co=AMB))

@S.plano(d4, d5)
def depois(q):
    a = q.t(3, 'Oito') - .08; b = q.t(3, 'dias') - .05
    return MESA(), J(F22(290, 450, 1.0), TV('8 DIAS\nDEPOIS', 450, a, tam=120, co=AMB, x=780, wmax=470), DIA('SETEMBRO', 30, '2026', 560, 930, b, esc=1.12, giro=3.))

@S.plano(d5, d6)
def depe(q):
    a = q.t(3, 'pé') - .30
    return MESA('noite'), J(LV('QUANTICO, VIRGÍNIA', 300, .10, sub='30 de setembro de 2026', co=GOV, ts=.6, tam=54), Anim(plateia(a, y=700, dx=140, dy=132, tam=60)),
                            LV('ELON MUSK', 500, a + .42, co=AMB, tam=64, x=540, de=(0, 30)), LV('PLATEIA DE MILITARES', 1200, q.t(3, 'plateia') - .12, co=CIN, tam=46))

@S.plano(d6, d7)
def estudo(q):
    g = q.t(4, 'guerra') - .12
    return MESA('noite'), J(TV('ELE SERIA', 185, .06, tam=60, co='#d8d2c4'), TV('UM DOS LÍDERES', 300, q.t(4, 'um') - .10, tam=104), TV('DE UM ESTUDO SOBRE', 430, q.t(4, 'estudo') - .12, tam=62, co='#d8d2c4'),
                            TV('A GUERRA\nDO FUTURO', 650, g, tam=150, co=AMB),
                            ICO('drone', 230, 960, g + .10, 200), ICO('robo', 520, 960, g + .25, 200), ICO('satelite', 810, 960, g + .40, 200))

@S.plano(d7, d8)
def meridian(q):
    return BO('m_pentagono2', q, .42, 9.), J(TV('PROJETO', 560, q.t(4, 'Projeto') - .10, tam=120), TV('MERIDIAN', 740, q.t(4, 'Merídian') - .08, tam=220, co=AMB))

@S.plano(d8, d9)
def dezembro(q):
    return MESA(), J(DOCC(380, .95), TV('VEIO A PÚBLICO', 610, q.t(5, 'veio') - .10, tam=110), DIA('DEZEMBRO', 29, '2026', 520, 1000, q.t(5, 'fim') - .10, esc=1.15, giro=3., faixa='#1f8a5b'))

@S.plano(d9, d10)
def atencao(q):
    a = q.t(6, 'não') - .06; b = q.t(6, 'ligando') - .10
    return MESA(), J(TV('ATENÇÃO', 250, q.t(6, 'atenção') - .10, tam=120, co=AMB), F22(290, 560, .95, -3., 'o acordo'), F30(790, 560, .95, 3., 'o anúncio'),
                     CV('NENHUM REGISTRO PÚBLICO', 870, a, tam=84, giro=-3.), TV('LIGA UMA COISA À OUTRA', 1040, b, tam=70))

@S.plano(d10, d11)
def diz(q):
    a = q.t(7, 'vários') - .12
    c0 = FI('O PENTÁGONO RESPONDE', 540, 600, .12, ('', ''), co=GOV, w=900, tam=66, tl=58, giro=-1.)
    c1 = FI('O PENTÁGONO RESPONDE', 540, 600, -1., ('vários fornecedores', 'foram consultados antes'), co=GOV, w=900, tam=66, tl=58, giro=-1.)
    return BO('m_pentagono', q, .40, 9.), J(Troca((0., c0), (a, c1)), LV('um funcionário do Pentágono', 880, q.t(7, 'funcionário') - .12, co=GOV, tam=46, x=540))

@S.plano(d11, d12)
def vinte(q):
    a = q.t(8, 'vinte') - .10; e = q.t(8, 'encerrado') - .12; d_ = q.t(8, 'depois') - .10
    # a barra do teto entra cedo, junto do "depois dos primeiros", para dar tempo de ler (exame de 01/01/2027); a fatia dos 20 milhoes acende com o numero
    return MESA(), J(DOCC(266, .78), CV('PODE SER ENCERRADO', 520, e, tam=96, giro=-4.), TV('DEPOIS DOS PRIMEIROS', 664, d_, tam=60, co='#d8d2c4'),
                     Num(lambda t: 20., 540, 838, a, tam=230, sub='MILHÕES DE DÓLARES', fmt=lambda n: '20'),
                     Fatia(d_ + .15, a + .35, 20 / 2837.71, y=1088, h=54), TV('TETO: 2,84 BILHÕES', 1186, d_ + .45, tam=50, co='#d8d2c4'))

@S.plano(d12, d13)
def spacex(q):
    return FF('m_falcon2', q, (.42, .50, 1.0), (.42, .50, 1.07)), J(LV('FOGUETE DA SPACEX', 480, .10, sub='lançamento na Flórida, em julho de 2026', co=AMB, ts=.58, tam=50),
                 CV('NÃO RESPONDEU', 1010, q.t(9, 'não') - .05, tam=120, giro=-4.))

@S.plano(d13, TOT)
def fim(q):
    a = q.t(10, 'Oito') - .08; n = q.t(10, 'nenhum') - .10
    return MESA(), J(SELO(150, sub='situação em 31 de dezembro de 2026'), F22(300, 500, .92, -3., 'o acordo'), F30(780, 500, .92, 3., 'o anúncio'),
                     TV('8 DIAS', 850, a, tam=220, co=AMB), TV('NENHUM DOCUMENTO PÚBLICO\nLIGA UMA COISA À OUTRA', 1090, n, tam=62))

if __name__ == '__main__': roda(S)
