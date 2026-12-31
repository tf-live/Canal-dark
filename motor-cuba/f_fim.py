from gn_fim import *
# Ultima parte do filme EUA x Cuba: aliados (falas 120 a 132), Brasil (133 a 148) e a volta (149 a 160).
# Fio da parte: o mundo fala e ninguem manda nada (ficha de papel = o que disse; carimbo = o que fez); no Brasil, mapa, numero e a sinuca;
# no fim, o porto em dois tempos, a gaveta de cheques que NAO fecha, a ilha de noite e a tela final.
# Cores: azul = lado de Washington; verde = lado de Havana; cinza = terceiros, imprensa e analistas; ambar = neutro (pais de que se fala).
PULA(I(120))
FIM_W = (-61., 9., 238.)                       # o mundo de cima a baixo (do Canada a Patagonia), Americas a esquerda e lugar para a ficha a direita
FIM_SALA = TEM('c_onu_sala'); FIM_ITA = TEM('c_itamaraty')   # fotos pedidas em PEDIDOS_MIDIA.md: enquanto nao chegam, o plano tem outra saida
def FIM_RUS(t1_, t2_, t0_=-1.):
    """a ficha da Russia fica no mesmo lugar em tres planos seguidos e vai sendo preenchida"""
    return Anim(ficha_pais('RÚSSIA', CIN, ((t1_, 'CHAMOU O ATAQUE DE', '“agressão não provocada”'), (t2_, 'PROMETEU', '“firme solidariedade”')), t0_, x=1090, y=335, w=760))

# ================================================================ 9. ALIADOS: quem entra do lado de Cuba? Muita nota, nenhum navio
@P(I(121), 'real')
def i_quem(q):
    m_ = MUNDO(q, (-30., 15.5, 228.), (-46., 21., 160.), .16); a = q.t(120, 'quem') - .3
    return m_, J(AcendePais(m_, 'CUB', .1, co=T_C, f=.9, borda=5), Pin(m_, (-79.5, 21.8), 'CUBA', -150, -120, .15, co=CUB, tam=64), LT('PRÓXIMA PERGUNTA', 960, 140, .12, tam=56, co=CIN), FI('QUEM ENTRA DO LADO DE CUBA?', 960, 770, a, co=AMB, w=1180, tam=68, num=3, giro=-.6, de=(-120, 0)))
@P(I(122), 'real')
def i_russia(q):
    m_ = Mapa(MUN, (0, -46., 21., 160.), (1.15, 50., 34., 144.), (q.dur, 52., 34., 140.), escuro=.16); a = q.t(121, 'agressao') - .35
    return m_, J(Acende_fim(m_, 'RUS', .12, f=.5), FIM_RUS(a, 99., .3))
@P(I(123), 'real')
def i_putin(q):
    a = q.t(122, 'ligou') - .3; b_ = q.t(122, 'firme') - .35
    return PR('c_putin_dc', q, x=545, y=440, w=930, h=640, giro=-1.2), J(LT('PUTIN E DÍAZ-CANEL', 545, 812, .35, sub='em encontro anterior', tam=46, co=CIN), IC('telefone', 1172, 212, a, 130), LT('PUTIN LIGOU', 1530, 212, a + .1, sub='pro presidente cubano', tam=64), FIM_RUS(-1., b_))
@P(I(124), 'real')
def i_nenhuma(q):
    m_ = Mapa(MUN, (0, 52., 34., 140.), (q.dur, 46., 36., 138.), escuro=.30); a = q.t(123, 'nenhuma') - .3
    return m_, J(Acende_fim(m_, 'RUS', -1., f=.42), FIM_RUS(-1., -1.), LT('AJUDA CONCRETA?', 500, 520, .12, tam=84), CB('NENHUMA ANUNCIADA', 520, 715, a, 92, -4., sub='até 30/12/2026'))
@P(I(125), 'real')
def i_ucrania(q):
    b_ = q.t(124, 'Em') - .3; c_ = q.t(124, 'Tropa') - .3
    m_ = Mapa(MUN, (0, 46., 36., 138.), (.9, 36., 45., 108.), (b_ - .15, 36., 45., 104.), (b_ + 1.25, -22., 34., 150.), (q.dur, -24., 34., 146.), escuro=.18); r_ = Rota(m_, (-12., 50.), CID['havana'], b_ + .35, 1.5, co=AMB, curva=.12)
    return m_, J(Acende_fim(m_, 'RUS', -1., f=.42), Acende_fim(m_, 'UKR', q.t(124, 'guerra') - .3, t1=b_ + 1.2, co=(226, 226, 222), f=.5), Pin(m_, (31.5, 49.), 'UCRÂNIA', -120, 110, q.t(124, 'Ucrania') - .35, t1=b_ + .1, co=CIN, tam=46), LT('PRESA NA GUERRA DA UCRÂNIA', 560, 800, q.t(124, 'presa') - .3, t1=b_ + .15, tam=58),
                 r_, Anda(r_, icone('navio', 104), b_ + .35, 1.5, vira=False), Pin(m_, 'havana', 'CUBA', 110, 90, b_ + 1.5, co=CUB, tam=46), LT('EM MARÇO: UM PETROLEIRO', 860, 640, b_ + .05, tam=52), IC('soldado', 560, 800, c_, 110, co='#5b5446'), LT('TROPA É OUTRA CONVERSA', 990, 790, c_ + .1, sub='na avaliação de analistas', tam=60))
