"""Short 2 de EUA vs Cuba: os 1.200 charutos de Kennedy antes do embargo.
Uso: charutos.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]"""
from cuba_v import *
S = Short('charutos'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur

d1 = p(0, 'Na') - .14            # Na manha seguinte
d2 = t0(1) - .14                 # Fevereiro de 1962
d3 = p(1, 'John') - .14          # John Kennedy chama
d4 = t0(2) - .14                 # Uns mil charutos
d5 = t0(3) - .14                 # O assessor corre
d6 = p(3, 'E') - .14             # E volta com 1.200
d7 = t0(4) - .14                 # Kennedy ouve o numero
d8 = t0(5) - .14                 # Era o decreto
d9 = t0(6) - .14                 # Dali em diante
d10 = p(6, 'Nem') - .14          # Nem charuto
d11 = t0(7) - .14                # Quem contou
d12 = t0(8) - .14                # Sessenta e quatro anos
d13 = t0(9) - .14                # Primeiro o estoque
S.leg.parte(L, 3, '1.200')                         # o resultado da contagem so acende junto com a voz
S.leg.parte(L, 8, 'continua')                      # "continua de pe." acende junto com a voz e com o carimbo
S.leg.parte(L, 5, 'do')                            # "do embargo total a Cuba." acende em cima da fala, sem a folga de costume
S.leg.fora = [(d13, TOT)]
DEC = lambda k=1.55: papel_g('EMBARGO TOTAL', 'a Cuba · fevereiro de 1962', k)

@S.plano(0, d1)
def abre(q):
    # rosto fechado: a foto sobe (apoiada no pe) para o queixo ficar acima da plaquinha, e a plaquinha desce
    return Foto('c_kennedy_pres', q.dur, (.50, 1., 1.12), (.50, 1., 1.18)), J(Vert(.40, .38), SELO(128), TV2('MIL CHARUTOS', 'CUBANOS', 264, q.t(0, 'mil') - .1, q.t(0, 'cubanos') - .1, tam=124, co=AMB, co2='#ffffff'),
                 LV('JOHN KENNEDY', 1172, .15, sub='presidente dos Estados Unidos', co=EUA))

@S.plano(d1, d2)
def proibiu(q):
    a = q.t(0, 'proibiu') - .16
    return MESA(), J(TV('NA MANHÃ SEGUINTE', 360, .08, tam=92), Charutos(lambda t: 15 * min(1., max(0., (t + .2) / .5)), y0=620, maxi=15), CV('PROIBIDOS', 740, a, tam=150, giro=-6.))

@S.plano(d2, d3)
def fev(q):
    return MESA(), J(TV('FEVEREIRO', 600, q.t(1, 'Fevereiro') - .1, tam=150), TV('DE 1962', 790, q.t(1, 'mil') - .12, tam=200, co=AMB))

@S.plano(d3, d4)
def assessor(q):
    return Foto('c_salinger62r', q.dur, (.55, .62, 1.0), (.58, .66, 1.12)), J(Vert(.30, .38), LV('PIERRE SALINGER', 1090, q.t(1, 'assessor') - .15, sub='assessor de imprensa de Kennedy', co=EUA),
                 TV('PEDIDO URGENTE', 330, q.t(1, 'pedido') - .1, tam=104, co=AMB))

@S.plano(d4, d5)
def pedido(q):
    a = q.t(2, 'mil') - .15
    return MESA(), J(TV('UNS MIL', 330, a, tam=190, co=AMB), Charutos(lambda t: 18 * min(1., max(0., (t - a) / 1.1)), y0=540, maxi=18), LV('PRA AMANHÃ DE MANHÃ', 1100, q.t(2, 'Pra') - .1))

@S.plano(d5, d6)
def lojas(q):
    return Foto('c_capitolio', q.dur, (.50, .50, 1.0), (.50, .48, 1.08)), J(Vert(.34, .38), LV('WASHINGTON', 1090, q.t(3, 'Washington') - .2, co=EUA))

@S.plano(d6, d7)
def volta(q):
    m = q.t(3, 'mil') + .04          # a contagem corre enquanto ele "volta" e fecha em 1.200 junto com a voz
    return MESA(), J(Charutos(lambda t: 24 * min(1., max(0., (t + .1) / .9)), y0=620, maxi=24), Num(lambda t: 1200 * ease((t - .12) / (m - .12)), 540, 330, .08, tam=250, sub='CHARUTOS'))

g1 = L.corte(p(4, 'abre'))       # abre a gaveta: o corte cai no respiro depois de "numero,", nao em cima da palavra
@S.plano(d7, g1)
def ouve(q):
    return Foto('c_kennedy_pres', q.dur, (.50, .50, 1.22), (.50, .51, 1.32)), J(Vert(.30, .40))      # o queixo fica acima da legenda

@S.plano(g1, d8)
def gaveta(q):
    b = q.t(4, 'tira') - .12
    return MESA(), J(GavetaV(((folha_g(520, 310), 0, 60, -4, -1.),), cy=640, entra=.02), Pousa(folha_g(), 540, 620, b, de=(0, 150), giro=0., vivo=0.))

@S.plano(d8, d9)
def decreto(q):
    a = q.t(5, 'assina') - .05; e = q.t(5, 'embargo') - .24          # o papel vira em cima da palavra: o titulo fica legivel junto com "embargo"
    return MESA(), J(Vira(folha_g(), DEC(), 540, 620, e), Risco(*ASS, a, a + .85), CV('ASSINADO', 1050, a + .95, tam=110, giro=-5.))

@S.plano(d9, d10)
def nenhum(q):
    return Foto('c_baia', q.dur, (.30, .50, 1.0), (.36, .50, 1.08)), J(Vert(.40, .40), TV('NENHUM PRODUTO', 300, q.t(6, 'nenhum') - .1, tam=112), TV('CUBANO', 430, q.t(6, 'cubano') - .1, tam=128, co=AMB),
                 LV('ENTRAVA NOS ESTADOS UNIDOS', 1090, q.t(6, 'entrava') - .12, co=EUA, tam=52))

@S.plano(d10, d11)
def nem(q):
    return MESA(), J(Charutos(15, y0=620, maxi=15), CV('NEM CHARUTO', 740, q.t(6, 'charuto') - .18, tam=140, giro=-6.))

@S.plano(d11, d12)
def contou(q):
    return Foto('c_salinger', q.dur, (.50, .40, 1.0), (.50, .38, 1.10)), J(Vert(.30, .38), LV('PIERRE SALINGER', 1090, .12, sub='em 1970', co=EUA, ts=.62))

@S.plano(d12, d13)
def anos(q):
    a = q.t(8, 'Sessenta') - .1; c = q.t(8, 'continua') - .16
    return MESA(), J(Pousa(dec_ass(1.25), 540, 720, -5., giro=0., vivo=0.),
                     Num(lambda t: 1962 + 64 * ease((t - a) / 1.5), 540, 300, a - .05, tam=210, fmt=lambda n: str(int(round(n)))), CV('CONTINUA DE PÉ', 1080, c, tam=104, giro=-4.))

@S.plano(d13, TOT)
def fim(q):
    a = q.t(9, 'Primeiro') - .1; b = q.t(9, 'Depois') - .1
    return MESA(), J(Charutos(12, y0=250, maxi=12), TV('PRIMEIRO O ESTOQUE.', 560, a, tam=96), Cola(dec_ass(1.0), 540, 860, b - .05, giro=-2.), TV('DEPOIS A LEI.', 1170, b, tam=124, co=AMB))

if __name__ == '__main__': roda(S)
