# ================================================================ 5. MUSK: o DOGE, a briga, a SpaceX de 2026 e os contratos de defesa
PULA(I(67))
@P(I(68))
def e_tres(q):
    return NOITE(), J(Anim(trio()), LT('OS TRÊS CODIRETORES', 1290, 150, .2, tam=54), FI('ELON MUSK', 630, 150, q.t(67, 'famoso') - .5, ('o mais famoso',), co=AMB, w=440, tam=60, tl=38))
@P(I(70))
def e_doge(q):
    a = q.t(69, 'DOGE') - .3
    return Mesa(), J(LT('MUSK JÁ PASSOU PELO GOVERNO TRUMP', 960, 120, .3, tam=52), TI('2025', 400, 430, q.t(69, '2025') - .3, tam=170, co=AMB), LT('NO COMANDO', 400, 620, q.t(69, 'comandou') - .3, tam=50, co=GOV), FO('DOGE', 1240, 470, a, ('', 'DEPARTAMENTO CRIADO', 'PRA CORTAR GASTO PÚBLICO', ''), sub='GOVERNO TRUMP', w=760, tam=84, giro=-2.))
@P(I(71))
def e_130(q):
    a = q.t(70, 'funcionário') - .3; b_ = q.t(70, '130') - .3
    return Mesa(), J(FI('FUNCIONÁRIO ESPECIAL', 560, 430, a, ('cargo temporário', 'no governo americano'), co=GOV, w=640, tam=56, tl=42, giro=-2., letra='#ffffff'), Num(ate(0, 130, b_, b_ + .8), 1360, 400, b_, tam=270, sub='DIAS: O LIMITE DO CARGO', subtam=.17))
@P(I(72))
def e_saiu(q):
    a = q.t(71, 'Saiu') - .2; b_ = q.t(71, 'junho') - .3
    return NOITE(), J(dia('MAIO', 30, '2025', 520, 430, a, esc=1.15, giro=-3.), LT('SAIU DO GOVERNO', 520, 770, a + .3, tam=52), TI('JUNHO', 1360, 360, b_, tam=150, co=VRM), LT('BRIGA COM TRUMP, EM PÚBLICO', 1360, 540, b_ + .2, tam=50, co=VRM))
@P(I(73))
def e_briga(q):
    a = q.t(72, 'pacote') - .4
    return Mesa(), J(FI('MUSK', 520, 400, .15, co=PAP, w=380, tam=84, giro=-3.), TI('×', 960, 400, .3, tam=170, co=VRM), FI('TRUMP', 1400, 400, .25, co=PAP, w=380, tam=84, giro=3.), FO('PACOTE DE ORÇAMENTO', 960, 740, a, ('',), sub='DO PRESIDENTE', w=620, tam=52, giro=-1.), LT('O MOTIVO DA BRIGA', 960, 570, a - .3, tam=46, co=CIN))
@P(I(75))
def e_pazes(q):
    a = q.t(73, 'pazes') - .4; b_ = q.t(74, 'Meridian') - .35; c_ = q.t(74, 'primeiro') - .3
    return Mesa(), J(FI('MUSK', 330, 400, .15, co=PAP, w=300, tam=70, giro=-3.), FI('TRUMP', 760, 400, .25, co=PAP, w=300, tam=70, giro=3.), Anim(elo(a, 470, 620, 400)), LT('FIZERAM AS PAZES', 545, 600, a + .2, tam=56), FO('PROJETO MERIDIAN', 1340, 420, b_, ('', 'CODIRETOR: ELON MUSK', ''), sub='PENTÁGONO, 30/09/2026', w=640, tam=64, giro=2.), CB('1º PAPEL OFICIAL', 1340, 680, c_, tam=72, sub='DESDE A BRIGA'))
@P(I(76), 'real')
def e_tamanho(q):
    f = FR('m_falcon', q, (.5, .5, 1.0), (.5, .42, 1.25), .95, .9)
    return f, J(DT('DEZ 2025', 'foguete da SpaceX sai da Flórida com carga militar'), LT('A EMPRESA DELE MUDOU DE TAMANHO', 960, 760, q.t(75, 'empresa') - .3, tam=60))
