from gn_meio import *
from gn_mesa import ms_balanca   # a mesma balanca da parte do dinheiro: os dois pratos sao azuis, porque as duas palavras sao de Trump
PULA(I(57))
T_V = hexrgb(VRM); T_A = hexrgb(AMB)
URSS = ['RUS', 'UKR', 'BLR', 'KAZ', 'UZB', 'TKM', 'KGZ', 'TJK', 'GEO', 'ARM', 'AZE', 'EST', 'LVA', 'LTU', 'MDA']
COATZ = (-94.42, 18.14)     # porto mexicano de petroleo no Golfo
VZC = (-76., 17.3, 40.)     # enquadramento Venezuela - Cuba no mapa do Caribe
EUAHAV = (-80., 31., 46.)   # enquadramento Washington - Havana no mapa do norte
NOR = Base('mapa_norte.jpg', (-125, 0, -35, 52), 1., estados=0, paises=3, costa=2)   # da linha do Equador ao Canada: cabe Caracas e Nova York

# ================================================================ 6. PADRINHO: Uniao Sovietica, Venezuela, a tregua de 2015
@P(I(58), 'real')
def f_padrinho(q):
    m_ = MAPA(CAR, q, (-80., 21.6, 40.), (-79.6, 21.6, 24.), .10); a = q.t(57, 'padrinho') - .35
    return m_, J(Pin(m_, 'havana', 'CUBA', -150, -110, .2, co=CUB, tam=60), LT('DAÍ PRA FRENTE', 960, 170, .15, tam=58, co=CIN), LT('SEMPRE UM PADRINHO DE FORA', 960, 800, a, tam=72))
@P(p(58, 'Depois') - .22, 'real')
def f_urss(q):
    m_ = MUNDO(q, (-15., 28., 170.), (-12., 29., 160.), .14); a = q.t(58, 'acabou') - .12
    return m_, J(AcendePais(m_, URSS, .15, co=T_V, f=.40), Pin(m_, 'havana', 'CUBA', 60, 120, .2, co=CUB, tam=46), Rota(m_, CID['moscou'], CID['havana'], .45, 1.3, co=VRM, corta=a, curva=.20), Pin(m_, 'moscou', 'UNIÃO SOVIÉTICA', -60, -150, .35, co=VRM, tam=58), LT('PRIMEIRO PADRINHO', 1240, 760, .2, tam=56, co=CIN, t1=a + .1), CB('ACABOU EM 1991', 1240, 760, a + .1, 100, -4))
@P(I(59), 'real')
def f_venezuela(q):
    m_ = MAPA(CAR, q, VZC, (-75.4, 17.2, 38.), .10); a = q.t(58, 'mandava') - .3
    return m_, J(AcendePais(m_, 'VEN', .12, co=T_A, f=.40), Pin(m_, 'caracas', 'VENEZUELA', 170, -90, .2, co=AMB, tam=58), Pin(m_, 'havana', 'CUBA', -170, 40, .3, co=CUB, tam=50), Rota(m_, CID['caracas'], CID['havana'], a, 1.2, co=AMB, curva=-.16, rot='PETRÓLEO'), LT('DEPOIS, A VENEZUELA', 520, 760, .15, tam=58))
@P(I(60), 'real')
def f_2015(q):
    a = q.t(59, 'reataram') - .4
    return PR('c_aperto2015', q, w=1380, h=760, y=450, giro=-1., zoom=(1.02, 1.08)), J(Ano(2015, .1), LT('ATÉ TRÉGUA', 1380, 150, q.t(59, 'tregua') - .3, tam=64), LT('ESTADOS UNIDOS E CUBA REATAM RELAÇÕES', 960, 830, a, tam=52))
@P(p(60, 'E') - .18, 'real')
def f_durou(q):
    return Seca(PR('c_aperto2015', q, w=1380, h=760, y=450, giro=-1., zoom=(1.08, 1.10), de=(0, 0)), .05, q.dur - .1), J(Ano(2015, -1.), CB('DUROU POUCO', 960, 470, .12, 150, -5))
