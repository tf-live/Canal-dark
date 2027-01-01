# ================================================================ 8. O QUE VAI SER ESTUDADO: a maquina que age sozinha, o laser, a Lua e a inteligencia artificial
UCR = (31.5, 48.8)
@P(I(117), 'fundo')
def k_estudar(q):
    return BO('m_pentagono2', q, .38, 9.), J(LT('O QUE ESSE GRUPO VAI ESTUDAR?', 960, 200, .25, tam=58), TI('5 TECNOLOGIAS', 960, 470, q.t(116, 'cinco') - .3, tam=170, co=AMB), LT('A LISTA É DO PENTÁGONO', 960, 700, q.t(116, 'Pentágono') - .2, tam=46, co=GOV))
@P(I(118))
def k_cinco(q):
    L_ = [('Inteligência', 'INTELIGÊNCIA', ('artificial',), 'chip'), ('Sistemas', 'SISTEMAS', ('autônomos',), 'drone'), ('Robótica', 'ROBÓTICA', (), 'robo'), ('Energia', 'ENERGIA', ('dirigida',), 'laser'), ('biotecnologia', 'BIOTECNOLOGIA', (), 'dna')]; ov = []
    for i, (w_, n, l, ic) in enumerate(L_): ti = q.t(117, w_) - .25; x = 230 + i * 365; ov += [IC(ic, x, 320, ti, 180), FI(n, x, 570, ti + .08, l, co=AMB, w=350, tam=42, tl=40, giro=(-2, 2, -1, 2, -2)[i])]
    return Mesa(), J(*ov)
@P(I(119))
def k_terrenos(q):
    a, z = q.t(118, 'subsolo') - .6, q.t(118, 'Lua') - .1
    return NOITE(), J(Anim(dominios(lambda t: 6.3 * lp(a, z, t) + .01)), LT('OS TERRENOS DO ESTUDO', 560, 130, .2, tam=52))
@P(I(120), 'fundo')
def k_ficcao(q):
    return BO('m_china_lua', q, .34, 9.), J(TI('PARECE FICÇÃO', 960, 400, q.t(119, 'ficção') - .4, tam=150), LT('3 DESSAS COISAS, NO MUNDO DE HOJE', 960, 680, q.t(119, 'três') - .3, tam=60))
@P(I(121), 'real')
def k_maquina(q):
    f = FR('m_ucr3_l', q, (.5, .42, 1.12), (.5, .40, 1.24), .95, .9)
    return f, J(DT('AGO 2026', 'Ucrânia · robô terrestre que lança drone'), LT('1. A MÁQUINA QUE AGE SOZINHA', 960, 760, q.t(120, 'máquina') - .5, tam=72))
@P(I(122), 'real')
def k_ucrania(q):
    m_ = Mapa(EUR, (0, 28., 49., 56.), (q.dur, *UCR, 28.), escuro=.12)
    return m_, J(AcendePais(m_, 'UKR', .3), Pin(m_, 'kiev', 'UCRÂNIA', 220, -170, q.t(121, 'Ucrânia') - .3, co=AMB, tam=64, sub='o campo de prova'))
@P(I(125))
def k_96(q):
    a = q.t(123, '100') - .4; b_ = q.t(123, '96') - .3; c_ = q.t(124, 'um') - .3
    return NOITE(), J(LT('CONTA DO GOVERNO UCRANIANO · MARÇO DE 2026', 960, 110, q.t(122, 'conta') - .3, tam=46, co=CIN), Anim(grade(100, lambda t: 96 * sv(b_, b_ + 1.2, t), t0=a, x=620, y=470, cols=10, passo=62, tam=26)), LT('DE CADA 100 BAIXAS RUSSAS', 1370, 300, a + .2, tam=48),
                     Num(ate(0, 96, b_, b_ + 1.1), 1370, 500, b_, tam=250, sub='FORAM POR DRONE', subtam=.2), FI('NÚMERO DE UM DOS LADOS DA GUERRA', 1370, 805, c_, co=PAP, w=860, tam=44, giro=-1.))