@P(I(78))
def e_xai(q):
    a = q.t(76, 'SpaceX') - .3; b_ = q.t(76, 'comprou') - .3; c_ = q.t(77, 'junho') - .3
    return Mesa(), J(Cal(1, 5, c_, .6, .1), FI('SPACEX', 520, 420, a, co=AMB, w=420, tam=90, giro=-2.), Anim(setas([(1090, 420, 760, 420, b_ + .3, AMB)])), FI('EMPRESA DE IA', 1400, 420, b_, ('de inteligência artificial', 'do próprio Musk'), co=PAP, w=560, tam=60, tl=40, giro=2.),
                     LT('FEVEREIRO: A SPACEX COMPRA', 960, 250, b_ + .2, tam=46, t1=c_), LT('JUNHO: ESTREIA NA BOLSA', 960, 250, c_ + .05, tam=52), IC('cifrao', 520, 660, c_ + .2, 150))
@P(I(80))
def e_8bi(q):
    a = q.t(78, '8') - .3; b_ = q.t(79, 'rádio') - .4
    return NOITE(), J(LT('SÓ EM 2026', 960, 150, q.t(78, '2026') - .3, tam=56), Num(ate(0, 8, a, a + .8), 960, 410, a, tam=270, fmt=lambda n: f'+ US$ {int(round(n))} BI', sub='EM CONTRATOS DE DEFESA', subtam=.17), LT('A CONTA É DA RÁDIO PÚBLICA AMERICANA', 960, 740, b_, tam=48, co=CIN, sub='feita com anúncios oficiais', ts=.65))
@P(I(81))
def e_tem(q):
    L_ = [(q.t(80, 'satélite') - .3, 'SATÉLITE', ('pra rastrear', 'avião e míssil'), 'satelite'), (q.t(80, 'rede') - .3, 'REDE', ('de comunicação', 'militar'), 'antena'), (q.t(80, 'lançamento') - .3, 'LANÇAMENTO', ('de foguete',), 'foguete')]; ov = []
    for i, (ti, n, l, ic) in enumerate(L_): ov += [IC(ic, 400 + i * 560, 300, ti, 190), FI(n, 400 + i * 560, 560, ti + .08, l, co=AMB, w=480, tam=62, tl=40, giro=(-2, 2, -2)[i])]
    return Mesa(), J(LT('O QUE A SPACEX VENDE PRA DEFESA', 960, 110, .2, tam=50), *ov)
@P(I(82))
def e_divisao(q):
    return NOITE(), J(IC('foguete', 500, 450, .15, 240), IC('satelite', 790, 300, .3, 150), FI('STARSHIELD', 1330, 440, q.t(81, 'divisão') - .3, ('a divisão da SpaceX', 'só pra governo'), co=AMB, w=660, tam=84, tl=42, giro=2.))
@P(I(84), 'real')
def e_domo(q):
    f = FR('m_domo_mapa', q, (.5, .5, 1.0), (.46, .5, 1.10), .95, .9); a = q.t(82, 'Domo') - .3; b_ = q.t(83, '185') - .3
    return f, J(DT('20 MAI 2025', 'Casa Branca · cartaz do anúncio do Domo de Ouro'), LT('DOMO DE OURO', 1380, 250, a, tam=84, sub='o escudo antimíssil de Trump', co=GOV), VEU(.3, b_ - .2), Num(ate(0, 185, b_, b_ + .9), 1300, 560, b_, tam=220, fmt=lambda n: f'US$ {int(round(n))} BI', sub='CUSTO DO ESCUDO, NA ESTIMATIVA DE 2026', subtam=.17))
@P(I(86))
def e_criticos(q):
    a = q.t(85, 'influência') - .5
    return Mesa(), J(LT('OS CRÍTICOS LEMBRAM DO DOGE', 960, 130, q.t(84, 'críticos') - .3, tam=58, co=CRI), CT('Musk ganhou influência sobre órgãos que fiscalizam as empresas dele', 'O QUE DIZIAM OS CRÍTICOS, EM 2025', 960, 500, a + .2, co=CRI, w=1240, tam=56, aspas=False))

# ================================================================ 6. LUCKEY: a Oculus, a Anduril, o Fury e o estaleiro
@P(I(87))
def g_luckey(q):
    return NOITE(), J(Anim(trio(cores=('#b9b3a3', AMB, '#b9b3a3'))), FI('PALMER LUCKEY', 960, 150, q.t(86, 'Palmer') - .3, ('o segundo nome',), co=AMB, w=520, tam=64, tl=38))
@P(I(89))
def g_oculus(q):
    a = q.t(87, 'Facebook') - .3; o_ = q.t(87, 'Oculus') - .3; b_ = q.t(88, '2') - .3
    return Mesa(), J(LT('COM VINTE E POUCOS ANOS, ELE VENDEU...', 960, 120, q.t(87, 'vendeu') - .5, tam=48), FI('OCULUS', 500, 400, o_, ('óculos de realidade virtual',), co=AMB, w=600, tam=96, tl=40, giro=-2.), Anim(setas([(840, 400, 1060, 400, o_ + .3, AMB)])),
                     FI('FACEBOOK', 1400, 400, a, ('o comprador',), co=PAP, w=560, tam=84, tl=40, giro=2.), Num(ate(0, 2, b_, b_ + .6), 960, 690, b_, tam=170, fmt=lambda n: f'UNS US$ {int(round(n))} BI'))