@P(I(61), 'real')
def f_caiu(q):
    m_ = MAPA(CAR, q, VZC, (-70., 13.5, 22.), .12); a = q.t(60, 'caiu') - .25
    return m_, J(Cal(0), AcendePais(m_, 'VEN', -1., co=T_A, f=.34), Pin(m_, 'caracas', 'VENEZUELA', 170, -90, -1., co=AMB, tam=58), LT('JANEIRO DE 2026', 560, 250, q.t(60, 'janeiro') - .3, tam=64), CB('O PADRINHO DA VEZ CAI', 620, 760, a, 84, -3))

# ================================================================ 7. TORNEIRA: 2026 mes a mes, ate as bombas
@P(p(61, 'levam') - .3, 'real')
def g_3jan(q):
    m_ = MAPA(CAR, q, (-70., 13.5, 22.), (-68.6, 11.8, 14.), .16); a = q.t(61, 'Tropas') - .3; b_ = q.t(61, 'Nicolas') - .35
    return m_, J(Cal(0), Pin(m_, 'caracas', 'CARACAS', -170, 110, .2, co=AMB, tam=52), TI('3 DE JANEIRO', 560, 270, .15, 120, AMB), LT('TROPAS AMERICANAS CAPTURAM O PRESIDENTE', 600, 430, a, tam=46, co=EUA), SO('c_maduro', 1440, 470, b_, w=460, h=520, giro=2.5), LT('NICOLÁS MADURO', 1440, 800, b_ + .3, tam=58, sub='presidente da Venezuela'))
@P(I(62), 'real')
def g_ny(q):
    m_ = MAPA(NOR, q, (-80., 26., 90.), (-80., 26.2, 87.), .12)
    return m_, J(Cal(0), Pin(m_, 'caracas', 'CARACAS', 170, -60, -1., co=AMB, tam=46), Rota(m_, CID['caracas'], CID['novayork'], .1, 1.3, co=EUA, curva=.14), Pin(m_, 'novayork', 'NOVA YORK', 180, 30, 1.0, co=EUA, tam=56), LT('MADURO É LEVADO PRA NOVA YORK', 560, 600, .2, tam=52, co=EUA))
@P(I(63), 'real')
def g_seca(q):
    m_ = MAPA(CAR, q, VZC, (-76.2, 17.4, 39.), .12); a = q.t(62, 'para') - .05
    return m_, J(Cal(0), AcendePais(m_, 'VEN', -1., co=T_A, f=.30), Pin(m_, 'caracas', 'VENEZUELA', 170, -90, -1., co=AMB, tam=52), Pin(m_, 'havana', 'CUBA', -170, 40, -1., co=CUB, tam=52), Rota(m_, CID['caracas'], CID['havana'], -2., 1., co=AMB, corta=a, curva=-.16, rot='PETRÓLEO'), LT('O PETRÓLEO VENEZUELANO PARA DE CHEGAR', 620, 800, q.t(62, 'petroleo') - .3, tam=50))
@P(p(63, 'E') - .2, 'real')
def g_mexico(q):
    m_ = MAPA(CAR, q, (-86., 20.5, 36.), (-87., 20.8, 33.), .12); a = q.t(63, 'suspende') - .05
    return m_, J(Cal(0), AcendePais(m_, 'MEX', .1, co=T_A, f=.36), Rota(m_, CID['caracas'], CID['havana'], -3., 1., co=AMB, corta=-2., curva=-.16), Rota(m_, COATZ, CID['havana'], -2., 1., co=AMB, corta=a, curva=-.20, rot='PETRÓLEO'), Pin(m_, 'cidademexico', 'MÉXICO', 70, -150, .15, co=AMB, tam=56), Pin(m_, 'havana', 'CUBA', 170, -80, -1., co=CUB, tam=52), LT('O MÉXICO SUSPENDE OS ENVIOS', 960, 820, .2, tam=56))