@P(I(126), 'real')
def k_10mi(q):
    f = FR('m_ucr3_l', q, (.5, .30, 1.45), (.5, .27, 1.58), .92, .9); a = q.t(125, '10') - .3
    return f, J(DT('AGO 2026', 'Ucrânia · drone sobre um robô terrestre'), Num(ate(0, 10, a, a + .7), 520, 500, a, tam=200, fmt=lambda n: f'{int(round(n))} MILHÕES', sub='DE DRONES POR ANO, DIZ A UCRÂNIA', subtam=.2))
@P(I(127), 'real')
def k_congresso(q):
    f = FR('m_capitolio', q, (.5, .5, 1.0), (.5, .46, 1.12), .85, .85); a = q.t(126, 'lição') - .3; b_ = q.t(126, 'argumento') - .3
    return f, J(DT('OUT 2026', 'Congresso americano'), FI('A LIÇÃO DA UCRÂNIA', 520, 520, a, co=AMB, w=600, tam=58, giro=-2.), Anim(setas([(840, 520, 1040, 520, b_ - .1, AMB)])), FI('ARGUMENTO PRO COMANDO NOVO', 1400, 520, b_, co=GOV, w=660, tam=46, giro=2., letra='#ffffff'))
@P(I(129))
def k_regra(q):
    a = q.t(128, '2012') - .3; b_ = q.t(128, 'norma') - .3
    return Mesa(), J(LT('UMA REGRA QUE POUCA GENTE CONHECE', 960, 120, q.t(127, 'regra') - .3, tam=56), TI('2012', 420, 430, a, tam=150, co=AMB), FO('DIRETIVA 3000.09', 1180, 500, b_, ('', 'AUTONOMIA EM SISTEMAS DE ARMAS', '', ''), sub='DEPARTAMENTO DE DEFESA DOS EUA', w=760, tam=70, giro=-1.5))
@P(I(130))
def k_define(q):
    L_ = [(q.t(129, 'escolhe') - .3, 'ESCOLHE O ALVO', 'olho'), (q.t(129, 'ataca') - .3, 'ATACA', 'raio'), (q.t(129, 'sem') - .3, 'SEM NOVA ORDEM', 'pessoa')]; ov = []
    for i, (ti, n, ic) in enumerate(L_): ov += [IC(ic, 400 + i * 560, 340, ti, 180), FI(n, 400 + i * 560, 580, ti + .08, ('de uma pessoa',) if i == 2 else (), co=AMB, w=(460, 320, 500)[i], tam=(56, 66, 56)[i], tl=42, giro=(-2, 2, -2)[i])]
    return Mesa(), J(LT('ARMA AUTÔNOMA, PELA NORMA DO PENTÁGONO', 960, 120, .2, tam=50, co=GOV), *ov, Anim(setas([(640, 340, 760, 340, L_[1][0], AMB), (1200, 340, 1320, 340, L_[2][0], AMB)])))
@P(I(131))
def k_proibe(q):
    return Mesa(), J(FO('DIRETIVA 3000.09', 760, 470, .15, ('', 'AUTONOMIA EM SISTEMAS DE ARMAS', '', ''), sub='DEPARTAMENTO DE DEFESA DOS EUA', w=700, tam=64, giro=-2.), CB('NÃO PROÍBE', 1300, 560, q.t(130, 'proíbe') - .15, tam=110, co=CIN, sub='ESSE TIPO DE ARMA'))
@P(I(132))
def k_niveis(q):
    return Mesa(), CT('níveis apropriados de julgamento humano', 'O QUE A NORMA EXIGE', 960, 470, q.t(131, 'níveis') - .3, co=GOV, w=1240, tam=68)
@P(P0('t03'))
def k_critica(q):
    a = q.t(132, 'ninguém') - .3
    return Mesa(), J(LT('A CRÍTICA DE ENTIDADES DE DIREITOS HUMANOS', 960, 130, .2, tam=48, co=CRI), TI('“APROPRIADO”', 960, 420, q.t(132, 'ninguém') - .9, tam=150, co='#ffffff'), CB('NINGUÉM DEFINIU', 960, 660, a, tam=100))
TOON('t03')
@P(I(135), 'fundo')
def k_revisao(q):
    return BO('m_pentagono', q, .38, 9.), FI('REVISÃO DE ALTO ESCALÃO', 960, 470, q.t(134, 'revisão') - .4, ('dentro do próprio Pentágono',), co=GOV, w=900, tam=70, tl=46, letra='#ffffff', giro=-1.)
