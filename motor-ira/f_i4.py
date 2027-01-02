# ================================================================ 7. ISRAEL
@P(P0('t06'), 'real')
def g_terceiro(q):
    m_ = MAPA(ORI, q, (46, 31, 38), (41, 32, 24), .45); a = w(q, 133, 'terceiro'); return m_, J(AcendePais(m_, 'IRN', .1, co=VERD, f=.25), AcendePais(m_, 'ISR', a, co=OSSO, f=.7), Pin(m_, 'telaviv', 'ISRAEL', -150, -120, w(q, 133, 'Israel'), co=ISR, tam=70), LT('EM QUASE TODA DATA, UM TERCEIRO PAÍS', 960, 800, w(q, 133, 'quase'), tam=56))
TOON('t06')
@P(I(136))
def g_tres(q):
    ts = (.2, w(q, 135, 'três'), w(q, 135, 'três') + .3); return Mesa(), J(FI('ESTADOS UNIDOS', 420, 330, ts[0], co=GOV, w=560, tam=66, letra='#ffffff', giro=-2.), FI('IRÃ', 1500, 330, ts[0] + .15, co=IRA_, w=560, tam=66, letra='#ffffff', giro=2.), FI('ISRAEL', 960, 620, ts[1], co=ISR, w=560, tam=66), Anim(setas([(560, 420, 820, 560, ts[2], AMB), (1360, 420, 1100, 560, ts[2], AMB), (710, 330, 1210, 330, ts[2], AMB)])), LT('UMA PARTE NÃO SE ENTENDE SEM A OUTRA', 960, 800, w(q, 135, 'entender'), tam=54))
@P(I(138))
def g_rompe(q):
    a = w(q, 136, 'relações'); b_ = w(q, 136, 'rompeu'); c_ = w(q, 137, 'fim'); return NOITE(), J(TI('ANTES DE 1979', 480, 190, .2, tam=84, co=CIN), FI('IRÃ E ISRAEL', 480, 420, a, ('tinham relações',), co=AMB, w=640, tam=70, tl=50), TI('DEPOIS', 1440, 190, w(q, 136, 'Depois'), tam=84, co=AMB), FI('O NOVO REGIME ROMPE', 1440, 420, b_, ('e prega o fim do Estado israelense',), co=IRA_, w=760, tam=60, tl=42, letra='#ffffff') , Anim(setas([(820, 420, 1040, 420, b_, AMB)])), LT('A REVOLUÇÃO IRANIANA', 960, 760, w(q, 136, 'revolução') - .2, tam=56, co=IRA_))
@P(I(139), 'real')
def g_grupos(q):
    m_ = MAPA(ORI, q, (39, 32.6, 20), (37.2, 32.6, 13), .45); a = w(q, 138, 'Hezbollah'); b_ = w(q, 138, 'Hamas'); return m_, J(AcendePais(m_, 'ISR', .1, co=OSSO, f=.6), AcendePais(m_, 'LBN', a, co=VERD, f=.5), Pin(m_, 'beirute', 'HEZBOLLAH', 230, -150, a, co=IRA_, tam=54, sub='Líbano'), Pin(m_, 'gaza', 'HAMAS', -200, 130, b_, co=IRA_, tam=54, sub='Gaza'), LT('GRUPOS ARMADOS PELO IRÃ', 960, 800, w(q, 138, 'armar'), tam=60, co=IRA_))
@P(I(141), 'real')
def g_sombras(q):
    f = BO('f_natanzrua', q, .32, 10.); return f, J(TI('GUERRA NAS SOMBRAS', 960, 320, w(q, 139, 'guerra'), tam=140), LT('CIENTISTAS NUCLEARES IRANIANOS ASSASSINADOS', 960, 590, w(q, 140, 'Cientistas'), tam=56, co=IRA_), LT('ATAQUES ATRIBUÍDOS AO SERVIÇO SECRETO ISRAELENSE', 960, 720, w(q, 140, 'atribuídos'), tam=50, co=CIN))
