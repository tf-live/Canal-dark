# ================================================================ 11. A JUSTICA: a acao, a lei de 1972, a ordem da juiza e o precedente de 2020
ENT = (('CREW', 90), ('PUBLIC CITIZEN', 50), ('POGO', 90))
REQ = ('ESTATUTO', 'AVISAR DAS REUNIÕES', 'ABRIR A PORTA', 'GUARDAR E MOSTRAR OS PAPÉIS', 'COMPOSIÇÃO EQUILIBRADA')
def _req(ts, t1=99.): return [FI(n, 700 + (i % 2) * 60, 210 + i * 125, ti, co=AMB, w=760, tam=52, giro=(-1, 1, -1, 1, -1)[i], num=i + 1, t1=t1) for i, (n, ti) in enumerate(zip(REQ, ts))]
@P(I(202))
def o_naoconv(q):
    a = q.t(201, 'ofereceram') - .3; b_ = q.t(201, 'Sem') - .15
    return Mesa(), J(*[FI(n, 400 + i * 560, 300, .15 + i * .12, co=CRI, w=480, tam=tm, letra='#ffffff', giro=(-2, 1, 2)[i]) for i, (n, tm) in enumerate(ENT)], LT('AS ENTIDADES NÃO SE CONVENCERAM', 960, 120, .25, tam=54, co=CRI), FI('OFERECERAM ESPECIALISTAS PRÓPRIOS', 760, 580, a, ('pro grupo, antes de processar',), co=PAP, w=900, tam=52, tl=42, giro=-1.5), CB('SEM RESPOSTA', 1400, 680, b_, tam=90))
@P(I(203), 'real')
def o_acao(q):
    f = FR('m_tribunal2', q, (.5, .5, 1.0), (.55, .5, 1.12), .85, .85)
    return f, J(DT('JUL 2026', 'tribunal federal em Washington'), LT('AS ENTIDADES VÃO À JUSTIÇA FEDERAL', 960, 540, q.t(202, 'Justiça') - .7, tam=60, co=CRI))
@P(I(204))
def o_lei72(q):
    a = q.t(203, 'lei') - .3
    return Mesa(), J(TI('1972', 420, 400, q.t(203, '1972') - .3, tam=170, co=AMB), FO('LEI DOS COMITÊS CONSULTIVOS', 1200, 480, a, ('', 'QUEM ACONSELHA O GOVERNO', 'TEM DE SEGUIR REGRAS', ''), sub='ESTADOS UNIDOS', w=820, tam=58, giro=-1.5), LT('A BASE DA AÇÃO', 1200, 170, .2, tam=52, co=CRI))
@P(I(207))
def o_precisa(q):
    ts = (q.t(204, 'estatuto') - .3, q.t(205, 'avisar') - .3, q.t(205, 'abrir') - .3, q.t(205, 'guardar') - .3, q.t(206, 'composição') - .3)
    return Mesa(), J(LT('COMITÊ COM GENTE DE FORA PRECISA DE...', 960, 90, .2, tam=46), *_req(ts))
@P(I(208))
def o_nada(q):
    a = q.t(207, 'não') - .2
    return Mesa(), J(LT('SEGUNDO A AÇÃO, O MERIDIAN...', 960, 90, .15, tam=46, co=CRI), *_req((-1.,) * 5), *[CB('NÃO FEZ', 1300 + (i % 2) * 60, 210 + i * 125, a + i * .13, tam=58, giro=(-5, 4, -4, 5, -5)[i]) for i in range(5)])
@P(I(210))
def o_general(q):
    a = q.t(208, 'general') - .3; b_ = q.t(209, 'não') - .3
    return NOITE(), J(Anim(balanca(lambda t: -13. * sv(b_, b_ + 1.0, t), .2, esq='GENTE DAS EMPRESAS', dir_='GENERAL DA RESERVA E PESQUISADORES', cy=230, co_e=AMB, co_d=CIN)), LT('PRAS ENTIDADES, ELES NÃO EQUILIBRAM A MESA', 960, 800, b_ + .2, tam=50, co=CRI))
