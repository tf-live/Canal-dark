# ================================================================ 5. COMO CHEGAMOS ATE AQUI
@P(I(75))
def e_volta(q):
    a = w(q, 74, '73'); return NOITE(), J(Anim(historia(ini53=a, y=430)), LT('POR QUE ESSA BOMBA CAIU', 960, 200, .5, tam=60, co=CIN), LT('VOLTANDO 73 ANOS', 960, 790, a, tam=70, co=IRA_))
@P(I(76), 'real')
def e_mossa(q):
    f = AN('f_53a', q, (.5, .5, 1.05), (.4, .4, 1.25), .8); return f, J(DT('AGO 1953', 'manifestação em Teerã'), FI('MOHAMMAD MOSSADEGH', 960, 680, w(q, 75, 'Mohammad'), ('primeiro-ministro do Irã',), co=IRA_, w=820, tam=66, tl=44, letra='#ffffff'))
@P(I(77), 'real')
def e_oleo(q):
    f = AN('f_abadan', q, (.5, .5, 1.02), (.6, .5, 1.2), .9); return f, J(DT('1951', 'refinaria de Abadan, no Irã'), LT('O PETRÓLEO SAI DA MÃO DOS BRITÂNICOS', 960, 800, w(q, 76, 'tirou'), tam=60))
@P(I(78), 'real')
def e_golpe(q):
    f = AN('f_53b', q, (.55, .5, 1.05), (.68, .5, 1.3), .95); return f, J(DT('19 AGO 1953', 'tanques em Teerã'), LT('DERRUBADO', 960, 690, w(q, 77, 'derrubado'), tam=96, co=VRM), LT('E NÃO FOI SÓ BRIGA INTERNA', 960, 818, w(q, 77, 'briga') - .6, tam=54))
@P(I(80), 'real')
def e_cia(q):
    f = BO('f_53c', q, .38); a = w(q, 78, 'CIA'); b_ = w(q, 78, 'teoria'); c_ = w(q, 79, 'reconheceu')
    return f, J(FI('CIA', 620, 330, a, ('serviço secreto americano',), co=GOV, w=640, tam=96, tl=44, letra='#ffffff', giro=-1.5), FI('MI6', 1300, 330, a + .7, ('serviço secreto britânico',), co=CIN, w=640, tam=96, tl=44, giro=1.5), LT('AJUDARAM A ORGANIZAR O GOLPE', 960, 560, w(q, 78, 'organizar') - .3, tam=60), CB('RECONHECIDO PELA CIA', 960, 740, c_, tam=80, co=VDE, sub='em 2013, sessenta anos depois'))
@P(I(82), 'real')
def e_xa(q):
    f = AN('f_53d', q, (.5, .55, 1.05), (.6, .5, 1.25), .75); a = w(q, 80, 'rei'); return f, J(DT('AGO 1953', 'praça Toopkhaneh, em Teerã'), FI('O XÁ', 960, 420, w(q, 80, 'xá'), ('rei aliado dos americanos',), co=AMB, w=700, tam=100, tl=46), LT('MAIS DE 25 ANOS DE GOVERNO AUTORITÁRIO', 960, 680, w(q, 80, 'vinte'), tam=58), LT('A RAIVA ACUMULA', 960, 800, w(q, 81, 'raiva'), tam=58, co=VRM))
@P(I(83))
def e_cal53(q): return NOITE(), J(Anim(historia(ini53=.1, y=430)), LT('AQUI COMEÇA O CALENDÁRIO DO IRÃ', 960, 790, w(q, 82, 'calendário'), tam=66, co=IRA_))
@P(I(84), 'real')
def e_1979(q):
    f = AN('f_79a', q, (.35, .45, 1.1), (.28, .35, 1.4), .95); a = w(q, 83, 'xá'); b_ = w(q, 83, 'aiatolás'); c_ = w(q, 83, 'Em', 2); return f, J(DT('NOV 1979', 'embaixada dos EUA em Teerã'), LT('O XÁ FOGE', 960, 620, a, t1=c_, tam=62), LT('OS AIATOLÁS TOMAM O PODER', 960, 740, b_, t1=c_, tam=62), LT('ESTUDANTES INVADEM A EMBAIXADA AMERICANA', 960, 800, c_ + .4, tam=60))
