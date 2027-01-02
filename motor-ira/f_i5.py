# ================================================================ 9. OS OUTROS PRESIDENTES
@P(I(200))
def i_antes(q):
    NO = ('CARTER', 'REAGAN', 'BUSH', 'OBAMA', 'BIDEN'); return Mesa(), J(FI('TRUMP ESCREVEU', 960, 210, .2, ('devia ter sido feito há muito tempo', 'e faltou coragem aos antecessores'), co=GOV, w=1040, tam=58, tl=48, letra='#ffffff'), *[FI(n, 300 + i * 330, 600, w(q, 199, 'Vamos') + i * .18, co=AMB, w=300, tam=56, giro=(-3, 2, -1, 2, -2)[i]) for i, n in enumerate(NO)], LT('UM POR UM', 960, 790, w(q, 199, 'um') if False else w(q, 199, 'Vamos') + .9, tam=56))
@P(I(201), 'real')
def i_carter(q): return Passa((0, FR('f_rh53b', q, (.5, .5, 1.02), (.55, .5, 1.22), .85))), J(DT('ABR 1980', 'helicópteros da missão, no Nimitz'), MO('JIMMY\nCARTER', '1977 a 1981', .2, 420, 500), LT('TENTA RESGATAR OS REFÉNS', 1310, 620, w(q, 200, 'resgatar'), tam=54), LT('FALHA NO DESERTO: 8 MILITARES MORTOS', 1270, 750, w(q, 200, 'falhou'), tam=50, co=VRM))
@P(I(202), 'real')
def i_reagan(q): return AN('f_sahand', q, (.5, .5, 1.02), (.45, .55, 1.22), .85), J(DT('18 ABR 1988', 'fragata iraniana Sahand em chamas'), MO('RONALD\nREAGAN', '1981 a 1989', .2, 420, 500), LT('ATACA A MARINHA IRANIANA', 1310, 620, w(q, 201, 'atacou'), tam=54), LT('E VENDE ARMAS AO IRÃ, EM SEGREDO', 1290, 750, w(q, 201, 'vendeu'), tam=50, co='#ff7b66', sub='o escândalo Irã-Contras', ts=.56))
@P(I(204), 'real')
def i_bush(q):
    m_ = MAPA(ORI, q, (47.1, 32, 46), (46.6, 32.4, 41), .5); a = w(q, 202, 'eixo'); b_ = w(q, 203, 'Afeganistão'); c_ = w(q, 203, 'Iraque'); return m_, J(AcendePais(m_, 'IRN', a, co=(196, 52, 43), f=.35), AcendePais(m_, 'AFG', b_, co=(74, 127, 212), f=.45), AcendePais(m_, 'IRQ', c_, co=(74, 127, 212), f=.45), MO('GEORGE W.\nBUSH', '2001 a 2009', .2, 340, 420), LT('“EIXO DO MAL”', 1240, 200, a, tam=66, co=VRM), LT('JÁ ATOLADO EM DUAS GUERRAS', 1180, 800, w(q, 203, 'duas'), tam=56, co=GOV))
@P(I(206), 'real')
def i_obama(q):
    b_ = q.i(205) - .2; return FR('f_capitolio2', q, (.5, .5, 1.02), (.5, .42, 1.2), .6), J(Ate(b_, MO('BARACK\nOBAMA', '2009 a 2017', .2, 420, 480)), LT('APERTA AS SANÇÕES', 1280, 400, w(q, 204, 'apertou'), t1=b_, tam=60), LT('E FECHA O ACORDO NUCLEAR', 1280, 540, w(q, 204, 'fechou'), t1=b_, tam=60), MO('JOE\nBIDEN', '2021 a 2025', b_ + .1, 420, 480), LT('TENTA VOLTAR AO ACORDO', 1280, 400, w(q, 205, 'tentou'), tam=60), LT('NÃO CONSEGUE', 1280, 540, w(q, 205, 'Não'), tam=60, co=VRM))