@P(I(212))
def o_conselho(q):
    a = q.t(210, 'conselho') - .4; b_ = q.t(211, 'fevereiro') - .3; c_ = q.t(211, 'estatuto') - .2
    return Mesa(), J(Cal(1, None, t0=b_), LT('AS ENTIDADES LEMBRAM OUTRA COISA', 960, 210, .2, tam=50, co=CRI, t1=b_ - .1), FO('CONSELHO OFICIAL DE TECNOLOGIA', 760, 520, a, ('', 'DO PENTÁGONO', '', ''), sub='JÁ EXISTE', w=820, tam=56, giro=-1.5), CB('COM ESTATUTO', 1380, 600, c_, tam=90, co='#2f7d4f'))
@P(I(213))
def o_pedido(q):
    a = q.t(212, 'anular') - .3; b_ = q.t(212, 'proibir') - .3
    return Mesa(), J(LT('O PEDIDO AO TRIBUNAL', 960, 130, .2, tam=58, co=CRI), FI('ANULAR O PROJETO', 520, 470, a, co=AMB, w=640, tam=68, giro=-2., num=1), FI('PROIBIR O USO', 1400, 470, b_, ('das recomendações',), co=AMB, w=640, tam=68, tl=46, giro=2., num=2))
@P(I(215))
def o_registro(q):
    a = q.t(213, 'não') - .3; b_ = q.t(214, 'regra') - .3
    return Mesa(), J(LT('UM REGISTRO IMPORTANTE', 960, 120, .2, tam=58), FI('DIRECIONAR CONTRATO', 520, 400, .4, co=CIN, w=680, tam=58, giro=-2.), FI('A AÇÃO NÃO ACUSA NINGUÉM DISSO', 520, 590, a, co=PAP, w=860, tam=50, giro=-3.), LT('A BRIGA É SOBRE', 1400, 300, b_ - .3, tam=48), FI('REGRA', 1400, 430, b_, co=AMB, w=460, tam=84, giro=2.), FI('TRANSPARÊNCIA', 1400, 620, q.t(214, 'transparência') - .3, co=AMB, w=560, tam=72, giro=-2.))
@P(I(216), 'fundo')
def o_decisao(q):
    return BO('m_tribunal', q, .36, 9.), J(dia('NOVEMBRO', 23, '2026', 600, 470, q.t(215, '23') - .3, esc=1.5, giro=-3.), LT('A PRIMEIRA DECISÃO', 1320, 470, q.t(215, 'primeira') - .3, tam=66))
@P(I(218))
def o_juiza(q):
    L_ = [(q.t(217, 'Ata') - .2, 'ATA'), (q.t(217, 'rascunho') - .2, 'RASCUNHO'), (q.t(217, 'mail') - .4, 'E-MAIL'), (q.t(217, 'mensagem') - .2, 'MENSAGEM DE TEXTO')]; n_ = q.t(217, 'Nada') - .2
    return Mesa(), J(FO('ORDEM DA JUÍZA', 480, 430, q.t(216, 'juíza') - .3, ('AMY BERMAN JACKSON', '', 'GUARDAR TUDO', ''), sub='TRIBUNAL FEDERAL · 23/11/2026', w=640, tam=64, giro=-2.), *[FI(n, (1130, 1540, 1110, 1530)[i], (300, 300, 470, 470)[i], ti, co=AMB, w=(300, 400, 280, 480)[i], tam=(60, 56, 60, 44)[i], giro=(-2, 2, 2, -2)[i]) for i, (ti, n) in enumerate(L_)],
                     IC('cadeado', 1130, 680, n_, 130), CB('NADA PODE SER APAGADO', 1480, 680, n_ + .1, tam=56))
