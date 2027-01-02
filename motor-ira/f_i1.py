# ================================================================ 1. GANCHO
@P(I(1), 'real')
def a_noite(q):
    m_ = MAPA(IRAB, q, (53.2, 32.6, 26.), (53.2, 32.7, 24.), .62)
    return m_, J(AcendePais(m_, 'IRN', .5, co=(150, 120, 60), f=.16), LT('1º DE JANEIRO DE 2027', 960, 170, .25, tam=78, sub='no Brasil', ts=.5), LT('SÁBADO, MADRUGADA', 960, 800, w(q, 0, 'madrugada') - .2, tam=66, sub='no Irã', ts=.52, co=IRA_))
@P(I(2), 'real')
def a_doze(q):
    m_ = MAPA(IRAB, q, *IRV, .58); ts = dict(teera=w(q, 1, 'Teerã'), mashhad=w(q, 1, 'Mashhad'), isfahan=w(q, 1, 'Isfahan'), qom=w(q, 1, 'Qom')); r = w(q, 1, 'imprensa'); z = [c_ for c_ in DOZE if c_ not in ts]
    return m_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.16), *[Pulsa(m_, c_, ts.get(c_, r + .22 * z.index(c_) if c_ in z else 0)) for c_ in DOZE], Pin(m_, 'teera', 'TEERÃ', 110, -100, ts['teera'], tam=48), Pin(m_, 'mashhad', 'MASHHAD', -130, 90, ts['mashhad'], tam=48), Pin(m_, 'isfahan', 'ISFAHAN', 120, 70, ts['isfahan'], tam=48), Pin(m_, 'qom', 'QOM', 130, 40, ts['qom'], tam=48),
                 LT('PELO MENOS 12 CIDADES', 960, 812, w(q, 1, 'doze'), tam=64, sub='na conta da imprensa', ts=.5))
@P(I(3), 'real')
def a_cargueiro(q):
    b_ = w(q, 2, 'meio') - .05; c_ = w(q, 2, 'rampa') - .25
    return Passa((0, V27(.05, q, .85, 1.3)), (b_, V27(4.05, q, .58, 1.42, .55)), (c_, V27(8.06, q, .8, 1.3))), J(CC27(), LT('NO MEIO DO GOLFO PÉRSICO', 960, 790, b_ + .1, tam=58, t1=c_ - .1))
@P(I(4), 'real')
def a_solta(q):
    b_ = 1.75; c_ = 3.3
    return Passa((0, V27(8.95, q, .8, 1.3)), (b_, V27(10.69, q, .9, 1.25)), (c_, V27(16.57, q, 1., 1.25, .51))), J(CC27(), LT('A BOMBA NÃO NUCLEAR MAIS POTENTE', 960, 790, w(q, 3, 'mais'), tam=58, sub='que os Estados Unidos já usaram em combate', ts=.62))
@P(I(5), 'real')
def a_mae(q):
    f = FR('f_moab', q, (.45, .55, 1.04), (.38, .55, 1.28), .72, .9); a = w(q, 4, 'Mãe')
    return f, J(DT('2003', 'a MOAB, na base de Eglin, Flórida'), TI('A MÃE DE', 960, 330, a, tam=130), TI('TODAS AS BOMBAS', 960, 520, a + .35, tam=190, co=AMB))
@P(I(7))
def a_47(q):
    return Mesa(), J(Anim(relogios(w(q, 5, '47') - .1, 999.)), LT('O ATAQUE, EXPLICADO COM UM NÚMERO', 960, 800, .6, t1=q.i(6), tam=56, co=GOV), LT('ATAQUES DO IRÃ, SEGUNDO ELE', 1380, 400, q.i(6) + .3, tam=54, co=GOV))
@P(ABRE[0])
def a_73(q):
    return Mesa(), J(Anim(relogios(-5., w(q, 7, '73') - .1)), LT('ENTRE OS DOIS NÚMEROS, QUASE TUDO', 960, 800, w(q, 8, 'diferença'), tam=58))
PULA(ABRE[1])
# ================================================================ 2. PROMESSA
TOON('t00')
@P(I(14))
def b_partes(q):
    its = (('1', 'A NOITE DO ATAQUE', w(q, 10, 'aconteceu'), AMB), ('2', 'A BOMBA', w(q, 10, 'essa', 2) if False else w(q, 10, 'bomba'), AMB), ('3', 'COMO A BRIGA COMEÇOU', w(q, 11, 'briga'), AMB), ('4', 'ONDE ISRAEL ENTRA', w(q, 11, 'Israel'), ISR), ('5', 'OS MOTIVOS DE TRUMP', w(q, 12, 'Trump'), GOV), ('6', 'OS OUTROS PRESIDENTES', w(q, 13, 'outros'), GOV), ('7', 'IRÃ, MUNDO E O SEU BOLSO', w(q, 13, 'muda'), IRA_))
    pos = [(430, 220), (960, 220), (1490, 220), (430, 480), (960, 480), (1490, 480), (960, 740)]
    return BO('f_teera26', q, .34, 7.), J(LT('NESTE VÍDEO', 960, 100, .3, tam=52, co=CIN), *[FI(t_, x, y, a, co=co, w=490 if i < 6 else 640, tam=52, num=int(n), giro=(-1.5, 1.2, -1., 1.5, -1.3, 1., 0)[i]) for i, ((n, t_, a, co), (x, y)) in enumerate(zip(its, pos))])