@P(P0('t09'))
def i_trump(q):
    a = w(q, 206, '2019'); b_ = w(q, 206, 'drone'); c_ = w(q, 206, 'ordenou'); d_ = w(q, 207, 'cancelou'); e_ = w(q, 207, 'dez'); g_ = w(q, 207, '150'); return Mesa(), J(MO('DONALD\nTRUMP', '1º mandato', .2, 380, 430), TI('JUNHO DE 2019', 1250, 140, a, tam=84, co=AMB), IC('drone', 920, 300, b_, 130), LT('IRÃ DERRUBA UM DRONE AMERICANO', 1390, 300, b_, tam=44, co=IRA_), LT('TRUMP ORDENA UM ATAQUE', 1300, 420, c_, tam=50, co=GOV), CB('CANCELADO', 1300, 570, d_, tam=96, sub='dez minutos antes, segundo ele'), LT('150 MORTES SERIAM DESPROPORCIONAIS, DISSE', 1180, 800, g_, tam=48, co=GOV))
TOON('t09')
@P(I(213))
def i_medos(q):
    a, b_, c_ = w(q, 210, 'Ormuz') - .4, w(q, 211, 'guerra'), w(q, 212, 'bombardear'); return BO('f_ormuz_noite', q, .5, 5.), J(LT('TRÊS MEDOS', 960, 110, w(q, 209, 'três') - .2, tam=72), FI('ORMUZ', 360, 360, a, ('o estreito fechado', 'e o petróleo disparado'), co=AMB, w=540, tam=70, tl=44, num=1), FI('A REGIÃO', 960, 360, b_, ('a guerra se espalhar',), co=AMB, w=540, tam=70, tl=44, num=2), FI('A BOMBA', 1560, 360, c_, ('atrasar o programa', 'e dar o motivo que faltava'), co=AMB, w=540, tam=70, tl=44, num=3), IC('navio', 360, 680, a + .3, 170), IC('globo', 960, 680, b_ + .3, 170), IC('onda' if False else 'escudo', 1560, 680, c_ + .3, 170))
@P(I(215))
def i_gates(q): return BO('f_pentagono', q, .32), J(LT('O TERCEIRO MEDO, COM TODAS AS LETRAS', 960, 90, .4, tam=48, co=CIN), FI('ROBERT GATES', 960, 290, w(q, 213, 'Robert'), ('chefiou o Pentágono com Bush e com Obama',), co=GOV, w=1040, tam=78, tl=46, letra='#ffffff'), TI('2012', 300, 560, w(q, 214, '2012'), tam=130, co=AMB), FI('O AVISO', 1180, 620, w(q, 214, 'avisou'), ('um ataque tornaria', 'a bomba iraniana inevitável'), co=CIN, w=900, tam=60, tl=58))
@P(t0(217) - .24, 'real')
def i_escudos(q):
    m_ = MAPA(ORI, q, (44, 33, 28), (41, 33.2, 19), .5); a = w(q, 215, 'Hezbollah') - .8; b_ = w(q, 216, 'Bashar') - .8
    return m_, J(AcendePais(m_, 'LBN', a, co=(141, 135, 120), f=.7), AcendePais(m_, 'SYR', b_, co=(141, 135, 120), f=.6), Pin(m_, 'beirute', 'HEZBOLLAH', 30, 190, a, co=CIN, tam=50, sub='Israel mata o líder em 2024'), Pin(m_, 'damasco', 'SÍRIA', 260, -190, b_, co=CIN, tam=50, sub='o governo Assad cai em dezembro de 2024'), LT('OS ESCUDOS DO IRÃ CAÍRAM', 960, 130, w(q, 215, 'escudos'), tam=62, co=IRA_))