@P(I(90))
def g_anduril(q):
    a = q.t(89, 'saiu') - .3; b_ = q.t(89, 'fundou') - .35
    return Mesa(), J(TI('2017', 960, 170, .2, tam=130, co=AMB), FI('SAIU DO FACEBOOK', 520, 500, a, ('demitido',), co=CIN, w=600, tam=58, tl=44, giro=-2.), Anim(setas([(850, 500, 1040, 500, b_ - .1, AMB)])), FI('FUNDOU A ANDURIL', 1400, 500, b_, ('no mesmo ano',), co=AMB, w=600, tam=58, tl=44, giro=2.))
@P(I(91))
def g_fabrica(q):
    L_ = [(q.t(90, 'drone') - .3, 'DRONE', 'drone'), (q.t(90, 'míssil') - .3, 'MÍSSIL', 'foguete'), (q.t(90, 'caça') - .3, 'CAÇA SEM PILOTO', 'caca')]; ov = []
    for i, (ti, n, ic) in enumerate(L_): ov += [IC(ic, 400 + i * 560, 320, ti, 190), FI(n, 400 + i * 560, 560, ti + .08, ('chamado FURY',) if i == 2 else (), co=AMB, w=480, tam=58, tl=44, giro=(-2, 2, -2)[i])]
    return Mesa(), J(LT('O QUE A ANDURIL FABRICA', 960, 110, .2, tam=52), *ov)
@P(I(92), 'real')
def g_fury(q):
    f = FK('m_fury', q, (.55, .5, 1.0), (.58, .46, 1.08)); a = q.t(91, 'Fury') - .3; b_ = q.t(91, 'piloto') - .4
    return f, J(DT('DEZ 2026', 'teste da Força Aérea americana, na Flórida'), Pin(f, (.865, .215), 'FURY', -330, 90, a, co=AMB, tam=64, sub='o caça-robô, sem piloto'), Pin(f, (.44, .56), 'CAÇA COM PILOTO HUMANO', 40, 128, b_, co='#ffffff', tam=46))   # a placa fica acima da faixa da legenda
@P(I(93), 'real')
def g_sub(q):
    m_ = MUNDO(q, (120., -10., 150.), (134., -26., 80.), .15)
    return m_, J(Pin(m_, 'canberra', 'AUSTRÁLIA', -420, -120, q.t(92, 'Austrália') - .3, co=AMB, tam=60, sub='encomendou o submarino-robô'), IC('submarino', 420, 300, q.t(92, 'submarino') - .3, 190), LT('SUBMARINO-ROBÔ DA ANDURIL', 520, 470, q.t(92, 'submarino') - .2, tam=46))
@P(I(94))
def g_programa(q):
    return NOITE(), J(Anim(rede(.25, centro='O PROGRAMA', nos=('drone', 'caca', 'submarino', 'foguete', 'satelite', 'navio'))), LT('O PROGRAMA DE COMPUTADOR', 400, 130, .2, tam=48, sub='que comanda tudo isso junto', ts=.65))
@P(I(95), 'real')
def g_ohio(q):
    m_ = MAPA(NOR, q, (-84., 39., 34.), (-83., 40., 16.), .10); b_ = q.t(94, '4') - .3
    return m_, J(Pin(m_, 'columbus', 'OHIO', -330, -120, q.t(94, 'Ohio') - .3, co=AMB, tam=64, sub='a fábrica principal'), Num(ate(0, 4000, b_, b_ + .8), 1380, 620, b_, tam=190, sub='EMPREGOS PROMETIDOS', subtam=.22))
@P(I(96))
def g_61(q):
    a = q.t(95, '61') - .3
    return NOITE(), J(Cal(4, None, t0=.1), Num(ate(0, 61, a, a + .9), 960, 450, a, tam=280, fmt=lambda n: f'US$ {int(round(n))} BI', sub='QUANTO VALE A ANDURIL, SEGUNDO INVESTIDORES', subtam=.13))