@P(I(219))
def o_opacas(q):
    return Mesa(), J(FO('ORDEM DA JUÍZA', 430, 430, -1., ('AMY BERMAN JACKSON', '', 'GUARDAR TUDO', ''), sub='TRIBUNAL FEDERAL · 23/11/2026', w=600, tam=60, giro=-2.), LT('COMO ELA DESCREVE AS ATIVIDADES DO GRUPO', 1300, 250, q.t(218, 'descreve') - .4, tam=40, co=CIN), CT('inteiramente opacas', 'JUÍZA AMY BERMAN JACKSON', 1300, 520, q.t(218, 'inteiramente') - .3, co=CIN, w=940, tam=84))
@P(P0('t06'))
def o_governo(q):
    a = q.t(219, 'arquivamento') - .5; b_ = q.t(220, 'juíza') - .5
    return Mesa(), J(FI('O GOVERNO', 520, 330, .2, ('pediu o arquivamento do caso',), co=GOV, w=700, tam=72, tl=44, letra='#ffffff', giro=-2.), dia('DEZEMBRO', 31, '2026', 1400, 430, q.t(220, 'fechamento') - .4, esc=1.25, giro=3.), CB('SEM DECISÃO', 620, 620, b_ + .6, tam=96), LT('A JUÍZA NÃO DECIDIU SE O GRUPO É LEGAL', 760, 790, b_, tam=46, co=CIN))
TOON('t06')
@P(I(225))
def o_2018(q):
    a = q.t(222, 'comissão') - .4; b_ = q.t(223, 'ex') - .4; c_ = q.t(224, 'processou') - .3
    return Mesa(), J(TI('2018', 330, 180, q.t(222, '2018') - .3, tam=120, co=AMB), FO('COMISSÃO DE INTELIGÊNCIA ARTIFICIAL', 640, 470, a, ('', '', ''), sub='CRIADA PELO CONGRESSO AMERICANO', w=860, tam=50, giro=-1.5), FI('ERIC SCHMIDT', 1460, 330, b_, ('presidia a comissão', 'ex-chefe do Google'), co=CIN, w=560, tam=60, tl=40, giro=2.),
                     CB('PROCESSADA', 1440, 560, c_, tam=80), LT('TRABALHAVA QUASE TODA EM SEGREDO', 1300, 720, q.t(224, 'segredo') - 1.0, tam=46, co=CRI))
@P(I(227))
def o_2020(q):
    a = q.t(225, 'juiz') - .3; d_ = q.t(226, 'Detalhe') - .2; b_ = q.t(226, 'Trump') - .05   # a virada so aparece quando a voz diz o nome
    return Mesa(), J(TI('2020', 330, 180, .2, tam=120, co=AMB), IC('martelo', 420, 470, a, 200), FI('O JUIZ MANDOU ABRIR AS REUNIÕES', 1160, 440, a + .15, co=AMB, w=1000, tam=60, giro=-1.5),
                     LT('DETALHE: QUEM INDICOU ESSE JUIZ?', 1160, 660, d_, tam=46, co=CIN, t1=b_), LT('DETALHE: O JUIZ TINHA SIDO INDICADO POR TRUMP', 1160, 660, b_, tam=46, co=GOV))
@P(I(230))
def o_no(q):
    a = q.t(228, 'relatório') - .3; b_ = q.t(228, 'juíza') - .4; c_ = q.t(229, 'imprensa') - .6
    ev = [(dia_n(2, 11), '2/11 · AÇÃO', CRI, .3, -1), (dia_n(23, 11), '23/11 · ORDEM', CRI, .5, 1), (dia_n(28, 1), '28/01 · RELATÓRIO', GOV, a, -1)]
    return NOITE(), J(LT('UM NÓ NO CALENDÁRIO', 960, 120, .2, tam=56), Anim(linha(ev, y=400)), TI('?', 1560, 640, b_, tam=170, co=VRM), LT('DECISÃO DA JUÍZA: SEM DATA', 1140, 640, b_ + .1, tam=52, co=CIN), LT('QUEM NOTOU: A IMPRENSA MILITAR AMERICANA', 960, 800, c_, tam=40, co=CIN))