@P(I(218), 'real')
def i_defesa(q): return FR('f_defesa', q, (.5, .5, 1.02), (.5, .45, 1.18), .85), J(DT('2017', 'sistema de defesa antiaérea, em Teerã'), LT('ISRAEL ATINGE A DEFESA ANTIAÉREA DO IRÃ', 960, 700, w(q, 217, 'atingiram') - .4, tam=54, co=ISR), LT('PARA MUITOS ANALISTAS, O RISCO FICOU MENOR', 960, 812, w(q, 217, 'analistas') - .4, tam=52, co=CIN))
@P(I(221))
def i_resultado(q):
    a = w(q, 218, 'outros'); b_ = w(q, 219, 'dois'); c_, d_ = w(q, 219, 'Ormuz'), w(q, 219, 'guerra') ; e_ = w(q, 220, 'terceiro'); return BO('f_ormuz2', q, .26), J(FI('QUEM APOIA', 480, 220, .3, ('“os outros empurraram,', 'ele enfrentou”'), co=GOV, w=740, tam=60, tl=46, letra='#ffffff'), FI('QUEM CRITICA', 1440, 220, w(q, 219, 'critica') if False else q.i(219) + .1, ('“dois dos três medos', 'viraram realidade”'), co=CIN, w=740, tam=60, tl=46),
        FI('1. ORMUZ', 360, 560, b_, co=AMB, w=500, tam=66), CB('FECHOU', 360, 710, c_, tam=78), FI('2. A REGIÃO', 960, 560, b_ + .15, co=AMB, w=500, tam=66), CB('SE ESPALHOU', 960, 710, d_, tam=78), FI('3. A BOMBA', 1560, 560, b_ + .3, co=AMB, w=500, tam=66), CB('PERGUNTA ABERTA', 1560, 710, e_, tam=64, co=LAR))
# ================================================================ 10. O IRA
@P(I(222), 'real')
def j_ira(q): return FR('f_teera2', q, (.5, .5, 1.02), (.5, .45, 1.1), .85), J(DT('2018', 'Teerã'), TI('E O IRÃ?', 960, 560, .3, tam=180))
@P(I(226))
def j_vidas(q):
    a = w(q, 223, 'três'); b_ = w(q, 224, 'sete'); c_ = w(q, 225, 'metade') - .3; return NOITE(), J(LT('AS VIDAS', 960, 120, .1, tam=72), Anim(barras([(a, 'MINISTÉRIO DA SAÚDE DO IRÃ', 3500, IRA_, '3.500'), (b_, 'GRUPO DE DIREITOS HUMANOS, SÓ ATÉ O COMEÇO DE ABRIL', 7600, AMB, '+7.600')], x0=260, y0=290, w=1400, hb=110, vao=100, maxv=8200.)), LT('QUASE METADE ERAM CIVIS', 960, 740, c_, tam=66, sub='em outro levantamento independente', ts=.54, co='#ff7b66'))
@P(I(228), 'real')
def j_economia(q):
    a = w(q, 226, 'milhão') - .2; b_ = w(q, 227, 'zero') - .3; c_ = w(q, 227, 'moeda'); d_ = w(q, 227, 'inflação'); return Passa((0, BO('f_petro1', q, .38)), (c_ - .1, FR('f_rial', q, (.5, .5, 1.02), (.5, .5, 1.25), .42, .6))), J(LT('A ECONOMIA', 960, 120, .1, t1=c_ - .1, tam=72), LT('PETRÓLEO EXPORTADO POR MAR', 960, 250, w(q, 226, 'exportações'), t1=c_ - .1, tam=52), Num(lambda t: 1.8 if t < b_ else max(0., 1.8 * (1 - (t - b_) / .8)), 960, 470, a, c_ - .1, tam=210, sub='MILHÃO DE BARRIS POR DIA', subtam=.22, fmt=lambda n: f'{n:.1f}'.replace('.', ',') if n > .05 else '0'), LT('PRATICAMENTE ZERO EM DEZEMBRO, SEGUNDO O FMI', 960, 800, b_ + .5, t1=c_ - .1, tam=52, co=CIN), LT('A MOEDA DERRETEU', 960, 400, c_, tam=80), LT('A INFLAÇÃO DISPAROU', 960, 580, d_, tam=80, co=VRM))