@P(I(64))
def g_ordem(q):
    a = q.t(63, 'quem') - .3; b_ = q.t(63, 'tarifa') - .3
    return Mesa(), J(Cal(0), SO('c_trump', 400, 500, .1, w=430, h=540, giro=-2.5), Pousa(decreto_sp(titulo='ORDEM EXECUTIVA', sub='29 de janeiro de 2026'), 1000, 400, .2, giro=2.), LT('TRUMP ASSINA UMA ORDEM', 1180, 190, .15, tam=58, co=EUA), FI('QUEM VENDER PETRÓLEO PRA CUBA', 1220, 660, a, co=EUA, w=1000, tam=56, letra='#ffffff', giro=-1.), CB('PODE LEVAR TARIFA', 1300, 800, b_, 70, -3))
@P(I(65))
def g_apagao(q):
    a = q.t(64, 'desaba') - .15; b_ = q.t(64, 'pais') - .3
    return Tela2(Solido((7, 10, 18), (13, 18, 30)), ilha(.0, lambda t: lp(a, b_ + 1.1, t), luzes=True, cy=520)), J(Cal(0, 2, .1, .7), LT('A REDE ELÉTRICA DE CUBA DESABA', 1300, 250, q.t(64, 'rede') - .3, tam=56, co=CUB), TI('O PAÍS INTEIRO NO ESCURO', 960, 810, b_ + .2, 84, '#ffffff'))
@P(I(66), 'fundo')
def g_rotina(q):
    a, b_ = q.t(65, 'Falta') - .3, q.t(65, 'Falta', 2) - .3
    return BO('c_rua_hoje', q, .34, 9.), J(Cal(2), LT('DAÍ EM DIANTE', 960, 230, .12, tam=50, co=CIN), TI('APAGÃO VIROU ROTINA', 960, 380, q.t(65, 'apagao') - .3, 110, AMB), FI('FALTA COMBUSTÍVEL', 620, 650, a, w=560, tam=60, giro=-2.), FI('FALTA COMIDA', 1300, 650, b_, w=560, tam=60, giro=1.5))
@P(I(67))
def g_fev(q):
    a = q.t(66, 'talvez') - .3
    return Mesa(luz=(.5, .4)), J(Cal(1), SO('c_trump', 380, 520, .1, w=430, h=540, giro=-2.), LT('TRUMP, EM FEVEREIRO', 1180, 230, .15, tam=56, co=EUA), CT('Talvez a gente faça uma tomada amigável de Cuba.', 'DONALD TRUMP', 1200, 540, a, quando='fevereiro de 2026', co=EUA, w=1040, tam=58))
@P(P0('t06'))
def g_mar(q):
    a = q.t(67, 'acho') - .3; b_ = q.t(67, 'Posso') - .3
    return Mesa(luz=(.5, .4)), J(Cal(1, 2, .05, .5), SO('c_trump', 380, 520, -1., w=430, h=540, giro=-2.), LT('EM MARÇO', 1180, 230, .15, tam=56, co=EUA), CT('Acho que vou ter a honra de tomar Cuba.', 'DONALD TRUMP', 1200, 470, a, quando='março de 2026', co=EUA, w=1040, tam=56, t1=b_ + .1), CT('Posso libertar ou tomar.', 'DONALD TRUMP', 1200, 520, b_, quando='março de 2026', co=EUA, w=1040, tam=76))
TOON('t06')
@P(I(70))
def g_segura(q):
    return Mesa(luz=(.5, .4)), J(Anim(ms_balanca(lambda t: 4.2 * math.sin(t * 2.4) * math.exp(-t * .35), .05, cy=250)), LT('BOA PERGUNTA', 420, 150, .1, tam=58), LT('SEGURA ELA', 1500, 150, q.t(69, 'Segura') - .25, tam=58, co=CIN))