@P(I(142), 'real')
def g_arsenal(q):
    f = FR('f_ta1', q, (.5, .5, 1.02), (.55, .5, 1.2), .7); a = w(q, 141, 'confirmou'); b_ = w(q, 141, 'único'); return f, J(DT('2022', 'Tel Aviv, Israel'), LT('NUNCA CONFIRMOU NEM NEGOU', 960, 560, a, tam=62, co=ISR), LT('TIDO COMO O ÚNICO COM ARMAS NUCLEARES', 960, 720, b_, tam=60, sub='no Oriente Médio', ts=.56))
@P(I(145), 'real')
def g_2023(q):
    m_ = MAPA(ORI, q, (37, 32.4, 15), (41, 32.6, 23), .45); a = w(q, 142, 'mil'); b_ = w(q, 143, 'Hezbollah'); c_ = w(q, 144, '2024'); d_ = w(q, 144, 'direto') - .4
    return m_, J(Ano('OUT 2023', .1, c_ - .05), Ano('2024', c_), AcendePais(m_, 'ISR', .1, co=OSSO, f=.6), Pin(m_, 'gaza', 'HAMAS', -200, 120, w(q, 142, 'Hamas'), b_, co=IRA_, tam=50), LT('CERCA DE 1.200 MORTOS EM ISRAEL', 960, 800, a - .2, t1=b_ - .1, tam=60, co=ISR), AcendePais(m_, 'LBN', b_, co=VERD, f=.5), Pin(m_, 'beirute', 'HEZBOLLAH', 200, -130, b_, co=IRA_, tam=50), AcendePais(m_, 'IRN', c_, co=VERD, f=.3), Rota(m_, CID['telaviv'], CID['teera'], d_, .9, co=ISR), Rota(m_, CID['teera'], CID['telaviv'], d_ + .3, .9, co=IRA_), LT('ISRAEL E IRÃ, UM CONTRA O OUTRO', 960, 800, d_, tam=60))
@P(I(147))
def g_rodadas(q):
    a = w(q, 145, 'primeiro'); b_ = w(q, 145, 'nove') - .2; c_ = w(q, 146, 'fevereiro'); return Mesa(), J(LT('QUEM ATACOU PRIMEIRO', 960, 120, .2, tam=58), FI('JUNHO DE 2025', 540, 330, q.i(145) + .2, ('1º: Israel', 'nove dias depois: Estados Unidos'), co=AMB, w=800, tam=62, tl=50, giro=-1.2), LT('GUERRA DOS DOZE DIAS', 540, 560, w(q, 145, 'Guerra'), tam=50, co=ISR), FI('FEVEREIRO DE 2026', 1400, 330, c_, ('os dois,', 'juntos'), co=AMB, w=760, tam=62, tl=50, giro=1.2))
@P(I(148))
def g_exec(q): return Mesa(), J(FI('ALI KHAMENEI', 960, 250, .2, ('líder supremo, morto em 28 de fevereiro de 2026',), co=IRA_, w=960, tam=70, tl=42, letra='#ffffff'), FI('QUEM EXECUTOU', 560, 580, w(q, 147, 'executado'), ('Força Aérea de Israel',), co=ISR, w=720, tam=58, tl=50, giro=-1.2), FI('QUEM APOIOU', 1360, 580, w(q, 147, 'apoio'), ('Estados Unidos',), co=GOV, w=720, tam=58, tl=50, letra='#ffffff', giro=1.2))
@P(I(149), 'real')
def g_fechou(q):
    f = FR('f_ormuz2', q, (.5, .5, 1.02), (.55, .45, 1.25), .85); return f, J(DT('2021', 'Ormuz visto da Estação Espacial'), LT('JUNHO DE 2026, DIAS DEPOIS DO ACORDO', 960, 560, .4, tam=48, co=CIN), LT('O IRÃ FECHA ORMUZ DE NOVO', 960, 670, w(q, 148, 'fechou'), tam=66, co=IRA_), LT('O MOTIVO APONTADO: A OFENSIVA DE ISRAEL NO LÍBANO', 960, 800, w(q, 148, 'motivo'), tam=52, co=CIN))
