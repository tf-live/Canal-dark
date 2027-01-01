# ================================================================ 14. O MUNDO: a analise chinesa, a ONU e a Cruz Vermelha
BRA_ = '#2f8f5b'; T_V = hexrgb(VRM); T_B = hexrgb(BRA_)      # verde: o que e do Brasil
URSS = ['RUS', 'UKR', 'BLR', 'KAZ', 'UZB', 'TKM', 'KGZ', 'TJK', 'GEO', 'ARM', 'AZE', 'EST', 'LVA', 'LTU', 'MDA']
@P(I(287), 'real')
def w_mundo(q):
    m_ = MUNDO(q, (70., 19., 200.), (100., 33., 112.), .16); a = q.t(286, 'China') - .3
    return m_, J(LT('E O RESTO DO MUNDO?', 960, 170, .2, tam=64, t1=a + 1.4), AcendePais(m_, 'CHN', a), Pin(m_, 'pequim', 'CHINA', -300, 130, a + .1, co=AMB, tam=64, sub='prestou atenção'))
@P(I(290))
def w_instituto(q):
    a = q.t(287, 'instituto') - .3; b_ = q.t(288, 'aprender') - .3; c_ = q.t(289, 'evitar') - .3; d_ = q.t(289, 'conflitos') - .3
    return Mesa(), J(Cal(9, None, t0=.1), FO('ANÁLISE DO PROJETO MERIDIAN', 470, 500, a, ('', '', ''), sub='UM INSTITUTO DE PEQUIM', w=660, tam=50, giro=-2.), LT('A RECOMENDAÇÃO À CHINA', 1320, 230, q.t(288, 'recomendação') - .3, tam=48, co=CIN),
                     FI('APRENDER COM O MODELO AMERICANO', 1320, 370, b_, co=AMB, w=940, tam=50, giro=1.5), LT('MAS EVITAR...', 1060, 500, c_, tam=52), CT('conflitos de interesse', 'PALAVRAS DO INSTITUTO', 1320, 680, d_, co=CIN, w=1000, tam=64))
@P(I(291), 'real')
def w_onu(q):
    f = FR('m_genebra2', q, (.5, .5, 1.02), (.5, .46, 1.12), .85, .9)
    return f, J(DT('AGO 2023', 'sede da ONU em Genebra'), LT('NA ONU, A CONVERSA É OUTRA', 960, 330, q.t(290, 'ONU') - .4, tam=60), FI('PÔR REGRA NA ARMA AUTÔNOMA', 960, 580, q.t(290, 'pôr') - .3, co=AMB, w=980, tam=62, giro=-1.5))
@P(p(291, 'prazo') - .3, 'real')
def w_guterres(q):
    f = FR('m_genebra', q, (.5, .5, 1.02), (.54, .5, 1.10), .88, .9)
    return f, J(DT('OUT 2014', 'sede da ONU em Genebra'), FI('O SECRETÁRIO-GERAL DA ONU', 1100, 600, q.t(291, 'secretário') - .3, ('tinha pedido um tratado',), co=AMB, w=900, tam=58, tl=44, giro=1.5))
@P(I(292))
def w_prazo(q):
    return NOITE(), J(LT('O PRAZO PRO TRATADO', 960, 280, .12, tam=56), TI('2026', 960, 530, q.t(291, '2026') - .25, tam=280, co=AMB))
@P(I(293), 'real')
def w_genebra(q):
    m_ = Mapa(EUR, (0, 8., 47.5, 44.), (q.dur, 6.5, 46.5, 18.), escuro=.16); a = q.t(292, '128') - .3; b_ = q.t(292, 'Não') - .2
    return m_, J(Cal(10, None, t0=.1), Pin(m_, 'genebra', 'GENEBRA', 230, -170, q.t(292, 'Genebra') - .3, co='#ffffff', tam=56, sub='Suíça'), Num(ate(0, 128, a, a + .8), 470, 420, a, tam=230, sub='PAÍSES REUNIDOS', subtam=.18), CB('NÃO SAIU TRATADO', 1300, 700, b_, tam=90))
@P(I(294))
def w_2028(q):
    a = q.t(293, '2028') - .3
    return NOITE(), J(LT('AS REGRAS FICARAM PRA DEPOIS', 960, 200, .3, tam=56), TI('2026', 520, 500, .1, tam=190, co=CIN), Anim(setas([(760, 500, 1100, 500, a - .45, AMB)])), TI('2028', 1400, 500, a, tam=250, co=AMB))