@P(I(85), 'real')
def e_refens(q):
    f = BO('f_79c', q, .36); a = w(q, 84, 'Cinquenta'); b_ = w(q, 84, '444'); return f, J(Num(lambda t: 52, 560, 360, a, tam=300, sub='REFÉNS', subtam=.22), Num(ate(0, 444, b_, b_ + .7), 1330, 360, b_, tam=300, sub='DIAS', subtam=.22))
@P(I(86))
def e_cal79(q): return NOITE(), J(Anim(historia(ini53=-5., ini79=.1, y=400)), LT('AQUI COMEÇA O CALENDÁRIO DE TRUMP', 960, 790, w(q, 85, 'calendário'), tam=66, co=GOV))
@P(I(88), 'real')
def e_1983(q):
    f = AN('f_beirute83', q, (.5, .5, 1.02), (.45, .55, 1.22), .9); a = w(q, 86, '241'); return f, J(DT('23 OUT 1983', 'Beirute, Líbano'), LT('241 MILITARES AMERICANOS MORTOS', 960, 690, a, tam=62, co=GOV), LT('WASHINGTON CULPA O HEZBOLLAH', 960, 810, w(q, 87, 'Washington'), tam=54, sub='grupo armado que o Irã financia', ts=.56, co=GOV))
@P(I(90), 'real')
def e_1988(q):
    f = AN('f_vincennes', q, (.5, .5, 1.02), (.55, .5, 1.2), .95); a = w(q, 88, 'avião'); b_ = w(q, 88, 'engano'); c_ = w(q, 89, 'nunca'); d_ = w(q, 89, '290') - .1
    return f, J(DT('1988', 'o navio USS Vincennes'), LT('DERRUBOU UM AVIÃO DE PASSAGEIROS IRANIANO', 960, 800, a, t1=b_, tam=56), LT('WASHINGTON DIZ: FOI ENGANO', 560, 700, b_, t1=d_ - .1, tam=48, co=GOV), LT('O IRÃ NUNCA ACEITOU', 1400, 700, c_, t1=d_ - .1, tam=48, co=IRA_), LT('290 MORTOS', 960, 760, d_, tam=110, co=IRA_))
@P(I(92))
def e_603(q):
    a = w(q, 90, 'bombas'); b_ = w(q, 91, '603'); return NOITE(), J(Anim(historia([(.1, 1983, '241 AMERICANOS', GOV, -1, 110), (.2, 1988, '290 NO VOO 655', IRA_, 1, 75), (.6, 2003, 'GUERRA DO IRAQUE', GOV, -1, 110)], y=400)), LT('BOMBAS DE BEIRA DE ESTRADA', 960, 560, a, tam=52), Num(ate(0, 603, b_, b_ + .7), 960, 700, b_, tam=130, co='#9db9ee', sub='SOLDADOS AMERICANOS, NA CONTA DO PENTÁGONO', subtam=.28))
@P(I(93))
def e_mortos(q): return NOITE(), J(Anim(historia(ini53=-5., ini79=-5., y=400)), LT('CADA PAÍS GUARDOU OS SEUS MORTOS', 960, 190, w(q, 92, 'guardou'), tam=60), LT('E CONTA A PARTIR DE UM DIA DIFERENTE', 960, 790, w(q, 92, 'conta'), tam=58))
@P(P0('t04'), 'real')
def e_medo(q):
    f = FR('f_centri', q, (.5, .5, 1.05), (.55, .45, 1.25), .8); return f, J(DT('1984', 'centrífugas de urânio, nos EUA'), TI('O MEDO MAIOR', 960, 480, w(q, 93, 'medo'), tam=150), LT('A BOMBA ATÔMICA', 960, 690, w(q, 93, 'bomba'), tam=72, co=VRM))
TOON('t04')
@P(I(96), 'real')
def e_uranio(q):
    f = FR('f_natanz', q, (.5, .5, 1.05), (.5, .5, 1.3), .85); return f, J(DT('JUN 2025', 'usina de Natanz vista de satélite'), LT('ATÉ ONDE SE SABE, NÃO TEM', 960, 660, w(q, 95, 'não'), tam=62), LT('TEM URÂNIO ENRIQUECIDO', 960, 790, w(q, 95, 'urânio'), tam=72, sub='o material que leva até ela', ts=.5))