@P(I(151), 'real')
def g_divisao(q):
    m_ = MAPA(IRAB, q, (53.2, 32.6, 26.), (54, 33.2, 23.), .6); a = w(q, 149, 'americanos'); c_ = q.i(150) + .1; b_ = w(q, 150, 'atribui'); d_ = w(q, 150, 'Trump')
    return m_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.18), TI('2027', 300, 150, .2, tam=130, co=AMB), FI('ESTADOS UNIDOS', 960, 430, a, ('alvo anunciado:', 'a Guarda Revolucionária'), co=GOV, w=820, tam=62, tl=50, letra='#ffffff', t1=c_ - .1), LT('O ATAQUE AO BUNKER', 1180, 150, c_, tam=66), FI('IMPRENSA', 530, 450, b_, ('americana e israelense:', 'foi Israel'), co=ISR, w=740, tam=62, tl=50), FI('TRUMP', 1390, 450, d_, ('disse que o ataque', 'foi americano'), co=GOV, w=740, tam=62, tl=50, letra='#ffffff'))
@P(I(153), 'real')
def g_casa(q):
    b_ = w(q, 151, 'Famílias'); c_ = w(q, 152, 'emergência'); return Passa((0, FR('f_ta_noite2', q, (.5, .5, 1.02), (.45, .5, 1.2), .8)), (b_ - .1, FR('f_abrigo', q, (.35, .6, 1.1), (.3, .65, 1.35), .85))), J(DT('ARQUIVO', 'Tel Aviv à noite, 2009', .1, b_ - .15), DT('ARQUIVO', 'abrigo de rua em Sderot, 2008', b_), LT('SIRENES EM VÁRIAS REGIÕES DE ISRAEL', 960, 800, w(q, 151, 'sirenes'), t1=b_ - .15, tam=58, co=ISR), LT('MILHÕES DE PESSOAS EM ABRIGOS', 960, 560, w(q, 152, 'Milhões'), tam=60, co=ISR), LT('EMERGÊNCIA DECLARADA', 960, 690, c_, tam=54), LT('ESPAÇO AÉREO FECHADO, ATIVIDADES RESTRITAS', 960, 800, w(q, 152, 'espaço'), tam=50))
@P(I(154))
def g_59(q): return NOITE(), J(LT('ISRAEL, ATÉ O FIM DA NOITE', 960, 150, .2, tam=54, co=ISR), Num(ate(0, 59, w(q, 153, '59'), w(q, 153, '59') + .5), 960, 400, w(q, 153, '59'), tam=300, sub='FERIDOS NO CAMINHO DOS ABRIGOS', subtam=.18), LT('NENHUM POR IMPACTO DIRETO', 960, 780, w(q, 153, 'Nenhum'), tam=62))
@P(I(157), 'real')
def g_provincias(q):
    m_ = MAPA(IRAB, q, *IRV, .58); a = w(q, 155, 'vinte'); b_ = w(q, 156, 'gente'); return m_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.18), *[Pulsa(m_, c_, .3 + i * .1) for i, c_ in enumerate(DOZE)], LT('12 CIDADES, NA CONTA DA IMPRENSA', 560, 170, w(q, 154, 'doze'), t1=b_ - 1.2, tam=46, co=CIN), LT('28 DAS 31 PROVÍNCIAS', 960, 660, a, t1=b_ - 1.2, tam=72, sub='segundo o Crescente Vermelho iraniano', ts=.52, co=IRA_), LT('NOS DOIS PAÍSES, GENTE COMUM COM MEDO', 960, 800, b_ - 1., tam=60))