@P(P0('t07'))
def w_cruz(q):
    return Mesa(), CT('Regular essas armas ficou ainda mais urgente', 'COMITÊ INTERNACIONAL DA CRUZ VERMELHA', 960, 470, q.t(294, 'regular') - .3, co=CIN, w=1260, tam=60, aspas=False)
TOON('t07')

# ================================================================ 15. O BRASIL: a ONU, o ceu e o chao de Goias
@P(I(297), 'real')
def x_tres(q):
    m_ = MUNDO(q, (-58., -8., 150.), (-54., -14., 80.), .16)
    return m_, J(AcendePais(m_, 'BRA', .25, co=T_B), TI('O BRASIL EM 3 PONTOS', 960, 170, q.t(296, 'três') - .6, tam=110))
@P(I(299))
def x_onu(q):
    a = q.t(297, 'ONU') - .3; b_ = q.t(298, 'grupo') - .4
    return Mesa(), J(TI('1', 300, 190, .15, tam=170, co=AMB), LT('A PRÓPRIA ONU', 700, 190, a, tam=64), FI('O BRASIL', 480, 500, q.t(298, 'Brasil') - .3, co=BRA_, w=520, tam=84, letra='#ffffff', giro=-2.), Anim(setas([(770, 500, 920, 500, b_, AMB)])),
                     FI('REGRA OBRIGATÓRIA', 1380, 500, b_ + .1, ('o Brasil tá no grupo que quer isso', 'pra arma autônoma'), co=AMB, w=800, tam=70, tl=40, giro=1.5))
@P(I(300))
def x_seis(q):
    a = q.t(299, 'juntou') - .3; b_ = q.t(299, 'seis') - .3; c_ = q.t(299, 'acelerar') - .4
    ic = [IC('globo', 390 + i * 190, 400, (a if i == 0 else b_ + (i - 1) * .08), 150, co=('#ffffff' if i == 0 else TIN), fundo=(BRA_ if i == 0 else PAP)) for i in range(7)]
    return NOITE(), J(Cal(10, None, t0=.1), *ic, LT('BRASIL', 390, 540, a + .1, tam=44, co=BRA_), LT('+ 6 PAÍSES', 1060, 540, b_ + .3, tam=52), FI('PRA ACELERAR A NEGOCIAÇÃO', 960, 720, c_, co=AMB, w=900, tam=54, giro=-1.))
@P(I(301))
def x_humano(q):
    a = q.t(300, 'uso') - .3; b_ = q.t(300, 'controle') - .3
    return Mesa(), J(FI('O BRASIL DEFENDEU', 960, 160, .2, co=BRA_, w=760, tam=60, letra='#ffffff', giro=-1.), IC('drone', 600, 450, a, 210), Anim(setas([(1200, 450, 760, 450, b_, AMB)])), IC('pessoa', 1350, 450, b_, 210),
                     FI('SOB CONTROLE HUMANO', 960, 720, b_ + .1, ('o uso dessas armas',), co=AMB, w=820, tam=62, tl=42, giro=1.))
@P(I(302))
def x_eua(q):
    a = q.t(301, 'resistem') - .3
    return NOITE(), Anim(dois_lados([(.12, '!ACORDO OBRIGATÓRIO'), (.25, 'Brasil e outros países')], [(a, '!RESISTEM'), (a + .14, 'a um acordo obrigatório')], .08, y0=280, h=440, titulo_esq='O QUE O BRASIL PEDE', titulo_dir='ESTADOS UNIDOS', cores=(BRA_, GOV)))
@P(I(303), 'real')
def x_ceu(q):
    m_ = Mapa(BRA, (0, -54., -15.5, 82.), (q.dur, -54., -15.5, 74.), escuro=.36)
    sat = [IC('satelite', x, y, .25 + i * .12, 120) for i, (x, y) in enumerate(((560, 250), (860, 170), (1170, 220), (1440, 310)))]
    return m_, J(AcendePais(m_, 'BRA', .1, co=T_B, f=.30), *sat, TI('2', 330, 650, .15, tam=170, co=AMB), LT('O CÉU DO BRASIL', 760, 650, q.t(302, 'céu') - .3, tam=64))