@P(I(229))
def j_poder(q): return BO('f_santuario', q, .32), J(LT('O PODER', 960, 110, .1, tam=72), FI('ALI KHAMENEI', 540, 350, w(q, 228, 'perdeu'), ('morto em fevereiro de 2026',), co=IRA_, w=740, tam=70, tl=46, letra='#ffffff', giro=-1.5), FI('MOJTABA KHAMENEI', 1380, 350, w(q, 228, 'Pode', 2), ('destino desconhecido',), co=CIN, w=740, tam=66, tl=46, giro=1.5), LT('O REGIME, ATÉ AQUI, CONTINUA DE PÉ', 960, 680, w(q, 228, 'continuou') - .6, tam=68, co=IRA_))
@P(I(231), 'real')
def j_gente(q):
    b_ = q.i(230); return Passa((0, FR('f_teera3', q, (.5, .5, 1.02), (.5, .55, 1.15), .7)), (b_ - .1, FR('f_26c', q, (.54, .44, 1.10), (.52, .44, 1.24), .9))), J(DT('2008', 'Teerã', .1, b_ - .15), DT('7 ABR 2026', 'resgate em Teerã', b_), LT('A POPULAÇÃO, ESPREMIDA NO MEIO', 960, 640, w(q, 229, 'população'), t1=b_ - .15, tam=62), LT('DE UM LADO, O GOVERNO QUE ATIROU EM MANIFESTANTES', 960, 800, w(q, 229, 'governo'), t1=b_ - .15, tam=50, co=IRA_), LT('DO OUTRO, BOMBAS ESTRANGEIRAS', 960, 800, w(q, 230, 'outro') + .1, tam=60, co=GOV))
@P(I(232), 'real')
def j_convoca(q): return FR('f_26f', q, (.54, .44, 1.10), (.57, .43, 1.24), .8), J(DT('7 ABR 2026', 'limpeza dos escombros em Teerã'), LT('TRUMP CONVOCOU OS IRANIANOS A DERRUBAR O GOVERNO', 960, 690, w(q, 231, 'convocar'), tam=52, co=GOV), LT('ATÉ AGORA, NÃO ACONTECEU', 960, 800, w(q, 231, 'Até'), tam=58))
# ================================================================ 11. MUNDO E BRASIL
@P(I(235), 'real')
def k_vizinhos(q):
    m_ = MAPA(ORI, q, (44, 31, 36), (39, 32.6, 20), .5); a = w(q, 233, 'quatro'); b_ = w(q, 234, 'dezenas'); return m_, J(AcendePais(m_, 'IRN', .1, t1=q.i(233), co=VERD, f=.3), LT('NUNCA FICOU SÓ NO IRÃ', 960, 150, .3, t1=q.i(233), tam=62), AcendePais(m_, 'LBN', q.i(233), co=(242, 178, 51), f=.6), AcendePais(m_, 'ISR', q.i(234), co=OSSO, f=.6), Pin(m_, 'beirute', 'LÍBANO', 210, -150, q.i(233) + .2, tam=54), LT('LÍBANO: MAIS DE 4.300 MORTOS', 960, 690, a - .3, tam=60), LT('ISRAEL: DEZENAS DE MORTOS DESDE FEVEREIRO', 960, 800, b_, tam=56, co=ISR))