@P(t0(97) - .24)
def e_2015(q):
    a = w(q, 96, 'acordo'); return BO('f_natanz', q, .34), J(TI('2015', 260, 130, .2, tam=130, co=AMB), LT('O ACORDO NUCLEAR, NO GOVERNO OBAMA', 1100, 130, a, tam=52), FI('O IRÃ ACEITA', 960, 480, w(q, 96, 'aceitou'), ('limitar o programa', 'abrir as portas a inspetores'), co=IRA_, w=900, tam=70, tl=54, letra='#ffffff'))
@P(I(99))
def e_trato(q):
    return Mesa(), J(FI('EM TROCA', 960, 220, w(q, 97, 'troca'), ('as sanções caem',), co=GOV, w=760, tam=64, tl=50, letra='#ffffff'), FI('QUEM DEFENDIA', 500, 610, w(q, 97, 'defendia'), ('“é a melhor', 'trava possível”'), co=PAP, w=760, tam=58, tl=52, giro=-1.3), FI('QUEM CRITICAVA', 1400, 610, w(q, 98, 'criticava'), ('“tem prazo e enche o caixa', 'de um regime perigoso”'), co=PAP, w=840, tam=58, tl=52, giro=1.3))
@P(I(101))
def e_2018(q):
    a = w(q, 99, '2018') - .5; b_ = w(q, 99, 'tirou'); return Mesa(), J(dia('MAIO', 8, '2018', 480, 440, a, esc=1.3, giro=-3.), FI('ACORDO NUCLEAR', 1260, 320, .3, ('assinado em 2015',), co=AMB, w=760, tam=66, tl=44), CB('EUA FORA', 1260, 520, b_, tam=120), LT('OS INSPETORES DIZIAM QUE O IRÃ VINHA CUMPRINDO', 1180, 790, w(q, 100, 'inspetores'), tam=46, co=CIN))
@P(I(103))
def e_60(q): return NOITE(), J(LT('O IRÃ ACELERA', 960, 150, w(q, 101, 'acelerou'), tam=64, co=IRA_), Anim(enriquece(w(q, 101, 'cinco') - .1, w(q, 101, 'sessenta'), w(q, 102, 'noventa') - .1)))
@P(I(104), 'real')
def e_2020(q):
    m_ = MAPA(ORI, q, (46, 33, 26), (45, 33.2, 16), .5); a = w(q, 103, 'Qasem'); return m_, J(DT('JAN 2020'), Pulsa(m_, 'bagda', w(q, 103, 'matar')), Pin(m_, 'bagda', 'BAGDÁ', 130, -100, w(q, 103, 'matar'), tam=50), FI('QASEM SOLEIMANI', 960, 740, a, ('comandava as milícias aliadas do Irã',), co=IRA_, w=900, tam=64, tl=44, letra='#ffffff'))
@P(I(105), 'real')
def e_2024(q):
    m_ = MAPA(ORI, q, (44, 32.5, 27), (43.5, 32.6, 25), .5); a = w(q, 104, 'Irã'); b_ = w(q, 104, 'junho') - .3
    return m_, J(AcendePais(m_, 'IRN', .1, co=VERD, f=.32), AcendePais(m_, 'ISR', .1, co=OSSO, f=.55), Ano('2024', .1, b_, sub='ataques diretos, pela primeira vez'), Ano('JUN 2025', b_, sub='a Guerra dos Doze Dias'), Rota(m_, CID['isfahan'], CID['telaviv'], a + .3, 1.2, co=IRA_), Rota(m_, CID['telaviv'], CID['isfahan'], a + .8, 1.2, co=ISR), LT('GUERRA DOS DOZE DIAS', 960, 800, w(q, 104, 'Guerra'), tam=74))
