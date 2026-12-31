"""Parte 'mesa' do filme EUA x Cuba: o dinheiro (falas 87 a 119). Lido por f_n.py, depois de f_meio.py.
A pergunta abre com a balanca que nao pende e fecha com ela. No meio, cada alegacao entra com o dono na tela (cinza = jornal, ONG e analista;
azul = Washington; verde = Havana; ambar = neutro) e cada peso tem o contrapeso do mesmo tamanho: a reportagem "nao prova", o acordo e
"preliminar", a mina fica a 800 km, "nao ha evidencia publica". O canal nao da veredito."""
from gn_mesa import *
PULA(I(87))

# ================================================================ 8a. a pergunta e o que e justo dizer
@P(I(88), 'fundo')
def h_pergunta(q):
    tl, tr = q.t(87, 'libertar') - .3, q.t(87, 'dinheiro') - .3; ca, cb = tl + .22, tr + .22   # ca, cb: a placa encosta no prato
    ang = lambda t: .5 * math.sin(t * 1.5) - (6. * (1 - math.exp(-3. * (t - ca)) * math.cos(6. * (t - ca))) if t >= ca else 0.) + (6. * (1 - math.exp(-2.2 * (t - cb)) * math.cos(5. * (t - cb))) if t >= cb else 0.)
    return BO('c_baia', q, .34, 10.), J(LT('A PERGUNTA QUE NÃO QUER CALAR', 960, 84, .05, tam=58), Anim(ms_balanca(ang, .12, cx=960, cy=228, e=.95, pousa=(tl, tr))),
                                        LT('“POSSO LIBERTAR OU TOMAR”', 960, 812, q.t(87, 'calar') + .3, sub='Donald Trump, em março de 2026', tam=46, co=EUA))
@P(I(89), 'fundo')
def h_justo(q):
    return BO('c_rua_hoje', q, .40, 9.), J(LT('PRIMEIRO, O QUE É JUSTO DIZER', 960, 330, .12, tam=62), TI('O PROBLEMA DA LIBERDADE EXISTE', 960, 540, q.t(88, 'problema') - .3, 124, '#ffffff'))
@P(I(90), 'real')
def h_partido(q):
    a, b_, c_ = q.t(89, 'desde') - .2, q.t(89, 'num') - .1, q.t(89, 'sistema') - .3
    f = FR('c_praca', q, (.5, .47, 1.03), (.5, .45, 1.12), .78) if ms_tem('c_praca') else FR('c_capitolio_hav', q, (.62, .36, 1.25), (.64, .34, 1.4), .8)
    return f, J(LT('HAVANA', 170, 96, .1, tam=54, co=CIN), LT('O MESMO GRUPO GOVERNA CUBA', 960, 220, .15, tam=66, co=CUB), LT('SISTEMA DE PARTIDO ÚNICO', 960, 440, c_, tam=84, co=CUB), Anim(ms_linha(a, b_, .1, y=742)))
@P(I(91))
def h_presos(q):
    a, b_ = q.t(90, '1.353') - .3, q.t(90, 'presos') - .05; n = ate(0, 1353, a, b_)
    return Mesa('cinza', (.3, .4), .95), J(LT('ONG PRISONERS DEFENDERS', 480, 150, .12, tam=58, co=CIN), Anim(ms_grade(n, a)), Num(n, 480, 400, a, tam=250, sub='PRESOS POLÍTICOS', subtam=.2),
                                           LT('NA ILHA, EM OUTUBRO', 480, 690, q.t(90, 'na') - .3, tam=52, co=CIN), LT('É RECORDE', 480, 810, q.t(90, 'recorde') - .3, tam=60, co=VRM))

# ================================================================ 8b. o que estava na mesa, segundo o jornal
@P(I(92))
def h_mesa0(q):
    return Mesa(), J(FI('WASHINGTON', 430, 300, .08, co=EUA, w=560, tam=84, letra='#ffffff', giro=-2., de=(-160, 0)), FI('HAVANA', 1490, 300, .2, co=CUB, w=560, tam=84, letra='#ffffff', giro=2., de=(160, 0)),
                     TI('O QUE ESTAVA\nNA MESA DE NEGOCIAÇÃO', 960, 620, q.t(91, 'que') - .25, 118, '#ffffff'))