# ================================================================ 12. OITO DIAS: o acordo com a SpaceX que apareceu em 29 de dezembro
@P(I(232))
def r_papel(q):
    a = q.t(230, 'papel') - .4; b_ = q.t(231, '29') - .3; c_ = q.t(231, 'entidade') - .3
    return Mesa(), J(Cal(11, None, t0=.1), FO('', 560, 500, a, ('', '', '', '', ''), w=520, h=560, giro=-3.), TI('?', 560, 500, a + .3, tam=170, co=VRM, t1=b_ + .3), dia('DEZEMBRO', 29, '2026', 1380, 455, b_, esc=.98, giro=3.), LT('UMA ENTIDADE QUE VIGIA O SETOR DE IA', 1340, 780, c_, tam=44, co=CRI, sub='The Midas Project', ts=.72))   # a folhinha nao cobre mais a regua dos meses
@P(I(234))
def r_achou(q):
    a = q.t(232, 'achou') - .3; b_ = q.t(233, '22') - .3; c_ = q.t(233, 'escritório') - .3
    pilha = [Pousa(folha('', ('', '', '', ''), w=400, h=480), 380 + i * 34, 500 - i * 12, .15 + i * .07, 99., (-6, 4, -3, 5, -2, 3)[i], (0, -80)) for i in range(6)]
    return Mesa(), J(*pilha, LT('ACORDOS DO PENTÁGONO', 470, 170, .3, tam=44, co=CIN), IC('lupa', 760, 300, q.t(232, 'revisou') - .3, 150), FO('ACORDO COM A SPACEX', 1300, 450, a, ('', '', ''), sub='SEM ANÚNCIO PÚBLICO', w=680, tam=62, giro=2.), dia('SETEMBRO', 22, '2026', 1060, 690, b_, esc=.8, giro=-3.), LT('ESCRITÓRIO DE IA DO PENTÁGONO', 1500, 700, c_, tam=42, co=GOV))
@P(I(235))
def r_sem(q):
    return Mesa(), J(FO('ACORDO COM A SPACEX', 960, 400, -1., ('', '', ''), sub='22 DE SETEMBRO DE 2026', w=720, tam=64, giro=-1.5), CB('SEM CONCORRÊNCIA', 620, 660, q.t(234, 'concorrência') - .5, tam=80, giro=-5.), CB('SEM ANÚNCIO', 1340, 670, q.t(234, 'anúncio') - .4, tam=80, giro=4.))
@P(I(236))
def r_90(q):
    a = q.t(235, '90') - .3; b_ = q.t(235, 'papel') - .4; d22 = dia_n(22, 9)
    return NOITE(), J(Anim(linha([(d22, '22/09 · ASSINADO', AMB, .25, -1), (dia_n(29, 12), '29/12 · APARECE', CRI, b_, -1)], faixa=(d22, lambda t: d22 + 90 * sv(a, a + 1.3, t), CIN), y=330)), Num(ate(0, 90, a, a + 1.1), 960, 620, a, tam=200, sub='DIAS: O PENTÁGONO SEGURA OS DADOS', subtam=.2))
@P(I(239))
def r_valor(q):
    a = q.t(236, '20') - .3; b_ = q.t(238, '2031') - .3; c_ = q.t(238, '2,84') - .3
    return NOITE(), J(LT('QUANTO VALE O ACORDO', 960, 130, .2, tam=54), Anim(barras([(a, 'VALOR INICIAL', 20, AMB, 'US$ 20 MILHÕES'), (c_, 'TETO, SE TODAS AS OPÇÕES FOREM USADAS (ATÉ 2031)', 2840, VRM, 'US$ 2,84 BILHÕES')], x0=330, y0=320, w=1260, hb=110, vao=120, maxv=2840., tam=42, d=1.1)))
@P(I(240))
def r_maior(q):
    a = q.t(239, 'maior') - .3; b_ = q.t(239, 'Cinco') - .3
    return NOITE(), J(LT('SEGUNDO A ENTIDADE', 960, 130, .2, tam=50, co=CRI), Anim(barras([(a, 'ACORDO COM A SPACEX: O MAIOR CONHECIDO DO ESCRITÓRIO', 5, AMB, ''), (b_, 'O SEGUNDO MAIOR', 1, CIN, '')], x0=330, y0=320, w=1260, hb=100, vao=120, maxv=5., tam=40)), TI('5 VEZES', 960, 740, b_ + .2, tam=130, co=AMB))