@P(I(106), 'real')
def e_b2(q):
    b_ = w(q, 105, 'bombardeiros'); c_ = w(q, 105, 'mísseis'); m_ = MAPA(IRAB, type(q)(q.a + b_ + .6, q.z), (52.2, 34.0, 12), (51.6, 33.8, 9.5), .45)
    return Passa((0, FR('f_b2deserto', q, (.5, .5, 1.02), (.5, .48, 1.25))), (b_ + .6, m_)), J(DT('ARQUIVO', 'bombardeiro B-2', .1, b_ + .55), LT('OS ESTADOS UNIDOS ENTRAM', 960, 800, w(q, 105, 'Estados'), t1=b_ + .55, tam=62, co=GOV), De(b_ + .6, J(Pin(m_, 'fordow', 'FORDOW', -150, -110, q.t(105, 'Fordow') - b_ - .85, co=GOV, tam=52, sub='bombardeiros B-2'), Pin(m_, 'natanz', 'NATANZ', 170, -60, q.t(105, 'Natanz') - b_ - .85, co=GOV, tam=52, sub='bombardeiros B-2'), Pin(m_, 'isfahan', 'ISFAHAN', -150, 100, q.t(105, 'Isfahan') - b_ - .9, co=GOV, tam=52, sub='mísseis de cruzeiro'))))
@P(I(107))
def e_aniq(q): return Mesa(), J(FI('PROGRAMA NUCLEAR DO IRÃ', 960, 330, .2, co=IRA_, w=900, tam=70, letra='#ffffff'), CB('ANIQUILADO', 960, 530, w(q, 106, 'aniquilado'), tam=130, sub='segundo Trump, em 2025'), LT('A HISTÓRIA ESTAVA LONGE DE ACABAR', 960, 800, w(q, 106, 'longe') - .5, tam=56))
# ================================================================ 6. 2026
@P(t0(108) - .24, 'real')
def f_janeiro(q): return FR('f_teera4', q, (.5, .55, 1.02), (.55, .55, 1.2), .6, .5), J(DT('ARQUIVO', 'Teerã, 2007'), TI('JANEIRO DE 2026', 960, 430, w(q, 107, 'Em'), tam=150, co=AMB), LT('O REGIME ESMAGA UMA ONDA DE PROTESTOS', 960, 720, w(q, 107, 'regime'), tam=60, co=VRM))
@P(I(110))
def f_contas(q):
    a = w(q, 108, '3.117'); b_ = w(q, 108, 'mais'); c_ = w(q, 109, 'trinta'); return NOITE(), J(Cal(0), Anim(barras([(a, 'O GOVERNO ADMITE', 3117, IRA_, '3.117'), (b_, 'ORGANIZAÇÃO DE DIREITOS HUMANOS, NOS EUA', 7000, AMB, '+7.000'), (c_, 'ESTIMATIVAS, SEM VERIFICAÇÃO INDEPENDENTE', 30000, '#8d8778', '+30.000')], x0=260, y0=300, w=1400, hb=100, vao=96, maxv=31000.)))
@P(I(111), 'real')
def f_28fev(q):
    return VI('v_portaavioes26', 23.6, q, 1., (.5, .5, 1.)), J(Cal(1, t0=-1.), dia('FEVEREIRO', 28, '2026', 420, 440, w(q, 110, '28'), esc=1.05, giro=-3.), LT('ESTADOS UNIDOS E ISRAEL ATACAM', 1230, 690, w(q, 110, 'Estados'), tam=54), LT('NO MEIO DE UMA NEGOCIAÇÃO', 1230, 800, w(q, 110, 'negociação') - .3, tam=50, co=CIN), LT('28 FEV 2026: PORTA-AVIÕES ABRAHAM LINCOLN', 1420, 190, .2, tam=34, co=CIN))
@P(I(112))
def f_khamenei(q):
    a = w(q, 111, 'Ali'); b_ = w(q, 111, 'Mojtaba'); return BO('f_santuario', q, .32), J(Cal(1, t0=-1.), FI('ALI KHAMENEI', 560, 400, a, ('líder supremo desde 1989', 'morto no primeiro dia'), co=IRA_, w=760, tam=76, tl=48, letra='#ffffff', giro=-1.5), Anim(setas([(770, 530, 970, 630, b_ - .3, AMB)])), FI('MOJTABA KHAMENEI', 1380, 640, b_, ('o filho, assume dias depois',), co=IRA_, w=760, tam=70, tl=48, letra='#ffffff', giro=1.5))