@P(I(126), 'real')
def i_china(q):
    m_ = Mapa(PAC, (0, 124., 30., 162.), (q.dur, 132., 28., 150.), escuro=.16); a = q.t(125, 'condenou') - .3; b_ = q.t(125, 'pediu') - .3
    return m_, J(AcendePais(m_, 'CHN', .12, f=.5), Anim(ficha_pais('CHINA', CIN, ((a, 'CONDENOU', '“veementemente”'), (b_, 'PEDIU', 'o fim das operações militares')), .25, x=1140, y=300, w=720)))
@P(I(127), 'real')
def i_taiwan(q):
    m_ = Mapa(PAC, (0, 132., 28., 150.), (1.3, 176., 11.3, 230.), (q.dur, 178., 11.3, 226.), escuro=.16); a = q.t(126, 'Taiwan') - .3; b_ = q.t(126, 'Pacifico') - .3; c_ = q.t(126, 'Analistas') - .3
    return m_, J(AcendePais(m_, 'CHN', -1., f=.46), LT('O FOCO DA CHINA É OUTRO', 960, 130, .15, tam=58), Pin(m_, (121., 23.7), 'TAIWAN', 150, 120, a, co=AMB, tam=52), TI('O PACÍFICO', 1010, 560, b_, 84, '#ffffff'), Pin(m_, 'havana', 'CUBA', -120, 140, 1.5, co=CUB, tam=46),
                 FI('ANALISTAS APOSTAM', 960, 768, c_, linhas=('ajuda indireta, no máximo',), co=CIN, w=780, tam=54, tl=48, letra='#ffffff', giro=-.8))
@P(I(128), 'real')
def i_venezuela(q):
    m_ = MAPA(AME, q, (-66., 10.1, 51.3), (-66.5, 10.3, 49.5), .12); a = q.t(127, 'era') - .3; b_ = q.t(127, 'Hoje') - .3
    return m_, J(AcendePais(m_, 'VEN', .12, f=.42), Rota(m_, CID['caracas'], CID['havana'], -3., 1., co=AMB, corta=-2., curva=-.16), Pin(m_, 'havana', 'CUBA', -150, 110, .2, co=CUB, tam=50),
                 Anim(ficha_pais('VENEZUELA', CIN, ((a, 'ERA', 'a grande aliada'), (b_, 'HOJE', 'quem governa lá coopera com Washington', EUA)), .25, x=1230, y=250, w=640)))
@P(I(129), 'real')
def i_nota(q):
    m_ = MUNDO(q, FIM_W, (-61., 9., 236.), .18); a = q.t(128, 'nota') - .35; b_ = q.t(128, 'nada') - .3; c_ = q.t(128, 'ajuda') - .3
    return m_, J(AcendePais(m_, 'MEX', .1, f=.55), AcendePais(m_, 'CAN', q.t(128, 'Canada') - .3, f=.55), AcendePais(m_, 'BRA', q.t(128, 'Brasil') - .3, f=.55), Pin(m_, 'cidademexico', 'MÉXICO', -110, 90, .15, tam=42), Pin(m_, (-100., 57.), 'CANADÁ', -130, -50, q.t(128, 'Canada') - .25, tam=42), Pin(m_, 'brasilia', 'BRASIL', -90, 110, q.t(128, 'Brasil') - .25, tam=42),
                 Anim(ficha_pais('NOTA CONJUNTA', CIN, ((b_, 'MÉXICO, CANADÁ E BRASIL PEDEM', 'nada de novos ataques'), (c_, 'E TAMBÉM', 'ajuda humanitária pra ilha')), a, x=1215, y=290, w=660, tam=42)))