@P(I(71))
def g_longe(q):
    a = q.t(70, 'dois') - .35
    return Mesa('noite', (.5, .42)), J(Cal(1), LT('ENQUANTO ISSO, LONGE DAS CÂMERAS', 960, 250, .12, tam=60), FI('WASHINGTON', 540, 520, a, co=EUA, w=560, tam=72, letra='#ffffff', giro=-1.5), FI('HAVANA', 1380, 520, a + .15, co=CUB, w=560, tam=72, letra='#ffffff', giro=1.5), Anim(elo(q.t(70, 'conversavam') - .35, 830, 1090, 520)), LT('OS DOIS GOVERNOS CONVERSAVAM', 960, 790, q.t(70, 'conversavam') - .2, tam=50, co=CIN))
@P(I(72))
def g_rubio(q):
    a = q.t(71, 'Marco') - .35; b_ = q.t(71, 'neto') - .35
    return Mesa('noite', (.5, .42)), J(Cal(1), LT('SEGUNDO A IMPRENSA AMERICANA', 1300, 290, q.t(71, 'segundo') - .3, tam=48, co=CIN), SO('c_rubio', 500, 510, a, w=420, h=500, giro=-2.), LT('MARCO RUBIO', 500, 820, a + .3, tam=56, sub='secretário de Estado', co=EUA), FI('UM NETO DE RAÚL CASTRO', 1340, 500, b_, co=CUB, w=760, tam=62, letra='#ffffff', giro=1.2), Anim(elo(b_ + .3, 740, 950, 510)))
@P(I(73), 'real')
def g_visitas(q):
    m_ = MAPA(NOR, q, EUAHAV, (-80.3, 30.8, 44.), .12); b_ = q.t(72, 'Em', 2) - .25
    return m_, J(Cal(3, 4, b_, .5), Pin(m_, 'washington', 'WASHINGTON', 170, 30, .15, co=EUA, tam=50), Rota(m_, CID['washington'], CID['havana'], .35, 1.1, co=EUA, curva=-.14), Pin(m_, 'havana', 'HAVANA', -170, -70, 1.2, co=CUB, tam=56), LT('ABRIL: DIPLOMATAS AMERICANOS EM HAVANA', 1300, 640, q.t(72, 'diplomatas') - .3, tam=44, co=EUA, t1=b_ + .1), LT('MAIO: O DIRETOR DA CIA', 1300, 640, b_, tam=54, co=EUA))
@P(I(74))
def g_recado(q):
    a = q.t(73, 'nao') - .35
    return Mesa('noite', (.5, .42)), J(Cal(4), LT('O RECADO, NAS PALAVRAS DELE', 960, 230, .12, tam=54, co=CIN), CT('Não deixem acontecer com vocês\no que aconteceu com Maduro.', 'O DIRETOR DA CIA', 960, 540, a, quando='Havana, maio de 2026', co=EUA, w=1300, tam=64))
@P(I(75))
def g_vaza(q):
    a = q.t(74, 'vaza') - .12; b_ = q.t(74, 'teria') - .3; c_ = q.t(74, '300') - .35
    return Mesa(), J(Cal(4), Pousa(telegrama_sp(titulo='RELATÓRIO', sub='INTELIGÊNCIA AMERICANA', sem=5), 520, 500, .1, giro=-4.), CB('VAZOU', 560, 690, a, 96, 6.), LT('CUBA TERIA COMPRADO', 1340, 240, b_, tam=56, co=EUA), LT('MAIS DE', 1340, 345, c_ - .1, tam=44, co=CIN, claro=True), Num(ate(0, 300, c_, c_ + .55), 1340, 540, c_, tam=220, sub='DRONES MILITARES', subtam=.21), LT('SEGUNDO O RELATÓRIO', 1340, 820, b_ + .2, tam=40, co=CIN))