@P(I(137), 'fundo')
def k_2019(q):
    a = q.t(135, 'nenhuma') - .3; b_ = q.t(136, 'registro') - .3
    return BO('m_pentagono', q, .32, 10., (1.16, 1.24)), J(TI('2019', 380, 240, q.t(135, '2019') - .3, tam=130, co=AMB), CT('Nenhuma arma tinha precisado passar pela revisão', 'PORTA-VOZ DO PENTÁGONO, À IMPRENSA', 1060, 470, a, co=GOV, w=1100, tam=56, aspas=False), LT('QUEM REGISTROU: A HUMAN RIGHTS WATCH', 1060, 770, b_, tam=44, co=CRI, sub='entidade de direitos humanos', ts=.72))
@P(P0('t04'), 'real')
def k_laser(q):
    f = FR('m_laser', q, (.5, .5, 1.0), (.55, .46, 1.14), .95, .9)
    return f, J(DT('NOV 2014', 'laser de teste num navio americano, no Golfo Pérsico'), LT('2. ENERGIA DIRIGIDA', 520, 300, q.t(137, 'energia') - .5, tam=72), TI('LASER', 520, 520, q.t(137, 'laser') - .25, tam=190, co=AMB))
TOON('t04')
@P(I(141))
def k_conta(q):
    a = q.t(138, 'custa') - .2; b_ = q.t(139, 'combustível') - .5; c_ = q.t(140, 'cálculo') - .3
    return NOITE(), J(IC('laser', 420, 330, .15, 200), LT('UM DISPARO DE LASER', 420, 520, .2, tam=48), TI('US$ 1 A 10', 1240, 340, a, tam=210, co=AMB), LT('QUASE SÓ O COMBUSTÍVEL DO GERADOR', 1240, 560, b_, tam=46), LT('CÁLCULO DO SERVIÇO DE PESQUISA DO CONGRESSO AMERICANO', 960, 750, c_, tam=40, co=CIN))
@P(I(143), 'real')
def k_teste(q):
    f = FR('m_preble', q, (.5, .6, 1.0), (.56, .62, 1.16), .90, .9); a = q.t(141, 'quatro') - .3; b_ = q.t(142, 'mesma') - .5; dr = [IC('drone', 1180 + i * 150, 330, a + i * .1, 120, t1=b_) for i in range(4)]
    return f, J(DT('NOV 2010', 'destróier da Marinha americana, no Pacífico'), LT('O TESTE DIVULGADO PELA MARINHA', 560, 330, .3, tam=46, t1=b_), *dr, LT('4 DRONES DERRUBADOS COM LASER', 1400, 470, a + .4, tam=46, t1=b_), LT('SEMANAS DEPOIS: USADA CONTRA DRONES DO IRÃ', 960, 330, b_ + .05, tam=52, sub='segundo a imprensa', co=CIN, ts=.62))
@P(I(144))
def k_fraco(q):
    L_ = [(q.t(143, 'Chuva') - .25, 'CHUVA'), (q.t(143, 'fumaça') - .25, 'FUMAÇA'), (q.t(143, 'neblina') - .25, 'NEBLINA')]
    ov = [FI(n, 700 + i * 420, 430, ti, co=CIN, w=360, tam=76, giro=(-3, 2, -2)[i]) for i, (ti, n) in enumerate(L_)]
    return Mesa(), J(LT('O PONTO FRACO DO LASER', 960, 130, q.t(143, 'ponto') - .3, tam=58), IC('laser', 300, 430, .2, 200), *ov, LT('ESPALHAM O FEIXE', 1120, 650, q.t(143, 'espalham') - .3, tam=60))
@P(I(145), 'real')
def k_caro(q):
    f = FR('m_laser2_l', q, (.45, .5, 1.0), (.4, .48, 1.12), .80, .85); a = q.t(144, '100') - .3
    return f, J(DT('JUL 2012', 'outro laser de teste da Marinha americana, em San Diego'), LT('O EQUIPAMENTO CUSTA CARO', 1300, 250, q.t(144, 'custa') - .3, tam=52), Num(ate(0, 100, a, a + .8), 1300, 500, a, tam=170, fmt=lambda n: f'US$ {int(round(n))} MI', sub='POR SISTEMA, NA ESTIMATIVA DA MARINHA', subtam=.2))