@P(I(93))
def h_jornal(q):
    a, b_, c_ = q.t(92, 'USA') - .3, q.t(92, 'Um') - .25, q.t(92, 'mais') - .25
    return Mesa(), J(Pousa(jornal_sp(), 560, 460, .08, giro=-2.5, de=(0, -90)), LT('LEMBRA DO JORNAL AMERICANO?', 560, 826, .3, tam=50, co=CIN), LT('USA TODAY', 1380, 250, a, tam=116, co=CIN, sub='jornal americano'),
                     FI('UM ANO DE APURAÇÃO', 1380, 500, b_, co=AMB, w=700, tam=64, giro=-1.2), FI('MAIS DE 30 FONTES', 1380, 680, c_, co=AMB, w=700, tam=64, giro=1.))
@P(p(93, 'Porto') - .45, 'real')
def h_queria(q):
    return FR('c_porto_hoje', q, (.60, .54, 1.06), (.70, .53, 1.26), .74), J(LT('PORTO DE HAVANA', 270, 96, .05, tam=48), LT('SEGUNDO O USA TODAY', 960, 190, .1, tam=48, co=CIN, claro=True),
                                                                            LT('WASHINGTON QUERIA', 960, 662, q.t(93, 'Washington') - .3, tam=70, co=EUA), TI('QUE CUBA PRIVATIZASSE ESTATAIS', 960, 792, q.t(93, 'Cuba') - .3, 96, '#ffffff'))
@P(I(94), 'real')
def h_setores(q):
    its = (('PORTO', 'c_porto_hoje', (.42, .12, .98, .78), 'ancora'), ('ENERGIA', 'c_karpower', (.0, .0, .60, .85), 'raio'),   # na ficha: ENERGIA E PETROLEO (o gancho prometeu petroleo; no jornal, a petroleira estatal entra em energia)
           ('MINERAÇÃO', 'c_moa_mina', (.0, .12, .75, .82), 'picareta'), ('TURISMO', 'c_hotel', (.10, .15, .72, .80), 'palmeira')); ov = []
    for i, (n, arq, rec, ic) in enumerate(its):
        ti = max(.1, q.t(93, n.lower()[:5]) - .2); x = 285 + i * 450
        ov += [SO(arq, x, 490, ti, w=396, h=282, giro=(-3, 2, -2, 3)[i], recorte=rec) if ms_tem(arq) else IC(ic, x, 490, ti, 210), FI('ENERGIA E PETRÓLEO' if n == 'ENERGIA' else n, x, 740, ti + .12, co=AMB, w=410 if n == 'ENERGIA' else 380, tam=46 if n == 'ENERGIA' else 64, giro=(-2, 1.5, -1.5, 2)[i])]
    return Mesa(), J(LT('WASHINGTON QUERIA QUE CUBA PRIVATIZASSE ESTATAIS', 960, 120, .06, tam=52, co=EUA), LT('SEGUNDO O USA TODAY', 960, 238, .08, tam=44, co=CIN, claro=True), *ov)
@P(I(95), 'fundo')
def h_imoveis(q):
    a, b_ = q.t(94, 'imoveis') - .25, q.t(94, 'valem') - .3
    return BO('c_havana50', q, .42, 8.), J(LT('SEGUNDO O USA TODAY', 960, 110, .08, tam=44, co=CIN, claro=True), IC('predio', 960, 300, a + .1, 170), FI('OS IMÓVEIS TOMADOS DEPOIS DE 1959', 960, 500, a, co=AMB, w=1240, tam=74, giro=-1.),
                                           TI('VALEM BILHÕES', 960, 720, b_, 150, AMB))
@P(I(96))
def h_leilao(q):
    a, b_, c_ = q.t(95, 'guardariam') - .35, q.t(95, 'depois') - .3, q.t(95, 'leiloariam') - .3
    return Mesa(luz=(.5, .4)), J(LT('UMA DAS FONTES DO JORNAL FOI ALÉM', 960, 120, .12, tam=58, co=CIN), CB('1 FONTE', 960, 300, q.t(95, 'alem') - .05, 110, -5),
                                 IC('cadeado', 470, 480, a + .1, 160), FI('OS ESTADOS UNIDOS GUARDARIAM', 470, 690, a, ['esses bens'], co=EUA, w=720, tam=58, tl=44, letra='#ffffff', giro=-1.5, de=(-120, 0)), Anim(ms_seta(b_, 870, 690, 1050, 690, w=15)),
                                 IC('martelo', 1450, 480, c_ + .1, 160), FI('E DEPOIS LEILOARIAM', 1450, 690, c_, ['pra empresas privadas'], co=EUA, w=720, tam=58, tl=44, letra='#ffffff', giro=1.5, de=(120, 0)))