@P(I(113), 'real')
def f_resposta(q):
    m_ = MAPA(ORI, q, (46, 30.5, 30), (46.5, 30.2, 27), .45); a = w(q, 112, 'Israel'); b_ = w(q, 112, 'bases'); return m_, J(AcendePais(m_, 'IRN', .1, co=VERD, f=.32), Rota(m_, CID['isfahan'], CID['telaviv'], a, 1., co=IRA_), *[Rota(m_, CID['shiraz'], CID[c_], b_ + i * .2, .9, co=IRA_) for i, c_ in enumerate(('kuwait', 'manama', 'doha', 'dubai'))], LT('MÍSSEIS CONTRA ISRAEL', 620, 170, a, tam=50, co=ISR), LT('E CONTRA BASES AMERICANAS NO GOLFO', 960, 810, b_, tam=56, co=GOV))
@P(P0('t05'), 'real')
def f_ormuz(q):
    f = FR('f_ormuz', q, (.5, .5, 1.02), (.55, .42, 1.25), .95); return f, J(DT('2020', 'imagem de satélite da NASA'), TI('ESTREITO DE ORMUZ', 960, 640, w(q, 113, 'Estreito'), tam=130, co=AMB), LT('ONDE MAIS DÓI', 960, 800, w(q, 113, 'dói') - .2, tam=56))
TOON('t05')
@P(I(116), 'real')
def f_corredor(q):
    m_ = MAPA(HOR, q, (56., 26.3, 11), (56.3, 26.3, 7.5), .25); a = w(q, 115, 'corredor'); b_ = w(q, 115, 'quinto') - .3
    return m_, J(Rota(m_, (53.2, 26.0), (56.5, 26.52), a, 1., co=AMB, curva=-.10), Rota(m_, (56.5, 26.52), (58.6, 24.9), a + .8, 1., co=AMB, curva=.18), Pin(m_, (54.6, 27.35), 'IRÃ', 40, -60, .3, co=IRA_, tam=56, raio=4), Pin(m_, (56.5, 26.52), 'ORMUZ', 190, 90, a, tam=52), LT('1 EM CADA 5 BARRIS DO MUNDO PASSAVA AQUI', 960, 800, b_, tam=58))
@P(I(118), 'real')
def f_120(q):
    a = w(q, 116, 'cento'); b_ = w(q, 117, 'maior'); f = BO('f_petro2', q, .42); return f, J(Num(ate(70, 120, a - .4, a + .6), 960, 320, a - .4, tam=280, sub='DÓLARES O BARRIL', subtam=.2, fmt=lambda n: f'+{int(round(n))}' if n > 119 else f'{int(round(n))}'), LT('A MAIOR INTERRUPÇÃO DE OFERTA DA HISTÓRIA DO PETRÓLEO', 960, 710, b_, tam=54, sub='segundo a Agência Internacional de Energia', ts=.6))
@P(I(120), 'real')
def f_abril(q):
    f = FR('f_porta2', q, (.5, .5, 1.02), (.45, .5, 1.2), .85); a = w(q, 118, 'trégua'); b_ = w(q, 119, 'bloquear'); return f, J(Cal(3), LT('TRÉGUA, COSTURADA PELO PAQUISTÃO', 960, 300, a, tam=56, t1=b_ - .1), LT('AS CONVERSAS TRAVAM', 960, 420, w(q, 119, 'travaram'), tam=52, t1=b_ - .1, co=CIN), LT('A MARINHA AMERICANA BLOQUEIA OS PORTOS DO IRÃ', 960, 720, b_, tam=56, co=GOV), LT('FOTO: PORTA-AVIÕES EM ORMUZ, 2012', 1500, 822, .2, tam=32, co=CIN))
@P(t0(121) - .24, 'real')
def f_junho(q): return FR('f_versalhes', q, (.5, .5, 1.02), (.5, .4, 1.2), .8), J(Cal(5), LT('ACORDO PRELIMINAR DE 14 PONTOS', 960, 690, w(q, 120, 'preliminar'), tam=60), LT('ASSINADO POR TRUMP NO PALÁCIO DE VERSALHES', 960, 800, w(q, 120, 'Versalhes'), tam=52, co=GOV))
@P(I(123))
def f_termos(q):
    ts = (w(q, 121, 'fim'), w(q, 121, 'Ormuz'), w(q, 121, 'trezentos')); return Mesa(), J(Cal(5, t0=-1.), *[FI(n, 420 + i * 540, 360, ts[i], (s_,), co=AMB, w=500, tam=56, tl=42) for i, (n, s_) in enumerate((('FIM DO BLOQUEIO', 'dos portos do Irã'), ('ORMUZ ABERTO', 'para os navios'), ('US$ 300 BILHÕES', 'pra reconstruir o Irã')))], CB('DUROU 3 SEMANAS', 960, 680, w(q, 122, 'três') - .2, tam=130))