@P(I(305))
def x_starlink(q):
    a = q.t(303, 'Starlink') - .3; c_ = q.t(303, '1') - .3; d_ = q.t(304, 'Anatel') - .3
    return NOITE(), J(IC('satelite', 420, 280, a, 190), FI('STARLINK', 420, 520, a + .1, ('a internet por satélite', 'da SpaceX'), co=AMB, w=560, tam=80, tl=42, giro=-2.), LT('PASSOU DE', 1280, 220, c_ - .35, tam=52),
                      Num(ate(0, 1000000, c_, c_ + 1.0), 1280, 400, c_, tam=170, fmt=lambda n: f'{int(round(n, -3)):,}'.replace(',', '.'), sub='ASSINANTES NO BRASIL', subtam=.27), LT('NÚMERO DA ANATEL · OUTUBRO DE 2026', 1280, 700, d_, tam=42, co=CIN))
@P(I(307))
def x_mercado(q):
    a = q.t(305, 'segundo') - .3; b_ = q.t(306, 'Estados') - .3
    return NOITE(), J(LT('OS MAIORES MERCADOS DA STARLINK NO MUNDO', 960, 130, .2, tam=48), FI('1º · ESTADOS UNIDOS', 960, 350, b_, co=GOV, w=980, tam=72, letra='#ffffff', giro=-1.), FI('2º · BRASIL', 960, 590, a, co=BRA_, w=980, tam=72, letra='#ffffff', giro=1.))
@P(I(309))
def x_ouseja(q):
    a = q.t(307, 'codiretor') - .3; b_ = q.t(308, 'comanda') - .3
    return Mesa(), J(FI('ELON MUSK', 420, 450, .2, co=PAP, w=520, tam=84, giro=-3.), FI('CODIRETOR', 1240, 300, a, ('do estudo de guerra do Pentágono',), co=GOV, w=760, tam=68, tl=38, letra='#ffffff', giro=1.5),
                     Anim(setas([(1240, 410, 1240, 500, b_, AMB)])), FI('COMANDA A EMPRESA', 1240, 610, b_ + .1, ('que conecta 1 milhão de endereços no Brasil',), co=AMB, w=860, tam=60, tl=38, giro=-1.))
@P(I(310))
def x_fato(q):
    return Mesa(), J(TI('É UM FATO', 960, 370, .12, tam=170, co='#ffffff'), LT('O PESO DELE, CADA UM AVALIA', 960, 610, q.t(309, 'peso') - .3, tam=58, co=CIN))
@P(I(311), 'real')
def x_chao(q):
    m_ = MAPA(GOI, q, (-49.2, -15.5, 13.), (-48.9, -15.1, 10.8), .10)
    return m_, J(TI('3', 300, 190, .15, tam=170, co=AMB), LT('DEBAIXO DO CHÃO DE GOIÁS', 880, 190, q.t(310, 'debaixo') - .3, tam=60), Pin(m_, 'goiania', 'GOIÂNIA', 170, -80, .4, co='#ffffff', tam=40, sub='capital'))
@P(I(313))
def x_hegseth(q):
    a = q.t(311, 'cadeias') - .3; b_ = q.t(312, 'lista') - .3; c_ = q.t(312, 'terras') - .3
    return Mesa(), J(LT('NO DISCURSO DE QUANTICO', 960, 110, .2, tam=48, co=GOV), FO('O PEDIDO DE HEGSETH', 520, 470, a, ('', 'CADEIAS DE SUPRIMENTO', 'EM SOLO AMERICANO', ''), sub='30/09/2026', w=700, tam=58, giro=-2.), LT('NA LISTA DELE', 1360, 250, b_, tam=48, co=CIN),
                     *[FI(n, 1360, 470 + i * 110, b_ + .15 + i * .08, co=PAP, w=600, tam=46, giro=(1, -1, 1)[i]) for i, n in enumerate(('METAIS ESPECIAIS', 'SEMICONDUTORES', 'PROPELENTES'))], FI('TERRAS RARAS', 1360, 360, c_, co=AMB, w=640, tam=64, giro=-1.5))
@P(I(314))
def x_ima(q):
    a = q.t(313, 'ímãs') - .3; ts = (q.t(313, 'motor') - .3, q.t(313, 'robô') - .3, q.t(313, 'equipamento') - .3)
    its = (('engrenagem', 'MOTOR'), ('robo', 'ROBÔ'), ('caca', 'EQUIPAMENTO MILITAR'))
    return Mesa(), J(FI('TERRAS RARAS', 420, 250, .15, ('são minerais',), co=AMB, w=560, tam=70, tl=44, giro=-2.), Anim(setas([(420, 360, 420, 470, a - .1, AMB)])), IC('ima', 330, 610, a, 190), LT('ÍMÃS', 560, 610, a + .1, tam=64),
                     *[x for i, (ic, n) in enumerate(its) for x in (IC(ic, 980 + i * 310, 390, ts[i], 210), LT(n, 980 + i * 310, 570, ts[i] + .1, tam=(54, 54, 36)[i]))])