@P(I(76), 'real')
def g_contra(q):
    m_ = MAPA(CAR, q, (-79.5, 22.6, 18.4), (-79.5, 22.6, 18.), .10); a = q.t(75, 'Guantanamo') - .35; b_ = q.t(75, 'Florida') - .35
    return m_, J(Cal(4), LT('TERIA DISCUTIDO USAR CONTRA...', 500, 215, .12, tam=50, co=EUA), Pin(m_, 'guantanamo', 'GUANTÁNAMO', -260, -130, a, co=EUA, tam=58), Pin(m_, 'keywest', 'FLÓRIDA', 230, 10, b_, co=EUA, tam=58), LT('SEGUNDO O RELATÓRIO AMERICANO', 500, 800, .3, tam=42, co=CIN))
@P(I(77), 'fundo')
def g_pretexto(q):
    a = q.t(76, 'pretexto') - .35
    return BO('c_baia', q, .32, 10.), J(Cal(4), Anim(dois_lados([(.1, 'CUBA TERIA COMPRADO'), (.18, 'MAIS DE 300 DRONES')], [(a, '!PRETEXTO'), (a + .14, '!FABRICADO')], .08, y0=290, h=480, titulo_esq='O RELATÓRIO AMERICANO DIZ', titulo_dir='O GOVERNO CUBANO RESPONDE', tam=56)))
@P(I(78))
def g_travou(q):
    a = q.t(77, 'travou') - .12; b_ = q.t(77, 'ultima') - .25
    return Mesa('noite', (.5, .42)), J(Cal(4, 9, b_, .9), FI('WASHINGTON', 540, 480, -1., co=EUA, w=560, tam=72, letra='#ffffff', giro=-1.5), FI('HAVANA', 1380, 480, -1., co=CUB, w=560, tam=72, letra='#ffffff', giro=1.5), CB('A CONVERSA TRAVOU', 960, 480, a, 110, -5), LT('ÚLTIMA RODADA: OUTUBRO', 960, 780, q.t(77, 'outubro') - .5, tam=62))
@P(I(79), 'real')
def g_congresso(q):
    a = q.t(78, 'partido') - .35; b_ = q.t(78, 'nova') - .35
    return FK('c_capitolio', q, (.5, .46, 1.04), (.5, .42, 1.16), .82), J(Cal(10), LT('O PARTIDO DE TRUMP PERDE A ELEIÇÃO PRO CONGRESSO', 960, 690, a, tam=50, co=EUA), LT('NOVA MAIORIA ASSUME EM 3 DE JANEIRO', 960, 820, b_, tam=56))
@P(I(80), 'real')
def g_dez(q):
    m_ = MAPA(CUBM, q, (-76.6, 20.7, 7.4), (-75.7, 20.3, 5.4), .12); a = q.t(79, 'mais') - .3; b_ = q.t(79, 'fuzileiros') - .35
    return m_, J(Cal(11), FI('MAIS SANÇÕES', 470, 300, a, co=EUA, w=520, tam=66, letra='#ffffff', giro=-2.), Pin(m_, 'guantanamo', 'BASE DE GUANTÁNAMO', -250, -150, .3, co=EUA, tam=54), IC('soldado', 1440, 640, b_, 130), LT('FUZILEIROS AMERICANOS TREINANDO', 1300, 800, b_ + .1, tam=50, co=EUA))
@P(I(81), 'real')
def g_dia28(q):
    m_ = MAPA(NOI, q, (-82.0, 23.7, 9.), (-82.3, 23.3, 5.2), 0.); a = q.t(80, 'Trinta') - .5
    return m_, J(Apaga(m_, 'havana'), Apaga(m_, (-81.40, 23.10), rx=.50, ry=.14, dn=.05), AcendePais(m_, 'CUB', -1., co=(7, 10, 19), f=.95, borda=2), Cal(11), Pin(m_, 'havana', 'HAVANA', -190, -110, .2, co=AMB, tam=56), TI('28 DE DEZEMBRO', 560, 270, .15, 100, '#ffffff'), Ate(q.dur, Escurece(.30, a, 99.)), Num(ate(0, 32, a, a + .5), 1380, 500, a, tam=280, sub='BOMBAS, SEGUNDO TRUMP', subtam=.17))