@P(I(126))
def f_lados(q):
    a = w(q, 123, 'voltou') - .3; b_ = w(q, 124, 'Israel'); c_ = w(q, 124, 'sanções') - .6; d_ = w(q, 125, 'morto') - .2; return NOITE(), J(Cal(6, t0=w(q, 125, 'julho') - .5), Anim(dois_lados([(a, '!O IRÃ VOLTOU A ATACAR'), (a + .5, 'navios comerciais')], [(b_, '!ISRAEL SEGUIU BOMBARDEANDO'), (b_ + .4, 'o Líbano'), (c_, '!AS SANÇÕES VOLTARAM')], .1, y0=190, h=440, titulo_esq='WASHINGTON DIZ', titulo_dir='TEERÃ DIZ', cores=(GOV, IRA_), tam=46)), CB('ACORDO MORTO', 960, 745, d_, tam=96, sub='Trump, 8 de julho de 2026'))
@P(I(127), 'real')
def f_baixo(q):
    f = FR('f_navio_sol', q, (.5, .5, 1.02), (.5, .5, 1.22), 1.); return f, J(Cal(7, 9, .3, 4.), LT('FOTO: NAVIO AMERICANO EM ORMUZ, 2005', 1460, 836, .2, tam=32, co=CIN), LT('GUERRA EM FOGO BAIXO', 960, 300, w(q, 126, 'guerra'), tam=70), LT('O BLOQUEIO VOLTOU', 960, 560, w(q, 126, 'bloqueio') - .2, tam=54), LT('PETROLEIROS ATACADOS', 960, 660, w(q, 126, 'Petroleiros'), tam=54), LT('+9 MIL SOLDADOS AMERICANOS NA REGIÃO', 960, 770, w(q, 126, 'Nove'), tam=54, co=GOV))
@P(I(129), 'real')
def f_urnas(q):
    b0 = q.i(128) - .1; return Passa((0, FR('f_vota', q, (.5, .5, 1.02), (.5, .45, 1.25), .85)), (b0, FR('f_capitolio2', q, (.5, .5, 1.02), (.5, .42, 1.25), .7))), J(Cal(10), LT('FOTO: MINNEAPOLIS, 2020', 1560, 190, .2, t1=b0 - .05, tam=34, co=CIN), LT('O PARTIDO DE TRUMP PERDE O CONGRESSO', 960, 620, w(q, 127, 'perdeu'), tam=62), FI('J. D. VANCE, O VICE', 960, 780, w(q, 128, 'vice') if False else q.i(128) + .3, ('ligou a derrota à impopularidade da guerra',), co=GOV, w=1000, tam=52, tl=44, letra='#ffffff'))
@P(I(131), 'real')
def f_oito(q):
    f = BO('f_petro1', q, .42); a = w(q, 129, 'oito'); return f, J(Cal(11), Num(lambda t: 8, 960, 380, a, tam=300, sub='PETROLEIROS, PELO MENOS, NUM SÓ DIA', subtam=.19, fmt=lambda n: '8'), LT('FONTES DE SEGURANÇA MARÍTIMA, À REUTERS', 960, 730, w(q, 129, 'fontes'), tam=46, co=CIN), LT('O MAIOR NÚMERO DESDE O COMEÇO DA GUERRA', 960, 826, w(q, 130, 'maior'), tam=50))
@P(I(133))
def f_31(q):
    a = w(q, 131, '31'); b_ = w(q, 131, 'iminente') - .2; c_ = w(q, 132, 'mesma'); return Mesa(), J(dia('DEZEMBRO', 31, '2026', 440, 430, a, esc=1.25, giro=-3.), FI('TRUMP, AOS REPÓRTERES', 1260, 280, w(q, 131, 'respondeu'), ('um ataque “não era iminente”',), co=GOV, w=980, tam=58, tl=52, letra='#ffffff', giro=1.), FI('UM FUNCIONÁRIO, AO AXIOS', 1260, 590, w(q, 132, 'mesma') - 1.0, ('na mesma noite, ele decidiu', 'atacar de novo'), co=CIN, w=980, tam=58, tl=52, giro=-1.))