@P(I(315), 'real')
def x_mina(q):
    m_ = MAPA(GOI, q, (-48.8, -14.4, 11.), (-48.3, -13.7, 5.), .10); a = q.t(314, 'Minaçu') - .3
    return m_, J(LT('A ÚNICA MINA DO BRASIL EM ESCALA COMERCIAL', 960, 150, q.t(314, 'mina') - .4, tam=48), Pin(m_, 'minacu', 'MINAÇU', 220, -130, a, co=AMB, tam=64, sub='Goiás'))
class _Troca:
    """troca seca de uma peca por outra no mesmo lugar: (hora, peca), ... - vale a ultima cuja hora ja chegou"""
    def __init__(s, *it): s.it = it
    def __call__(s, im, t):
        o = None
        for t0, f in s.it:
            if t >= t0: o = f
        return o(im, t) if o else im
@P(I(316))
def x_controle(q):
    # 01/01/2027: a foto aerea da cidade saiu. A ficha dela no Commons da 14/05/2024, mas o nome do arquivo traz a hora de 12/01/2023:
    # 2024 e a data do envio, nao a da foto. Sem data certa (e com a origem em duvida), o plano fica no desenho: a folhinha e a ficha.
    a = q.t(315, 'passou') - .3; b = q.t(315, 'empresa') - .05    # a segunda linha da ficha so entra junto com a voz (a tela nao conta antes da fala)
    f0 = FI('A MINA MUDOU DE DONO', 1270, 440, a, ('passou pro controle', ''), co=AMB, w=820, tam=64, tl=44, giro=1.5)
    f1 = FI('A MINA MUDOU DE DONO', 1270, 440, a, ('passou pro controle', 'de uma empresa americana'), co=AMB, w=820, tam=64, tl=44, giro=1.5)
    return Mesa(), J(dia('SETEMBRO', 3, '2026', 480, 440, .15, esc=1.25, giro=-3.), _Troca((a, f0), (b, f1)))
@P(I(317))
def x_negocio(q):
    a = q.t(316, '2,8') - .3
    return NOITE(), J(LT('O NEGÓCIO', 960, 200, .15, tam=60), Num(ate(0, 2.8, a, a + .8), 960, 470, a, tam=250, fmt=lambda n: 'US$ ' + f'{n:.1f}'.replace('.', ',') + ' BI', sub='CERCA DE 2,8 BILHÕES DE DÓLARES', subtam=.16))
@P(I(319))
def x_dfc(q):
    a = q.t(317, 'agência') - .3; c_ = q.t(318, '565') - .3
    return Mesa(), J(LT('ANTES DISSO', 960, 120, .2, tam=52), FI('UMA AGÊNCIA DO GOVERNO AMERICANO', 640, 360, a, ('financiou a ampliação da mina',), co=GOV, w=920, tam=48, tl=42, letra='#ffffff', giro=-1.5),
                     Num(ate(0, 565, c_, c_ + .8), 1300, 620, c_, tam=190, fmt=lambda n: f'US$ {int(round(n))} MI', sub='565 MILHÕES DE DÓLARES', subtam=.18))
@P(I(321))
def x_comprador(q):
    a = q.t(319, 'comprador') - .3; b_ = q.t(319, '15') - .3; c_ = q.t(320, 'empresa') - .3
    return Mesa(), J(FI('A PRODUÇÃO DA 1ª FASE', 500, 280, .2, ('da mina',), co=AMB, w=740, tam=54, tl=42, giro=-2.), Anim(setas([(900, 280, 1050, 280, a, AMB)])), FI('JÁ TEM COMPRADOR', 1420, 280, a + .1, co=PAP, w=640, tam=60, giro=2.),
                     Num(ate(0, 15, b_, b_ + .6), 500, 600, b_, tam=220, sub='ANOS DE CONTRATO', subtam=.18), FI('UMA EMPRESA CRIADA SÓ PRA ISSO', 1400, 620, c_, co=PAP, w=840, tam=48, giro=-1.5))
@P(I(322))
def x_750(q):
    a = q.t(321, 'Pentágono') - .3; b_ = q.t(321, '750') - .3
    return NOITE(), J(FI('A EMPRESA COMPRADORA', 500, 320, .15, co=PAP, w=700, tam=54, giro=-2.), Anim(setas([(1180, 320, 880, 320, a + .3, GOV)])), FI('O PENTÁGONO', 1460, 320, a, ('prometeu investir nela',), co=GOV, w=560, tam=66, tl=42, letra='#ffffff', giro=2.),
                      Num(ate(0, 750, b_, b_ + .8), 960, 630, b_, tam=200, fmt=lambda n: f'US$ {int(round(n))} MI', sub='750 MILHÕES DE DÓLARES', subtam=.18))