@P(I(147), 'real')
def k_cislunar(q):
    f = FK('m_terra_lua', q, (.5, .5, 1.0), (.42, .56, 1.25)); a = q.t(146, 'cislunar') - .5
    return f, J(DT('2016', 'a Lua passa na frente da Terra · câmera da NASA'), LT('3. O ESPAÇO ENTRE A TERRA E A LUA', 960, 760, q.t(145, 'espaço') - .4, tam=62, t1=a), TI('ESPAÇO CISLUNAR', 960, 740, a + .05, tam=130, co=AMB))
@P(I(148))
def k_forca(q):
    return NOITE(), J(Anim(cislunar(lambda t: sv(.2, 1.6, t))), FI('FORÇA ESPACIAL AMERICANA', 960, 170, q.t(147, 'Força') - .3, ('criou um escritório só pra essa região',), co=GOV, w=1000, tam=60, tl=42, letra='#ffffff'))
@P(I(149))
def k_sats(q):
    a = q.t(148, 'cinco') - .3
    return NOITE(), J(Anim(cislunar(lambda t: 1.)), *[IC('satelite', 700 + i * 130, 330 - i * 14, a + i * .12, 96, co=TIN, fundo=AMB) for i in range(5)], LT('5 SATÉLITES MILITARES EM ESTUDO', 960, 170, a + .3, tam=56, co=GOV))
@P(I(150), 'real')
def k_china(q):
    f = FR('m_china_lua', q, (.5, .5, 1.0), (.55, .5, 1.14), .95, .95)
    return f, J(DT('2019', 'sonda chinesa no lado oculto da Lua'), LT('META DA CHINA', 520, 250, q.t(149, 'meta') - .3, tam=60), LT('ASTRONAUTAS NA LUA ANTES DE 2030', 620, 380, q.t(149, 'astronautas') - .3, tam=54))
@P(I(151), 'real')
def k_artemis(q):
    f = FR('m_artemis_lua', q, (.5, .5, 1.0), (.58, .52, 1.5), .95, .95)
    return f, J(DT('6 ABR 2026', 'a Lua vista de dentro da nave da Artemis 2'), LT('OS AMERICANOS DERAM A VOLTA NA LUA', 960, 760, q.t(150, 'volta') - .4, tam=56))
@P(I(152))
def k_tratado(q):
    return Mesa(), J(FO('TRATADO DO ESPAÇO', 700, 440, .15, ('', 'A LUA E OS OUTROS CORPOS CELESTES', '', ''), sub='1967', w=800, tam=72, giro=-2.), CB('PROÍBE BASE MILITAR NA LUA', 1080, 700, q.t(151, 'proíbe') - .1, tam=80))
@P(I(153))
def k_pisar(q):
    return NOITE(), J(Anim(cislunar(1.)), LT('É NESSE TERRENO QUE O ESTUDO VAI PISAR', 960, 170, .3, tam=56))
@P(I(154))
def k_ia(q):
    return NOITE(), J(Anim(rede(.25, centro='INTELIGÊNCIA ARTIFICIAL', nos=('drone', 'laser', 'satelite', 'robo', 'submarino', 'caca'))), LT('COSTURANDO TUDO', 360, 130, .2, tam=52))
@P(I(155), 'fundo')
def k_grok(q):
    a = q.t(154, 'Grok') - .3
    return BO('m_pentagono2', q, .36, 9.), J(FI('PENTÁGONO', 480, 470, .2, ('já usa',), co=GOV, w=480, tam=76, tl=46, letra='#ffffff', giro=-2.), Anim(setas([(750, 470, 980, 470, a - .1, AMB)])), FI('GROK', 1340, 470, a, ('o robô de conversa', 'da empresa de Musk'), co=AMB, w=600, tam=100, tl=44, giro=2.))
