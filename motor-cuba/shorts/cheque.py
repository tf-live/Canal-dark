"""Short 1 de EUA vs Cuba: o aluguel de Guantanamo que Cuba nao desconta.
Uso: cheque.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]"""
from cuba_v import *
S = Short('cheque'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur

K = L.corte                      # corta ate 0,14 s antes da palavra, mas nunca em cima do resto da fala anterior (medido no som)
c1 = K(p(0, 'E', 3))             # E pagam aluguel
c2 = K(t0(1))                    # E o aluguel da base
c3 = K(p(1, 'Contrato'))
c4 = K(t0(2))                    # Hoje
c6 = K(t0(3))                    # So que Cuba
c7 = K(p(3, 'Pra'))              # Pra ela
c8 = K(t0(4))                    # Fidel
c9 = K(p(4, 'só'))               # so um cheque
c10 = K(t0(5))                   # Os outros
c11 = K(t0(6))                   # E vinham
c12 = K(t0(7))                   # O contrato
c13 = K(p(7, 'Só'))              # So acaba
c14 = K(t0(8))                   # Um paga
ANOS = tuple(range(1974, 2005, 3))                 # US$ 4.085 vale de 1974 para ca; Fidel mostrou a gaveta em 2007 e morreu em 2016: na gaveta dele, so cheque ate 2004
S.leg.parte(L, 3, 'não')                           # a virada: "nao desconta." so acende junto com a voz
S.leg.parte(L, 7, 'não')                           # "nao tem prazo." tambem
S.leg.parte(L, 4, 'confusão')                      # e o "por confusao"
S.leg.fora = [(c14, TOT)]
CHQ = dict(x=540, y=690, de=(0, -160), giro=2., vivo=0.)

@S.plano(0, c1)
def abre(q):
    m_ = MAPA(NOI, q, (-81.3, 23.0, 6.9), (-81.7, 23.0, 6.2), 0.)
    return m_, J(Apaga(m_, 'havana'), Apaga(m_, (-81.40, 23.10), rx=.50, ry=.14, dn=.05), AcendePais(m_, 'CUB', -1., co=(7, 10, 19), f=.95, borda=2), Vert(.30, .34),
                 SELO(178), LV('28 DE DEZEMBRO DE 2026', 296, .12, tam=54, co=CIN), Pin(m_, 'miami', 'FLÓRIDA', -200, 90, q.t(0, 'os') - .1, co=CIN, tam=44),
                 Pin(m_, 'havana', 'HAVANA', -150, -130, q.t(0, 'em') - .06, co=AMB, tam=60))

@S.plano(c1, c2)
def aluguel(q):
    # o cheque do gancho entra em branco: de que aluguel se trata e quanto e, a voz so diz depois
    return MESA(), J(Pousa(cheque_g(2026, valor='', linha='', rodape=''), 540, 700, .05, de=(0, -160), giro=-3., vivo=0.), TV('ALUGUEL', 330, q.t(0, 'aluguel') - .1, co=AMB), LV('TODO ANO', 1050, q.t(0, 'todo') - .1))

@S.plano(c2, c3)
def base(q):
    return Foto('c_gtmo1', q.dur, (.58, .50, 1.0), (.63, .50, 1.10), brilho=1.02), J(Vert(.36, .36), LV('BASE NAVAL DE GUANTÁNAMO', 1090, q.t(1, 'base') - .15, sub='dos Estados Unidos, dentro de Cuba'))

@S.plano(c3, c4)
def contrato(q):
    return MESA(), J(Pousa(papel_g('CONTRATO DE ALUGUEL', 'Guantánamo · 1903'), 540, 600, .05, de=(0, -140), giro=1.5, vivo=0.), TV('US$ 2 MIL', 1000, q.t(1, 'dois') - .1, co=AMB, tam=136), LV('POR ANO, EM OURO', 1140, q.t(1, 'por') - .1))

@S.plano(c4, c6)
def hoje(q):
    n = q.t(2, 'Não') - .12; v = q.t(2, 'quatro') - .06; pa = q.t(2, 'por') - .10
    # o cheque volta com o motivo escrito (a voz ja disse) e o valor entra na hora em que e falado
    return MESA(), J(Troca((0., Pousa(cheque_g(2026, valor='', rodape=''), CHQ['x'], CHQ['y'], .04, **{k: CHQ[k] for k in ('de', 'giro', 'vivo')})),
                           (v, Pousa(cheque_g(2026, rodape=''), CHQ['x'], CHQ['y'], -5., **{k: CHQ[k] for k in ('de', 'giro', 'vivo')})),
                           (pa, Pousa(cheque_g(2026), CHQ['x'], CHQ['y'], -5., **{k: CHQ[k] for k in ('de', 'giro', 'vivo')}))),
                     TV('HOJE', 330, q.t(2, 'Hoje') - .1), LV('POR ANO', 1050, pa, t1=n),
                     LV('MENOS DE R$ 2 MIL POR MÊS', 1060, n + .10, sub='no câmbio de dezembro de 2026', ts=.82))

@S.plano(c6, c7)
def nao(q):
    return MESA(), J(Pousa(cheque_g(2026), CHQ['x'], CHQ['y'], -5., **{k: CHQ[k] for k in ('de', 'giro', 'vivo')}), TV('HOJE', 330, -1., t1=.12), CV('CUBA NÃO DESCONTA', 700, q.t(3, 'não') - .16, tam=112))

@S.plano(c7, c8)
def ilegal(q):
    return FotoF(B.acha_midia('c_gtmo_portao'), q.dur, (.5, .52, 1.), (.5, .52, 1.07), y0=300, y1=1240), J(Vert(.28, .30), LV('PARA CUBA: OCUPAÇÃO ILEGAL', 1110, q.t(3, 'ocupação') - .12, co=CUB, tam=54))

@S.plano(c8, c9)
def fidel(q):
    return Foto('c_fidel59', q.dur, (.50, .42, 1.0), (.50, .41, 1.08)), J(Vert(.28, .38), LV('FIDEL CASTRO', 1090, .10, sub='em 1959', co=CUB))

@S.plano(c9, c10)
def c59(q):
    return MESA(), J(Pousa(cheque_g(1959, valor=''), 540, 690, .04, de=(0, -160), giro=-2.5, vivo=0.), TV('SÓ UM', 330, .06, co=AMB),
                     CV('DESCONTADO', 720, q.t(4, 'descontado') - .16, tam=92, giro=-9., co='#2f5d46', x=600),
                     LV('O DE 1959', 1040, q.t(4, 'mil') - .25), LV('POR CONFUSÃO', 1160, q.t(4, 'confusão') - .1, co=CUB))

@S.plano(c10, c11)
def gaveta(q):
    return MESA(), J(GavetaV(pilha(ANOS, .50, .11), cy=610, entra=.02), LV('OS OUTROS: NA GAVETA', 1160, q.t(5, 'gaveta') - .15))

@S.plano(c11, c12)
def nome(q):
    return MESA(), J(Pousa(cheque_g(1989), 540, 660, .04, de=(0, -160), giro=2., vivo=0.), TV('EM NOME DO', 320, q.t(6, 'nome') - .2, tam=96), LV('TESOUREIRO-GERAL DA REPÚBLICA', 1020, q.t(6, 'tesoureiro') - .12, tam=54),
                     CV('CARGO EXTINTO', 660, q.t(6, 'deixou') - .16, tam=104, giro=-5.))

@S.plano(c12, c13)
def prazo(q):
    return MESA(), J(Pousa(papel_g('CONTRATO DE ALUGUEL', 'Guantánamo · 1903'), 540, 600, -5., de=(0, -140), giro=1.5, vivo=0.), CV('SEM PRAZO', 690, q.t(7, 'não') - .16, tam=132, giro=-6.))

@S.plano(c13, c14)
def acaba(q):
    return Foto('c_gtmo3', q.dur, (.42, .50, 1.0), (.50, .50, 1.08)), J(Vert(.34, .38), TV('SÓ ACABA SE', 330, .08, tam=100), LV('OS DOIS QUISEREM', 1005, q.t(7, 'os') - .12), LV('OU OS AMERICANOS SAÍREM', 1120, q.t(7, 'ou') - .1, co=CIN))

@S.plano(c14, TOT)
def fim(q):
    # o resumo em tres gestos: o cheque do ano pousa (sem ano: e o de todo ano), o carimbo de Cuba cai no "nao", e a ultima linha fecha
    a = q.t(8, 'Um') - .1; b = q.t(8, 'O') - .1; n = q.t(8, 'não') - .16; c = q.t(8, 'E') - .1
    return MESA(), J(Pousa(cheque_g(''), 540, 600, a, de=(0, -160), giro=-2.5, vivo=0.), CV('CUBA NÃO DESCONTA', 615, n, tam=112), TV('UM PAGA.', 1100, a + .04, tam=92),
                     TV2('O OUTRO', 'NÃO ACEITA.', 1215, b, n + .10, tam=92), TV('E NINGUÉM SAI.', 1345, c, tam=120, co=AMB))

if __name__ == '__main__': roda(S)