@P(I(130), 'real')
def i_apoio(q):
    m_ = MUNDO(q, (-61., 9., 236.), (-61., 9., 233.), .18); a = q.t(129, 'Estados') - .15; b_ = q.t(129, 'Argentina') - .3; c_ = q.t(129, 'Colombia') - .3
    return m_, J(AcendePais(m_, ['MEX', 'CAN', 'BRA'], -1., f=.30), AcendePais(m_, 'USA', a, co=T_E, f=.6), AcendePais(m_, 'ARG', b_, co=T_E, f=.6), AcendePais(m_, 'COL', c_, co=T_E, f=.6), Pin(m_, (-98., 39.5), 'ESTADOS UNIDOS', -120, -70, a + .1, co=EUA, tam=42), Pin(m_, (-64.5, -31.), 'ARGENTINA', -170, -40, b_ + .1, co=EUA, tam=42), Pin(m_, (-73., 4.), 'COLÔMBIA', -120, 40, c_ + .1, co=EUA, tam=42),
                 Anim(ficha_pais('E DO OUTRO LADO', EUA, ((b_, 'ARGENTINA E COLÔMBIA', 'ficaram do lado do bombardeio'),), q.t(129, 'apoio') - .3, x=1215, y=330, w=660, tam=42)))
@P(I(131), 'real')
def i_onu(q):
    a = q.t(130, 'reuniu') - .3; b_ = q.t(130, 'sem') - .25
    m_ = Mapa(NOR, (0, -80., 36., 48.), (q.dur, -78., 37.5, 41.), escuro=.22)   # mapa, nao foto: a foto de arquivo do Conselho (2016) com a data de 29/12/2026 em cima virava documento falso
    return m_, J(LT('CONSELHO DE SEGURANÇA DA ONU', 960, 150, .15, tam=62), Pin(m_, 'novayork', 'NOVA YORK', 190, -70, .3, co=CIN, tam=46, sub='sede da ONU'), LT('REUNIDO NO DIA SEGUINTE', 560, 780, a, sub='29 de dezembro de 2026', tam=52, co=CIN), CB('SEM DECISÃO', 1380, 770, b_, 110, -4.))
@P(I(132))
def i_placar(q):
    a = q.t(131, 'muita') - .3; b_ = q.t(131, 'Nenhum') - .3; ic = [IC(n, 700 + i * 260, 782, q.t(131, n) - .25, 112, co='#6a6252') for i, n in enumerate(('soldado', 'navio', 'aviao'))]
    return Mesa('noite', (.5, .42)), J(Anim(placar([(a, 'NOTAS DE REPÚDIO', 'MUITAS', AMB), (b_, 'SOLDADO, NAVIO OU AVIÃO ANUNCIADO', 'NENHUM', '#d8d2c2')], 'O PLACAR', 'ATÉ 30 DE DEZEMBRO DE 2026', .1, y0=150)), *ic)
@P(P0('t11'), 'real')
def i_62(q):
    return AN('c_misseis', q, (.52, .50, 1.30), (.50, .50, 1.46)), J(Ano(1962, .1), LT('MÍSSEIS SOVIÉTICOS EM CUBA', 960, 800, q.t(132, 'misseis') - .35, tam=64, co=VRM))
TOON('t11')

# ================================================================ 10. BRASIL: o que ja aconteceu, o bolso, a divida, a gente, o precedente e a sinuca
@P(I(134), 'real')
def j_brasil(q):
    m_ = Mapa(AME, (0, -68., 5.5, 84.), (q.dur, -68., -10.4, 84.), escuro=.14); a = q.t(133, 'Comeca') - .3
    return m_, J(AcendePais(m_, 'CUB', -1., co=T_C, f=.8), AcendePais(m_, 'BRA', .1, f=.5), FI('O QUE SOBRA PRO BRASIL?', 420, 330, .12, co=AMB, w=1180, tam=68, num=4, giro=1., de=(-120, 0), esc=.62), LT('COMEÇA PELO QUE JÁ ACONTECEU', 420, 520, a, tam=44, co=CIN))
@P(I(135), 'real')
def j_160(q):
    b_ = q.t(134, '160') - .35; c_ = q.t(134, 'embaixada') - .3
    m_ = Mapa(CUBM, (0, -79.6, 21.6, 12.6), (c_ - .3, -79.9, 21.7, 11.8), (c_ + 1.3, -80.6, 22.1, 9.2), (q.dur, -80.7, 22.1, 9.), escuro=.10)
    return m_, J(LT('SEGUNDO O ITAMARATY', 1400, 150, .12, tam=50, co=CIN), CB('NENHUM BRASILEIRO FERIDO', 1380, 300, q.t(134, 'Nenhum') - .1, 76, -3., co='#2f5d46'), Num(ate(0, 160, b_, b_ + .7), 470, 640, b_, tam=210, sub='BRASILEIROS VIVEM EM CUBA', subtam=.2, fmt=lambda n: f'UNS {int(round(n))}'),
                 Pin(m_, 'havana', 'EMBAIXADA DO BRASIL', -40, -150, c_, tam=46, sub='segue aberta'))