@P(I(97))
def g_figurino(q):
    return Mesa(), J(LT('LUCKEY FOGE DO FIGURINO DE EXECUTIVO', 960, 120, .3, tam=52), IC('palmeira', 470, 480, q.t(96, 'camisa') - .3, 280), FI('CAMISA HAVAIANA', 1240, 330, q.t(96, 'camisa') - .3, co=AMB, w=600, tam=62, giro=-2.), FI('BERMUDA', 1240, 500, q.t(96, 'bermuda') - .3, co=AMB, w=420, tam=62, giro=2.),
                     FI('CHINELO', 1240, 670, q.t(96, 'chinelo') - .3, co=AMB, w=420, tam=62, giro=-2.))
@P(I(98), 'real')
def g_trump(q):
    f = FR('m_navio_balt', q, (.5, .5, 1.0), (.5, .54, 1.08), .85, .9)
    return f, J(DT('6 OUT 2026', 'perto de Baltimore · evento da Anduril'), LT('6 DIAS DEPOIS DE QUANTICO', 560, 300, q.t(97, 'seis') - .3, tam=58), LT('TRUMP VAI A UM EVENTO DA ANDURIL', 560, 420, q.t(97, 'Trump') - .3, tam=44, co=CIN))
@P(I(99), 'real')
def g_estaleiro(q):
    m_ = MAPA(LES, q, (-77.0, 38.95, 4.6), (-76.8, 39.1, 2.8), .06)
    return m_, J(Pin(m_, 'quantico', 'QUANTICO', -260, -40, .2, 2.5, co='#ffffff', tam=40), Pin(m_, 'washington', 'WASHINGTON', -300, -40, .3, co='#ffffff', tam=40), Pin(m_, 'baltimore', 'BALTIMORE', -300, -160, q.t(98, 'Baltimore') - .3, co=AMB, tam=60, sub='estaleiro pra peças de submarino nuclear'))
@P(I(100), 'real')
def g_29(q):
    f = FR('m_navio_balt', q, (.5, .5, 1.12), (.5, .46, 1.20), .80, .85); a = q.t(99, '2') - .3
    return f, J(DT('6 OUT 2026', 'perto de Baltimore'), LT('O GOVERNO PROMETEU COMPRAR O QUE SAIR DALI', 960, 200, q.t(99, 'governo') - .3, tam=50, co=GOV), VEU(.25, a - .2), Num(ate(0, 2.9, a, a + .9), 960, 520, a, tam=250, fmt=lambda n: 'US$ ' + f'{n:.1f}'.replace('.', ',') + ' BI'))
# ================================================================ 7. GINGRICH: a Camara, a base na Lua, o escritorio fechado e o que ele diz
@P(I(101))
def h_terceiro(q):
    return NOITE(), J(Anim(trio(cores=('#b9b3a3', '#b9b3a3', AMB))), FI('O TERCEIRO NOME', 1290, 150, q.t(100, 'terceiro') - .3, ('o que menos combina com os outros dois',), co=AMB, w=660, tam=56, tl=32))
@P(I(102), 'fundo')
def h_gingrich(q):
    a = q.t(101, 'fábrica'); b_ = q.t(101, 'décadas') - .3
    return BO('m_capitolio2', q, .34, 9.), J(LT('NEWT GINGRICH', 960, 190, q.t(101, 'Newt') - .3, tam=96), IC('fabrica', 520, 470, q.t(101, 'Newt') + .25, 230), CB('NÃO TEM', 650, 590, q.t(101, 'não') - .05, tam=84, giro=-6.), LT('FÁBRICA', 520, 730, a - .2, tam=50, co=CIN), IC('predio', 1360, 500, b_, 220), LT('DÉCADAS DE POLÍTICA', 1360, 710, b_ + .1, tam=54))
@P(P0('t02'), 'fundo')
def h_camara(q):
    return BO('m_capitolio', q, .36, 9.), J(FI('PRESIDENTE DA CÂMARA', 960, 380, q.t(102, 'presidente') - .3, ('dos Deputados dos Estados Unidos',), co=AMB, w=900, tam=70, tl=40, giro=-1.5), TI('ANOS 90', 960, 660, q.t(102, 'anos') - .3, tam=130, co='#ffffff'))
TOON('t02')
@P(I(105))
def h_lua(q):
    a = max(.1, q.t(103, 'prometeu') - .3); b_ = q.t(104, 'candidato') - .3; c_ = q.t(104, '2020') - .3
    return Mesa('noite'), J(TI('2012', 960, 150, .15, tam=120, co=AMB), IC('lua', 520, 430, a, 230), LT('PROMETEU UMA BASE NA LUA', 520, 620, a + .15, tam=52), FI('CANDIDATO A PRESIDENTE', 1380, 390, b_, co=PAP, w=640, tam=52, giro=2.), FI('PRAZO: 2020', 1380, 600, c_, co=AMB, w=520, tam=80, giro=-2.))
