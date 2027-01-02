# ================================================================ 4. A BOMBA
@P(I(31), 'real')
def d_abre(q): return VI('v_moab2003', VT['chao'], q, .78, (.5, .5, 1.06)), J(DT('2003', 'teste da bomba, nos Estados Unidos'),)
@P(I(33), 'real')
def d_nome(q):
    f = FR('f_moabmuseu', q, (.5, .55, 1.05), (.48, .55, 1.25), .85); a = w(q, 31, 'GBU'); b_ = w(q, 32, 'MOAB'); c_ = w(q, 32, 'Massive')
    return f, J(DT('2006', 'MOAB em museu, na Flórida'), LT('GBU-43/B', 480, 300, a, tam=100), LT('MASSIVE ORDNANCE AIR BLAST', 960, 740, c_, tam=64, sub='“explosão aérea de grande porte”', ts=.6))
@P(I(34), 'real')
def d_apelido(q):
    f = FR('f_moab', q, (.42, .55, 1.25), (.5, .5, 1.06), .7, .85); a = w(q, 33, 'Mother')
    return f, J(DT('2003', 'a MOAB, na base de Eglin, Flórida'), TI('M.O.A.B.', 960, 250, .3, tam=150, co=AMB), LT('MOTHER OF ALL BOMBS', 960, 520, a, tam=90), LT('A MÃE DE TODAS AS BOMBAS', 960, 740, w(q, 33, 'Mãe'), tam=74, co=VRM))
@P(I(35))
def d_tamanho(q):
    a = w(q, 34, 'dez'); b_ = w(q, 34, 'nove'); c_ = w(q, 34, 'micro')
    return NOITE(), J(Anim(escala(b_, c_, c_ + .8)), LT('QUASE 10 TONELADAS', 270, 520, a, tam=46) if False else LT('QUASE 10 TONELADAS', 232, 548, a, tam=42))
@P(P0('t02'))
def d_forca(q):
    a = w(q, 35, 'oito'); b_ = w(q, 35, 'onze')
    def g(c, t): bomba(c, 960, 260, 1250); u = sv(a, a + .7, t); u > 0 and (redondo(c, 960 - 420, 260 - 52, 800 * u, 104, 14), rgba(c, '#e5533f', .9), c.fill())
    return NOITE(), J(Anim(g), LT('8,5 TONELADAS DE EXPLOSIVO', 960, 500, a, tam=64, co='#e5533f'), Num(ate(0, 11, b_, b_ + .6), 960, 670, b_, tam=150, sub='TONELADAS DE TNT: A FORÇA DELA', subtam=.3))
TOON('t02')
@P(I(38))
def d_hiro(q): return NOITE(), J(TI('NÃO.', 960, 110, .15, tam=110, co=AMB), Anim(hiroshima(w(q, 37, 'Hiroshima'), w(q, 37, 'MOAB'), w(q, 37, 'Hiroshima') - .2)))
@P(I(40), 'real')
def d_fraca(q):
    f = BO('f_aletas', q, .38); a = w(q, 38, 'mil'); b_ = w(q, 38, 'nuclear'); c_ = w(q, 38, 'radiação'); d_ = w(q, 39, 'mais')
    return f, J(LT('MAIS DE 1.000 VEZES MAIS FRACA QUE A DE HIROSHIMA', 960, 200, a, tam=56), FI('NÃO É NUCLEAR', 560, 420, b_, co=PAP, w=620, tam=70, giro=-1.5), FI('NÃO DEIXA RADIAÇÃO', 1360, 420, c_, co=PAP, w=680, tam=70, giro=1.5), LT('A BOMBA COMUM MAIS POTENTE', 960, 700, d_, tam=70, sub='que os Estados Unidos já usaram em combate', ts=.56))
@P(I(41), 'real')
def d_bombardeiro(q):
    f = FR('f_b2', q, (.5, .45, 1.02), (.5, .5, 1.2)); a = w(q, 40, 'grande')
    return f, J(DT('2006', 'bombardeiro B-2 no Pacífico'), LT('COMO ELA CHEGA AO ALVO', 960, 700, w(q, 40, 'chega'), tam=56), LT('GRANDE DEMAIS PRA UM BOMBARDEIRO', 960, 810, a, tam=60, co=VRM))