@P(I(244))
def r_calend(q):
    a = q.t(241, '22') - .3; b_ = q.t(242, '30') - .3; c_ = q.t(243, 'Oito') - .15
    return NOITE(), J(LT('AGORA OLHA O CALENDÁRIO', 960, 110, .2, tam=52, t1=c_), Anim(dias(22, 30, lambda t: sv(a, a + .3, t) + 8 * sv(b_ - .9, b_ + .2, t), .15, y=330, mes='SETEMBRO DE 2026')), FI('DIA 22', 420, 620, a, ('o acordo com a SpaceX',), co=AMB, w=560, tam=80, tl=44, giro=-2., t1=c_), FI('DIA 30', 1500, 620, b_, ('Musk de pé, em Quantico',), co=GOV, w=560, tam=80, tl=44, giro=2., letra='#ffffff', t1=c_),
                      TI('8 DIAS', 960, 650, c_, tam=250, co=AMB))
@P(I(246))
def r_cuidado(q):
    a = q.t(245, 'Nenhum') - .3
    return NOITE(), J(TI('CUIDADO', 960, 170, q.t(244, 'cuidado') - .4, tam=110, co=AMB), FI('O ACORDO', 480, 420, .2, ('22 de setembro',), co=AMB, w=520, tam=72, tl=44, giro=-2.), FI('O ANÚNCIO', 1440, 420, .3, ('30 de setembro',), co=GOV, w=520, tam=72, tl=44, giro=2., letra='#ffffff'), TI('?', 960, 420, .5, tam=130, co='#ffffff'), FI('NENHUM REGISTRO PÚBLICO', 960, 700, a, ('liga uma coisa à outra',), co=PAP, w=900, tam=64, tl=46, giro=-1.5))
@P(I(247))
def r_site(q):
    return Mesa(), J(IC('lupa', 330, 300, .2, 170), CT('Não achou sinal de participação de Musk na decisão', 'O SITE QUE APUROU A HISTÓRIA (MILITARY.COM)', 1040, 480, q.t(246, 'Não') - .3, co=CIN, w=1180, tam=56, aspas=False))
@P(I(249))
def r_pentagono(q):
    a = q.t(247, 'consultou') - .6; b_ = q.t(248, 'encerrado') - .7
    return Mesa(), J(LT('UM FUNCIONÁRIO DO PENTÁGONO RESPONDE', 960, 120, .2, tam=52, co=GOV), FI('CONSULTOU VÁRIOS FORNECEDORES', 960, 350, a, ('antes de fechar o acordo',), co=GOV, w=1100, tam=60, tl=44, letra='#ffffff', giro=-1.5, num=1), FI('PODE SER ENCERRADO', 960, 620, b_, ('depois dos primeiros 20 milhões de dólares',), co=GOV, w=1100, tam=60, tl=42, letra='#ffffff', giro=1.5, num=2))
@P(I(250))
def r_spacex(q):
    return NOITE(), J(FI('SPACEX', 960, 380, .15, co=AMB, w=620, tam=130, giro=-2.), CB('NÃO RESPONDEU', 960, 640, q.t(249, 'não') - .1, tam=110, co=CIN))
@P(I(252))
def r_entregar(q):
    a = q.t(250, 'entregar') - .4; b_ = q.t(251, 'compras') - .4
    return Mesa(), J(LT('O QUE AINDA NÃO SE SABE', 520, 170, .2, tam=52), LT('O QUE A EMPRESA VAI ENTREGAR', 520, 360, a - .6, tam=46, co=CIN), TI('?', 520, 580, a, tam=230, co=VRM), FO('REGISTRO DO ACORDO', 1340, 470, q.t(251, 'descrição') - .4, ('DESCRIÇÃO:', '', '', ''), sub='BANCO DE CONTRATOS DO GOVERNO', w=760, tam=56, giro=2.), LT('“COMPRAS EXPERIMENTAIS”', 1340, 520, b_, tam=58, claro=True))