@P(I(106))
def h_perdeu(q):
    return NOITE(), J(CB('PERDEU', 560, 430, q.t(105, 'Perdeu') + .05, tam=130, sub='A DISPUTA NO PARTIDO'), IC('lua', 1360, 400, q.t(105, 'base') - .7, 240), LT('E A BASE NÃO SAIU', 1360, 640, q.t(105, 'base') - .3, tam=60))
@P(I(107))
def h_capitulo(q):
    return Mesa(), J(FO('NEWT GINGRICH', 680, 470, .15, ('', 'BIOGRAFIA', '', ''), sub='EX-PRESIDENTE DA CÂMARA', w=700, tam=72, giro=-2.), LT('OUTRO CAPÍTULO', 1420, 470, q.t(106, 'capítulo') - .4, tam=64))
@P(I(109))
def h_ota(q):
    a = q.t(107, 'fechou') - .6; b_ = q.t(107, 'escritório') - .1; c_ = q.t(108, 'avaliava') - .3; d_ = q.t(108, '200') - .3
    return Mesa(), J(TI('1995', 400, 170, .2, tam=130, co=AMB), LT('GINGRICH NO COMANDO DA CÂMARA', 1180, 170, q.t(107, 'Gingrich') - .3, tam=46, co=CIN), FO('ESCRITÓRIO DO CONGRESSO', 620, 520, a, ('', '', ''), sub='AVALIAÇÃO DE TECNOLOGIA', w=640, tam=50, giro=-2.), CB('FECHADO', 620, 600, b_, tam=110),
                     LT('AVALIAVA TECNOLOGIA PROS PARLAMENTARES', 1370, 420, c_, tam=40), Num(ate(0, 200, d_, d_ + .7), 1370, 620, d_, tam=170, fmt=lambda n: f'QUASE {int(round(n))}', sub='ESPECIALISTAS', subtam=.26))
@P(I(111))
def h_31(q):
    a = q.t(109, '31') - .3; b_ = q.t(109, 'ajuda') - .3; c_ = q.t(110, 'imprensa') - .5
    return NOITE(), J(FI('1995', 440, 450, .15, ('o Congresso fecha o escritório', 'que avaliava tecnologia'), co=CIN, w=640, tam=96, tl=38, giro=-1.5), Anim(setas([(790, 450, 1120, 450, a, AMB)])), LT('31 ANOS DEPOIS', 955, 360, a + .1, tam=46),
                      FI('2026', 1480, 450, b_, ('Gingrich ajuda a avaliar', 'tecnologia pro Pentágono'), co=GOV, w=640, tam=96, tl=38, giro=1.5, letra='#ffffff'), LT('QUEM FEZ A LIGAÇÃO: A IMPRENSA AMERICANA DE DEFESA', 960, 740, c_, tam=42, co=CIN))
@P(I(113), 'fundo')
def h_diz(q):
    return BO('m_capitolio2', q, .32, 10.), J(LT('O QUE GINGRICH DIZ DO PROJETO', 960, 170, .25, tam=54), CT('Conhecer a arma do futuro é só o começo', 'NEWT GINGRICH', 960, 500, q.t(112, 'conhecer') - .3, co=GOV, w=1180, tam=62, aspas=False))
@P(I(114))
def h_importa(q):
    L_ = [(q.t(113, 'como') - .3, 'COMO USAR'), (q.t(113, 'por') - .3, 'POR QUE USAR'), (q.t(113, 'definir') - .6, 'COMO DEFINIR O SUCESSO')]
    return Mesa(), J(LT('O QUE IMPORTA, SEGUNDO GINGRICH', 960, 130, .2, tam=52, co=GOV), *[FI(n, (420, 960, 1460)[i], (400, 600, 400)[i], ti, co=AMB, w=(480, 540, 700)[i], tam=(64, 64, 52)[i], giro=(-3, 1, 3)[i], num=i + 1) for i, (ti, n) in enumerate(L_)])
@P(I(115))
def h_registro(q):
    a = q.t(114, 'ação') - .3; b_ = q.t(114, 'não') - .3
    return Mesa(), J(LT('UM REGISTRO', 960, 130, .2, tam=58), FO('AÇÃO NA JUSTIÇA', 560, 480, a, ('', '', '', ''), sub='(A GENTE CHEGA LÁ)', w=560, tam=60, giro=-3.), CT('não aponta interesse financeiro de Gingrich', 'A AÇÃO DAS ENTIDADES', 1300, 500, b_, co=CRI, w=860, tam=50, aspas=False))