@P(I(323), 'real')
def x_reserva(q):
    m_ = MUNDO(q, (15., 9., 228.), (18., 9., 218.), .2); a = q.t(322, 'segunda') - .3; b_ = q.t(322, 'China') - .3
    return m_, J(LT('RESERVAS CONHECIDAS DE TERRAS RARAS', 960, 130, .2, tam=50), AcendePais(m_, 'BRA', a, co=T_B), Pin(m_, 'brasilia', 'BRASIL', 300, 10, a + .1, co=BRA_, tam=56, sub='2ª maior reserva'), AcendePais(m_, 'CHN', b_), Pin(m_, 'pequim', 'CHINA', -260, 230, b_ + .1, co=AMB, tam=56, sub='a maior'))
@P(I(324), 'real')
def x_lei(q):
    f = FR('m_congresso_br2', q, (.5, .5, 1.02), (.52, .48, 1.12), .85, .9)
    return f, J(DT('MAI 2015', 'Congresso Nacional, em Brasília'), FI('LEI PROS MINERAIS CRÍTICOS', 700, 660, q.t(323, 'lei') - .4, ('aprovada pelo Congresso brasileiro',), co=BRA_, w=900, tam=58, tl=42, letra='#ffffff', giro=-1.5))
@P(I(325), 'real')
def x_encosta(q):
    m_ = MUNDO(q, (-62., 6., 152.), (-60., 6., 144.), .2); a = q.t(324, 'encosta') - 1.0
    return m_, J(Pin(m_, 'quantico', 'QUANTICO', 230, 50, .25, co=GOV, tam=50, sub='Estados Unidos'), Rota(m_, CID['quantico'], CID['minacu'], a, 1.1, co=AMB, curva=.14), Pin(m_, 'minacu', 'MINAÇU', 250, -70, a + .95, co=BRA_, tam=58, sub='Goiás, Brasil'))

# ================================================================ 16. O FINAL: 1953, o Projeto Solarium, e 1961, o aviso
@P(I(326))
def y_promessa(q):
    return Mesa('noite'), J(LT('A PROMESSA DO COMEÇO', 960, 120, .2, tam=60), Pop(icone('pessoa', 230, TIN, PAP), 560, 430, .1, 99., 0., 1., 2.), TI('?', 560, 410, .2, tam=150, co=VRM), LT('UM PRESIDENTE AMERICANO', 560, 640, .3, tam=44, co=CIN),
                            FO('ESTUDO SECRETO', 1300, 450, .3, ('', '', '', ''), sub='O MAIS FAMOSO DESSE TIPO', w=600, tam=66), CB('SEGREDO MÁXIMO', 1300, 640, .6, tam=56))
@P(p(326, 'presidente') - .3)
def y_1953(q):
    return NOITE(), J(LT('VOLTA NO TEMPO', 960, 190, .1, tam=52, co=CIN), TI('1953', 960, 500, q.t(326, '1953') - .3, tam=380, co=AMB))
@P(I(327))
def y_ike(q):
    a = q.t(326, 'Dwight') - .3; g_ = q.t(326, 'general') - .3
    return Mesa('noite'), J(Pop(icone('pessoa', 230, TIN, PAP), 480, 430, -1., 99., 0., 1., 2.), TI('?', 480, 410, -1., tam=150, co=VRM, t1=a), LT('UM GENERAL', 480, 650, g_, tam=56), FI('DWIGHT EISENHOWER', 1260, 400, a, ('presidente dos Estados Unidos',), co=AMB, w=900, tam=80, tl=44, giro=1.5))
@P(I(328), 'real')
def y_diad(q):
    m_ = Mapa(EUR, (0, 2., 50.2, 30.), (q.dur, -.4, 49.6, 13.), escuro=.16)
    return m_, J(LT('O COMANDANTE DO DIA D', 960, 150, q.t(327, 'comandante') - .3, tam=60), Pin(m_, (-.6, 49.35), 'NORMANDIA', 240, 150, q.t(327, 'Dia') - .3, co=AMB, tam=60, sub='6 de junho de 1944'))