@P(I(16))
def b_aviso(q):
    a = w(q, 15, 'Tudo'); b_ = w(q, 15, 'madrugada')
    return Mesa(), J(TI('UM AVISO', 960, 450, .15, tam=150, co=AMB, t1=w(q, 15, 'Tudo') - .1), LT('ESTA GUERRA ESTÁ EM ANDAMENTO', 960, 130, w(q, 14, 'guerra'), tam=64, co=VRM), dia('JANEIRO', 2, '2027', 620, 470, b_ + .5, esc=1.25, giro=-3.), LT('TUDO AQUI VALE ATÉ ESTA MADRUGADA', 1290, 420, a, tam=46), LT('HORÁRIO DE BRASÍLIA', 1290, 540, w(q, 15, 'horário'), tam=46, co=CIN))
# ================================================================ 3. A NOITE
@P(I(17), 'real')
def c_juntos(q):
    b0 = w(q, 16, 'israelenses') - .35; m_ = MAPA(ORI, q, (46, 31, 40), (46.5, 31.4, 36), .45); a = w(q, 16, 'Estados'); b_ = b0 + .25; tk = lambda i, v=1.: VI('v_tomahawk2027', i, q, v)
    return Passa((0, tk(.75)), (2.55, tk(4.6, .9)), (min(4.3, b0 - .6), tk(9.0, .9)), (b0, m_)), J(DT('1º JAN 2027', 'navios americanos disparam mísseis na abertura do ataque', .1, b0 - .1), LT('ESTADOS UNIDOS + ISRAEL', 960, 800, a, tam=64, co=GOV, t1=b0 - .1), De(b0, J(AcendePais(m_, 'IRN', 0., co=VERD, f=.34), AcendePais(m_, 'ISR', .2, co=OSSO, f=.6), Pin(m_, 'telaviv', 'ISRAEL', -130, -120, .2, co=ISR, tam=50))), LT('“ALIANÇA VERDADEIRA”', 960, 800, w(q, 16, 'Aliança'), tam=64, sub='o nome que Israel deu à operação', ts=.52, co=ISR))
@P(I(19))
def c_alvos(q):
    ts = (w(q, 17, 'comandantes'), w(q, 17, 'bases'), w(q, 17, 'programa'), w(q, 18, 'armas')); its = (('soldado', 'COMANDANTES', 'Exército de Israel', ISR), ('foguete', 'BASES DE MÍSSEIS', 'Exército de Israel', ISR), ('fabrica', 'PROGRAMA NUCLEAR', 'Exército de Israel', ISR), ('lupa', 'ARMAS QUÍMICAS?', 'locais suspeitos, segundo a CNN', CIN))
    return Mesa('noite'), J(LT('OS ALVOS, SEGUNDO CADA UM', 960, 130, .2, tam=58), *[x for i, (ic, n, s_, co) in enumerate(its) for x in (IC(ic, 285 + i * 450, 360, ts[i], 190), FI(n, 285 + i * 450, 620, ts[i] + .12, (s_,), co=co, w=420, tam=50, tl=34))])
@P(I(21), 'real')
def c_guarda(q):
    f = FR('f_b1', q, (.45, .5, 1.02), (.55, .5, 1.2)); a = w(q, 19, 'Guarda')
    return f, J(DT('ABRIL DE 2026', 'B-1B em base de apoio ao Comando Central'), FI('COMANDO CENTRAL DOS EUA', 620, 640, w(q, 19, 'Comando'), ('“grandes operações de combate”',), co=GOV, w=800, tam=58, tl=44, letra='#ffffff'), FI('GUARDA REVOLUCIONÁRIA', 1420, 660, a, ('tropa de elite do regime', 'responde ao líder supremo'), co=IRA_, w=720, tam=56, tl=42, letra='#ffffff'))
@P(t0(22) - .24, 'real')
def c_bunker(q):
    m_ = MAPA(IRAB, q, (55.5, 33.6, 20.), (58.6, 35.6, 12.), .5); a = w(q, 21, 'bunker')
    return m_, J(LT('UM ALVO AINDA MAIOR', 960, 160, w(q, 21, 'alvo'), tam=62, co=VRM), Pulsa(m_, 'mashhad', a), Pin(m_, 'mashhad', 'MASHHAD', -230, 130, a, tam=58, sub='um bunker, segundo o New York Times'))