@P(I(254))
def r_prof(q):
    return Mesa(), J(LT('JESSICA TILLIPMAN', 960, 150, q.t(252, 'professora') - .3, tam=70, sub='professora de direito de contratos públicos', co=CIN), CT('É muito dinheiro pra uma lei pensada pra experimento', 'A AVALIAÇÃO DA PROFESSORA', 960, 520, q.t(253, 'muito') - .5, co=CIN, w=1240, tam=58, aspas=False))
@P(I(257))
def r_vagas(q):
    a = q.t(254, '23') - .3; b_ = q.t(255, 'centros') - .5; c_ = q.t(256, 'nenhum') - .3
    return Mesa(), J(LT('MAIS UMA PEÇA SOLTA', 960, 110, .2, tam=52), Num(ate(0, 23, a, a + .7), 470, 400, a, tam=250, sub='VAGAS ABERTAS PELA SPACEX', subtam=.16), LT('SETEMBRO E OUTUBRO · ÁREA DE IA', 470, 640, a + .4, tam=40, co=CIN), FO('ANÚNCIO DE VAGA', 1360, 420, a + .2, ('', '', '', ''), sub='SPACEX', w=640, tam=60, giro=2.), LT('“CENTROS DE DADOS ULTRASSECRETOS”', 1360, 470, b_, tam=42, claro=True),
                     FI('NENHUM REGISTRO LIGA AS VAGAS AO ACORDO', 1100, 760, c_, co=PAP, w=1020, tam=46, giro=-1.5))
@P(I(259))
def r_google(q):
    a = q.t(257, 'Google') - .3; b_ = q.t(258, 'sem') - .3; c_ = q.t(258, '500') - .3
    return NOITE(), J(FI('22/09', 440, 330, .15, ('SpaceX',), co=AMB, w=460, tam=96, tl=50, giro=-2.), Anim(setas([(700, 330, 1160, 330, .5, AMB)])), LT('2 DIAS DEPOIS', 930, 240, q.t(257, 'dois') - .3, tam=48), FI('24/09', 1440, 330, a, ('Google: acordo parecido',), co=CIN, w=520, tam=96, tl=44, giro=2.), CB('TAMBÉM SEM CONCORRÊNCIA', 600, 585, b_, tam=52, giro=-3.),
                      Num(ate(0, 500, c_, c_ + .7), 1380, 730, c_, tam=130, fmt=lambda n: f'ATÉ US$ {int(round(n))} MI'))
@P(I(261))
def r_auditoria(q):
    a = q.t(259, 'auditoria') - .4; b_ = q.t(260, 'contratos') - .5; c_ = q.t(260, 'não') - .2
    return Mesa(), J(Cal(10, None, t0=.1), IC('lupa', 330, 420, a, 180), FO('AUDITORIA', 900, 440, a + .1, ('', '', ''), sub='FISCAL INTERNO DO PENTÁGONO', w=760, tam=76, giro=-1.5), LT('COMO O DEPARTAMENTO FECHA CONTRATOS E ACORDOS', 900, 680, b_, tam=40, co=CIN), FI('NÃO CITA A SPACEX', 1500, 520, c_, co=PAP, w=640, tam=62, giro=-4.))