@P(I(82), 'fundo')
def g_ferido(q):
    a = q.t(81, 'balanco') - .35
    return BO('c_porto_hoje', q, .32, 10.), J(Cal(11), Anim(dois_lados([(-1., '!32 BOMBAS'), (-1., 'segundo Trump')], [(a, '!1 FERIDO'), (a + .14, 'balanço oficial')], .05, y0=300, h=420, titulo_esq='O GOVERNO AMERICANO DIZ', titulo_dir='O GOVERNO CUBANO DIZ', tam=58)))
@P(I(83))
def g_fotos(q):
    a = q.t(82, 'seria') - .4
    return Mesa(), J(Cal(11), LT('O GOVERNO AMERICANO MOSTROU FOTOS', 960, 230, .12, tam=56, co=EUA), Pousa(foto_cega(430, 310, 1), 520, 520, .15, giro=-5.), Pousa(foto_cega(430, 310, 2), 960, 500, .32, giro=3.), Pousa(foto_cega(430, 310, 3), 1400, 530, .5, giro=-2.), LT('DO QUE SERIA A FÁBRICA DE DRONES', 960, 800, a, tam=56, co=CIN))
@P(I(84))
def g_prova(q):
    a = q.t(83, 'nao') - .15
    return Mesa(), J(Cal(11), Pousa(foto_cega(430, 310, 1), 520, 520, -1., giro=-5., vivo=.6), Pousa(foto_cega(430, 310, 2), 960, 500, -1., giro=3., vivo=.6), Pousa(foto_cega(430, 310, 3), 1400, 530, -1., giro=-2., vivo=.6), Escurece(.45, .0, 99., .25), FI('PROVA PÚBLICA DE QUE CUBA IA ATACAR', 960, 400, .15, w=1340, tam=64), CB('NÃO APARECEU', 960, 620, a, 130, -4., sub='até 30/12/2026'))
@P(p(84, 'E') - .2, 'real')
def g_rompe(q):
    m_ = MAPA(NOR, q, EUAHAV, (-80.2, 30.8, 45.), .14); a = q.t(84, 'rompeu') - .05
    return m_, J(Cal(11), Pin(m_, 'washington', 'WASHINGTON', 170, 30, -1., co=EUA, tam=50), Pin(m_, 'havana', 'HAVANA', -170, -70, -1., co=CUB, tam=56), Rota(m_, CID['havana'], CID['washington'], -2., 1., co=CUB, corta=a, curva=.14), LT('CUBA ROMPE RELAÇÕES COM OS ESTADOS UNIDOS', 1280, 640, a - .2, tam=42, co=CUB))
@P(P0('t07'))
def g_fase(q):
    a = q.t(84, 'fase') - .3
    return Mesa(luz=(.5, .4)), J(Cal(11), SO('c_trump', 420, 520, .1, w=430, h=540, giro=2.), LT('E TRUMP AVISOU', 1200, 250, .12, tam=58, co=EUA), TI('“FASE UM”', 1200, 500, a, 190, AMB), LT('DONALD TRUMP · 28/12/2026', 1200, 720, a + .25, tam=44, co=EUA))
TOON('t07')
@P(I(87))
def g_disser(q):
    a = q.t(86, 'eles') - .35
    return Mesa(luz=(.5, .4)), J(Cal(11), LT('ELE NÃO EXPLICOU', 960, 240, .1, tam=60, co=CIN), CT('Eles vão fazer o que a gente disser.', 'DONALD TRUMP', 960, 540, a, quando='28 de dezembro de 2026', co=EUA, w=1240, tam=64))