@P(I(156))
def k_humanoide(q):
    a = q.t(155, 'chefe') - .3
    return NOITE(), J(Anim(grade(21, lambda t: sv(a, a + .4, t), t0=.2, x=600, y=470, passo=140, tam=54)), IC('robo', 1400, 330, q.t(155, 'robô') - .4, 210), LT('NO GRUPO DO MERIDIAN', 1400, 130, .3, tam=48), FI('A CHEFE', 1400, 620, a + .2, ('de uma fábrica', 'de robô humanoide'), co=AMB, w=560, tam=64, tl=44, giro=2.))
@P(I(158))
def k_cinco_emp(q):
    a = q.t(157, 'cinco') - .5
    return Mesa(), J(LT('O QUE O DIRETOR QUER VER', 960, 150, q.t(156, 'Emil') - .3, tam=54, co=GOV), CT('mais cinco Andurils, Palantirs e SpaceXs', 'EMIL MICHAEL', 960, 500, a, co=GOV, w=1180, tam=64))
@P(I(160))
def k_argumento(q):
    a = q.t(159, 'empresas') - .3; b_ = q.t(159, 'quartéis') - .4
    return Mesa(), J(LT('O ARGUMENTO DE QUEM DEFENDE O PROJETO', 960, 120, q.t(158, 'argumento') - .3, tam=54, co=GOV), LT('A TECNOLOGIA DE PONTA, HOJE, TÁ...', 960, 290, q.t(159, 'tecnologia') - .3, tam=48), IC('fabrica', 560, 500, a, 190), FI('NAS EMPRESAS', 560, 700, a + .08, co=AMB, w=520, tam=66, giro=-2.), IC('soldado', 1360, 500, b_, 190, fundo='#8d8778'), FI('NÃO NOS QUARTÉIS', 1360, 700, b_ + .08, co=CIN, w=560, tam=60, giro=2.))
@P(I(161), 'real')
def k_espinha(q):
    f = FR('m_falcon2', q, (.5, .5, 1.0), (.45, .45, 1.12), 1., 1.)
    return f, J(DT('JUL 2026', 'subida e pouso de um foguete da SpaceX, na Flórida'), LT('SPACEX', 1400, 300, q.t(160, 'SpaceX') - .3, tam=90), LT('VISTA COMO A ESPINHA DORSAL DOS LANÇAMENTOS MILITARES', 1180, 460, q.t(160, 'espinha') - .4, tam=40, co=GOV))
@P(I(162))
def k_nem(q): return Mesa('noite'), TI('NEM SEMPRE FOI ASSIM', 960, 470, .2, tam=130)
@P(I(163), 'real')
def k_sputnik(q):
    f = FR('m_sputnik', q, (.4, .45, 1.0), (.36, .42, 1.25), .95, .9); a = q.t(162, 'criou') - .4
    return f, J(DT('DEZ 2017', 'réplica do Sputnik, satélite soviético de 1957, num museu americano'), LT('DEPOIS DO SUSTO DO SPUTNIK', 1300, 330, q.t(162, 'susto') - .4, tam=50), LT('O GOVERNO CRIA A PRÓPRIA AGÊNCIA DE PESQUISA MILITAR', 1260, 480, a, tam=40, co=GOV))
@P(I(164), 'real')
def k_arpanet(q):
    f = PR('m_arpanet', q, x=960, y=450, w=1300, h=740, giro=-1., zoom=(1., 1.05))
    return f, J(DT('1977', 'mapa da rede criada pela agência'), LT('DELA SAIU A REDE QUE VIROU A INTERNET', 960, 800, q.t(163, 'rede') - .4, tam=56))

# ================================================================ 9. A VIRADA: quem aconselha tambem vende
@P(I(165))
def l_ateaqui(q):
    return NOITE(), J(Anim(grade(21, 0, t0=.2, x=960, y=430, passo=150, tam=58)), LT('GENTE EXPERIENTE PENSANDO NO FUTURO', 960, 770, q.t(164, 'gente') - .3, tam=54))
@P(I(166))
def l_sala(q):
    return NOITE(), J(Anim(grade(21, lambda t: 3., t0=.1, x=960, y=400, cols=7, passo=150, tam=64)), LT('OLHA DE NOVO QUEM TÁ NA SALA', 960, 790, q.t(165, 'olha') - .2, tam=60))