@P(I(237), 'real')
def k_mar(q): return FR('f_petro2', q, (.45, .5, 1.02), (.4, .5, 1.25), .8), J(DT('ARQUIVO', 'petroleiro no Golfo, 2004'), LT('25 MARINHEIROS MORTOS, PELO MENOS', 960, 680, w(q, 235, 'vinte'), tam=64, sub='em torno de Ormuz, até novembro, segundo a ONU', ts=.54), LT('GENTE QUE SÓ ESTAVA TRABALHANDO', 960, 826, w(q, 236, 'trabalhando') - .6, tam=46, co=CIN))
@P(I(239), 'real')
def k_eua(q):
    b_ = w(q, 238, 'quarenta') - .2; return FR('f_pentagono', q, (.5, .5, 1.02), (.5, .55, 1.25), .65), J(DT('2010', 'o Pentágono'), LT('PELO MENOS 20 AMERICANOS MORTOS', 960, 300, w(q, 237, 'vinte'), tam=58, co=GOV), LT('E CENTENAS DE FERIDOS', 960, 410, w(q, 237, 'centenas'), tam=52, co=GOV), Num(ate(0, 47, b_, b_ + .8), 960, 590, b_, tam=170, sub='DE CUSTO DIRETO, ATÉ MEADOS DE OUTUBRO', subtam=.22, fmt=lambda n: f'+ US$ {int(round(n))} BILHÕES'), LT('ESTIMATIVA DO PENTÁGONO AO CONGRESSO', 960, 826, w(q, 238, 'estimativa'), tam=44, co=CIN))
@P(P0('t10'))
def k_barril(q):
    a = w(q, 240, 'cinco'); b_ = w(q, 240, 'noventa') - .3; return NOITE(), J(LT('E O PETRÓLEO', 960, 120, .1, tam=68), LT('NA VÉSPERA, SÓ COM O MEDO', 560, 300, w(q, 240, 'véspera'), tam=50), Num(lambda t: 5, 560, 480, a, tam=210, sub='NUM DIA', subtam=.22, fmt=lambda n: '+5%'), Num(ate(80, 90, b_, b_ + .6), 1380, 480, b_, tam=210, sub='O BARRIL, PERTO DISSO', subtam=.22, fmt=lambda n: f'US$ {int(round(n))}'), LT('O MERCADO REABRE NO DOMINGO À NOITE', 960, 790, w(q, 241, 'reabre'), tam=56, co=CIN))
TOON('t10')
@P(I(244), 'real')
def k_tem(q):
    a, b_, c_ = w(q, 243, 'diesel'), w(q, 243, 'comida'), w(q, 243, 'lado') - .3; return BO('f_estrada', q, .38), J(*[FI(n, 360 + i * 600, 450, tt, co=AMB, w=530, tam=s_, giro=(-2, 1, 2)[i]) for i, (n, tt, s_) in enumerate((('DIESEL', a, 100), ('COMIDA', b_, 100), ('UM LADO MENOS ÓBVIO', c_, 56)))])
@P(I(245), 'real')
def k_diesel(q): return FR('f_posto', q, (.4, .5, 1.02), (.3, .5, 1.25), .7), J(DT('2023', 'posto em Mato Grosso'), Num(ate(0, 20, w(q, 244, '20'), w(q, 244, '20') + .6), 520, 440, w(q, 244, '20'), tam=210, sub='O DIESEL, EM 3 SEMANAS', subtam=.2, fmt=lambda n: f'+{int(round(n))}%'), Num(lambda t: 6, 1430, 440, w(q, 244, 'gasolina'), tam=150, sub='A GASOLINA', subtam=.26, fmt=lambda n: 'QUASE 6%'), LT('SEGUNDO A ANP', 960, 790, w(q, 244, 'ANP'), tam=52, co=CIN))
@P(I(246), 'real')
def k_frete(q): return FR('f_caminhao', q, (.5, .5, 1.02), (.55, .55, 1.25), .85), J(DT('2014', 'divisa entre DF e Goiás'), LT('DIESEL É CAMINHÃO', 960, 560, .2, tam=64), LT('CAMINHÃO É FRETE', 960, 680, w(q, 245, 'frete'), tam=64), LT('FRETE ESTÁ NO PREÇO DE QUASE TUDO', 960, 800, w(q, 245, 'preço') - .5, tam=64))
@P(I(248), 'real')
def k_adubo(q):
    a = w(q, 246, 'oitenta'); b_ = w(q, 247, 'terço') - .3; return FR('f_soja', q, (.5, .5, 1.02), (.6, .5, 1.22), .7), J(DT('2009', 'colheita de soja em Rondonópolis, MT'), LT('O BRASIL IMPORTA PELO MENOS 80% DO ADUBO', 960, 640, a - .5, tam=58), LT('CERCA DE 1/3 DA UREIA VEIO DO IRÃ E DOS VIZINHOS', 960, 790, b_, tam=54, sub='importação de 2025', ts=.56, co=IRA_))