@P(I(42), 'real')
def d_berco(q):
    f = FR('f_moab', q, (.4, .62, 1.3), (.36, .68, 1.6), .9); a = w(q, 41, 'C-130') if False else w(q, 41, 'Hércules'); b_ = w(q, 41, 'berço')
    return Passa((0, FR('f_c130voo', q, (.5, .5, 1.02), (.5, .5, 1.2), 1.)), (b_ - .6, f)), J(DT('2016', 'C-130 em voo noturno, no Japão', .1, b_ - .6), DT('2003', 'a bomba no berço, em Eglin', b_ - .5), LT('FAMÍLIA DO HÉRCULES C-130', 960, 800, a, t1=b_ - .6, tam=62), LT('O BERÇO E A PLATAFORMA', 960, 800, b_, tam=62))
@P(I(44), 'real')
def d_saida(q):
    b_ = w(q, 42, 'paraquedas'); c_ = w(q, 42, 'solta') - .1; d_ = w(q, 43, 'guiada'); e_ = w(q, 43, 'aletas'); v = .62
    return Passa((0, VI('v_moab2003', max(5.95, 7.85 - v * c_), q, v, lambda t: (.5, .50 - .04 * sv(c_ - .2, d_, t), 1.06 + .14 * sv(c_ - .6, c_ + .3, t)))), (d_ - .1, FR('f_aletas', q, (.5, .45, 1.04), (.6, .4, 1.3), .9))), J(DT('2003', 'teste da bomba, nos Estados Unidos', .1, d_ - .15), LT('O PARAQUEDAS PUXA', 960, 690, b_, t1=d_ - .15, tam=58), LT('O BERÇO SE SOLTA', 960, 800, c_, t1=d_ - .15, tam=58), DT('2006', 'as aletas em grade da MOAB', d_), LT('GUIADA POR GPS', 960, 690, w(q, 43, 'GPS'), tam=62), LT('AS ALETAS CORRIGEM A ROTA', 960, 800, e_, tam=58))
@P(I(45), 'real')
def d_explode(q):
    c_ = w(q, 44, 'explode'); a = w(q, 44, 'furar')
    return Passa((0, VI('v_moab2003', VT['queda2'], q, .5, (.5, .5, 1.06))), (c_ - 1.2, Tela2(NOITE(), lambda c, t: _est(c, t)))), J(DT('2003', 'teste da bomba, nos Estados Unidos', .1, c_ - 1.25), LT('NÃO FOI FEITA PRA FURAR CONCRETO', 960, 800, a - .3, t1=c_ - 1.25, tam=56), LT('EXPLODE NO AR, LOGO ACIMA DO ALVO', 960, 150, c_, tam=60))
_est = estouro(.0, 1.15)
@P(I(46), 'real')
def d_pressao(q):
    a = w(q, 45, 'onda')
    return VI('v_moab2003', VT['estouro'], q, 1., (.5, .74, 1.06)), J(DT('2003', 'teste da bomba, nos Estados Unidos'), LT('A ONDA DE PRESSÃO', 960, 812, a, tam=66, sub='é ela que destrói', ts=.5))
@P(I(48))
def d_serve(q):
    b_ = w(q, 47, 'lugares')
    return Passa((0, Tela2(NOITE(), estouro(0., .7))), (b_ - .2, Tela2(NOITE(), estouro(0., .9, 'vale')))), J(LT('ALVOS NA SUPERFÍCIE, ESPALHADOS', 960, 140, w(q, 46, 'superfície'), t1=b_ - .2, tam=58), LT('VALES, CAVERNAS, ENTRADAS DE TÚNEL', 960, 120, b_, tam=58), LT('A ONDA FICA PRESA', 960, 226, w(q, 47, 'presa') - .3, tam=50, co=VRM))
@P(t0(49) - .24)
def d_exagero(q):
    a = w(q, 48, '2017'); return NOITE(), J(Anim(raios(0, 999., 999., (a, 99.))), LT('ATÉ ONDE VAI A DESTRUIÇÃO?', 960, 800, .4, tam=56))