@P(I(136), 'real')
def j_voos(q):
    m_ = MAPA(AME, q, (-68., 3.9, 84.), (-68., 3.6, 82.), .14); a = q.t(135, 'liga') - .3; c_ = q.t(135, 'cancelou') - .1; d_ = q.t(135, 'dois') - .3; r_ = Rota(m_, (-52., -6.), CID['havana'], a, 1.25, co=AMB, corta=c_, curva=.14)
    return m_, J(AcendePais(m_, 'BRA', -1., f=.36), AcendePais(m_, 'CUB', -1., co=T_C, f=.8), r_, Anda(r_, icone('aviao', 92, '#ffffff', None), a, 1.25, t1=c_ + .45), Pin(m_, 'havana', 'CUBA', -150, 80, .15, co=CUB, tam=50), Pin(m_, (-52., -6.), 'BRASIL', 130, 60, .2, tam=50),
                 LT('COPA AIRLINES', 430, 300, .15, sub='liga o Brasil à ilha', tam=60, co=CIN), CB('VOOS CANCELADOS', 450, 480, c_, 80, -4.), Anim(dias(28, 29, lambda t: 2 * sv(d_, d_ + .5, t), d_ - .15, y=745, x0=250, x1=650, mes='DEZEMBRO DE 2026')))
@P(I(137), 'real' if FIM_ITA else 'desenho')
def j_condena(q):
    a = q.t(136, 'condenou') - .3; b_ = q.t(136, 'violacao') - .4
    f = FK('c_itamaraty', q, (.5, .5, 1.04), (.52, .5, 1.14), .70) if FIM_ITA else Mesa(luz=(.5, .4))
    return f, J(LT('O GOVERNO BRASILEIRO', 960, 150, .12, tam=60), LT('CONDENOU O ATAQUE', 960, 290, a, tam=76, co=CIN), CT('violação do direito internacional', 'O GOVERNO BRASILEIRO', 960, 600, b_, co=CIN, w=1240, tam=66))
@P(I(138), 'real')
def j_dentro(q):
    m_ = Mapa(BRA, (0, -53., -14.2, 76.), (q.dur, -53., -14.4, 72.), escuro=.36); a = q.t(137, 'tem') - .2; b_ = q.t(137, 'tem', 2) - .2
    return m_, J(LT('AQUI DENTRO', 960, 150, .12, tam=64), FI('TEM QUEM APLAUDA', 520, 520, a, co=AMB, w=660, tam=62, giro=-1.5), FI('TEM QUEM CRITIQUE', 1400, 520, b_, co=AMB, w=660, tam=62, giro=1.5))
@P(I(139))
def j_bolso(q):
    a = q.t(138, 'quase') - .3; b_ = q.t(138, 'Cuba') - .3
    return Mesa(luz=(.5, .4)), J(IC('cifrao', 520, 200, .1, 120), LT('NO BOLSO, POR ENQUANTO', 1010, 200, .15, tam=60, co=CIN), TI('QUASE NADA', 960, 450, a, 210, AMB), LT('CUBA PESA POUCO NO NOSSO COMÉRCIO', 960, 740, b_, tam=58))
@P(I(140), 'real')
def j_risco(q):
    b_ = q.t(139, 'briga') - .3; c_ = q.t(139, 'contra') - .35; d_ = q.t(139, 'China') - .3; e_ = q.t(139, 'Ai') - .3
    m_ = Mapa(PAC, (0, 270., 24., 112.), (b_, 268., 24., 106.), (b_ + 1.4, 180., 11., 232.), (q.dur, 180., 11., 228.), escuro=.18)
    return m_, J(AcendePais(m_, 'CUB', -1., co=T_C, f=.9, borda=4), AcendePais(m_, 'USA', -1., co=T_E, f=.5), AcendePais(m_, 'CHN', d_, f=.5), LT('O RISCO QUE OS ANALISTAS APONTAM', 960, 110, .12, tam=54, co=CIN), Pin(m_, 'havana', 'CUBA', 120, 100, .2, co=CUB, tam=44, t1=b_ + .6),
                 Dist(m_, 'washington', 'pequim', 'CONTRA', c_, 1.0, dy=-70, tam=58), Pin(m_, (-98., 39.5), 'ESTADOS UNIDOS', -60, 120, b_ + 1.2, co=EUA, tam=48), Pin(m_, (104., 35.), 'CHINA', 90, -150, d_ + .1, tam=48), IC('cifrao', 700, 770, e_, 116), LT('AÍ O DÓLAR SENTE', 1050, 770, e_ + .1, tam=64))