@P(I(97), 'fundo')
def h_extorsao(q):
    a = q.t(96, 'mais') - .5
    k = ('UM FUNCIONÁRIO CUBANO', 'ao USA Today', CUB, 1320, 84, True)   # o cartao chega com o nome de quem disse; a frase entra na hora em que e dita
    return BO('c_baia_barcos', q, .40, 8.), J(Pousa(cita_sp(('', ''), *k), 960, 480, .1, a + .3, giro=-.6, de=(0, 60), d=.4, vivo=.8), Pousa(cita_sp(('É mais que extorsão,', 'é submissão.'), *k), 960, 480, a, giro=-.6, de=(0, 0), d=.25, vivo=.8))
@P(I(98))
def h_naoprova(q):
    a, b_, c_, d_ = q.t(97, 'nao') - .1, q.t(97, 'atencao') - .25, q.t(97, 'reportagem') - .3, q.t(97, 'que') - .3
    return Mesa(luz=(.5, .42)), J(LT('A CASA BRANCA', 960, 330, .1, tam=92, co=EUA, t1=b_), CB('NÃO COMENTOU', 960, 540, a, 120, -4, t1=b_),
                                  LT('ATENÇÃO', 960, 170, b_, tam=66), TI('A REPORTAGEM NÃO PROVA', 960, 420, c_, 132, '#ffffff'), TI('QUE FOI ISSO QUE LEVOU ÀS BOMBAS', 960, 610, d_, 92, AMB))

# ================================================================ 8c. segundo ponto: a conta antiga
@P(I(99))
def h_5913(q):
    a, b_, c_ = q.t(98, 'conta') - .3, q.t(98, 'Lembra') - .2, q.t(98, '5.913') - .3
    return Mesa(luz=(.5, .4)), J(LT('SEGUNDO PONTO', 960, 170, .12, tam=60, t1=b_), TI('A CONTA ANTIGA', 960, 480, a, 190, '#ffffff', t1=b_ + .05),
                                 LT('LISTA OFICIAL DO GOVERNO AMERICANO', 960, 130, b_ + .1, tam=58, co=EUA), Num(ate(0, 5913, c_, c_ + .7), 960, 470, c_, tam=320, sub='PEDIDOS DE INDENIZAÇÃO', subtam=.17))
@P(I(100), 'fundo')
def h_lei(q):
    a, b_, c_ = q.t(99, '1996') - .3, q.t(99, 'amarra') - .3, q.t(99, 'embargo') - .3
    return BO('c_capitolio', q, .34, 9., c=(.5, .40)), J(Ano(1996, a), LT('UMA LEI AMERICANA', 960, 110, .12, tam=58, co=EUA), FI('O EMBARGO', 480, 480, .3, ['total, desde 1962'], co=EUA, w=560, tam=92, tl=34, letra='#ffffff', giro=-1.5),
                                                         FI('O ACERTO', 1440, 480, .45, ['dos 5.913 pedidos de indenização'], co=AMB, w=600, tam=92, tl=34, giro=1.5), Anim(elo(b_, 780, 1130, 480)), IC('cadeado', 955, 330, b_ + .35, 130),
                                                         LT('O EMBARGO SÓ CAI DEPOIS DESSE ACERTO', 960, 790, c_, tam=64, co=EUA))
@P(I(101), 'real')
def h_abril(q):
    m_ = MAPA(CUBM, q, (-80.9, 22.5, 8.6), (-81.4, 22.75, 6.4), .12); a, b_ = q.t(100, 'em') - .25, q.t(100, 'indenizacao') - .2
    return m_, J(Cal(3, t0=.08), Pin(m_, 'havana', 'HAVANA', -170, 150, .35, co=CUB, tam=60, sub='reunião de abril'), Anim(ms_lista(max(.5, a), max(a + .5, b_), x=1400, y=540)))