@P(I(50), 'real')
def d_alcis(q): return VI('v_moabdepois', VT['dep'], q), J(DT('2017', 'o local do ataque, no Afeganistão'), LT('ANÁLISE DE IMAGENS DE SATÉLITE', 960, 790, w(q, 49, 'análise'), tam=58, sub='da empresa Alcis, depois do ataque', ts=.56))
@P(I(53))
def d_medida(q):
    a = w(q, 50, 'Trinta') if False else .9; b_ = w(q, 50, '150'); c_ = w(q, 51, '450'); d_ = w(q, 51, 'quarteirões') - .5; e_ = w(q, 52, 'inteira') - .3
    return NOITE(), J(Anim(raios(0, b_, c_, (-9., 0.), a)), LT('38 CONSTRUÇÕES DESTRUÍDAS', 400, 180, .3, tam=50, co=VRM), LT('TODAS A ATÉ 150 METROS', 400, 290, b_, tam=50), LT('A ONDA NÃO CHEGOU AOS 450 M', 1520, 180, c_, tam=48, co=CIN), LT('VÁRIOS QUARTEIRÕES', 400, 740, d_, tam=54), LT('NÃO UMA CIDADE INTEIRA', 1500, 740, e_, tam=54))
@P(I(54), 'real')
def d_eglin(q):
    f = FR('f_moab', q, (.5, .3, 1.5), (.5, .45, 1.1), .8); return f, J(DT('2003', 'a MOAB, na base de Eglin, Flórida'), LT('O PROJETO É DE 2002', 960, 660, w(q, 53, '2002'), tam=66), LT('LABORATÓRIO DA FORÇA AÉREA, EM EGLIN', 960, 790, w(q, 53, 'Laboratório'), tam=56, co=GOV))
@P(I(56), 'real')
def d_teste(q):
    a = w(q, 54, 'teste'); b_ = w(q, 55, 'trinta'); c_ = q.i(55) - .15
    return Passa((0, FR('f_moab', q, (.4, .55, 1.15), (.3, .55, 1.5), .8)), (c_, VI('v_moab2003', VT['cogu'], q, .6, (.5, .62, 1.06)))), J(DT('2003', 'a MOAB preparada pro teste, em Eglin', .1, c_ - .05), FI('ALBERT WEIMORTS', 1330, 620, w(q, 54, 'Albert'), ('o engenheiro responsável',), co=AMB, t1=c_ - .05, w=640, tam=62, tl=42), LT('O TESTE MAIS FAMOSO: 11 DE MARÇO DE 2003', 960, 810, a, t1=c_ - .05, tam=56), DT('2003', 'outro teste da bomba, no mesmo ano', c_), LT('A FUMAÇA DO TESTE DE MARÇO: VISTA A MAIS DE 30 KM', 960, 815, b_ - .3, tam=54))