@P(I(141))
def j_divida(q):
    a = q.t(140, 'Cuba') - .3; b_ = q.t(140, '1') - .35; c_ = q.t(140, 'pelas') - .3
    return Mesa(luz=(.5, .4)), J(LT('TEM TAMBÉM UMA DÍVIDA', 960, 130, .12, tam=62), FI('CUBA', 560, 320, a, co=CUB, w=420, tam=72, letra='#ffffff', giro=-1.5), Anim(lambda c, t: seta(c, 800, 320, 1120, 320, AMB, 12, lp(a + .15, a + .55, t))), LT('DEVE AO', 960, 248, a + .2, tam=40, co=CIN, claro=True), FI('BRASIL', 1360, 320, a + .3, co=AMB, w=420, tam=72, giro=1.5),
                 Num(ate(0, 1.09, b_, b_ + .9), 960, 560, b_, tam=230, fmt=lambda n: 'US$ ' + f'{n:.2f}'.replace('.', ',') + ' BILHÃO'), LT('PELAS CONTAS DO MINISTÉRIO DA FAZENDA', 960, 800, c_, tam=50, co=CIN))
@P(p(141, 'Os') - .25, 'real')
def j_mariel(q):
    m_ = Mapa(CUBM, (0, -81.2, 22.4, 9.5), (2.0, -82.5, 22.95, 4.7), (q.dur, -82.55, 22.97, 4.3), escuro=.10); a = q.t(141, 'Mariel') - .4; b_ = q.t(141, 'financiado') - .3
    return m_, J(LT('A MAIOR PARTE DA DÍVIDA', 960, 140, .12, tam=58, co=CIN), Pin(m_, 'havana', 'HAVANA', 150, -110, .25, co=CIN, tam=44), Pin(m_, 'mariel', 'PORTO DE MARIEL', -130, 140, a, tam=60), LT('FINANCIADO PELO BNDES', 1380, 780, b_, tam=54, co=CIN))
@P(I(142))
def j_atraso(q):
    a = q.t(141, 'desde') - .35
    return Mesa(luz=(.5, .4)), J(LT('OS PAGAMENTOS ATRASAM', 960, 200, .12, tam=64), Anim(dias(2018, 2026, lambda t: 9 * sv(a, a + 1.1, t), .15, y=540, x0=200, x1=1720, mes='PAGAMENTOS EM ATRASO')), CB('DESDE 2018', 960, 780, q.t(141, '2018') - .2, 100, -3.))
@P(I(143))
def j_volta(q):
    a = q.t(142, 'ninguem') - .3; b_ = q.t(142, 'quando') - .3
    return Tela2(Solido((7, 10, 18), (13, 18, 30)), ilha(.0, lambda t: 1., luzes=True, cy=400, larg_=1500)), J(LT('A ILHA SEM LUZ E DEBAIXO DE BOMBA', 960, 110, .15, tam=52, co=CIN), TI('NINGUÉM SABE', 960, 700, a, 120, '#ffffff'), LT('QUANDO ESSE DINHEIRO VOLTA', 960, 828, b_, tam=56))
@P(p(143, 'quase') - .3, 'real')
def j_gente(q):
    m_ = Mapa(BRA, (0, -56., -13., 78.), (q.dur, -54., -14., 70.), escuro=.24); a = q.t(143, '2025') - .4; b_ = q.t(143, 'cubanos') - .35
    return m_, J(TI('E TEM GENTE', 960, 170, .12, 110, '#ffffff', t1=a + .1), De(a, Ano(2025, 0.)), LT('PEDIDOS DE REFÚGIO NO BRASIL', 560, 330, a + .25, tam=50, co=CIN), FI('CUBANOS', 560, 520, b_, linhas=('os que mais pedem',), co=AMB, w=640, tam=84, tl=46, num=1, giro=-1.))
@P(p(144, 'E') - .25, 'real')
def j_42(q):
    m_ = Mapa(BRA, (0, -54., -14., 70.), (q.dur, -53., -14.4, 66.), escuro=.42); a = q.t(143, '42') - .4; b_ = q.t(144, 'Passaram') - .3
    return m_, J(Ano(2025, -1.), Num(ate(0, 42, a, a + .6), 960, 400, a, tam=300, sub='PEDIDOS DE REFÚGIO DE CUBANOS', subtam=.16, fmt=lambda n: f'QUASE {int(round(n))} MIL'), LT('PASSARAM OS VENEZUELANOS', 690, 800, b_, tam=56), CB('PELA PRIMEIRA VEZ', 1390, 800, q.t(144, 'primeira') - .3, 68, -3., co='#2f3d6e'))