@P(I(329), 'real')
def y_urss(q):
    m_ = MUNDO(q, (-10., 19., 200.), (5., 23., 186.), .22); a = q.t(328, 'União') - .4
    return m_, J(Pin(m_, 'washington', 'ESTADOS UNIDOS', 260, 130, .25, co=GOV, tam=50), AcendePais(m_, URSS, a, co=T_V, f=.40), Pin(m_, 'moscou', 'UNIÃO SOVIÉTICA', 60, 190, a + .1, co=VRM, tam=58), LT('COMO ENFRENTAR?', 860, 760, q.t(328, 'como') - .3, tam=60))
@P(I(330))
def y_segredo(q):
    a = q.t(329, 'estudo') - .3; b_ = q.t(329, 'segredo') - .2
    return Mesa('noite'), J(FO('ESTUDO', 760, 430, a, ('', '', '', ''), sub='1953', w=640, tam=90, giro=-2.), IC('cadeado', 1330, 380, b_, 170), CB('SEGREDO MÁXIMO', 1060, 650, b_ + .1, tam=84))
@P(I(331), 'real')
def y_porao(q):
    f = AN('m_warcollege', q, (.5, .56, 1.24), (.5, .58, 1.36)); a = q.t(330, 'três') - .3; b_ = q.t(330, 'porão') - .3
    return f, J(DT('SEM DATA', 'foto de arquivo da escola militar onde o estudo foi feito, em Washington'), *[FI(f'EQUIPE {l}', 520 + i * 440, 330, a + i * .12, co=AMB, w=380, tam=64, giro=(-2, 1, 2)[i]) for i, l in enumerate('ABC')], LT('NUM PORÃO', 960, 760, b_, tam=64))
@P(I(332))
def y_gente(q):
    a = q.t(331, 'governo') - .3; b_ = q.t(331, 'fora') - .3
    return NOITE(), J(Anim(grade(21, lambda t: 0., t0=.15, x=1030, y=330, cols=7, passo=150, tam=72, base='#a59b86')), *[TI(l, 420, 180 + i * 150, .2 + i * .08, tam=86, co=AMB) for i, l in enumerate('ABC')],
                      FI('GENTE DO GOVERNO', 560, 720, a, co=GOV, w=640, tam=56, letra='#ffffff', giro=-1.5), FI('GENTE DE FORA', 1360, 720, b_, ('das universidades',), co=AMB, w=600, tam=56, tl=42, giro=1.5))
@P(I(333))
def y_caminho(q):
    a = q.t(332, 'caminho') - .4; b_ = q.t(332, 'seis') - .3
    return NOITE(), J(*[TI(l, 400, 300 + i * 170, .15 + i * .1, tam=110, co=AMB) for i, l in enumerate('ABC')], Anim(setas([(500, 300, 900, 210, a, AMB), (500, 470, 900, 470, a + .12, AMB), (500, 640, 900, 730, a + .24, AMB)])),
                      LT('CADA EQUIPE, UM CAMINHO', 700, 110, a, tam=48), Num(ate(0, 6, b_, b_ + .5), 1400, 420, b_, tam=280, sub='SEMANAS DE TRABALHO', subtam=.15))
@P(I(334))
def y_nome(q):
    a = q.t(333, 'Solarium') - .05   # o nome paga a promessa do comeco: so aparece quando a voz diz (e o cartao de 12 palavras, que ficava 1,4 s, saiu)
    return Mesa('noite'), J(LT('O NOME DO ESTUDO', 960, 250, .15, tam=56, co=CIN), TI('PROJETO SOLARIUM', 960, 480, a, tam=170, co='#ffffff'))
@P(I(335))
def y_diretriz(q):
    a = q.t(334, 'diretriz') - .3; b_ = q.t(334, 'guiou') - .3
    return Mesa('noite'), J(FO('DIRETRIZ NSC 162/2', 600, 450, a, ('', '', '', ''), sub='CONSELHO DE SEGURANÇA NACIONAL · 1953', w=720, tam=62, giro=-2.), FI('GUIOU O PAÍS', 1400, 450, b_, ('durante a Guerra Fria',), co=AMB, w=600, tam=68, tl=44, giro=2.))
@P(I(337))
def y_nao2026(q):
    ts = (q.t(335, 'gente') - .3, q.t(335, 'segredo') - .3, q.t(335, 'guerra') - .3); a = q.t(336, 'não') - .2
    return NOITE(), J(*[FI(n, 400 + i * 560, 300, ts[i], co=PAP, w=500, tam=52, giro=(-2, 1, 2)[i]) for i, n in enumerate(('GENTE DE FORA', 'EM SEGREDO', 'A GUERRA DO FUTURO'))], TI('NÃO COMEÇOU EM 2026', 960, 620, a, tam=130, co=AMB))