@P(I(57))
def d_fabrica(q):
    a = w(q, 56, 'McAlester'); b_ = w(q, 56, 'quinze')
    def g(c, t):
        for i in range(15):
            u = sv(b_ + i * .05, b_ + i * .05 + .2, t); u > 0 and bomba(c, 480 + (i % 5) * 240 + 0, 560 + (i // 5) * 100, 200, al=u)
    return Mesa('noite'), J(IC('fabrica', 960, 220, .2, 190), FI('McALESTER, OKLAHOMA', 960, 410, a, co=AMB, w=760, tam=64), Anim(g), LT('FORAM FEITAS 15', 960, 838, b_ + .5, tam=52))
@P(I(59), 'real')
def d_assustar(q):
    f = BO('f_moab', q, .40); a = w(q, 57, 'assustar'); b_ = w(q, 57, 'Iraque') - .4; c_ = w(q, 58, 'pressão') - .5
    return f, J(TI('ASSUSTAR', 960, 210, a - .1, tam=190, co=AMB), LT('VÉSPERA DA INVASÃO DO IRAQUE', 960, 400, b_, tam=54), FI('DONALD RUMSFELD', 960, 620, w(q, 58, 'Donald'), ('secretário de Defesa dos EUA em 2003', 'a meta: pressão pra Saddam Hussein cooperar'), co=GOV, w=1080, tam=66, tl=46, letra='#ffffff'))
@P(I(60))
def d_14anos(q):
    a = w(q, 59, 'catorze'); b_ = w(q, 59, '13')
    return NOITE(), J(TI('2003', 330, 420, .2, tam=170, co=CIN), Anim(setas([(560, 420, 1330, 420, a, AMB)])), LT('14 ANOS GUARDADA', 945, 300, a, tam=60), dia('ABRIL', 13, '2017', 1560, 430, b_, esc=1.1, giro=2.), LT('AFEGANISTÃO, PRIMEIRO GOVERNO TRUMP', 960, 790, w(q, 59, 'Afeganistão'), tam=56))
@P(I(62), 'real')
def d_2017(q):
    a = w(q, 61, 'Autoridades'); b_ = w(q, 61, 'deputado')
    return VI('v_moab2017', VT['a17'], q, VT['v17']), J(DT('13 ABR 2017', 'Nangarhar, Afeganistão'), LT('TÚNEIS DO ESTADO ISLÂMICO', 960, 800, w(q, 60, 'túneis'), t1=a, tam=60), LT('MAIS DE 90 COMBATENTES MORTOS', 960, 700, a + .2, tam=54, sub='segundo autoridades afegãs', ts=.58), LT('UM PROFESSOR E O FILHO PEQUENO', 960, 826, b_ + .6, tam=46, sub='segundo um deputado afegão', ts=.6, co='#ff7b66'))
@P(P0('t03'), 'real')
def d_agora(q):
    a = w(q, 62, 'Comando'); b_ = w(q, 62, 'bomba') - .1; c_ = q.i(63) - .12; d_ = w(q, 63, 'chegou') - .1; m_ = MAPA(IRAB, q, (51.2, 28.6, 15.), (50.9, 28.3, 9.5), .42)
    return Passa((0, MAPA(IRAB, q, (53.2, 32.6, 26.), (53.0, 31.5, 22.), .6)), (b_, V27(16.57, q, .62, 1.25, .51)), (c_, V27(10.69, q, 1.42 / max(d_ - c_, 1.5), 1.18)), (d_, m_)), J(TI('2027', 300, 170, .2, tam=150, co=AMB, t1=b_ - .05), LT('COMANDO CENTRAL DOS EUA', 960, 430, a, tam=66, co=GOV, t1=b_ - .05), LT('CONFIRMADO', 960, 590, w(q, 62, 'confirmou'), tam=110, co=IRA_, t1=b_ - .05),
        CC27(b_ + .05, d_ - .1), LT('O VÍDEO OFICIAL: UMA ILHA DO IRÃ', 960, 800, b_ + .6, tam=58, t1=c_ - .05), LT('A CNN COMPAROU A IMAGEM COM O MAPA', 960, 800, w(q, 63, 'comparou'), tam=58, t1=d_ - .05), De(d_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.16))), Pulsa(m_, 'farsi', d_ + .3), Pin(m_, 'farsi', 'ILHA DE FARSI', -60, -190, w(q, 63, 'Farsi'), tam=60), LT('BASE NAVAL DA GUARDA REVOLUCIONÁRIA', 960, 810, w(q, 63, 'Guarda'), tam=56))
TOON('t03')
@P(I(66))
def d_monte(q):
    b_ = w(q, 65, 'GBU'); return NOITE(), J(Anim(montanha(1.1, b_ + .5)), LT('A MOAB NÃO CHEGA LÁ', 960, 130, .2, tam=64, co=VRM), LT('QUEM FURA É A GBU-57', 1420, 250, b_, tam=52))
@P(I(67))
def d_duas(q):
    a = w(q, 66, 'catorze'); b_ = w(q, 66, 'explosivo'); c_ = w(q, 66, 'aço')
    return NOITE(), J(Anim(duas_bombas(-1, .1)), LT('MOAB', 240, 300, .1, tam=64), LT('GBU-57', 250, 620, .2, tam=64), LT('QUASE 14 TONELADAS', 1600, 620, a, tam=44), LT('EXPLOSIVO', 1060, 470, b_, tam=44, co='#e5533f'), LT('O RESTO É AÇO PRA PERFURAR', 1060, 780, c_ - .2, tam=54, co=CIN))