@P(I(264))
def r_michael(q):
    a = q.t(261, 'Emil') - .3; b_ = q.t(262, 'chefia') - .3; c_ = q.t(262, 'escritório') - .4; d_ = q.t(263, 'nenhum') - .3
    return NOITE(), J(LT('UM MESMO NOME NAS DUAS PONTAS', 960, 110, .2, tam=52), FI('EMIL MICHAEL', 960, 300, a, ('diretor de tecnologia do Pentágono',), co=GOV, w=760, tam=76, tl=36, letra='#ffffff'), Anim(setas([(760, 390, 540, 490, b_, AMB), (1160, 390, 1380, 490, c_, AMB)])),
                      FI('O ESTUDO', 440, 570, b_ + .1, ('Projeto Meridian: ele chefia',), co=AMB, w=640, tam=64, tl=40, giro=-2.), FI('O ESCRITÓRIO DE IA', 1480, 570, c_ + .1, ('assinou o acordo com a SpaceX', 'responde a ele desde 2025'), co=AMB, w=680, tam=58, tl=38, giro=2.),
                      FI('NENHUM REGISTRO PÚBLICO', 960, 790, d_, ('mostra participação dele na decisão',), co=PAP, w=860, tam=48, tl=36, giro=-1.))

# ================================================================ 13. O COMANDO QUE TAMBEM TRAVOU: a lei de defesa, o memorando e as criticas
@P(I(266))
def s_travou(q):
    a = q.t(265, 'comando') - .3
    return NOITE(), J(Anim(fita(lambda t: 21.934, [(21.934, '1º', GOV, .2), (29.7, '2º: MERIDIAN', AMB, .35)])), LT('OUTRO ANÚNCIO DE QUANTICO QUE TRAVOU', 960, 480, q.t(264, 'travou') - 1.2, tam=50, t1=a), IC('drone', 820, 700, a, 150), IC('robo', 1100, 700, a + .15, 150), LT('COMANDO DE GUERRA AUTÔNOMA', 960, 500, a + .05, tam=76, co=GOV))
@P(I(268))
def s_prazo(q):
    a = q.t(266, 'outubro') - .3; b_ = q.t(267, 'décimo') - .3
    return NOITE(), J(LT('O PRAZO DE HEGSETH PRO COMANDO FUNCIONAR', 960, 120, .2, tam=48, co=GOV), dia('OUTUBRO', 1, '2027', 520, 480, a, esc=1.4, giro=-3.), TI('12º', 1320, 400, b_, tam=250, co='#ffffff'), LT('GRANDE COMANDO MILITAR AMERICANO', 1320, 620, b_ + .2, tam=44))
@P(I(271))
def s_dinheiro(q):
    a = q.t(269, '54,6') - .3; b_ = q.t(270, '226') - .3
    return NOITE(), J(LT('O GRUPO DE GUERRA AUTÔNOMA NO ORÇAMENTO AMERICANO', 960, 130, q.t(269, 'orçamento') - .5, tam=46, co=GOV), Anim(barras([(a, 'PEDIDO DO GOVERNO PRA 2027', 54.6, AMB, 'US$ 54,6 BILHÕES'), (b_, 'UM ANO ANTES', .226, CIN, 'PERTO DE US$ 226 MILHÕES')], x0=330, y0=320, w=1260, hb=110, vao=120, maxv=54.6, tam=44, d=1.1)))
@P(I(272), 'fundo')
def s_lei(q):
    return BO('m_capitolio', q, .34, 9.), J(FO('LEI DE DEFESA DE 2027', 800, 450, .2, ('', 'O COMANDO DEPENDE DELA', '', ''), sub='CONGRESSO AMERICANO', w=760, tam=66, giro=-2.), CB('TRAVOU', 1380, 540, q.t(271, 'travou') - .15, tam=140))
@P(I(274))
def s_quatro(q):
    a = q.t(272, 'quatro') - .3; b_ = q.t(273, 'Senado') - .3; c_ = q.t(273, 'faltaram') - .3
    return NOITE(), J(LT('A LEI DE DEFESA, EM DEZEMBRO', 960, 110, .2, tam=50), *[CB('DERROTADA', 330 + i * 420, 290, a + i * .16, tam=56, giro=(-6, 4, -3, 5)[i]) for i in range(4)], Anim(barras([(b_, 'A ÚLTIMA VOTAÇÃO, NO SENADO: VOTOS A FAVOR', 56, GOV, '56'), (b_ + .2, 'PRECISAVA DE', 60, CIN, '60')], x0=420, y0=480, w=1000, hb=80, vao=76, maxv=60., tam=36)),
                      CB('FALTARAM 4 VOTOS', 960, 780, c_, tam=62, giro=-2.))