# ================================================================ 8d. terceiro ponto: o que tem debaixo da terra
@P(P0('t08'), 'real')
def h_terra(q):
    f = FK('c_moa_iss', q, (.5, .60, 1.02), (.5, .68, 1.12), .92) if ms_tem('c_moa_iss') else MAPA(CUBM, q, (-79.5, 21.6, 12.6), (-77.6, 21.2, 9.), .10)
    return f, J(LT('TERCEIRO PONTO', 960, 150, .12, tam=60), TI('O QUE TEM DEBAIXO DA TERRA', 960, 760, q.t(101, 'que') - .3, 116, '#ffffff'))
TOON('t08')
@P(I(103))
def h_usos(q):
    its = (('BATERIA', 'bateria', 'bateria'), ('AVIÃO', 'aviao', 'aviao'), ('EQUIPAMENTO MILITAR', 'escudo', 'equipamento')); ov = []
    for i, (n, ic, w_) in enumerate(its):
        ti = max(.15, q.t(102, w_) - .2); x = 380 + i * 580; ov += [IC(ic, x, 440, ti, 210), FI(n, x, 680, ti + .1, co=AMB, w=530, tam=58, giro=(-2, 1.5, -1.5)[i])]
    return Mesa('noite', (.5, .42)), J(LT('COBALTO E NÍQUEL', 960, 150, .06, tam=76, sub='vão em'), *ov)
@P(p(103, '500') - .35, 'real')
def h_quinta(q):
    m_ = MUNDO(q, (-52., 22., 200.), (-72., 21.5, 120.), .16); a, b_ = q.t(103, 'quinta') - .3, q.t(103, 'cobalto') - .3
    return m_, J(AcendePais(m_, ['CUB'], .15, co=hexrgb(AMB), f=.92, borda=3), Pin(m_, (-79.5, 21.6), 'CUBA', 130, -120, .3, co=AMB, tam=64), TI('5ª MAIOR RESERVA', 960, 690, a, 140, '#ffffff'), LT('DE COBALTO DO PLANETA', 960, 830, b_, tam=62))
@P(I(104), 'real')
def h_500(q):
    m_ = MAPA(CUBM, q, (-79.5, 21.9, 12.4), (-79.5, 21.9, 11.6), .46); a, b_ = .1, q.t(103, 'nas') - .3
    return m_, J(LT('RESERVA DE COBALTO DE CUBA', 960, 120, .06, tam=56, co=CUB), Num(ate(0, 500, a, a + .8), 960, 420, a, tam=300, sub='TONELADAS', subtam=.2, fmt=lambda n: f'{int(round(n))} MIL'),
                 LT('NAS CONTAS DO SERVIÇO GEOLÓGICO DOS ESTADOS UNIDOS', 960, 810, b_, tam=50, co=EUA))
@P(I(105))
def h_sete(q):
    b_ = q.t(104, 'os') - .3
    return Mesa(luz=(.5, .4)), J(LT('RESERVAS DE COBALTO', 960, 130, .06, tam=58, sub='nas contas do Serviço Geológico dos Estados Unidos', co=EUA),
                                 Anim(barras([(-1., 'CUBA', 500, CUB, '500 MIL t'), (b_, 'ESTADOS UNIDOS', 70, EUA, '70 MIL t')], x0=330, y0=350, w=1260, hb=110, vao=110, maxv=500., tam=46)),
                                 TI('7 VEZES', 1330, 625, max(.1, q.t(104, 'sete') - .2), 170, AMB))
@P(I(106), 'real')
def h_moa(q):
    m_ = MAPA(CUBM, q, (-79.6, 21.7, 12.4), (-76.3, 21.1, 6.0), .08); a, b_, c_, d_ = q.t(105, 'Moa') - .4, q.t(105, 'socia') - .3, q.t(105, 'empresa') - .3, q.t(105, 'Sherritt') - .3
    ov = [LT('GOVERNO CUBANO', 600, 770, b_, tam=62, co=CUB), TI('+', 960, 770, c_, 110, '#ffffff'), LT('UMA EMPRESA DO CANADÁ', 1330, 770, c_, tam=56, co=CIN, t1=d_), LT('SHERRITT', 1330, 770, d_, tam=62, co=CIN, sub='empresa do Canadá')]
    if not ms_tem('c_moa_iss'): return m_, J(Pin(m_, 'moa', 'MOA', -240, -170, a, co=AMB, tam=70, sub='a maior mina'), *ov)
    tb = b_ - .35; return Emenda(m_, FK('c_moa_iss', q, (.5, .50, 1.0), (.5, .58, 1.1), .9), tb, .5), J(Pin(m_, 'moa', 'MOA', -240, -170, a, t1=tb + .2, co=AMB, tam=70, sub='a maior mina'), LT('MOA', 190, 96, tb + .3, tam=60, sub='vista do espaço'), *ov)