@P(I(68), 'real')
def d_b2(q):
    c_ = w(q, 67, 'Nesta') - .15; m_ = MAPA(IRAB, q, (52.4, 34.2, 15.), (51.4, 34.6, 9.), .42); fo = (50.99, 34.88)
    return Passa((0, VI('v_mop', VT['mop'], q, 1., (.5, .5, 1.05))), (c_, m_)), J(DT('ARQUIVO', 'B-2 solta uma GBU-57 em teste', .1, c_ - .05), LT('USADA EM 2025, NA USINA DE FORDOW', 960, 800, w(q, 67, '2025'), tam=60, t1=c_ - .05), De(c_, AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.14)), Pulsa(m_, fo, w(q, 67, 'Fordow', 2)), Pin(m_, fo, 'FORDOW', -190, -170, c_ + .3, tam=60, sub='segundo o Irã, atacada de novo'), LT('COM QUAL BOMBA? AINDA NÃO SE SABE', 960, 812, w(q, 67, 'Ainda'), tam=58, co=CIN))
@P(I(69), 'real')
def d_porque(q):
    a = w(q, 68, 'superfície'); b_ = w(q, 68, 'agora'); c_ = w(q, 68, 'Comando') - .25; d_ = w(q, 68, 'seiscentos') - .2
    m_ = MAPA(IRAB, q, (53.3, 27.6, 11.5), (53.3, 27.4, 10.6), .42)
    return Passa((0, FR('f_moabmuseu', q, (.3, .55, 1.5), (.45, .55, 1.25), .6)), (c_, m_)), J(DT('2006', 'MOAB em museu, na Flórida', .1, c_ - .05), LT('UMA BOMBA DE SUPERFÍCIE', 960, 300, a, tam=62, t1=c_ - .05), TI('POR QUE ELA, AGORA?', 960, 510, b_ - .5, tam=120, co=AMB, t1=c_ - .05), De(c_, AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.14)), LT('COMANDO CENTRAL: ILHA USADA PRA AMEAÇAR VIZINHOS E NAVIOS', 960, 130, w(q, 68, 'ameaçar'), tam=48, co=GOV), Pin(m_, 'farsi', 'FARSI', -40, -150, c_ + .3, tam=54), Pin(m_, (56.25, 26.57), 'ESTREITO DE ORMUZ', -110, -210, w(q, 68, 'Ormuz'), tam=50), Rota(m_, CID['farsi'], (56.25, 26.57), d_ - .3, 1.0, curva=.10), LT('UNS 600 KM, PERTO DA ROTA DOS NAVIOS', 960, 812, d_ + .1, tam=56))
@P(t0(70) - .24, 'real')
def d_psico(q):
    return FR('f_moab', q, (.3, .6, 1.5), (.45, .5, 1.15), .5), J(DT('2003', 'a MOAB, na base de Eglin, Flórida'), LT('OUTUBRO DE 2026', 960, 300, .3, tam=58), FI('UMA FONTE, À CNN', 960, 560, w(q, 69, 'fonte'), ('a principal vantagem seria', 'o efeito psicológico'), co=CIN, w=980, tam=62, tl=56))
@P(I(71))
def d_duvida(q): return BO('f_aletas', q, .3), J(LT('OUTUBRO DE 2026', 960, 180, .1, tam=52, co=CIN), FI('A DÚVIDA, NA PRÓPRIA CNN', 960, 400, w(q, 70, 'dúvida'), ('ela mudaria o rumo da guerra?',), co=CIN, w=1000, tam=66, tl=60))
@P(I(74), 'real')
def d_lento(q):
    f = FR('f_c130luz', q, (.5, .5, 1.02), (.45, .5, 1.22), .95); a = w(q, 71, 'lento'); b_ = w(q, 72, 'céu'); c_ = w(q, 73, 'Israel'); return f, J(DT('2010', 'C-130 em base aérea'), LT('CARGUEIRO LENTO, ALVO FÁCIL', 960, 250, a, tam=56), LT('PRECISA DE CÉU SEM DEFESA ANTIAÉREA', 960, 690, b_ - .3, tam=56), LT('ISRAEL DIZ: DEFESAS ATACADAS NA PRIMEIRA ONDA', 960, 800, c_, tam=54, co=ISR))