@P(I(276))
def s_ira(q):
    a = q.t(275, 'democratas') - .5; b_ = q.t(275, 'Irã') - .8
    return Mesa(), J(LT('O NÓ PRINCIPAL NEM ERA O COMANDO', 960, 130, .2, tam=54), FI('A MAIORIA DOS DEMOCRATAS', 640, 400, a, ('queria um limite',), co=CIN, w=860, tam=60, tl=46, giro=-1.5), FI('UM LIMITE PRA QUÊ?', 1240, 650, b_, ('pro dinheiro das operações contra o Irã',), co=AMB, w=900, tam=60, tl=42, giro=1.5))
@P(I(278))
def s_novo(q):
    a = q.t(276, '3') - .3; b_ = q.t(277, '65') - .3; c_ = q.t(277, 'risco') - .5
    return Mesa(), J(dia('JANEIRO', 3, '2027', 400, 400, a, esc=1.2, giro=-3.), LT('POSSE DO CONGRESSO NOVO', 400, 720, a + .2, tam=46), Num(ate(0, 65, b_, b_ + .8), 1260, 370, b_, tam=230, sub='ANOS SEGUIDOS COM A LEI APROVADA', subtam=.16), CB('SEQUÊNCIA EM RISCO', 1260, 690, c_, tam=72, sub='segundo a imprensa americana'))
@P(I(282))
def s_memo(q):
    a = q.t(279, 'memorando') - .4; b_ = q.t(280, 'Mandar') - .3; c_ = q.t(280, '7') - .3; d_ = q.t(281, 'imprensa') - .6
    return Mesa(), J(LT('O PENTÁGONO TINHA UM CALENDÁRIO PRÓPRIO', 960, 110, q.t(278, 'calendário') - .5, tam=50, co=GOV), FO('MEMORANDO INTERNO', 400, 470, a, ('', 'O PASSO SEGUINTE', '', ''), sub='PENTÁGONO', w=560, tam=56, giro=-2.), FI('MANDAR A TRUMP', 1060, 360, b_, ('o nome do primeiro comandante',), co=GOV, w=660, tam=64, tl=40, letra='#ffffff', giro=1.5),
                     LT('ATÉ', 1620, 190, c_ + .1, tam=52), dia('JANEIRO', 7, '2027', 1620, 450, c_, esc=.85, giro=3.), LT('QUEM MOSTROU O PAPEL: A IMPRENSA DE DEFESA AMERICANA', 960, 770, d_, tam=40, co=CIN))
@P(I(284), 'fundo')
def s_critica(q):
    return BO('m_capitolio', q, .34, 9.), J(LT('CRÍTICA AO PRÓPRIO COMANDO', 960, 150, .3, tam=54), LT('O DEPUTADO QUE PRESIDIA A COMISSÃO DE DEFESA', 960, 290, q.t(283, 'deputado') - .3, tam=40, co=CIN), CT('prematuro demais', 'MIKE ROGERS', 960, 600, q.t(283, 'prematuro') - .3, quando='em novembro de 2026', co=CIN, w=860, tam=92))
@P(I(286))
def s_analistas(q):
    a = q.t(284, 'atrasar') - .4; b_ = q.t(285, 'generais') - .3; c_ = q.t(285, '20') - .3
    return Mesa(), J(LT('ANALISTAS DIZEM', 960, 110, .2, tam=54, co=CIN), FI('PODE ATRASAR OS DRONES', 520, 380, a, ('em vez de acelerar',), co=CIN, w=720, tam=58, tl=44, giro=-2.), FI('CRIAR GENERAIS', 520, 650, b_, co=AMB, w=560, tam=66, giro=2.), Num(ate(0, 20, c_, c_ + .6), 1420, 500, c_, tam=250, co=VRM, fmt=lambda n: f'−{int(round(n))}%', sub='O CORTE DE GENERAIS DE HEGSETH', subtam=.16))