@P(I(107), 'real')
def h_parou(q):
    a, b_, c_, d_, e_ = max(.12, q.t(106, 'bloqueio') - .3), q.t(106, 'parou') - .1, q.t(106, 'sancoes') - .3, q.t(106, 'Sherritt') - .3, q.t(106, 'afastou') - .25
    ov = [LT('BLOQUEIO DO PETRÓLEO', 560, 290, a, tam=58, co=EUA), CB('A MINA PAROU', 560, 470, b_, 104, -5), LT('SANÇÕES DE MAIO', 1370, 290, c_, tam=58, co=EUA), LT('A SHERRITT SE AFASTOU DE CUBA', 1370, 470, d_, tam=52, co=CIN),
          LT('GOVERNO CUBANO', 560, 780, .15, tam=58, co=CUB), MsAnda(letreiro('SHERRITT', 'empresa do Canadá', 58, CIN), 1110, 780, 1500, 780, e_, e_ + .9, .25, giro=2., apaga=.72)]
    if ms_tem('c_moa_mina'): return FR('c_moa_mina', q, (.42, .50, 1.04), (.36, .48, 1.16), .78, .85), J(LT('MOA', 170, 96, .1, tam=60, sub='a mina'), *ov)
    m_ = MAPA(CUBM, q, (-76.3, 21.1, 6.0), (-75.9, 20.95, 5.0), .16); return m_, J(Pin(m_, 'moa', '', 0, 0, -1., co=AMB, raio=15), LT('MOA', 170, 96, .05, tam=60, sub='a mina'), *ov)

# ================================================================ 8e. o candidato a comprar, e o freio
@P(I(108))
def h_candidato(q):
    a, b_, c_ = q.t(107, 'candidato') - .3, q.t(107, 'comprar') - .3, q.t(107, 'firma') - .3
    return Mesa(luz=(.5, .42)), J(LT('APARECEU UM CANDIDATO', 960, 130, max(.2, q.t(107, 'apareceu') - .25), tam=60), FI('SHERRITT', 430, 560, .05, ['empresa do Canadá', 'sócia do governo cubano em Moa'], co=CIN, w=680, tam=100, tl=40, letra='#ffffff', giro=-1.5),
                                  FI('UM CANDIDATO', 1480, 560, a, co=AMB, w=640, tam=84, giro=1.5, de=(140, 0), t1=c_), Anim(ms_seta(b_, 1130, 560, 800, 560, w=16)), LT('COMPRAR O CONTROLE', 960, 300, b_ + .15, tam=50),
                                  FI('A FIRMA DA FAMÍLIA', 1480, 560, c_, ['de Ray Washburne', 'do Texas'], co=CIN, w=680, tam=76, tl=54, letra='#ffffff', giro=1.5))
@P(I(109))
def h_washburne(q):
    a, b_ = max(.25, q.t(108, 'teve') - .2), q.t(108, 'arrecada') - .3
    return Mesa('cinza', (.5, .5), .95), Anim(ficha_pais('RAY WASHBURNE', CIN, [(a, '', 'Teve cargo no primeiro governo Trump', None), (b_, '', 'Arrecada dinheiro de campanha pro partido', None)], .04, x=360, y=210, w=1200, tam=64))
@P(I(110))
def h_preliminar(q):
    a, b_ = q.t(109, 'preliminar') - .12, q.t(109, 'depende') - .3
    return Mesa(luz=(.5, .42)), J(Pousa(decreto_sp(titulo='ACORDO', sub='compra do controle da Sherritt'), 560, 450, .08, giro=-3., esc=1.3), CB('PRELIMINAR', 560, 520, a, 104, -9),
                                  Anim(ms_vaga(b_, 1390, 430)), LT('DEPENDE DE LICENÇA DO GOVERNO AMERICANO', 960, 800, b_ + .1, tam=54, co=EUA))