@P(I(145))
def j_33(q):
    a = q.t(144, 'janeiro') - .35; b_ = q.t(144, 'mais') - .3
    return Mesa(luz=(.5, .4)), J(LT('PEDIDOS DE REFÚGIO DE CUBANOS NO BRASIL', 960, 130, .12, tam=52, co=CIN), Anim(barras_fim([(-1., -2., '2025', 41.919, AMB, 'QUASE 42 MIL'), (a, b_, 'JANEIRO A SETEMBRO DE 2026', 33.185, AMB, 'MAIS 33 MIL')], x0=330, y0=330, w=1260, hb=110, vao=120, maxv=44., t0=.05)))
@P(I(146), 'real')
def j_caminho(q):
    c_ = q.t(145, 'Foi') - .3; d_ = q.t(145, 'Brasil') - .4
    m_ = Mapa(AME, (0, -78., 19., 44.), (c_ - .2, -78., 18., 40.), (c_ + 1.4, -68., 3.9, 84.), (q.dur, -68., 3.5, 84.), escuro=.14)
    return m_, J(AcendePais(m_, 'CUB', .1, co=T_C, f=.7), LT('QUANTO PIOR A CRISE NA ILHA', 420, 590, .15, tam=46), LT('MAIS GENTE SAI', 420, 700, q.t(145, 'mais') - .3, tam=66), LT('FOI ASSIM ATÉ AQUI', 420, 812, c_, tam=44, co=CIN), AcendePais(m_, 'BRA', d_, f=.5), Rota(m_, CID['havana'], (-52., -6.), d_ - .2, 1.3, co=AMB, curva=-.14), Pin(m_, (-52., -6.), 'BRASIL', 120, 70, d_ + .9, tam=54, sub='um dos caminhos'))
@P(I(147), 'real')
def j_precedente(q):
    m_ = MAPA(AME, q, (-72., 13.5, 52.), (-72., 13.3, 50.), .16); a = q.t(146, 'segundo') - .35; b_ = q.t(146, 'atacado') - .35; c_ = q.t(146, 'menos') - .35
    return m_, J(Cal(0, 11, b_ - .1, 1.0), LT('O PRECEDENTE', 330, 420, q.t(146, 'precedente') - .3, tam=72), AcendePais(m_, 'VEN', a, f=.5), Pin(m_, 'caracas', 'VENEZUELA', 170, -70, a, tam=52, sub='3 de janeiro'), AcendePais(m_, 'CUB', b_, f=.8, borda=4), Pin(m_, 'havana', 'CUBA', 170, 130, b_, tam=52, sub='28 de dezembro'),
                 LT('2º PAÍS DA AMÉRICA LATINA', 400, 610, a + .2, sub='atacado pelos Estados Unidos', tam=50, co=EUA), LT('EM MENOS DE UM ANO', 400, 800, c_, tam=56))
@P(I(148), 'real')
def j_rachou(q):
    m_ = MUNDO(q, (-76., -11.6, 165.), (-76., -11.6, 160.), .20); a = q.t(147, 'rachou') - .25; b_ = q.t(147, 'Dividida') - .3
    return m_, J(AcendePais(m_, ['MEX', 'BRA'], -1., f=.5), AcendePais(m_, ['ARG', 'COL'], -1., co=T_E, f=.6), FI('MÉXICO E BRASIL', 250, 330, .12, linhas=('nota contra novos ataques',), co=CIN, w=440, tam=50, tl=30, letra='#ffffff', giro=-1.), FI('ARGENTINA E COLÔMBIA', 1650, 330, .25, linhas=('do lado do bombardeio',), co=EUA, w=470, tam=46, tl=31, letra='#ffffff', giro=1.),
                 TI('A REGIÃO RACHOU', 330, 760, a, 84, '#ffffff'), LT('DIVIDIDA, NEGOCIA MAIS FRACA', 1560, 760, b_, sub='com Washington, segundo analistas', tam=46))
@P(I(149))
def j_sinuca(q):
    ta = q.t(148, 'condenar') - .35; tb = q.t(148, 'abrir') - .35; tc = q.t(148, 'sinuca') - .35; mira = lambda t: -15.6 * sv(ta - .1, ta + .6, t) + 31.2 * sv(tb - .1, tb + .7, t) - 15.6 * sv(tc, tc + .9, t); recuo = lambda t: 50 + 26 * (.5 - .5 * math.cos(t * 1.7)) + 60 * sv(tc, tc + .9, t)
    return Mesa('noite', (.5, .45)), J(Anim(sinuca(.08, ta, tb)), Anim(taco_fim(mira, .25, folga=recuo)), LT('ANALISTAS AVISAM', 520, 84, .12, tam=50, co=CIN), LT('ITAMARATY', 560, 588, .3, tam=40, co='#ffffff'),
                 LT('CONDENAR O ATAQUE', 1090, 262, ta + .35, tam=44, co=EUA), LT('PODE PESAR NAS NEGOCIAÇÕES', 1368, 428, q.t(148, 'pesar') - .3, sub='com os americanos', tam=36, co=EUA), LT('ABRIR MÃO DO PRINCÍPIO', 1090, 740, tb + .35, tam=44), LT('TAMBÉM COBRA SEU PREÇO', 1380, 575, q.t(148, 'cobra') - .3, tam=38), LT('É A SINUCA DO ITAMARATY', 1280, 84, tc, tam=56))