@P(I(338))
def y_parte2(q):
    return NOITE(), J(TI('SÓ QUE...', 960, 330, .15, tam=110, co=CIN), TI('A SEGUNDA PARTE', 960, 560, q.t(337, 'segunda') - .3, tam=150, co='#ffffff'))
@P(I(339))
def y_1961(q):
    a = q.t(338, 'despede') - .3
    return NOITE(), J(dia('JANEIRO', 17, '1961', 500, 440, .2, esc=1.15, giro=-3.), IC('antena', 1340, 270, q.t(338, 'televisão') - .3, 170), FI('EISENHOWER SE DESPEDE', 1340, 540, a, ('da presidência, pela televisão',), co=AMB, w=820, tam=62, tl=44, giro=2.))
@P(I(342), 'real')
def y_aviso(q):
    a = q.t(339, 'aviso') - .3; b_ = q.t(340, 'indústria') - .3; c_ = q.t(341, 'guardar') - .5
    return PR('m_ike61_folha', q, x=430, y=510, w=520, h=640, giro=-2.), J(DT('17 JAN 1961', 'página do texto do discurso de despedida'), LT('O AVISO', 1340, 230, a, tam=72), FI('UMA INDÚSTRIA DE ARMAS', 1340, 430, b_, ('permanente, e enorme',), co=AMB, w=820, tam=60, tl=46, giro=1.5),
                                                                          FI('O GOVERNO PRECISAVA SE GUARDAR', 1340, 690, c_, ('da influência indevida dela',), co=VRM, w=880, tam=48, tl=44, letra='#ffffff', giro=-1.5))
@P(I(343), 'real')
def y_cim(q):
    a = q.t(342, 'complexo') - .05   # o rascunho (que mostra a expressao em ingles) e o cartao so entram com a voz, depois da pausa
    return PR('m_ike61_mic', q, x=960, y=355, w=900, h=430, giro=-1., t0=a), J(LT('ELE DEU NOME A ISSO', 960, 400, .15, tam=64, t1=a), DT('ARQUIVO', 'rascunho do discurso, com a expressão em inglês', a + .15), CT('complexo industrial-militar', 'DWIGHT EISENHOWER', 960, 715, a, quando='17 de janeiro de 1961', co=CIN, w=1260, tam=68))
@P(I(345), 'real')
def y_trecho(q):
    a = q.t(343, 'menos') - .3; c_ = q.t(344, 'política') - .5
    return PR('m_ike61_folha', q, x=400, y=510, w=520, h=640, giro=3.), J(DT('17 JAN 1961', 'página do texto do discurso de despedida'), LT('NO MESMO DISCURSO', 1300, 200, .2, tam=52), LT('O TRECHO MENOS LEMBRADO', 1300, 300, a, tam=56),
                                                                         LT('O OUTRO RISCO', 1300, 420, q.t(344, 'outro') - .3, tam=48, co=CIN), CT('A política pública virar refém de uma elite científica e tecnológica', 'O AVISO DE EISENHOWER', 1300, 640, c_, co=CIN, w=1000, tam=50, aspas=False))
@P(I(347))
def y_mesmo(q):
    a = q.t(346, 'Ouviu') - .3; b_ = q.t(346, 'avisou') - .3
    return NOITE(), J(LT('O MESMO HOMEM FEZ AS DUAS COISAS', 960, 130, .2, tam=56), TI('1953', 520, 380, a, tam=190, co=AMB), FI('OUVIU OS ESPECIALISTAS', 520, 620, a + .15, co=PAP, w=720, tam=56, giro=-2.), TI('1961', 1400, 380, b_, tam=190, co=VRM),
                      FI('AVISOU DO PODER DELES', 1400, 620, b_ + .15, co=PAP, w=720, tam=56, giro=2.))
@P(I(348))
def y_65(q):
    a = q.t(347, 'Sessenta') - .15; b_ = q.t(347, 'pergunta') - .3
    return NOITE(), J(Num(ate(0, 65, a, a + .9), 960, 270, a, tam=170, sub='ANOS DEPOIS DO AVISO', subtam=.22), TI('1961', 330, 540, .1, tam=130, co=CIN), Anim(setas([(490, 540, 1430, 540, a, AMB)])), TI('2026', 1590, 540, a + .9, tam=130, co='#ffffff'),
                      LT('A PERGUNTA CONTINUA DE PÉ', 960, 740, b_, tam=64))