@P(t0(159) - .24)
def g_governo(q):
    a = w(q, 158, 'Benjamin'); b_ = w(q, 158, 'Gadi'); return BO('f_ta1', q, .32), J(LT('ISRAEL TROCA DE GOVERNO', 960, 130, w(q, 157, 'trocou') - .6, tam=64, co=ISR), FI('BENJAMIN NETANYAHU', 500, 460, a, ('sai em dezembro de 2026',), co=CIN, w=760, tam=60, tl=48, giro=-1.3), Anim(setas([(895, 470, 1025, 470, b_, AMB)])), FI('GADI EISENKOT', 1420, 460, b_, ('ex-comandante do Exército',), co=ISR, w=760, tam=66, tl=48, giro=1.3))
@P(I(161), 'real')
def g_longa(q): return FR('f_ta1', q, (.45, .5, 1.05), (.55, .5, 1.22), .65), J(DT('2022', 'Tel Aviv, Israel'), LT('3 SEMANAS DEPOIS: A OPERAÇÃO CONJUNTA', 960, 420, w(q, 159, 'operação') - .4, tam=58), LT('E O AVISO: PODE SER LONGA', 960, 540, w(q, 159, 'longa') - .4, tam=54, co=ISR), LT('O GOVERNO MUDOU. A POSIÇÃO SOBRE O IRÃ, NÃO', 960, 780, w(q, 160, 'posição') - .6, tam=60))
TOON('t07')
@P(t0(163) - .24, 'real')
def g_puxa(q): return FR('f_domo', q, (.5, .5, 1.02), (.55, .5, 1.25), .75), J(DT('2014', 'sistema antimíssil israelense'), FI('PRA ISRAEL, É SOBREVIVÊNCIA', 960, 680, w(q, 162, 'sobrevivência') - .2, ('um regime que prega o seu fim', 'não pode chegar perto da bomba'), co=ISR, w=1000, tam=62, tl=50))
@P(t0(164) - .24)
def g_criticos(q): return BO('f_capitolio2', q, .28), J(FI('O PRIMEIRO-MINISTRO EISENKOT DIZ', 960, 260, .3, ('a diplomacia se esgotou',), co=ISR, w=1040, tam=58, tl=52), FI('OS CRÍTICOS DIZEM', 960, 600, w(q, 163, 'críticos'), ('Israel puxou Washington', 'pra essa guerra'), co=CIN, w=1040, tam=62, tl=54))
@P(I(166))
def g_kent(q):
    return BO('f_capitolio2', q, .28, c=(.45, .5)), J(LT('QUEM DISSE ISSO', 960, 80, .2, tam=46, co=CIN), FI('JOE KENT', 960, 290, w(q, 164, 'Joe'), ('chefe do centro de combate ao terrorismo', 'do governo Trump', 'pediu demissão em março de 2026'), co=CIN, w=1080, tam=76, tl=48), CB('REJEITADO PELA CASA BRANCA', 960, 560, w(q, 165, 'rejeitou'), tam=66, co=GOV), FI('O GOVERNO TRUMP DIZ', 960, 765, w(q, 165, 'governo'), ('age pelos interesses americanos, depois de 47 anos de ataques',), co=GOV, w=1240, tam=54, tl=42, letra='#ffffff'))
@P(I(167))
def g_fato(q):
    a = w(q, 166, 'três'); return Mesa(), J(LT('O QUE DÁ PRA AFIRMAR', 960, 150, .2, tam=58), *[FI(n, 420 + i * 540, 400, a + i * .25, ('EUA + Israel',), co=AMB, w=490, tam=58, tl=50, giro=(-1.5, 0, 1.5)[i]) for i, n in enumerate(('JUNHO DE 2025', 'FEVEREIRO DE 2026', 'JANEIRO DE 2027'))], LT('DO MESMO LADO, NAS TRÊS ÚLTIMAS RODADAS', 960, 730, w(q, 166, 'mesmo') - .3, tam=60))