@P(I(250), 'real')
def k_bolsos(q):
    a = w(q, 248, 'Petrobras') - .6; b_ = w(q, 249, 'ganha'); c_ = w(q, 249, 'perde'); d_ = w(q, 249, 'Quem'); return BO('f_refinaria', q, .42, 5.), J(FI('UM BOLSO GANHA', 540, 360, a, ('Petrobras e governo,', 'com os royalties'), co=VDE, w=760, tam=64, tl=50, letra='#ffffff', giro=-1.5), FI('O OUTRO PERDE', 1380, 360, c_, ('quem abastece', 'e quem vai ao mercado'), co=VRM, w=760, tam=64, tl=50, letra='#ffffff', giro=1.5), LT('QUEM SENTE PRIMEIRO É O SEGUNDO', 960, 760, d_, tam=60))
@P(I(252), 'real')
def k_itamaraty(q): return FR('f_itamaraty', q, (.5, .5, 1.02), (.55, .5, 1.2), .5), J(DT('2008', 'Palácio Itamaraty, em Brasília'), LT('A POSIÇÃO DO BRASIL', 960, 220, .2, tam=58), FI('FEVEREIRO DE 2026', 540, 520, w(q, 250, 'fevereiro'), ('o Itamaraty condena o ataque,', 'feito em meio a negociações'), co=VDE, w=800, tam=60, tl=46, letra='#ffffff', giro=-1.3), FI('1º DE JANEIRO DE 2027', 1400, 520, w(q, 251, 'ataque'), ('sem nota até o fechamento', 'deste vídeo'), co=CIN, w=760, tam=58, tl=46, giro=1.3))
# ================================================================ 12. E AGORA
@P(I(253))
def l_portas(q): return NOITE(), J(Anim(portas((99, 99, 99))))
@P(I(256), 'real')
def l_escalada(q):
    b_ = w(q, 254, 'Trump'); return Passa((0, Tela2(NOITE(), portas((.3, 99, 99)))), (b_ - .1, FR('f_sassan', q, (.5, .5, 1.05), (.55, .45, 1.25), .75))), J(DT('18 ABR 1988', 'plataforma iraniana atacada pelos EUA', b_), LT('O AVISO DE TRUMP', 960, 540, b_ + .2, tam=52, co=GOV), LT('SE O IRÃ ATACAR A ENERGIA DA REGIÃO,', 960, 650, w(q, 254, 'atacar') - .2, tam=52), LT('A ENERGIA E A ECONOMIA DELE SERÃO ANIQUILADAS', 960, 750, w(q, 254, 'economia') - .3, t1=q.i(255) - .05, tam=52), LT('E O IRÃ JÁ PROVOU QUE SABE REVIDAR', 960, 770, q.i(255), tam=58, co=IRA_))
@P(I(258))
def l_politica(q):
    b_ = w(q, 256, 'novo') + .2; c_ = w(q, 257, 'vetar'); d_ = w(q, 257, 'dois') - .3; return Passa((0, Tela2(NOITE(), portas((-9, .3, 99)))), (b_, BO('f_capitolio2', q, .30))), J(FI('O NOVO CONGRESSO', 960, 210, b_ + .1, ('promete votar o fim da guerra', 'já na primeira semana'), co=AMB, w=980, tam=66, tl=48), CB('O PRESIDENTE PODE VETAR', 960, 480, c_, tam=84, co=GOV), Num(lambda t: 1, 960, 660, d_, tam=170, sub='DOS VOTOS, NAS DUAS CASAS, PRA DERRUBAR O VETO', subtam=.24, fmt=lambda n: '2/3'))