@P(P0('t09'), 'fundo' if ms_tem('c_moa_mina') else 'desenho')
def h_acoes(q):
    a, b_, c_ = q.t(110, 'acoes') - .3, q.t(110, 'subiram') - .3, q.t(110, 'mais') - .3
    f = BO('c_moa_mina', q, .36, 9.) if ms_tem('c_moa_mina') else Mesa(luz=(.5, .4))
    return f, J(LT('PRIMEIRO PREGÃO DEPOIS DAS BOMBAS', 960, 130, .12, tam=58, co=CIN), LT('AÇÕES DA SHERRITT', 1215, 340, a, tam=70, co=CIN, sub='em 29 de dezembro de 2026'), Anim(seta_sobe(b_, 470, 830, 290, 120, AMB)), TI('MAIS DE 60%', 1215, 580, c_, 196, AMB))
TOON('t09')
@P(I(113), 'real')
def h_800(q):
    m_ = MAPA(CUBM, q, (-78.7, 22.1, 11.8), (-78.7, 22.1, 11.0), .10); a, b_, c_ = q.t(112, 'mina') - .3, q.t(112, '800') - .35, q.t(112, 'porto') - .4
    return m_, J(LT('CALMA.', 960, 120, .05, c_, tam=84), Pin(m_, 'moa', 'A MINA', -70, -150, a, co=AMB, tam=58, sub='Moa'), Dist(m_, 'moa', 'havana', '800 km', b_, 1.0, tam=70), Pin(m_, 'havana', 'O PORTO BOMBARDEADO', 70, -140, c_, co=AMB, tam=52, sub='Havana'))
@P(p(113, 'nao') - .35)
def h_analista(q):
    return Mesa(luz=(.5, .42)), J(IC('papel', 960, 300, .1, 170), LT('UM ANALISTA DA CNN BRASIL', 960, 520, .15, tam=84, co=CIN), LT('ESCREVEU ASSIM:', 960, 690, q.t(113, 'escreveu') - .3, tam=56, co=CIN, claro=True))
@P(I(114), 'fundo' if ms_tem('c_moa_mina') else 'desenho')
def h_evidencia(q):
    f = BO('c_moa_mina', q, .36, 9., z=(1.16, 1.05)) if ms_tem('c_moa_mina') else Mesa(luz=(.5, .4))
    return f, J(LT('UM ANALISTA DA CNN BRASIL', 960, 130, .05, tam=58, co=CIN), TI('NÃO HÁ EVIDÊNCIA PÚBLICA', 960, 420, .18, 156, '#ffffff'), LT('DE QUE OS MINERAIS PESARAM NA DECISÃO MILITAR', 960, 650, q.t(113, 'de') - .3, tam=62))

# ================================================================ 8f. as outras explicacoes, o outro lado do dinheiro e o fecho
@P(p(114, 'disputa') - .4, 'real')
def h_congresso(q):
    return FR('c_capitolio', q, (.5, .46, 1.02), (.5, .43, 1.12), .84, .9), J(LT('OUTRAS EXPLICAÇÕES NA PRAÇA', 480, 110, .12, tam=56), LT('O CALENDÁRIO DO CONGRESSO', 960, 770, q.t(114, 'calendario') - .3, tam=72, sub='a nova maioria assume em 3 de janeiro'))
@P(I(115), 'real')
def h_russia(q):
    m_ = MUNDO(q, (92., 46., 170.), (96., 44., 150.), .18); a, b_ = q.t(114, 'Russia') - .35, q.t(114, 'China') - .35
    return m_, J(LT('A DISPUTA ANTIGA COM RÚSSIA E CHINA', 960, 800, .08, tam=60), AcendePais(m_, ['RUS'], a, co=hexrgb(AMB), f=.5), Pin(m_, (95., 61.), 'RÚSSIA', 120, -70, a + .1, co=AMB, tam=56),
                 AcendePais(m_, ['CHN'], b_, co=hexrgb(AMB), f=.5), Pin(m_, (103., 35.), 'CHINA', 120, 60, b_ + .1, co=AMB, tam=56))