@P(I(168))
def l_vende(q):
    a = q.t(166, 'dizer') - .4; b_ = q.t(167, 'vende') - .2
    return NOITE(), J(LT('PARTE DO GRUPO', 960, 150, .2, tam=56), FI('DIZ DO QUE O PENTÁGONO PRECISA', 960, 340, a, co=PAP, w=1100, tam=64, giro=-1.5), TI('E', 960, 500, b_ - .05, tam=110, co=AMB), FI('VENDE PRO PENTÁGONO', 960, 670, b_, co=AMB, w=860, tam=80, giro=1.5))
@P(I(169), 'real')
def l_justica(q):
    f = FR('m_tribunal', q, (.5, .5, 1.0), (.45, .5, 1.14), .85, .85)
    return f, J(DT('ABR 2026', 'tribunal federal em Washington'), TI('O ESTUDO VAI PRA JUSTIÇA', 960, 520, q.t(168, 'Justiça') - .5, tam=120))

# ================================================================ 10. O CONFLITO: 19 de 21, os contratos, a lei e os dois lados
@P(I(171))
def n_21(q):
    a = q.t(170, '19') - .3
    return NOITE(), J(LT('LEMBRA DO NÚMERO 21?', 560, 120, .2, tam=54), Anim(grade(21, lambda t: 19 * sv(a, a + 1.0, t), t0=.3, x=500, y=490, passo=125, tam=50, n_b=2)), Num(ate(0, 19, a, a + .9), 1400, 400, a, tam=200, fmt=lambda n: f'{int(round(n))} DE 21', sub='VÊM DO SETOR PRIVADO', subtam=.22))
@P(I(172))
def n_conta(q):
    ov = [FI(n, 400 + i * 560, 500, .3 + i * .18, l, co=CRI, w=500, tam=(90, 50, 90)[i], tl=36, letra='#ffffff', giro=(-2, 1, 2)[i]) for i, (n, l) in enumerate((('CREW', ('Cidadãos pela Responsabilidade', 'e Ética em Washington')), ('PUBLIC CITIZEN', ('entidade de defesa', 'do consumidor')), ('POGO', ('Projeto de Fiscalização', 'do Governo'))))]
    return Mesa(), J(LT('A CONTA É DE TRÊS ENTIDADES QUE FISCALIZAM O GOVERNO', 960, 150, q.t(171, 'três') - .5, tam=46, co=CRI), *ov)
@P(I(173))
def n_dois(q):
    a = q.t(172, 'Emil') - .3; b_ = q.t(172, 'cientista') - .3
    return NOITE(), J(Anim(grade(21, 19, t0=-1., x=500, y=470, passo=120, tam=46, n_b=2)), LT('DO GOVERNO, SÓ DOIS', 1380, 200, q.t(172, 'dois') - .4, tam=58, co=GOV), FI('EMIL MICHAEL', 1380, 400, a, ('diretor de tecnologia do Pentágono',), co=GOV, w=700, tam=60, tl=36, letra='#ffffff', giro=-1.5), FI('CIENTISTA-CHEFE', 1380, 640, b_, ('da Força Aérea',), co=GOV, w=700, tam=60, tl=40, letra='#ffffff', giro=1.5))
@P(I(174))
def n_lista(q):
    L_ = [(q.t(173, 'executiva') - .3, 'EXECUTIVA', ('da Oracle',), 'pessoa'), (q.t(173, 'fundador') - .3, 'FUNDADOR', ('da Palantir',), 'pessoa'), (q.t(173, 'fabricante') - .3, 'FABRICANTE', ('de barco-robô',), 'navio')]; ov = []
    for i, (ti, n, l, ic) in enumerate(L_): ov += [IC(ic, 400 + i * 560, 320, ti, 180), FI(n, 400 + i * 560, 560, ti + .08, l, co=AMB, w=460, tam=60, tl=44, giro=(-2, 2, -2)[i])]
    return Mesa(), J(LT('NA LISTA DO GRUPO', 960, 110, .2, tam=54), *ov)