@P(I(350))
def y_pergunta(q):
    return Mesa('noite'), faixa_txt(('COMO OUVIR QUEM MAIS ENTENDE', 'SEM DEIXAR A RESPOSTA NAS MÃOS', 'DE QUEM PODE LUCRAR COM ELA?'), y=320, tam=80, vao=1.9, co=('#ffffff', '#ffffff', AMB), quando=(q.t(348, 'Como') - .2, q.t(349, 'sem') - .2, q.t(349, 'quem') - .3))
@P(I(352))
def y_respostas(q):
    a = q.t(350, 'MITRE') - .3; b_ = q.t(350, 'relatório') - .3; c_ = q.t(351, 'reunião') - .3; d_ = q.t(351, '19') - .3; e_ = q.t(351, 'não') - .2
    return NOITE(), Anim(dois_lados([(a, '!A MITRE ASSINA A ANÁLISE'), (b_, '!O RELATÓRIO VAI SER PÚBLICO')], [(c_, '!REUNIÃO FECHADA'), (d_, '!19 EM 21'), (e_, 'não é equilíbrio')], .1, y0=250, h=520, titulo_esq='O PENTÁGONO RESPONDE', titulo_dir='OS CRÍTICOS RESPONDEM', cores=(GOV, CRI), tam=48))
@P(I(354))
def y_desempata(q):
    a = q.t(352, 'não') - .2; ts = (q.t(353, 'juíza') - .3, q.t(353, 'Congresso') - .3, q.t(353, 'relatório') - .3)
    its = (('martelo', 'UMA JUÍZA'), ('predio', 'UM CONGRESSO NOVO'), ('documento', 'UM RELATÓRIO DE ATÉ 30 PÁGINAS'))
    return Mesa('noite'), J(LT('QUEM DESEMPATA?', 960, 130, .15, tam=64), FI('NÃO É ESTE CANAL', 960, 280, a, co=PAP, w=620, tam=60, giro=-2.), *[x for i, (ic, n) in enumerate(its) for x in (IC(ic, 400 + i * 550, 500, ts[i], 190), LT(n, 400 + i * 550, 680, ts[i] + .1, tam=(48, 48, 36)[i]))])

# ================================================================ 17. O FECHO: as datas, a validade, a pergunta e o convite
@P(I(358))
def z_datas(q):
    a = q.t(355, '3') - .3; b_ = q.t(356, '28') - .3; c_ = q.t(357, 'qualquer') - .4
    return Mesa(), J(LT('ANOTA AS DATAS', 960, 110, .15, tam=64), dia('JANEIRO', 3, '2027', 400, 400, a, esc=1.05, giro=-3.), LT('POSSE DO CONGRESSO', 400, 700, q.t(355, 'posse') - .3, tam=50, sub='que vai decidir o comando dos robôs', ts=.62), dia('JANEIRO', 28, '2027', 960, 400, b_, esc=1.05, giro=2.),
                     LT('PRAZO DO RELATÓRIO', 960, 700, q.t(356, 'prazo') - .3, tam=50), IC('martelo', 1520, 400, c_, 230), LT('A DECISÃO DA JUÍZA', 1520, 700, q.t(357, 'decisão') - .3, tam=50, sub='a qualquer momento', ts=.62))
@P(P0('t09'))
def z_fechado(q):
    a = q.t(358, '31') - .3; b_ = q.t(358, 'Se') - .3
    return NOITE(), J(LT('ESTE VÍDEO FOI FECHADO EM', 960, 120, .15, tam=56), dia('DEZEMBRO', 31, '2026', 960, 470, a, esc=1.0), LT('SE A HISTÓRIA MUDAR, A GENTE VOLTA', 960, 800, b_, tam=56, co=CIN))
TOON('t09')
TOON('t10')
@P(TOTAL, 'fundo')
def z_fim(q):
    return Fim(Borra(FotoK(M('m_pentagono2'), (0, .5, .5, 1.05), (q.dur, .5, .5, 1.25)), 7., .42)), J(TI('QUEM FABRICA A ARMA', 700, 56, .15, 46, '#ffffff'), TI('DEVE AJUDAR A ESCOLHER A ARMA?', 700, 122, .3, 58, AMB),
        FI('INSCREVA-SE', 560, 700, q.t(362, 'inscreve') - .2, co=VRM, w=520, tam=84, letra='#ffffff'), LT('O QUE TEM POR TRÁS DA NOTÍCIA', 560, 830, q.t(362, 'trás') - .35, tam=42), Preto(q.dur - .7, q.dur - .05))