@P(p(115, 'Um') - .3, 'fundo')
def h_cubano(q):
    return BO('c_rua_hoje', q, .40, 9., z=(1.16, 1.06)), J(TI('DO LADO CUBANO', 960, 420, .1, 150, CUB), TI('TAMBÉM TEM DINHEIRO', 960, 620, q.t(115, 'tambem') - .3, 150, '#ffffff'))
@P(I(116), 'fundo')
def h_40(q):
    a, b_ = q.t(115, 'controla') - .3, q.t(115, '40') - .35
    return BO('c_hotel', q, .34, 10.), J(Anim(rosca(lambda t: .40 * (1 - (1 - lp(b_, b_ + .9, t)) ** 3), .05, 520, 500, 230, CUB)), TI('A ECONOMIA', 520, 500, .3, 64, '#ffffff'), LT('UM CONGLOMERADO DOS MILITARES', 1290, 320, .08, tam=58, co=CUB),
                                         LT('CONTROLA', 1290, 450, a, tam=58, co=CUB), TI('PERTO DE 40%', 1290, 610, b_, 150, AMB), LT('É ESTIMATIVA', 1290, 770, b_ + .35, sub='as contas variam de 40% a 70%', tam=46, co=CIN))
@P(P0('t10'))
def h_naoda(q):
    b_, c_, d_ = q.t(116, 'Nao') - .12, q.t(117, 'Da') - .3, q.t(117, 'Tambem') - .12
    return Mesa(luz=(.5, .42)), J(Pousa(ms_pergunta_sp(('Dá pra provar', 'que foi por dinheiro?')), 500, 470, .08, giro=-1.5, de=(-120, 0)), CB('NÃO DÁ', 500, 600, b_, 120, -5),
                                  Pousa(ms_pergunta_sp(()), 1420, 470, .22, c_ + .12, giro=1.5, de=(120, 0)), Pousa(ms_pergunta_sp(('Dá pra dizer que não tinha', 'dinheiro na mesa?')), 1420, 470, c_, giro=1.5, de=(0, 0)), CB('TAMBÉM NÃO', 1420, 600, d_, 120, 4))
TOON('t10')
@P(p(119, 'Com') - .3, 'fundo')
def h_talvez(q):
    a, b_, c_ = q.t(119, 'uma') - .25, q.t(119, 'outra') - .25, q.t(119, 'duas') - .25; on = lambda x, t: sv(x, x + .25, t)
    return BO('c_baia', q, .34, 10., z=(1.16, 1.07)), J(Anim(ms_balanca(lambda t: .6 * math.sin(t * 1.5), -1., cx=960, cy=215, e=.84, brilho=lambda t: (on(a, t) * (1 - on(b_, t)) + on(c_, t), on(b_, t)))),
                                                        LT('PODE SER UMA', 560, 730, a, tam=54), LT('PODE SER A OUTRA', 1360, 730, b_, tam=54), LT('PODEM SER AS DUAS', 960, 826, c_, tam=58))
@P(I(120))
def h_julga(q):
    cs = (('1.353 PRESOS POLÍTICOS', 'ONG Prisoners Defenders', CIN), ('PRIVATIZAR ESTATAIS', 'segundo o USA Today', CIN), ('5.913 PEDIDOS', 'lista oficial americana', EUA),
          ('COBALTO: 500 MIL t', 'Serviço Geológico dos EUA', EUA), ('NÃO HÁ EVIDÊNCIA PÚBLICA', 'analista da CNN Brasil', CIN), ('PERTO DE 40% DA ECONOMIA', 'com os militares, por estimativa', CUB))
    ov = [FI(t_, 360 + (i % 3) * 600, 190 + (i // 3) * 190, .06 + i * .09, [s_], co=co, w=540, tam=50, tl=30, letra='#ffffff', giro=(-2, 1, -1.5, 1.5, -1, 2)[i]) for i, (t_, s_, co) in enumerate(cs)]
    return Mesa(luz=(.5, .45)), J(*ov, LT('COM OS FATOS NA MÃO', 960, 560, .12, tam=58), TI('QUEM JULGA É VOCÊ', 960, 740, q.t(119, 'quem') - .3, 160, '#ffffff'))