@P(I(23), 'real')
def c_mojtaba(q):
    b_ = w(q, 22, 'Mojtaba'); a = w(q, 22, 'chance'); c_ = w(q, 22, 'Irã', 2) - .1; f = FR('f_mashhad', q, (.5, .5, 1.02), (.47, .52, 1.3), .95)
    return f, J(DT('2016', 'Mashhad à noite, vista de um avião'), FI('MOJTABA KHAMENEI', 960, 400, b_, ('líder supremo do Irã',), co=IRA_, w=700, tam=68, tl=44, letra='#ffffff'), LT('TRUMP: “50-50, TALVEZ 70-30”', 960, 640, a, tam=62, sub='a chance de ele ter morrido, ao New York Times', ts=.58, co=GOV), LT('O IRÃ NÃO CONFIRMOU', 960, 810, c_, tam=60, co=CIN))
TOON('t01')
@P(I(25), 'real')
def c_resposta(q):
    m_ = MAPA(ORI, q, (43.5, 32.6, 26), (43.0, 32.8, 24), .5); a = w(q, 24, 'dezenas')
    return m_, J(AcendePais(m_, 'IRN', 0., co=VERD, f=.3), AcendePais(m_, 'ISR', .2, co=OSSO, f=.55), *[Rota(m_, CID[c_], CID['telaviv'], a + i * .3, 1.3, co=IRA_, curva=.16 + .05 * i) for i, c_ in enumerate(('hamadan', 'isfahan', 'tabriz'))], LT('DEZENAS DE MÍSSEIS', 960, 800, a, tam=66), LT('EM DIREÇÃO A ISRAEL', 960, 160, w(q, 24, 'direção'), tam=52, co=ISR))
@P(I(26), 'real')
def c_sirene(q):
    a = w(q, 25, 'sirenes'); b_ = w(q, 25, 'abrigos')
    return FR('f_sirene', q, (.45, .4, 1.02), (.42, .35, 1.3), .85), J(DT('2014', 'sirene de alerta em Israel'), LT('SIRENES EM VÁRIAS REGIÕES', 960, 700, a, tam=62, co=ISR), LT('OS MORADORES VÃO PROS ABRIGOS', 960, 810, b_ - .5, tam=56, co=ISR))
@P(I(27), 'real')
def c_golfo(q):
    m_ = MAPA(ORI, q, (50, 28, 24), (49.6, 27.6, 21), .45); a = w(q, 26, 'Golfo'); b_ = w(q, 26, 'Arábia')
    return m_, J(AcendePais(m_, 'IRN', 0., co=VERD, f=.3), AcendePais(m_, ('KWT', 'ARE', 'BHR', 'QAT'), a, co=(242, 178, 51), f=.4), AcendePais(m_, 'SAU', b_, co=(242, 178, 51), f=.25), Rota(m_, CID['shiraz'], CID['riad'], b_, 1., co=IRA_), LT('A ARÁBIA SAUDITA DIZ QUE INTERCEPTOU 5', 960, 800, w(q, 26, 'interceptou') - .2, tam=54))
@P(I(29))
def c_mortos(q):
    a = w(q, 27, 'Saeed'); b_ = w(q, 27, 'quatro'); c_ = w(q, 28, 'menino'); d_ = w(q, 28, 'iniciais')
    return NOITE(), J(LT('SEGUNDO AUTORIDADES E A TV ESTATAL DO IRÃ', 960, 120, .25, tam=50, co=IRA_), FI('SAEED JALILI', 560, 380, a, ('conselheiro do líder supremo', 'morto em Teerã'), co=IRA_, w=800, tam=72, tl=46, letra='#ffffff'), Num(lambda t: 4, 1400, 330, b_, tam=230, sub='MORTOS EM BANDAR ABBAS', subtam=.19), LT('UM MENINO DE 2 ANOS, EM TEERÃ', 960, 700, c_, tam=56, sub='segundo uma autoridade médica', ts=.56), LT('NÚMEROS INICIAIS', 960, 838, d_, tam=44, co=CIN))
@P(I(30), 'real')
def c_dias(q):
    f = FR('f_capitolio', q, (.5, .40, 1.02), (.5, .5, 1.16), .75, .9)
    return f, J(FI('O GOVERNO AVISOU PARLAMENTARES', 960, 560, w(q, 29, 'avisou'), co=GOV, w=980, tam=62, letra='#ffffff'), LT('OS ATAQUES DEVEM CONTINUAR POR DIAS', 960, 740, w(q, 29, 'continuar') - .2, tam=60))