# ================================================================ 11. VOLTA: hoje, o porto em dois tempos, a gaveta, o povo e a pergunta
@P(I(151), 'real')
def k_agora(q):
    a = q.t(149, 'Trump') - .3; b_ = q.t(149, 'de') - .3; c_ = q.t(150, 'presidente') - .3; d_ = q.t(150, 'nao') - .3
    return PR('c_trump', q, x=480, y=385, w=470, h=500, giro=-1.5, t0=a, zoom=(1., 1.03)), J(TI('E AGORA?', 960, 130, .12, 110, '#ffffff'), LT('TRUMP DIZ QUE CONVERSA COM CUBA', 480, 690, a + .25, tam=40, co=EUA), FI('“DE HORA EM HORA”', 480, 800, b_, co=EUA, w=620, tam=60, letra='#ffffff', giro=-1.),
                 SO('c_diazcanel', 1440, 385, c_, w=470, h=500, giro=1.5), LT('O PRESIDENTE CUBANO DIZ', 1440, 690, c_ + .25, tam=40, co=CUB), FI('NÃO NEGOCIA SOB PRESSÃO', 1440, 800, d_, co=CUB, w=660, tam=56, letra='#ffffff', giro=1.))
@P(I(152))
def k_fase2(q):
    a = q.t(151, 'se') - .3; b_ = q.t(151, 'ninguem') - .3
    return Mesa(luz=(.5, .4)), J(LT('TRUMP FALOU EM “FASE UM”', 960, 170, .12, tam=54, co=EUA), TI('FASE DOIS', 800, 470, .2, 220, AMB), TI('?', 1440, 470, b_, 300, '#ffffff'), LT('SE VIER, NINGUÉM SABE QUAL É', 960, 770, a, tam=60))
@P(p(152, 'um') - .3, 'real')
def k_porto(q):
    a = q.t(152, 'Em') - .25; f = FK('c_iss', q, (.60, .46, 1.35), (.63, .44, 2.0), .92)
    return f, J(Pin(f, (.635, .43), 'PORTO DE HAVANA', -260, -170, q.t(152, 'porto') - .4, tam=60), LT('O QUE DÁ PRA SABER', 420, 800, .15, tam=56, co=CIN))   # foto de hoje fica na cor dela e sem selo de 1898 (o selo entra com a foto de 1898, no plano seguinte)
@P(I(153), 'real')
def k_1898(q):
    a = q.t(152, 'explodiu') - .1; b_ = q.t(152, 'Estados') - .4
    return Emenda(AN('c_maine', q, (.46, .44, 1.12), (.42, .42, 1.3)), AN('c_maine_destroco', q, (.5, .5, 1.04), (.48, .5, 1.16), .94), a, .5), J(Ano(1898, -1.), LT('UM NAVIO AMERICANO', 600, 800, .15, tam=54, co=EUA, t1=b_ + .1), LT('EXPLODIU ALI', 1200, 800, a + .15, tam=54, co=VRM, t1=b_ + .1), LT('E OS ESTADOS UNIDOS ENTRARAM EM CUBA', 960, 800, b_ + .1, tam=54, co=EUA))
@P(I(154), 'real')
def k_2026(q):
    e_ = Com(AN('c_maine_destroco', q, (.48, .5, 1.16), (.47, .5, 1.20), .94), Fica(placa_fim('1898'), 960, 150, -1.)); m_ = Mapa(CUBM, (0, -82.38, 23.05, 4.6), (q.dur, -82.38, 23.05, 4.3), escuro=.12); d_ = Com(m_, J(Fica(placa_fim('2026'), 960, 150, -1.), Pin(m_, 'havana', 'HAVANA', 150, -120, -1., tam=46)))   # o lado de 2026 e MAPA (nao foto com data em cima, nem as luzes da noite, que parecem clarao ao lado da palavra bombas)
    return Metades(e_, d_, lambda t: 1 - .5 * sv(.05, .85, t)), J(LT('BOMBAS AMERICANAS CAÍRAM ALI', 1440, 800, q.t(153, 'bombas') - .3, tam=44))