@P(I(260))
def l_mesa(q):
    b_ = w(q, 258, 'Catar'); c_ = w(q, 259, 'exige'); d_ = w(q, 259, 'abriu'); e_ = w(q, 259, 'fechou'); return Passa((0, Tela2(NOITE(), portas((-9, -9, .3)))), (b_ - .1, BO('f_ormuz_noite', q, .5, 5.))), J(FI('CATAR E ARÁBIA SAUDITA', 540, 280, b_, ('pedem diálogo',), co=AMB, w=780, tam=58, tl=50, giro=-1.3), FI('IRÃ', 1400, 280, c_, ('antes, o fim do bloqueio',), co=IRA_, w=740, tam=66, tl=50, letra='#ffffff', giro=1.3), LT('A PORTA JÁ ABRIU 2 VEZES EM 2026', 960, 600, d_, tam=62), LT('E FECHOU 2 VEZES', 960, 740, e_, tam=62, co=VRM))
@P(I(261))
def l_qual(q): return NOITE(), J(Anim(portas((-9, -9, -9))))
# ================================================================ 13. FECHO
@P(I(262))
def m_dois(q): return Mesa(), J(LT('LEMBRA DOS DOIS NÚMEROS?', 960, 800, .15, tam=58), Anim(relogios(w(q, 261, 'Quarenta'), w(q, 261, 'Setenta'))))
@P(I(264))
def m_linha(q): return NOITE(), J(Anim(historia(ini79=w(q, 262, '1979'), ini53=w(q, 262, '1953'), y=390)), LT('RESPOSTA, PRA QUEM ATIRA', 560, 790, w(q, 263, 'resposta') - .2, tam=58), LT('AGRESSÃO, PRA QUEM RECEBE', 1390, 790, w(q, 263, 'agressão') - .2, tam=58, co=VRM))
@P(I(266), 'real')
def m_recado(q):
    b_ = q.i(265) - .1; c_ = w(q, 265, 'recado') - 1.1
    return Passa((0, VI('v_moab2003', VT['fim'], q, .8, (.5, .66, 1.06))), (b_, V27(10.69, q, 1.42 / max(c_ - b_, 1.4), 1.18)), (c_, V27(16.57, q, .7, 1.25, .51))), J(DT('2003', 'teste da bomba, nos Estados Unidos', .1, b_ - .1), LT('TESTADA PRA DAR UM RECADO', 960, 812, w(q, 264, 'recado') - .5, tam=60, t1=b_ - .1), CC27(b_ + .05), LT('QUASE 24 ANOS DEPOIS, O RECADO DE NOVO', 960, 812, b_ + .2, tam=58))
@P(I(267), 'real')
def m_pergunta(q):
    a = w(q, 266, 'recado'); b_ = w(q, 266, 'conta') - .8; return FR('f_26d', q, (.5, .5, 1.02), (.55, .5, 1.2), .6), J(DT('7 ABR 2026', 'Teerã'), TI('ENCERRA A BRIGA?', 960, 400, a, tam=130), TI('OU ENTRA NA CONTA?', 960, 620, b_, tam=130, co=AMB))
@P(TOTAL, 'fundo')
def m_fim(q):
    return Fim(Borra(FotoK(M('f_teera1'), (0, .5, .5, 1.05), (q.dur, .5, .5, 1.25)), 7., .40)), J(TI('EUA vs IRÃ', 560, 92, .15, 92, AMB), LT('CADA NÚMERO TEM FONTE NA DESCRIÇÃO', 1370, 92, w(q, 267, 'número'), tam=40, co=CIN), TI('PRA VOCÊ, ESSA GUERRA\nCOMEÇOU QUANDO?', 560, 690, w(q, 268, 'você') - .1, 66, '#ffffff'), LT('ME CONTA NOS COMENTÁRIOS', 560, 832, w(q, 268, 'conta'), tam=46), Preto(q.dur - .7, q.dur - .05))