# ================================================================ 8. OS MOTIVOS
@P(I(168))
def h_mesa(q): return Mesa(), J(FI('O COMUNICADO DE TRUMP', 960, 330, .3, ('os motivos do ataque',), co=GOV, w=900, tam=74, tl=50, letra='#ffffff'), CONF(430, 660, w(q, 167, 'carimbo') - .9, 70), DISP(960, 690, w(q, 167, 'carimbo') - .6, 70), SEMP(1490, 660, w(q, 167, 'carimbo') - .3, 62))
def _caso(foto, titulo, linhas, tt, carimbo, x=1330, **k): return None
@P(I(169), 'real')
def h_navios(q): return PR('f_petro2', q, x=520, y=470, w=860, h=640, giro=-2.), J(DT('ARQUIVO', 'petroleiro no Golfo, 2004'), FI('NAVIOS E ORMUZ', 1400, 300, w(q, 168, 'Ataques'), ('ataques a navios', 'e o fechamento do estreito'), co=GOV, w=800, tam=66, tl=48, letra='#ffffff'), CONF(1400, 600, w(q, 168, 'Confirmado'), 110), LT('DE MARÇO DE 2026 EM DIANTE', 1400, 790, w(q, 168, 'março'), tam=46))
@P(I(171))
def h_soldados(q):
    a = w(q, 169, 'milhares'); b_ = w(q, 170, '603'); return Mesa(), J(FI('SOLDADOS AMERICANOS MORTOS', 960, 180, .2, ('ao longo de décadas',), co=GOV, w=1000, tam=64, tl=46, letra='#ffffff'), CB('CONFIRMADO', 960, 400, w(q, 169, 'Confirmado'), tam=90, co=VDE, sub='com um porém'), FI('TRUMP FALA EM', 520, 690, a, ('milhares',), co=GOV, w=640, tam=56, tl=72, letra='#ffffff', giro=-1.5), FI('PENTÁGONO, SÓ NO IRAQUE', 1400, 690, b_ - .6, ('603',), co=CIN, w=700, tam=52, tl=72, giro=1.5))
@P(I(173), 'real')
def h_cole(q): return PR('f_cole', q, x=520, y=470, w=840, h=640, giro=-2.), J(DT('12 OUT 2000', 'o casco do USS Cole'), FI('O USS COLE', 1400, 260, .3, ('atentado no ano 2000',), co=GOV, w=800, tam=70, tl=46, letra='#ffffff'), DISP(1400, 460, w(q, 171, 'disputa') - .3, 100), FI('QUEM ATACOU: AL-QAEDA', 1400, 650, w(q, 171, 'Quem'), co=PAP, w=800, tam=54), LT('JUIZ DOS EUA CONDENOU O IRÃ POR APOIAR O GRUPO', 1180, 815, w(q, 172, 'juiz'), tam=44, co=CIN))
@P(I(176), 'real')
def h_semanas(q): return PR('f_centri', q, x=500, y=470, w=800, h=640, giro=-2.), J(DT('1984', 'centrífugas de urânio, nos EUA'), FI('BOMBA EM SEMANAS, EM 2025', 1390, 200, .3, co=GOV, w=880, tam=60, letra='#ffffff'), DISP(1390, 370, w(q, 173, 'disputa') - .3, 96), FI('O URÂNIO ESTAVA PERTO', 1390, 550, w(q, 174, 'urânio'), ('mas material não é bomba',), co=PAP, w=880, tam=54, tl=46), FI('INTELIGÊNCIA DOS EUA, MARÇO DE 2025', 1420, 760, w(q, 175, 'inteligência'), ('o Irã não estava construindo a bomba',), co=CIN, w=860, tam=46, tl=44))
@P(I(179))
def h_corrida(q): return Mesa(), J(FI('UMA NOVA CORRIDA PELA BOMBA', 960, 140, .2, co=GOV, w=1000, tam=62, letra='#ffffff'), DISP(960, 310, w(q, 176, 'disputa') - .3, 96), FI('A DIRETORA DE INTELIGÊNCIA, POR ESCRITO', 620, 540, w(q, 177, 'diretora'), ('março de 2026: programa aniquilado', 'e sem esforço pra reconstruir'), co=CIN, w=1000, tam=48, tl=46), FI('E AOS SENADORES', 620, 770, w(q, 178, 'intenção') - .5, ('a intenção continuava',), co=CIN, w=1000, tam=48, tl=46), FI('ISRAEL DIZ', 1560, 640, w(q, 178, 'Israel'), ('o Irã vinha', 'acelerando'), co=ISR, w=560, tam=60, tl=50))
@P(I(182))
def h_75(q):
    a = w(q, 179, 'Setenta'); b_ = w(q, 179, 'massacre'); c_ = w(q, 179, 'fonte') - .4; n_ = [(w(q, 180, 'trinta'), '32 mil', 32), (w(q, 180, 'quarenta'), '42 mil', 42), (w(q, 180, 'setenta'), '75 mil', 75), (w(q, 180, 'oitenta'), '81 mil', 81)]; d_ = w(q, 181, 'contagem')
    return Mesa('noite'), J(FI('75 MIL MANIFESTANTES MORTOS', 960, 120, a, co=GOV, w=1040, tam=62, letra='#ffffff'), LT('O MASSACRE É REAL', 400, 250, b_, tam=46), CB('NÚMERO SEM FONTE CONHECIDA', 1330, 262, c_, tam=56, giro=-3.), Anim(barras([(tt, '', v, GOV, r) for tt, r, v in n_] + [(d_, 'CONTAGEM DOCUMENTADA', 7, AMB, '7 mil')], x0=300, y0=340, w=1250, hb=54, vao=46, maxv=85., tam=34, trilho=False)))