@P(I(177))
def n_contratos(q):
    a = q.t(175, '25') - .4; b_ = q.t(176, '8') - .4
    return NOITE(), J(LT('CONTRATOS COM O PENTÁGONO, NA SOMA DAS ENTIDADES', 960, 140, q.t(174, 'somaram') - .3, tam=46, co=CRI), Anim(barras([(a, 'ANDURIL (EMPRESA DE LUCKEY)', 25, AMB, 'PERTO DE US$ 25 BI'), (b_, 'SPACEX (EMPRESA DE MUSK)', 8, AMB, 'PERTO DE US$ 8 BI')], x0=330, y0=330, w=1260, hb=110, vao=110, maxv=25., tam=44)))
@P(I(178))
def n_interesse(q):
    return Mesa(), CT('Esse grupo tem interesse direto no que vai recomendar', 'O ARGUMENTO DAS ENTIDADES', 960, 470, q.t(177, 'grupo') - .5, co=CRI, w=1240, tam=62, aspas=False)
@P(P0('t05'))
def n_serviu(q):
    return NOITE(), J(Anim(trio()), LT('OS CRÍTICOS LEMBRAM', 960, 120, .25, tam=52, co=CRI), CB('NENHUM DOS TRÊS SERVIU', 960, 400, q.t(178, 'nenhum') - .1, tam=84, sub='NAS FORÇAS ARMADAS'))
TOON('t05')
@P(I(181), 'fundo')
def n_depende(q):
    return BO('m_pentagono', q, .34, 10.), J(TI('DEPENDE', 960, 380, .15, tam=190, co=AMB), LT('DE UMA COISA QUE O PENTÁGONO NÃO RESPONDEU', 960, 660, q.t(180, 'Pentágono') - .5, tam=52))
@P(I(183))
def n_lei(q):
    a = q.t(181, 'funcionário') - .4
    return Mesa(), J(FO('A LEI AMERICANA', 760, 470, a, ('FUNCIONÁRIO PÚBLICO', 'NÃO PARTICIPA DE DECISÃO', 'QUE MEXE NO PRÓPRIO BOLSO', ''), sub='CONFLITO DE INTERESSES', w=820, tam=66, giro=-1.5), CB('É CRIME', 1380, 560, q.t(182, 'crime') - .12, tam=150))
@P(I(184))
def n_vale(q):
    a = q.t(183, 'funcionário') - .3; b_ = q.t(183, 'empresa') - .3; c_ = q.t(183, 'não') - .15
    return NOITE(), Anim(dois_lados([(a, '!VALE')], [(c_, '!NÃO VALE')], .12, y0=260, h=440, titulo_esq='FUNCIONÁRIO DO GOVERNO', titulo_dir='EMPRESA CONTRATADA', cores=(GOV, CIN)))
@P(I(186))
def n_qual(q):
    a = q.t(184, 'Musk') - .3; b_ = q.t(185, 'rádio') - .5
    return Mesa(), J(FI('MUSK', 790, 300, a, co=AMB, w=330, tam=76, giro=-2.), FI('LUCKEY', 1130, 300, a + .2, co=AMB, w=330, tam=76, giro=2.), Anim(setas([(700, 370, 560, 450, .5, AMB), (1220, 370, 1360, 450, .6, AMB)])), FI('FUNCIONÁRIO?', 440, 520, .2, co=GOV, w=520, tam=60, letra='#ffffff', giro=-2.), FI('CONTRATADO?', 1480, 520, .35, co=CIN, w=520, tam=60, giro=2.),
                     CB('O PENTÁGONO NÃO DISSE', 960, 700, q.t(184, 'não') - .1, tam=76), LT('QUEM PERGUNTOU: A RÁDIO PÚBLICA AMERICANA', 960, 130, b_, tam=46, co=CIN))
@P(I(188))
def n_painter(q):
    a = q.t(187, 'proposta') - .3
    return Mesa(), J(LT('RICHARD PAINTER', 960, 150, q.t(186, 'ex') - .3, tam=76, sub='ex-chefe de ética da Casa Branca', co=CRI), CT('Proposta de Musk não pode ser lida como serviço público neutro', 'RICHARD PAINTER, À RÁDIO PÚBLICA AMERICANA', 960, 520, a, co=CRI, w=1240, tam=56, aspas=False))
