"""Short 2 do Projeto Meridian: as duas vezes em que o Brasil aparece na historia (a Starlink no ceu e a mina de Minacu no chao).
Uso: brasil.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]
Sem foto de pessoa. A data nunca vai em cima de foto de arquivo."""
from meridian_v import *
S = Short('brasil'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur

d1 = L.corte(p(0, 'dizer'))      # dizer como vai ser a guerra do futuro
d2 = L.corte(p(0, 'E'))          # E o Brasil aparece duas vezes
d3 = t0(1) - .14                 # A primeira e no ceu
d4 = L.corte(p(1, 'passou'))     # passou de 1 milhao de assinantes
d5 = t0(2) - .14                 # O Brasil e o segundo maior mercado
d6 = t0(3) - .14                 # A segunda nao tem Musk
d8 = L.corte(p(3, 'a', 2))       # a unica do pais
d9 = t0(4) - .14                 # Terra rara vira ima
d11 = t0(5) - .14                # Em setembro de 2026
d12 = t0(6) - .14                # E a producao da primeira fase
d13 = L.corte(p(6, 'uma'))       # uma empresa em que o Pentagono prometeu investir
d14 = t0(7) - .14                # Uma vez no ceu
S.leg.parte(L, 0, 'duas')
def _puxa(leg, palavra):
    """a palavra que ficou sozinha na legenda puxa a primeira do pedaco seguinte: "duas" / "vezes nessa historia." vira "duas vezes" / "nessa historia." """
    for i, it in enumerate(leg.it):
        if len(it[2]) == 1 and it[2][0].lower().strip('.,:;!?') == palavra and i + 1 < len(leg.it) and leg.it[i + 1][4] == it[4] and len(leg.it[i + 1][2]) > 2:
            nx = leg.it[i + 1]; it[2] = tuple(it[2]) + tuple(nx[2][:1]); it[3] = tuple(it[3]) + tuple(nx[3][:1]); nx[2] = tuple(nx[2][1:]); nx[3] = tuple(nx[3][1:]); nx[0] = nx[3][0] - .02; it[1] = nx[0] - .001; return
    raise KeyError(palavra)
_puxa(S.leg, 'duas')
S.leg.parte(L, 6, '750')                           # o valor so acende junto com a voz
BR = (-54., -15.)
def brasil(q, w0=60., w1=54., esc=.30, f=.44, t_ac=-1.):
    m_ = Mapa(MUN, (0, *BR, w0), (q.dur, *BR, w1), escuro=esc); return m_, AcendePais(m_, 'BRA', t_ac, co=T_VD, f=f)

@S.plano(0, d1)
def abre(q):
    return FF('m_pentagono2', q, (.46, .52, 1.0), (.46, .52, 1.07)), J(SELO(150), LV('O PENTÁGONO', 480, .12, sub='em foto de 2003', co=GOV, ts=.58, tam=50),
                 LV('ELON MUSK', 1120, q.t(0, 'Elon') - .12, sub='chamado pra ajudar numa missão', co=AMB, tam=64, ts=.52))

@S.plano(d1, d2)
def guerra(q):
    g = q.t(0, 'guerra') - .12
    return MESA('noite'), J(TV('COMO VAI SER', 330, .06, tam=90), TV('A GUERRA\nDO FUTURO', 580, g, tam=160, co=AMB),
                            ICO('drone', 230, 920, g + .10, 210), ICO('robo', 520, 920, g + .25, 210), ICO('satelite', 810, 920, g + .40, 210))

@S.plano(d2, d3)
def duas(q):
    m_, ac = brasil(q, t_ac=.10)
    return m_, J(ac, TV('O BRASIL', 320, q.t(0, 'Brasil') - .10, tam=170, co='#ffffff'), TV('2 VEZES', 1090, q.t(0, 'duas') - .10, tam=190, co=AMB))

@S.plano(d3, d4)
def ceu(q):
    m_, ac = brasil(q, 54., 50., .55, .30)
    return m_, J(ac, Sats(t0=q.t(1, 'céu') - .25), TV('1', 300, q.t(1, 'primeira') - .10, tam=200, co=AMB, x=250), TV('NO CÉU', 300, q.t(1, 'céu') - .10, tam=150, x=640, wmax=600),
                 LV('STARLINK', 1110, q.t(1, 'Starlink') - .12, sub='da SpaceX, de Elon Musk', co=AMB, tam=70, ts=.50))

@S.plano(d4, d5)
def milhao(q):
    m_, ac = brasil(q, 50., 47., .62, .30)
    return m_, J(ac, Sats(t0=-1., ini=d4 - d3), TV('MAIS DE', 330, q.t(1, 'passou') - .10, tam=84), TV('1 MILHÃO', 520, q.t(1, 'um') - .10, tam=230, co=AMB),
                 TV('DE ASSINANTES NO BRASIL', 710, q.t(1, 'assinantes') - .10, tam=70), TV('em outubro de 2026', 800, q.t(1, 'assinantes') - .02, tam=46, co='#d8d2c4'))

@S.plano(d5, d6)
def segundo(q):
    b = q.t(2, 'segundo') - .12
    return MESA(), J(TV('MERCADOS DA STARLINK', 290, .10, tam=88), TV('NO MUNDO', 400, .22, tam=60, co='#d8d2c4'), Anim(podio(.15, b, y=1190, w=400, h1=590, h2=420)),
                     TV('1º', 730, .40, tam=170, x=326, wmax=360), TV('ESTADOS\nUNIDOS', 1020, .50, tam=70, x=326, wmax=360),
                     TV('2º', 900, b + .30, tam=170, x=754, wmax=360), TV('BRASIL', 1080, b + .40, tam=84, x=754, wmax=360))

@S.plano(d6, d8)
def goias(q):
    # o Brasil inteiro, com o alfinete no lugar da mina: quem nao conhece a regiao ve onde ela fica (exame de 01/01/2027).
    # u usa o SEGUNDO "tem" da fala ("Tem uma mina"): com o primeiro, o "2 / NAO TEM MUSK" sumia em 9 quadros
    m_ = Mapa(MUN, (0, *BR, 50.), (q.dur, -52., -15., 42.), escuro=.45); ac = AcendePais(m_, 'BRA', -1., co=T_VD, f=.34); a = q.t(3, 'Minaçu') - .25; u = q.t(3, 'mina') - .22
    # o "2" fica o plano inteiro, como o "1" do primeiro topico; ao lado dele, "NAO TEM MUSK" da lugar a "UMA MINA" quando a voz chega na mina
    return m_, J(ac, TV('2', 300, q.t(3, 'segunda') - .10, tam=200, co=AMB, x=250), TV('NÃO TEM\nMUSK', 320, q.t(3, 'não') - .10, tam=110, x=650, wmax=560, t1=u),
                 TV('UMA MINA', 300, u + .12, tam=150, x=700, wmax=500), Pin(m_, 'minacu', 'MINAÇU', -70, 180, a, co=AMB, tam=70, sub='Goiás'))

@S.plano(d8, d9)
def unica(q):
    # a foto aerea da cidade saiu (a data dela nao fecha: a ficha diz 2024 e o nome do arquivo, janeiro de 2023). No lugar, a regiao vista do satelite
    m_ = MAPA(GOI, q, (-48.9, -14.6, 6.6), (-48.25, -13.65, 3.6), .10)
    return m_, J(TV('A ÚNICA DO PAÍS', 290, q.t(3, 'única') - .10, tam=116), Pin(m_, 'minacu', 'MINAÇU', 150, -170, .10, co=AMB, tam=70, sub='Goiás'),
                 LV('TERRAS RARAS', 1110, q.t(3, 'terras') - .12, sub='em escala comercial', co=AMB, tam=70, ts=.50))

@S.plano(d9, d11)
def ima(q):
    i = q.t(4, 'ímã') - .10; a, b, c_ = q.t(4, 'motor') - .10, q.t(4, 'robô') - .10, q.t(4, 'equipamento') - .10
    return MESA(), J(TV('TERRA RARA', 290, q.t(4, 'Terra') - .10, tam=120), ICO('ima', 300, 510, i, 240), TV('VIRA ÍMÃ', 510, q.t(4, 'vira') - .10, tam=104, co=AMB, x=700, wmax=520),
                     ICO('engrenagem', 200, 830, a, 240), TV('MOTOR', 1010, a + .10, tam=62, x=200, wmax=300),
                     ICO('robo', 520, 830, b, 240), TV('ROBÔ', 1010, b + .10, tam=62, x=520, wmax=300),
                     ICO('tanque', 840, 830, c_, 240), TV('MILITAR', 1010, c_ + .10, tam=62, x=840, wmax=240))

@S.plano(d11, d12)
def dono(q):
    a = q.t(5, 'passou') - .12; b = q.t(5, 'empresa') - .05   # a segunda linha da ficha so entra com a voz
    c0 = FI('A MINA MUDOU DE DONO', 530, 1010, a, ('passou pro controle', ''), co=AMB, w=840, tam=64, tl=50, giro=-1.)
    c1 = FI('A MINA MUDOU DE DONO', 530, 1010, -1., ('passou pro controle', 'de uma empresa americana'), co=AMB, w=840, tam=64, tl=50, giro=-1.)
    return MESA(), J(DIA('SETEMBRO', 3, '2026', 540, 540, .08, esc=1.5, giro=-2.), Troca((a, c0), (b, c1)))

@S.plano(d12, d13)
def quinze(q):
    a = q.t(6, 'quinze') - .10
    return MESA(), J(TV('A PRODUÇÃO DA 1ª FASE', 320, .06, tam=84), TV('JÁ TEM COMPRADOR', 470, q.t(6, 'comprador') - .10, tam=100, co=AMB),
                     Num(lambda t: 15 * ease((t - a) / .6), 540, 800, a, tam=320, sub='ANOS', subtam=.30))

@S.plano(d13, d14)
def pent750(q):
    a = q.t(6, 'setecentos') - .10
    return BO('m_pentagono', q, .40, 9.), J(TV('UMA EMPRESA EM QUE', 200, .06, tam=58, co='#d8d2c4'), TV('O PENTÁGONO', 330, q.t(6, 'Pentágono') - .10, tam=120), TV('PROMETEU INVESTIR', 480, q.t(6, 'prometeu') - .10, tam=80, co='#d8d2c4'),
                 Num(lambda t: 750 * ease((t - a) / .9), 540, 770, a, tam=300, sub='MILHÕES DE DÓLARES'))

@S.plano(d14, TOT)
def fim(q):
    m_, ac = brasil(q, 52., 48., .42, .40); c_ = q.t(7, 'céu') - .20; h = q.t(7, 'chão') - .20
    return m_, J(ac, SELO(150, sub='situação em 31 de dezembro de 2026'), Sats(filas=((300, 0.), (470, 380.)), t0=c_), TV('NO CÉU', 360, c_ + .10, tam=130, co=AMB),
                 Pin(m_, 'minacu', '', 0, 0, h, co=AMB, raio=16), TV('NO CHÃO', 1110, h + .10, tam=130, co=AMB))

if __name__ == '__main__': roda(S)