@P(I(185))
def h_plano(q):
    a = w(q, 183, 'documentos'); b_ = w(q, 183, 'ampliou'); c_ = w(q, 184, 'material') - .2; d_ = w(q, 184, 'coberto') - .1
    return BO('f_capitolio', q, .30), J(FI('PLANO PRA MATAR O PRESIDENTE', 960, 190, .2, ('e outras autoridades',), co=GOV, w=1040, tam=64, tl=46, letra='#ffffff'), LT('A CASA BRANCA LIBERA DOCUMENTOS COM TARJAS', 960, 370, a - .2, tam=50, co=CIN), FI('O QUE ELES DIZEM', 960, 560, b_ - .5, ('planos de ataque ampliados no exterior',), co=CIN, w=1100, tam=50, tl=46, t1=c_ - .08), FI('O QUE ELES DIZEM', 960, 560, c_, ('em semanas, material pra armar', 'pelo menos um míssil'), co=CIN, w=1100, tam=50, tl=46), CB('NOME DO MATERIAL: TARJA', 960, 785, d_, tam=72))
@P(t0(186) - .24)
def h_fentanil(q): return Mesa(), J(LT('A ÚLTIMA ACUSAÇÃO', 960, 140, w(q, 185, 'última') - .1, tam=52, co=CIN), FI('FENTANIL SOBRE GRANDES CIDADES', 960, 330, w(q, 185, 'plano'), ('em forma de névoa',), co=GOV, w=1080, tam=68, tl=52, letra='#ffffff'), SEMP(960, 620, w(q, 185, 'Sem'), 110))
@P(t0(188) - .24, 'real')
def h_quimicas(q): return BO('f_pentagono', q, .32), J(FI('O PANO DE FUNDO', 960, 400, w(q, 186, 'pano'), ('há anos os EUA acusam o Irã', 'de descumprir o tratado de armas químicas'), co=CIN, w=1120, tam=64, tl=50), LT('DO PLANO DAS CIDADES, NADA FOI MOSTRADO', 960, 740, w(q, 187, 'nada') - .4, tam=58, co=VRM))
@P(I(189))
def h_sanner(q): return BO('f_capitolio2', q, .28), J(FI('BETH SANNER, À CNN', 960, 420, .5, ('ex-vice-diretora de inteligência dos EUA:', 'a história não faz sentido'), co=CIN, w=1140, tam=70, tl=54))
@P(P0('t08'))
def h_resto(q): return Mesa(), J(LT('O COMUNICADO CITA AINDA', 960, 130, .15, tam=54), *[x for i, (ic, n, k) in enumerate((('foguete', 'MÍSSEIS DE MAIOR ALCANCE', 'mísseis'), ('drone', 'DRONES DE ATAQUE', 'drones'), ('globo', 'ATENTADOS NO OCIDENTE', 'atentados'))) for x in (IC(ic, 400 + i * 560, 350, w(q, 189, k), 190), LT(n, 400 + i * 560, 540, w(q, 189, k) + .1, tam=(40, 46, 42)[i]))], CB('SEM PROVAS NO TEXTO', 960, 730, w(q, 190, 'não'), tam=90))
TOON('t08')
@P(I(193))
def h_leituras(q): return Mesa(), J(TI('LEITURAS', 560, 420, w(q, 192, 'leituras'), tam=180, co=AMB), TI('NÃO FATOS', 1360, 420, w(q, 192, 'não') - .1, tam=150, co=CIN), LT('É IMPORTANTE SEPARAR', 960, 690, w(q, 192, 'importante'), tam=56))
@P(t0(195) - .24)
def h_apoia(q): return Mesa('noite'), J(LT('QUEM APOIA O ATAQUE APONTA DEZEMBRO', 960, 110, .3, tam=58, co=GOV), FI('8 PETROLEIROS', 500, 340, w(q, 193, 'oito'), ('atingidos num só dia',), co=AMB, w=740, tam=70, tl=48, giro=-1.2), FI('ISRAEL DIZ', 1420, 340, w(q, 193, 'Israel'), ('o Irã acelerou a busca', 'por armas de destruição em massa'), co=ISR, w=800, tam=62, tl=44, giro=1.2), FI('TRUMP AFIRMA', 500, 620, w(q, 194, 'Trump'), ('a diplomacia teve', 'muitas chances'), co=GOV, w=740, tam=62, tl=48, letra='#ffffff', giro=1.), LT('ESPERAR SAIRIA MAIS CARO', 1400, 660, w(q, 194, 'esperar'), tam=62, co=GOV))
@P(I(198), 'real')
def h_critica(q): return FR('f_capitolio', q, (.5, .4, 1.02), (.5, .5, 1.2), .45, .8), J(LT('QUEM CRITICA APONTA O CALENDÁRIO', 960, 110, .3, tam=58, co=CIN), dia('JANEIRO', 3, '2027', 420, 440, w(q, 196, '3') - .2, esc=1.15, giro=-3.), LT('POSSE DO NOVO CONGRESSO', 1260, 300, w(q, 196, 'posse'), tam=54), LT('MAIORIA DA OPOSIÇÃO', 1260, 400, w(q, 196, 'maioria'), tam=50, co=CIN), LT('PROMETE VOTAR O FIM DA GUERRA', 1260, 500, w(q, 196, 'votar') - .3, tam=50, co=CIN), LT('O ATAQUE VEIO MENOS DE 48 HORAS ANTES', 1180, 680, w(q, 197, 'menos'), tam=52), LT('O CONGRESSO NUNCA AUTORIZOU A GUERRA', 1180, 790, w(q, 197, 'nunca') - .3, tam=52, co=CIN))
@P(I(199))
def h_naMesa(q): return Mesa(), J(FI('QUEM APOIA', 560, 400, .2, co=GOV, w=680, tam=90, letra='#ffffff', giro=-2.), FI('QUEM CRITICA', 1360, 400, .35, co=CIN, w=680, tam=90, giro=2.), LT('OS FATOS DE CADA LADO ESTÃO NA MESA', 960, 720, w(q, 198, 'fatos'), tam=60))