@P(I(189))
def n_bush(q):
    a = q.t(188, 'vendia') - .4
    return Mesa(), J(LT('ELE LEMBRA DO GOVERNO BUSH', 960, 140, .2, tam=54, co=CRI), IC('predio', 460, 420, .3, 180), LT('QUEM ENTRAVA NO PENTÁGONO...', 460, 610, q.t(188, 'entrava') - .3, tam=44), Anim(setas([(660, 420, 860, 420, a - .1, AMB)])), FI('VENDIA AS AÇÕES', 1300, 420, a, ('de empresas de defesa',), co=AMB, w=680, tam=72, tl=46, giro=2.))
@P(I(190))
def n_enorme(q):
    return Mesa(), J(LT('UM EX-FUNCIONÁRIO DO PENTÁGONO', 960, 160, .25, tam=56, co=CRI, sub='que pediu pra não ter o nome divulgado', ts=.58), CT('enorme conflito de interesses', 'UM EX-FUNCIONÁRIO DO PENTÁGONO', 960, 540, q.t(189, 'enorme') - .3, quando='ouvido pela rádio pública americana', co=CRI, w=1200, tam=84))
@P(I(192))
def n_exemplo(q):
    a = q.t(190, 'drone') - .3; b_ = q.t(190, 'satélite') - .3; c_ = q.t(191, 'tanque') - .3
    return Mesa(), J(LT('O EXEMPLO DELE: PRA ONDE O ESTUDO PODE PUXAR', 960, 110, q.t(190, 'exemplo') - .3, tam=46, co=CRI), IC('drone', 420, 340, a, 190, fundo=AMB), IC('satelite', 760, 340, b_, 190, fundo=AMB), FI('ELES FABRICAM', 590, 570, q.t(190, 'fabricam') - .3, co=AMB, w=560, tam=60, giro=-2.),
                     IC('tanque', 1400, 340, c_, 190, fundo='#8d8778'), FI('ELES NÃO FABRICAM', 1400, 570, q.t(191, 'não', 2) - .3, co=CIN, w=600, tam=56, giro=2.))
@P(I(193))
def n_outro(q): return NOITE(), TI('O OUTRO LADO', 960, 470, .15, tam=170, co='#8fb5f0')
@P(I(196))
def n_menos(q):
    a = q.t(194, 'conselho') - .4; b_ = q.t(195, 'Escrever') - .3
    return Mesa(), J(LT('OUTRO EX-FUNCIONÁRIO VÊ MENOS RISCO', 960, 120, q.t(193, 'menos') - .6, tam=54, co=GOV, sub='ouvido pela mesma rádio', ts=.62), FI('DAR CONSELHO', 480, 480, a, ('é uma coisa',), co=GOV, w=560, tam=66, tl=46, letra='#ffffff', giro=-2.), LT('NÃO É O MESMO QUE', 960, 300, b_ - .1, tam=40, co=CIN),
                     FI('ESCREVER A ENCOMENDA', 1420, 480, b_, ('de uma arma, e depois', 'concorrer a ela: é outra'), co=CIN, w=680, tam=52, tl=42, giro=2.))
@P(I(197))
def n_protecoes(q):
    a = q.t(196, 'proteções') - .3
    return Mesa(), J(IC('escudo', 420, 430, a, 220), FI('PROTEÇÕES', 1180, 430, a + .1, ('contra conflito de interesses', 'aplicadas pela MITRE'), co=GOV, w=860, tam=84, tl=46, letra='#ffffff', giro=-1.5), LT('A PROMESSA DO PENTÁGONO', 960, 130, .2, tam=54, co=GOV))
@P(I(198))
def n_mitre_diz(q):
    return Mesa(), CT('O estudo não escolhe fornecedor, nem escreve pedido de compra', 'A MITRE', 960, 470, q.t(197, 'estudo') - .5, co=CIN, w=1240, tam=60, aspas=False)
@P(I(200), 'fundo')
def n_vies(q):
    return BO('m_pentagono', q, .34, 9.), J(LT('HEGSETH MANTÉM O ARGUMENTO DO COMEÇO', 960, 200, .3, tam=50, co=GOV), CT('Deixar a pergunta só com quem tá dentro também tem viés', 'O ARGUMENTO DE HEGSETH', 960, 520, q.t(199, 'Deixar') - .4, co=GOV, w=1100, tam=54, aspas=False))