@P(I(155), 'real')
def k_128(q):
    e_ = Com(AN('c_maine_destroco', q, (.47, .5, 1.20), (.46, .5, 1.26), .94), Fica(placa_fim('1898'), 960, 150, -1.)); m_ = Mapa(CUBM, (0, -82.38, 23.05, 4.3), (q.dur, -82.38, 23.05, 4.1), escuro=.12); d_ = Com(m_, J(Fica(placa_fim('2026'), 960, 150, -1.), Pin(m_, 'havana', 'HAVANA', 150, -120, -1., tam=46))); a = q.t(154, '128') - .25
    return Metades(e_, d_, lambda t: .5), J(Escurece(.38, a - .1, 99., .4), Num(ate(0, 128, a, a + .9), 960, 400, a, tam=250, fmt=lambda n: f'{int(round(n))} ANOS'), LT('A PERGUNTA CONTINUA A MESMA', 960, 625, q.t(154, 'pergunta') - .3, tam=50, co=CIN), TI('QUEM MANDA NA ILHA?', 960, 780, q.t(154, 'quem') - .3, 104, '#ffffff'))
@P(I(156))
def k_gaveta(q):
    a = q.t(155, 'Continuam') - .25
    return Mesa('cinza', (.5, .55), .9), J(Gaveta(lambda t: sv(.05, 1.0, t), _cheques(-9., 11)), LT('OS CHEQUES DO ALUGUEL DE GUANTÁNAMO', 500, 832, .35, tam=46), CB('CONTINUAM NA GAVETA', 1440, 810, a, 72, -3.))
@P(I(157))
def k_cheque(q):
    a = q.t(156, 'manda') - .25; b_ = q.t(156, 'outro') - .3; c_ = q.t(156, 'essa') - .3
    return Mesa('cinza', (.5, .55), .9), J(Gaveta(lambda t: 1., _cheques(-9., 11) + ((cheque('TODO ANO'), 70, 40, 5, a + .15),)), LT('UM LADO MANDA O CHEQUE', 480, 830, a, tam=50, co=EUA, t1=c_ + .1), LT('O OUTRO NÃO DESCONTA', 1420, 830, b_, tam=50, co=CUB, t1=c_ + .1), CB('ESSA BRIGA NÃO ACABOU', 960, 804, c_, 84, -2.))
@P(P0('t12'))
def k_povo(q):   # a ilha apagada, a mesma do apagao de marco (o mapa da noite com as luzes acesas desmentia o "sem luz")
    return Tela2(Solido((7, 10, 18), (13, 18, 30)), ilha(.0, lambda t: 1., luzes=True, cy=400)), J(TI('UM POVO INTEIRO', 960, 690, q.t(157, 'povo') - .35, 104, '#ffffff'), LT('SEM LUZ', 640, 820, q.t(157, 'Sem') - .3, tam=54, co=CIN), LT('SEM COMBUSTÍVEL', 1180, 820, q.t(157, 'sem', 2) - .3, tam=54, co=CIN), LT('DE MADRUGADA, OLHANDO PRO CÉU', 1340, 150, q.t(157, 'olhando') - .3, tam=44, co=CIN))
TOON('t12')
@P(I(160))
def k_pergunta(q):
    ov = []
    for i, (n, ic) in enumerate((('SEGURANÇA', 'escudo'), ('LIBERDADE', 'aberto_fim'), ('DINHEIRO', 'cifrao'))):
        ti = q.t(159, n[:6]) - .3; x = 480 + i * 480; ov += [FI(n, x, 650, ti, co=AMB, w=400, tam=64, giro=(-2, 1.5, -1)[i]), IC(ic, x, 480, ti + .08, 150)]
    return Mesa(luz=(.5, .4)), J(LT('ME CONTA NOS COMENTÁRIOS', 960, 120, .12, tam=54, co=CIN), LT('PRA VOCÊ, O QUE PESA MAIS NESSA HISTÓRIA?', 960, 260, q.t(159, 'pra') - .3, tam=62), *ov)
@P(TOTAL, 'fundo')
def k_fim(q):
    return Fim(Borra(FotoK(M('c_baia'), (0, .5, .5, 1.05), (q.dur, .5, .5, 1.25)), 7., .42)), J(TI('PRA VOCÊ, O QUE PESA MAIS?', 700, 56, .15, 46, '#ffffff'), TI('SEGURANÇA, LIBERDADE OU DINHEIRO?', 700, 122, .3, 58, AMB),
        FI('INSCREVA-SE', 560, 700, q.t(160, 'inscreve') - .2, co=VRM, w=520, tam=84, letra='#ffffff'), LT('O QUE TEM POR TRÁS DA NOTÍCIA', 560, 830, q.t(160, 'tras') - .35, tam=42), Preto(q.dur - .7, q.dur - .05))
