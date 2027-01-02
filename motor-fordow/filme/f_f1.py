CENA_ = {}   # plano -> cena da maquete
def P3(fim, cena, **m):
    """plano com a maquete: guarda a duracao e as marcas (hora no video) que o motor 3D vai usar"""
    def d(f):
        a = qd(_ult[0]) / FPS; C3[cena] = dict(dur=round(qd(fim) / FPS - a, 5), **{k: round(v - a, 3) for k, v in m.items()})
        def g(q): mq = Maq(cena, q); return mq, f(q, mq)
        g.__name__ = f.__name__; P(fim)(g); TIPO[f.__name__] = '3d'; CENA_[f.__name__] = cena; return f
    return d
L8 = 812; L7 = 724
# ================================================================ 1. GANCHO
@P3(I(2), 'voo')
def a_voo(q, m): return J(TI('O QUE TEM EMBAIXO', 960, 300, -1., tam=150, t1=4.3), TI('DESTA MONTANHA?', 960, 470, -1., tam=150, co=AMB, t1=4.3), DT('IRÃ', 'a uns 30 km da cidade de Qom', .5, q.i(1) - .1), Rot(lambda t: m.a('estrada', t), 'ESTRADA', -70, 150, w(q, 1, 'Estrada')), Rot(lambda t: m.a('galpao', t), 'GALPÃO', 190, 170, w(q, 1, 'galpão')))
@P3(I(5), 'corte', abre=p(2, 'embaixo', fim=True) + .15, entra=t0(4) - .1)
def a_corte(q, m):
    e = q.i(4) - .15
    return J(Cota(lambda t: m.a('crista', t), lambda t: m.a('teto', t), 'UNS 80 METROS', w(q, 3, 'oitenta'), e, dx=-270, dy=-10, sub='de rocha', tam=56), Cota(lambda t: m.a('pN', t), lambda t: m.a('pS', t), '250 METROS', w(q, 3, '250'), e, dy=92, tam=56, co='#9fd8e6'),
             DT('JUN 2025', 'o que tinha ali', q.i(4) + .1), LT('QUASE 3 MIL MÁQUINAS', 960, L8, w(q, 4, 'quase'), tam=72, sub='de enriquecer urânio', ts=.56), ESTI(p(2, 'embaixo', fim=True) - q.a + .5))
@P3(I(7), 'salao')
def a_nome(q, m):
    a = w(q, 5, 'Fordow'); b = w(q, 5, 'Naquele'); c_ = w(q, 5, 'alvo'); d_ = w(q, 6, 'estopim')
    return J(ESTI(), TI('FORDOW', 960, 400, a, tam=300, t1=b - .1), LT('OS EUA ENTRAM NA GUERRA', 960, 300, w(q, 5, 'Estados'), tam=72, sub='entre Israel e Irã, em junho de 2025', co=GOV, t1=d_ - .2), LT('O ALVO PRINCIPAL: FORDOW', 960, L8, c_, tam=72, t1=d_ - .2), TI('O ESTOPIM', 960, 380, d_, tam=230, co=AMB), LT('leitura nossa', 960, 560, d_ + .3, tam=46))
@P3(I(9), 'noite')
def a_noite(q, m): return J(DT('2 JAN 2027', 'madrugada de sábado, reconstrução', .1), LT('ESTADOS UNIDOS E ISRAEL', 960, L7, w(q, 7, 'Estados'), tam=70, sub='atacam o Irã de novo', ts=.56, t1=q.i(8) - .1), LT('FORDOW TAMBÉM', 960, L7, w(q, 8, 'Fordow'), tam=80, sub='segundo o próprio Irã', co=IRA_, ts=.54))
TOON('t00')
PULA(ABRE[1])
# ================================================================ 2. PROMESSA
@P3(I(13), 'raiox', rx=p(10, 'relevo') - .1, planta=p(11, 'planta') - .2, estima=p(12, 'estimativa') - .3)
def b_raiox(q, m):
    c_ = w(q, 12, 'estimativa')
    return J(LT('RELEVO DE VERDADE', 960, L8, w(q, 10, 'relevo'), tam=66, sub='medido por satélite', t1=q.i(11) - .1), LT('OS TÚNEIS', 960, L8, q.i(11) + .1, tam=66, sub='da planta do arquivo nuclear do próprio Irã', t1=q.i(12) - .1), Rot(lambda t: m.a('salao', t), 'SALÃO', 210, -170, p(11, 'planta') - q.a + .9, q.i(12) - .1), Rot(lambda t: m.a('norte', t), 'ENTRADA', -130, -150, p(11, 'planta') - q.a + 1.6, q.i(12) - .1),
             LT('ESTIMATIVA', 960, 790, c_, tam=96, sub='esta etiqueta marca o que não tem planta nem foto', ts=.42))
# ================================================================ 3. O SEGREDO
@P3(I(15), 'crista')
def c_anos(q, m): return J(LT('COMEÇO DOS ANOS 2000', 960, 250, w(q, 14, 'começo'), tam=72), LT('UMA OBRA SECRETA', 960, L7, w(q, 14, 'obra'), tam=76, sub='numa base da Guarda Revolucionária', ts=.54))
@P(I(16), 'real')
def c_onu(q): return FR('f_viena', q, (.55, .42, 1.05), (.5, .40, 1.2), .86), J(LT('AGÊNCIA NUCLEAR DA ONU', 960, 560, w(q, 15, 'agência'), tam=66, sub='em Viena, na Áustria', co=CIN), LT('NÃO FOI AVISADA', 960, 740, w(q, 15, 'obra') - .1, tam=60, co=VRM))
@P(I(17), 'real')
def c_olho(q):
    m_ = MAPA(IRAB, q, (52.6, 34.0, 15.), (51.6, 34.5, 10.), .42); return m_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.14), Pulsa(m_, 'fordow', .5), Pin(m_, 'fordow', 'FORDOW', 150, -120, .7, tam=56), LT('A ESPIONAGEM JÁ SABIA', 960, L8, w(q, 16, 'espionagem'), tam=62, co=CIN))
@P(I(19))
def c_carta(q):
    a = w(q, 17, 'carta'); b = q.i(18) + .05; c_ = w(q, 18, 'Estados')
    return Mesa(), J(dia('SET', 21, '2009', 470, 400, .5, 99., 1.15), FO('À AGÊNCIA DA ONU', 1000, 400, a, ('Temos mais uma usina', 'de enriquecimento.'), w=620, h=430, tam=52, giro=-2.), dia('SET', 25, '2009', 1530, 400, b, 99., 1.15), LT('ESTADOS UNIDOS · FRANÇA · REINO UNIDO', 960, 756, c_, tam=60, sub='mostram o segredo ao mundo', co=GOV))
@P(p(19, 'Na') - .14)
def c_2007(q): return Mesa(), J(FI('O IRÃ GARANTIU', 960, 400, w(q, 19, 'Irã'), ('a obra é recente, de 2007',), co=IRA_, w=980, tam=84, tl=58, letra='#ffffff'), CB('NÃO ERA', 960, 680, p(19, 'Não') - q.a - .02, tam=130), ZO(q.dur, 1.07))
@P(I(21), 'real')
def c_sat(q):
    d = Dupla(Sat('terreno/l2001_r.png', (0, 60, -40, 640), sat=1.), Sat('terreno/l2004_r.png', (0, 60, -40, 640), sat=1.), .05, q.i(20) + .05, 'SET 2001', 'OUT 2004'); c_ = w(q, 20, 'escavação')
    ps = lambda x, n: (1430 + (d.p[1].xy(x, n, 0)[0] - 960) * 800 / 1080, 440 + (d.p[1].xy(x, n, 0)[1] - 540) * 800 / 1080)
    return d, J(LT('NADA NA ENCOSTA', 490, 110, w(q, 19, 'não', 1) if False else p(19, 'aparece') - q.a - .5, tam=46, co=CIN), *[Mira(lambda t, a=a, b=b: ps(a, b), '', c_ + k * .2, r=46, co=AMB) for k, (a, b) in enumerate(((0, 82), (100, -160)))], LT('ESCAVAÇÃO', 1430, 110, c_, tam=46), ZO(q.dur, 1.045, c=(.5, .30)))
@P3(I(22), 'entrada')
def c_tunel(q, m): return J(DT('OUT 2009', 'os inspetores entram pela primeira vez', w(q, 21, 'Outubro')), LT('SÃO DOIS SALÕES', 960, L8, w(q, 21, 'dois'), tam=66), ESTI(1.))
@P3(I(24), 'arrancado')
def c_arranca(q, m): return J(ESTI(), LT('ARRANCANDO A TUBULAÇÃO', 960, L8, w(q, 22, 'arrancando'), tam=66, t1=q.i(23) - .1), LT('POR QUÊ?', 960, 230, w(q, 23, 'perguntam'), tam=90), LT('1 · EQUIPAMENTO MAIOR', 960, L8, w(q, 23, 'equipamento'), tam=64, sub='a resposta dos iranianos', co=IRA_))
@P3(I(25), 'balde', sobe=p(24, 'esquecido') - .15)
def c_teto(q, m): return J(ESTI(), LT('2 · PINTAR O TETO', 960, L8, w(q, 24, 'pintar'), tam=72, co=IRA_))
TOON('t01')
@P3(I(29), 'limpo', fantasma=p(26, 'cano', 2) + .1, apaga=t0(28) + .25)
def c_vazio(q, m): return J(ESTI(), LT('DUAS SEMANAS DEPOIS', 960, 240, .25, tam=70, t1=w(q, 26, 'cano', 2)), LT('O DESENHO DOS CANOS', 960, L8, w(q, 27, 'desenho'), tam=66, sub='mostra até onde iria o enriquecimento', t1=q.i(28) - .05), LT('URÂNIO PRA BOMBA', 960, 300, w(q, 28, 'urânio'), tam=90, sub='a desconfiança de vários inspetores', co=VRM, ts=.46))
@P(I(30), 'real')
def c_arquivo(q): return FR('f_teera1', q, (.5, .55, 1.05), (.5, .5, 1.22), .74), J(DT('TEERÃ', 'capital do Irã, foto de arquivo'), LT('O ARQUIVO NUCLEAR DO PAÍS', 960, L8, w(q, 29, 'arquivo'), tam=68, sub='levado por agentes de Israel, em 2018', co=ISR))
@P(I(31))
def c_papeis(q): return Mesa(), J(FO('PLANTA', 560, 420, .2, ('túneis', 'entradas', 'salão'), w=520, h=430, giro=-3), FO('RELATÓRIO', 1000, 400, .5, ('equipamento', 'prazos', 'meta'), w=520, h=430, giro=1.5), FO('FOTOS DA OBRA', 1430, 430, .8, ('dentro', 'da montanha'), w=520, h=430, giro=-1.5), LT('INSTITUTE FOR SCIENCE AND INTERNATIONAL SECURITY', 960, L8 + 10, w(q, 30, 'instituto'), tam=46, sub='Washington', co=CIN))
@P(I(32))
def c_ghadir(q): return Mesa(), J(FO('ARQUIVO NUCLEAR', 960, 395, .0, ('trazido de Teerã',), w=900, h=330, tam=92, giro=1.6), FO('AL GHADIR', 960, 400, w(q, 31, 'Al'), ('nome de código da obra',), w=900, h=330, tam=92, giro=-1.2), ZO(q.dur, 1.07), LT('A META: 1 OU 2 BOMBAS POR ANO', 960, 770, w(q, 31, 'meta'), tam=74, sub='material pra isso, segundo os papéis', co=VRM))
@P(I(33), 'real')
def c_planta(q):
    s = Sat('terreno/antes_2025-06-20_r.png', (0, 350, -118, 540), (q.dur, 350, -118, 470), ganho=.85, sat=1.); e = w(q, 32, 'entradas'); a = w(q, 32, 'planta')
    return s, J(DT('JUN 2025', 'foto de satélite'), LT('O IRÃ DIZ: É FALSO', 960, L8, w(q, 32, 'falso') - .3, tam=70, co=IRA_, t1=a - .05), Planta(s, a, 1.5), LT('A PLANTA BATE COM AS ENTRADAS', 960, L8 + 10, e, tam=58), *[Mira(lambda t, k=k: s.xy(*REDE_[k][-1], t), '', e + i * .18, r=40, co=AMB) for i, k in enumerate(('norte', 'oeste2', 'sul', 'leste'))])
# ================================================================ 4. POR DENTRO
@P3(I(35), 'boca')
def d_boca(q, m): return J(LT('DA PLANTA', 960, 190, w(q, 33, 'curvas'), tam=70, sub='as curvas e o tamanho', co=VDE, t1=q.i(34) - .1), LT('ESTIMATIVA', 960, 190, q.i(34) + .1, tam=70, sub='cor, luz, cano e o lugar exato dos poços'))
@P3(I(36), 'tunel')
def d_tunel(q, m): return J(ESTI(), LT('CURVAS DE PROPÓSITO', 960, L8, w(q, 35, 'curva'), tam=62, t1=w(q, 35, 'bolsões')), LT('BOLSÕES SEM SAÍDA', 960, L8, w(q, 35, 'bolsões'), tam=66))
@P3(I(37), 'bolsao', explode=p(36, 'explode') - .05, chega=p(36, 'bolsão') - .1, morre=p(36, 'morre') + .1)
def d_bolsao(q, m): return J(Rot(lambda t: m.a('porta', t), 'A PORTA', -60, -150, .25, w(q, 36, 'pancada') + .4), Rot(lambda t: m.a('bolsao', t), 'O BOLSÃO', 190, -140, w(q, 36, 'bolsão') - .3, sub='a pancada de ar morre aqui', co='#ff9a4a'))
@P3(I(38), 'chegada')
def d_chega(q, m): return J(ESTI(), LT('250 METROS DE COMPRIMENTO', 960, 690, w(q, 37, '250'), tam=64), LT('13 METROS DE LARGURA', 960, 820, w(q, 37, '13'), tam=64))
@P3(I(39), 'campos', entra=p(38, 'mais') - .2)
def d_campos(q, m): return J(ESTI(), LT('MAIS DE DOIS CAMPOS DE FUTEBOL', 700, 720, w(q, 38, 'dois'), tam=64, sub='no comprimento, em fila'))
@P3(I(40), 'centri')
def d_centri(q, m): return J(ESTI(), TI('CENTRÍFUGAS', 960, 230, w(q, 39, 'centrífugas'), tam=170, t1=w(q, 39, 'Por')), LT('POR FORA: UM TUBO PARADO', 960, L8, w(q, 39, 'tubo'), tam=64))
@P3(p(40, 'As') - .18, 'rotor')
def d_rotor(q, m): return J(Rot(lambda t: m.a('fora', t), 'TUBO DE FORA', -250, -60, .35, sub='parado', co=CIN), Rot(lambda t: m.a('dentro', t), 'TUBO DE DENTRO', 290, 40, w(q, 40, 'outro'), sub='na velocidade do som, ou mais'))
class Silhueta:
    """gente de escala: contorno de uma pessoa de 1,75 m, do pe a cabeca, nos pontos da maquete"""
    def __init__(s, pe, cab, t0): s.p = (pe, cab, t0)
    def __call__(s, im, t):
        pe, cab, t0 = s.p
        if t < t0: return im
        (x, y), (_, y1) = pe(t), cab(t); h = y - y1; a = min(1., (t - t0) / .35)
        def f(c, _t):
            k = h / 1.75; c.translate(x, y); c.scale(k, -k); c.set_line_join(C.LINE_JOIN_ROUND); c.arc(0, 1.61, .115, 0, TAU); c.close_path(); c.new_sub_path(); c.move_to(-.055, 1.50); c.curve_to(-.10, 1.45, -.235, 1.45, -.245, 1.33); c.line_to(-.285, .80); c.curve_to(-.285, .74, -.215, .74, -.21, .80); c.line_to(-.175, 1.22); c.line_to(-.165, .86); c.line_to(-.155, .06); c.curve_to(-.155, 0, -.035, 0, -.035, .06); c.line_to(-.005, .78); c.line_to(.005, .78); c.line_to(.035, .06); c.curve_to(.035, 0, .155, 0, .155, .06); c.line_to(.165, .86); c.line_to(.175, 1.22); c.line_to(.21, .80); c.curve_to(.215, .74, .285, .74, .285, .80); c.line_to(.245, 1.33); c.curve_to(.235, 1.45, .10, 1.45, .055, 1.50); c.close_path(); c.set_source_rgba(.05, .09, .12, .80 * a); c.fill_preserve(); c.set_source_rgba(1., .78, .18, a); c.set_line_width(.014); c.stroke(); c.identity_matrix()
        return Anim(f)(im, t)
@P3(I(41), 'pessoa')
def d_pessoa(q, m): return J(ESTI(), Silhueta(lambda t: m.a('pe', t), lambda t: m.a('cab', t), .25), LT('A ALTURA DE UMA PESSOA', 960, 120, w(q, 40, 'altura'), tam=62, sub='as mais antigas'))
@P3(I(44), 'giro', separa=p(41, 'giro'), leve=p(42, 'leve') - .1, fila=p(43, 'fila') - .5)
def d_giro(q, m):
    f_ = w(q, 43, 'Por')
    return J(LT('O URÂNIO ENTRA COMO GÁS', 960, L8, w(q, 41, 'urânio'), tam=62, t1=w(q, 41, 'parte')), Rot(lambda t: m.a('parede', t), 'PARTE PESADA', -330, -60, w(q, 41, 'pesada'), f_, sub='vai pra parede', co='#6fb4ff'), Rot(lambda t: m.a('meio', t), 'PARTE LEVE', 400, 50, w(q, 42, 'leve'), f_, sub='é a que interessa', co='#ffb43a'), LT('ÀS CENTENAS, EM FILA', 960, L8, w(q, 43, 'centenas'), tam=68))
def pct(t5, t90, t60, t83=None, y=420):
    """regua de enriquecimento: usina 3 a 5, Fordow 60, bomba 90 (e as particulas de 83,7)"""
    x0, wd, h = 190, 1540, 96; X = lambda v: x0 + wd * v / 100
    def f(c, t):
        a = sv(0, .3, t); redondo(c, x0, y, wd, h, 10); rgba(c, '#0e0d0c', .80 * a); c.fill_preserve(); rgba(c, '#ffffff', .35 * a); c.set_line_width(3); c.stroke(); v = max(5 * sv(t5, t5 + .5, t), 60 * sv(t60, t60 + 1.0, t))
        g = C.LinearGradient(x0, 0, x0 + wd, 0); g.add_color_stop_rgba(0, .18, .55, .34, 1); g.add_color_stop_rgba(.5, .95, .70, .20, 1); g.add_color_stop_rgba(1, .77, .20, .17, 1); redondo(c, x0, y, max(3, wd * v / 100), h, 10); c.set_source(g); c.fill()
        for p_, tt, n, l, co, ali, lado in ((5, t5, '3 A 5%', 'USINA DE ENERGIA', '#7fd1a0', -1, -1), (60, t60, '60%', 'FORDOW', AMB, 0, -1), (90, t90, '90%', 'BOMBA', '#ff8a7d', 0, -1)) + (((83.7, t83, '83,7%', 'PARTÍCULAS, EM 2023', '#ffd9a0', 0, 1),) if t83 else ()):
            b = sv(tt, tt + .3, t)
            if b <= 0: continue
            x = X(p_); rgba(c, '#ffffff', b); c.set_line_width(5); c.move_to(x, y - (30 if lado < 0 else 0)); c.line_to(x, y + h + (30 if lado > 0 else 0)); c.stroke(); xx = x if ali == 0 else x0
            if lado < 0: tx(c, n, xx, y - 156, 116, co, ali=ali, contorno='#0e0d0c', w=10, a=b); tx(c, l, xx, y - 66, 46, '#ffffff', ali=ali, contorno='#0e0d0c', w=8, a=b)
            else: tx(c, n, xx, y + h + 100, 116, co, ali=ali, contorno='#0e0d0c', w=10, a=b); tx(c, l, xx, y + h + 186, 46, '#ffffff', ali=ali, contorno='#0e0d0c', w=8, a=b)
    return f
@P(I(46), 'real')
def d_pct(q): return BO('f_cascata', q, .30, 7., (1.05, 1.18)), J(LT('QUANTO TEM DA PARTE LEVE', 960, 130, w(q, 44, 'porcentagem'), tam=56), Anim(pct(w(q, 44, 'três'), w(q, 44, 'Bomba'), w(q, 45, 'sessenta') - .5)))
@P(I(47), 'real')
def d_part(q): return BO('f_cascata', q, .30, 7., (1.18, 1.28)), J(Anim(pct(-9., -9., -9., w(q, 46, '83,7'))), LT('O IRÃ: FOI OSCILAÇÃO, SEM QUERER', 620, 800, w(q, 46, 'Irã'), tam=54, co=IRA_))
class Placar:
    """quantos dos 16 conjuntos ja acenderam, lido do proprio 3D"""
    def __init__(s, m, x, y, t1): s.m, s.p = m, (x, y, t1)
    def __call__(s, im, t):
        x, y, t1 = s.p
        if t > t1: return im
        n = int(s.m.n('n', t)); im = np.ascontiguousarray(im); im = cola(im, tit(str(n), 230, AMB), x, y, 1.); return cola(im, tit('DE 16 CONJUNTOS', 54, '#ffffff', '#0e0d0c', FC), x, y + 168, 1.)
def nove(ta, tb):
    """nove discos que acendem um a um: material pra nove bombas em tres semanas (21 dias)"""
    def f(c, t):
        a = sv(ta, ta + .3, t); k = int(lp(ta + .1, tb, t) * 9 + 1e-6)
        for i in range(9): x = 960 + (i - 4) * 150; c.arc(x, 620, 54, 0, TAU); rgba(c, AMB if i < k else '#0e0d0c', a * (1. if i < k else .75)); c.fill_preserve(); rgba(c, '#ffffff', a * .85); c.set_line_width(4); c.stroke(); tx(c, str(i + 1), x, 622, 58, TIN if i < k else '#8d8778', a=a)
    return f
@P3(I(49), 'conta', ini=p(47, 'dezesseis') - .4, cheio=p(47, 'montados', fim=True) + .5, nove=t0(48) + .1)
def d_conta(q, m):
    a = w(q, 47, '2.780'); b = q.i(48)
    return J(ESTI(1., b), Placar(m, 330, 300, a - .05), Num(ate(0, 2780, a, a + .9), 560, 330, a, b, tam=230, sub='MÁQUINAS, EM JUNHO DE 2025', subtam=.24), VEU(.45, b), Anim(nove(w(q, 48, 'nove') - .3, p(48, 'semanas', fim=True) - q.a)), LT('A CONTA DO INSTITUTO DE WASHINGTON', 960, 230, b + .25, tam=56, co=CIN), LT('COM O URÂNIO QUE O IRÃ JÁ TINHA', 960, 420, w(q, 48, 'com') - .1, tam=62, t1=w(q, 48, 'material') - .1), LT('MATERIAL PRA 9 BOMBAS EM 3 SEMANAS', 960, 420, w(q, 48, 'material'), tam=72))
@P(I(50), 'real')
def d_material(q): return FR('f_capitolio2', q, (.5, .5, 1.04), (.5, .45, 1.18), .62), J(LT('MATERIAL NÃO É BOMBA PRONTA', 960, 300, .2, tam=74), DT('WASHINGTON', 'foto de arquivo'), LT('O IRÃ NÃO ESTÁ FABRICANDO UMA', 960, L7, w(q, 49, 'Irã'), tam=70, sub='serviços de inteligência dos EUA, em março de 2025', co=GOV))
@P(I(51), 'real')
def d_pacifico(q): return FR('f_natanzrua', q, (.5, .55, 1.04), (.42, .5, 1.2), .80), J(DT('2022', 'rua da usina de Natanz'), LT('“PROGRAMA PACÍFICO”', 960, 690, w(q, 50, 'pacífico') - .2, tam=72, sub='o que o Irã sempre disse', co=IRA_), LT('ENTERRADA POR MEDO DE ATAQUE', 960, 832, w(q, 50, 'medo') - .2, tam=52, co=IRA_))
@P(I(52), 'real')
def d_caine(q): return BO('f_pentagono', q, .42, 6.), J(FI('GENERAL DAN CAINE', 960, 300, .35, ('chefe militar dos Estados Unidos',), co=GOV, w=980, tam=78, tl=46, t1=w(q, 51, 'ninguém') - .1, letra='#ffffff'), CT('Ninguém constrói um bunker com centrífugas, dentro de uma montanha, pra fim pacífico.', 'GENERAL DAN CAINE', 960, 430, w(q, 51, 'ninguém'), quando='em resumo, 26/6/2025', co=GOV, w=1380, tam=72, aspas=False))
# ================================================================ 5. O ESTOPIM
@P3(I(53), 'lado')
def e_vira(q, m): return J(TI('O ESTOPIM', 960, 400, w(q, 52, 'estopim'), tam=240, co=AMB))
@P(p(53, 'Mas') - .15, 'real')
def e_junho(q):
    m_ = MAPA(IRAB, q, (52.6, 33.4, 17.), (52.2, 33.6, 14.), .46); return m_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.14), Pulsa(m_, 'natanz', w(q, 53, 'Israel'), ISR), Pulsa(m_, 'isfahan', w(q, 53, 'Israel') + .3, ISR), Pulsa(m_, 'teera', w(q, 53, 'Israel') + .6, ISR), Pin(m_, 'natanz', 'NATANZ', 150, -60, w(q, 53, 'Israel'), tam=46, co=ISR), Pin(m_, 'isfahan', 'ISFAHAN', -190, -30, w(q, 53, 'Israel') + .3, tam=46, co=ISR), Pin(m_, 'teera', 'TEERÃ', -170, 50, w(q, 53, 'Israel') + .6, tam=46, co=ISR), DT('JUN 2025'), LT('ISRAEL ATACA O PROGRAMA NUCLEAR', 960, L8, w(q, 53, 'bombardeia'), tam=62, co=ISR))
@P3(I(55), 'arranha', b1=p(53, 'arranha') - .1, b2=p(53, 'arranha') + .55, b3=p(53, 'arranha') + 1.15)
def e_arranha(q, m): return J(ESTI(), LT('FALTAVA A BOMBA CERTA', 960, 590, w(q, 54, 'bomba'), tam=66), LT('E UM AVIÃO PRA CARREGAR', 960, 716, w(q, 54, 'avião'), tam=66))
@P(I(56), 'real')
def e_so(q): return VI('v_b2hammer', 1.0, q, 1., (.5, .48, 1.06)), J(DT('JUN 2025', 'base de Whiteman, nos EUA'), LT('ESTADOS UNIDOS', 960, L8, w(q, 55, 'país') + .1, tam=84, co=GOV))
@P(I(58))
def e_cofre(q):
    a = w(q, 56, '2009'); b = w(q, 57, 'viu'); c_ = w(q, 57, 'quinze')
    return Passa((0, BO('f_pentagono', q, .40, 7.)), (b - .35, Mesa())), J(LT('JÁ SE PREPARAVA FAZIA TEMPO', 960, 300, .3, tam=70, co=GOV, t1=a - .1), LT('UM ANALISTA MILITAR', 960, 420, w(q, 56, 'analista'), tam=84, co=GOV, t1=w(q, 56, 'sala') - .05), LT('UMA SALA-COFRE', 960, 420, w(q, 56, 'sala'), tam=84, co=GOV, t1=b - .4), SO2('v_relevo', 500, 478, b - .1, w=700, h=520, giro=-3.), SO2('v_sat01', 1040, 450, b + .55, w=610, h=480, giro=2.5), SO2('v_sat04', 1470, 505, b + 1.2, w=570, h=450, giro=-2.), ZO(q.dur, 1.06, b - .3), DT('2009', 'uma sala-cofre, nos Estados Unidos', a, b - .45), DT('2009', 'reconstrução, com satélite civil', b - .25), LT('MAIS DE 15 ANOS ESTUDANDO ESTE LUGAR', 960, L8 + 18, c_, tam=62, sub='dois analistas militares americanos', co=GOV))
@P3(I(60), 'ventila', acende=p(58, 'ventilação') - .05)
def e_ventila(q, m):
    e = q.i(59); return J(Rot(lambda t: m.a('rocha', t), 'A ROCHA', 210, -130, w(q, 58, 'rocha'), e), Rot(lambda t: m.a('salao', t), 'A OBRA', 250, 210, w(q, 58, 'obra'), e), Rot(lambda t: m.a('poco1', t), 'A VENTILAÇÃO', -250, -110, w(q, 58, 'ventilação'), sub='poços de ar', co='#ff9a4a'), LT('DAVA PRA ENTRAR POR ALI', 960, L8, w(q, 59, 'ali') - .5, tam=70, co=LAR), ESTI(.2))
@P(p(60, 'Levavam') - .15, 'real')
def e_b2(q):
    b = w(q, 60, 'dezoito') - .1
    return Passa((0, VI('v_b2hammer', 9.0, q, 1., (.5, .5, 1.08))), (b, VI('v_b2mop', 26.2, q, .8, (.5, .5, 1.02)))), J(DT('JUN 2025', 'os B-2 da missão, antes de decolar', .1, b - .1), DT('ARQUIVO', 'um B-2 em voo', b + .1), LT('6 BOMBARDEIROS B-2', 960, L7, w(q, 60, 'seis'), tam=78, co=GOV, t1=b - .1), LT('18 HORAS DE VOO', 960, L7, b + .1, tam=84, co=GOV))
@P(I(62), 'real')
def e_gbu(q):
    a = q.i(61) - .05; b = w(q, 61, 'furar') - .2
    return Passa((0, VI('v_mop', .3, q, .8, (.5, .5, 1.04))), (a, VI('v_moptest', 20.0, q, 1., (.5, .46, 1.5))), (b, VI('v_moptest', 37.0, q, 1.2, (.5, .44, 1.45)))), J(DT('TESTE', 'a GBU-57, nos Estados Unidos'), LT('GBU-57', 960, L7, .3, tam=100, t1=a - .05), LT('QUASE 14 TONELADAS', 960, L7, w(q, 61, 'catorze'), tam=78, t1=b), LT('FURA ROCHA E ABRE O TETO DO TÚNEL', 960, L8, b + .15, tam=60))
_bb = p(63, 'buraco') - .25
@P3(I(64), 'poco', tampa=p(62, 'tampado') - .2, b1=p(62, 'arrancou') - .05, desce=t0(63) + .1, b2=_bb + .2, b3=_bb + 1.05, b4=_bb + 1.9, b5=_bb + 2.75)
def e_poco(q, m):
    c_ = p(62, 'arrancou') - q.a; g = [_bb - q.a + .2 + .85 * i for i in range(4)]
    return J(ESTI(), LT('SEGUNDO O PENTÁGONO', 960, 130, .2, tam=52, co=GOV, t1=w(q, 62, 'Irã')), Rot(lambda t: m.a('tampa', t), 'TAMPA DE CONCRETO', 330, -110, w(q, 62, 'tampado') + .1, c_ - .1), LT('1ª: ARRANCA A TAMPA', 960, L8, c_ - .1, tam=66, t1=q.i(63)), *[LT(f'{i + 2}ª: BURACO ABAIXO', 960, L8, x, tam=66, t1=g[i + 1] if i < 3 else w(q, 63, 'sexta') - .05) for i, x in enumerate(g)], LT('MAIS DE 1.000 km/h', 1540, 250, w(q, 63, 'mil'), tam=58, t1=w(q, 63, 'sexta') - .05), LT('6ª: RESERVA', 960, L8, w(q, 63, 'sexta'), tam=66, co=CIN))
@P3(I(65), 'dois')
def e_dois(q, m): return J(ESTI(), Rot(lambda t: m.a('poco1', t), '6 BOMBAS', -280, -30, w(q, 64, 'Seis') + .2, tam=60), Rot(lambda t: m.a('poco2', t), '6 BOMBAS', 290, -30, w(q, 64, 'cada'), tam=60), LT('12 NO TOTAL', 960, L8, w(q, 64, 'Doze'), tam=92))
@P3(I(66), 'onda', bate=p(65, 'pressão') + .25, rede=p(65, 'corre') - .08)
def e_onda(q, m): return J(ESTI(), TI('A PRESSÃO', 960, 250, w(q, 65, 'pressão'), tam=190, t1=p(65, 'parede') - q.a))
@P(I(68), 'real')
def e_ditos(q): return Borra(Sat('terreno/depois_2025-07-05_r.png', (0, 380, -250, 420), (q.dur, 380, -250, 360), sat=1.), 7., .55), J(FI('TRUMP', 400, 400, w(q, 66, 'Trump'), ('“totalmente', 'aniquilada”'), co=GOV, w=540, tam=78, tl=60, letra='#ffffff'), FI('AGÊNCIA DA ONU', 960, 400, w(q, 66, 'chefe'), ('quase todo o', 'equipamento', 'sensível destruído'), co=CIN, w=540, tam=62, tl=54), FI('CHANCELER DO IRÃ', 1520, 400, w(q, 67, 'chanceler'), ('instalação', '“destruída”'), co=IRA_, w=540, tam=62, tl=60, letra='#ffffff'), DT('JUN A SET 2025'))
TOON('t02')
# ================================================================ 6. O QUE SOBROU
@P(I(70), 'real')
def r_insp(q): return FR('f_insp1', q, (.5, .5, 1.04), (.5, .55, 1.3), .92, .9), J(DT('ARQUIVO', 'inspetores da agência da ONU em treinamento, 2017'), LT('NENHUM INSPETOR EM FORDOW', 960, L7, w(q, 69, 'nenhum'), tam=74, sub='desde junho de 2025', co=CIN))
@P(I(72), 'real')
def r_cima(q): return Sat('terreno/antes_2025-06-20_r.png', (0, 300, -200, 2300), (q.dur, 360, -240, 560), sat=1.), J(LT('SENTINEL', 960, L8, w(q, 71, 'satélite'), tam=76, sub='satélite europeu', co=CIN))
@P(I(73), 'real')
def r_antes(q):
    b = p(72, 'esta', 2) - q.a - .35; k = ((0, 360, -240, 560), (q.dur, 370, -270, 460))
    return Desliza(Sat('terreno/antes_2025-06-20_r.png', *k, sat=1.), Sat('terreno/depois_2025-07-05_r.png', *k, sat=1.), b, 1.3), J(LT('20 JUN 2025', 960, L8, .2, tam=76, sub='dois dias antes das bombas', co=CIN, t1=b + .2), LT('5 JUL 2025', 960, L8, b + .9, tam=76, sub='treze dias depois'))
@P(I(75), 'real')
def r_poeira(q):
    s = Sat('terreno/depois_2025-07-05_r.png', (0, 370, -270, 460), (2.4, 410, -270, 360), (q.dur, 405, -320, 330), sat=1.); return s, J(DT('5 JUL 2025'), Rot(lambda t: s.xy(440, -185, t), 'POEIRA DAS EXPLOSÕES', 330, -150, w(q, 73, 'mancha'), tam=52), Rot(lambda t: s.xy(388, -392, t), 'ESTRADA NOVA', -330, 60, w(q, 74, 'risco'), sub='até os buracos', tam=52))
@P3(I(78), 'montes', muros=p(76, 'montes') - .3)
def r_montes(q, m): return J(ESTI(), DT('MAI 2026', 'reconstrução'), LT('4 ENTRADAS ENTERRADAS', 960, L8, w(q, 75, 'quatro'), tam=68, t1=w(q, 76, 'montes') - .1), LT('MONTES DE TERRA NO CAMINHO', 960, L8, w(q, 76, 'montes'), tam=66, t1=q.i(77) - .1), LT('TRANCA EM CASA VAZIA?', 960, L8, w(q, 77, 'tranca') - .2, tam=76, sub='leitura nossa'))
@P3(I(79), 'interroga')
def r_tres(q, m): return J(ESTI(), *[TI('?', 0, 0, 0) if False else Rot(lambda t, k=k: m.a(k, t), n, dx, -230, w(q, 78, 'três') + i * .3, tam=92) for i, (k, n, dx) in enumerate((('a', '1', -160), ('b', '2', 190), ('c', '3', -330)))], LT('TRÊS POSSIBILIDADES', 960, L8, w(q, 78, 'possibilidades') - .2, tam=72))
@P3(I(80), 'sucata')
def r_maq(q, m): return J(ESTI(), LT('1 · MÁQUINA', 960, 220, w(q, 79, 'máquina'), tam=88, t1=w(q, 79, 'quase') - .1), LT('SUCATA', 960, L8, w(q, 79, 'sucata') - .3, tam=92, sub='muito provavelmente', ts=.46))
@P3(I(81), 'caixas')
def r_caixas(q, m): return J(ESTI(), LT('MAIS 1.000, NOVAS', 960, 200, w(q, 80, 'mil') - .1, tam=80), LT('GUARDADAS ALI?', 960, L8, w(q, 80, 'guardadas') - .2, tam=74))
@P3(I(84), 'cilindros')
def r_ura(q, m):
    b = q.i(82) - .05; c_ = q.i(83) - .05
    return J(ESTI(), LT('2 · URÂNIO', 1330, 236, w(q, 81, 'urânio'), tam=88, t1=w(q, 81, 'abril') - .1), LT('AINDA TEM MATERIAL NUCLEAR', 960, L8, w(q, 81, 'ainda'), tam=66, sub='agência da ONU, abril de 2026', co=CIN, t1=b), LT('ATÉ 80 kg, A 60%', 960, L8, w(q, 82, 'oitenta') - .1, tam=84, sub='conta não oficial', t1=c_, ts=.5), LT('POUCOS CILINDROS', 960, L8, w(q, 83, 'poucos'), tam=80, sub='parecidos com os de mergulho', ts=.5))
@P3(I(86), 'caminhoes')
def r_cam(q, m):
    b = q.i(85) - .05; return J(ESTI(), LT('3 · QUASE NADA', 960, 190, w(q, 84, 'quase'), tam=88, t1=w(q, 84, 'Dias')), DT('JUN 2025', 'dias antes das bombas', w(q, 84, 'Dias')), LT('O URÂNIO INDO EMBORA?', 960, 690, b + .2, tam=68), LT('OU SÓ O PESSOAL DO CONCRETO?', 960, 832, w(q, 85, 'Trump'), tam=60, sub='é o que Trump disse', co=GOV))
# ================================================================ 7. HOJE
@P3(I(88), 'hoje')
def h_hoje(q, m): return J(DT('2 JAN 2027', 'até as 8h50, hora de Brasília'), LT('FEV 2026', 960, L8, w(q, 86, 'fevereiro'), tam=84, sub='EUA e Israel voltam a atacar o Irã', t1=q.i(87) - .1, ts=.5), LT('A TRÉGUA NÃO DUROU', 960, L8, w(q, 87, 'trégua'), tam=70, t1=w(q, 87, 'Nesta')), LT('ATACARAM JUNTOS OUTRA VEZ', 960, L8, w(q, 87, 'atacaram'), tam=70))
@P(p(89, 'Isfahan') - .2, 'real')
def h_fordow(q): return Sat('terreno/agora_2026-12-24.png', (0, 250, -190, 1250), (q.dur, 280, -200, 760), ganho=1.22, sat=.46), J(DT('24 DEZ 2026', 'foto de satélite, antes do ataque'), LT('ATAQUE AÉREO E DE MÍSSEIS', 960, L8, w(q, 88, 'ataque'), tam=70, sub='informou o Irã à agência da ONU', co=IRA_, t1=q.i(89) - .1), LT('RADIAÇÃO LÁ FORA: NÃO SUBIU', 960, L8, w(q, 89, 'radiação') - .1, tam=66, sub='diz o Irã', co=IRA_))
@P(I(91), 'real')
def h_mapa(q):
    m_ = MAPA(IRAB, q, (52.3, 33.45, 11.), (52.1, 33.5, 9.6), .42); i_ = .25; n_ = w(q, 90, 'Natanz') - .2
    return m_, J(AcendePais(m_, 'IRN', 0., co=(150, 120, 60), f=.14), Pulsa(m_, 'fordow', .0), Pin(m_, 'fordow', 'FORDOW', -170, -90, .0, tam=50), Pulsa(m_, 'isfahan', i_), Pin(m_, 'isfahan', 'ISFAHAN', -230, 10, i_, tam=50, sub='diz o Irã', co=IRA_), Pulsa(m_, 'natanz', n_), Pin(m_, 'natanz', 'NATANZ', 190, 60, n_, tam=50, sub='anunciou Israel', co=ISR), LT('NO MESMO ATAQUE', 960, 130, i_ + .6, tam=62))
@P(I(92), 'real')
def h_lapid(q): return BO('f_ta1', q, .46, 5.), J(FI('YAIR LAPID', 960, 300, w(q, 91, 'Yair') - .5, ('chanceler de Israel',), co=ISR, w=820, tam=86, tl=48, t1=w(q, 91, 'impedir') - .1), LT('O MOTIVO DECLARADO', 960, 190, w(q, 91, 'impedir'), tam=56, co=ISR), FI('IMPEDIR', 960, 470, w(q, 91, 'impedir'), ('que o regime dos aiatolás tenha', 'armas nucleares e não convencionais'), co=ISR, w=1200, tam=100, tl=58))
@P(I(93), 'real')
def h_navio(q): return FR('f_petro1', q, (.5, .5, 1.04), (.52, .44, 1.18), .72), J(DT('ARQUIVO', 'petroleiro no Golfo Pérsico, 2005'), LT('TRUMP PÔS MAIS COISA NA LISTA', 960, 690, .2, tam=66, co=GOV), LT('COMO OS ATAQUES A NAVIOS', 960, 826, w(q, 92, 'ataques') - .2, tam=58, co=GOV))
@P3(I(94), 'duvida')
def h_naosei(q, m): return J(LT('QUE ARMA ATINGIU?', 960, 560, w(q, 93, 'arma'), tam=72), LT('O QUE ELA ACERTOU?', 960, 690, w(q, 93, 'acertou') - .2, tam=72), LT('O QUE SOBROU?', 960, 820, w(q, 93, 'sobrou') - .2, tam=72))
@P(I(96), 'real')
def h_nyt(q): return BO('f_tambores', q, .44, 5.), J(FI('TRUMP', 960, 330, w(q, 94, 'Trump'), ('ao New York Times',), co=GOV, w=900, tam=92, tl=48, letra='#ffffff'), LT('NENHUM SINAL DO IRÃ', 960, 640, w(q, 95, 'não') - .1, tam=78, sub='tentando chegar no estoque de urânio', co=GOV))
@P(I(97), 'real')
def h_chute(q): return Borra(Sat('terreno/agora_2026-12-24.png', (0, 300, -200, 620), (q.dur, 300, -200, 520), ganho=1.3, sat=.46), 7., .40), J(FI('“FOI DESTRUÍDA DE VEZ”', 530, 370, w(q, 96, 'destruída') - .4, co=CIN, w=820, tam=72), CB('CHUTE', 530, 560, w(q, 96, 'chutando'), tam=110), FI('“NÃO ACONTECEU NADA”', 1390, 370, w(q, 96, 'aconteceu') - .4, co=CIN, w=820, tam=72), CB('CHUTE', 1390, 560, w(q, 96, 'também'), tam=110, giro=5))
# ================================================================ 8. FECHO
OPI = lambda t0_=0.: DT('OPINIÃO', 'do canal', t0_)
@P3(I(98), 'opiniao')
def f_opin(q, m): return J(OPI(.2), ESTI(), LT('ESCONDE USINA DENTRO DE MONTANHA', 960, 690, w(q, 97, 'esconde'), tam=62), LT('MENTE A DATA DA OBRA', 960, 820, w(q, 97, 'mente'), tam=62))
@P(I(99), 'real')
def f_povo(q): return FR('f_teera3', q, (.5, .55, 1.04), (.5, .5, 1.18), .55, .6), J(OPI(), LT('ATIROU NO PRÓPRIO POVO', 960, 560, w(q, 98, 'atirou'), tam=72, sub='janeiro de 2026', co=VRM), LT('NÃO PODE TER A BOMBA ATÔMICA', 960, L8, w(q, 98, 'não'), tam=72))
@P(I(100))
def f_papel(q): return Mesa(), J(FO('ACORDO', 960, 420, .15, ('assinado por um governo assim',), w=820, h=400, tam=84, giro=-1.6), ZO(q.dur, 1.06), OPI(), LT('PAPEL, SEM FORÇA POR TRÁS, NÃO SEGURA', 960, L8 + 4, w(q, 99, 'sem'), tam=62))
@P(I(102), 'real')
def f_2015(q): return FR('f_viena2', q, (.5, .5, 1.04), (.5, .42, 1.2), .82), J(LT('O OUTRO LADO', 960, 330, .2, tam=70, sub='e o argumento é sério', co=CIN, t1=w(q, 100, '2015')), DT('VIENA', 'foto de arquivo'), LT('O ACORDO NUCLEAR DE 2015', 960, 500, w(q, 100, '2015') + .05, tam=70, sub='o Irã aceitou limites', co=CIN), LT('ATÉ 2018, O IRÃ CUMPRIA', 960, 700, w(q, 101, 'inspetores'), tam=72, sub='diziam os inspetores', co=CIN))
@P3(I(103), 'descida')
def f_fundo(q, m): return J(ESTI(), LT('O IRÃ CAVA MAIS FUNDO', 960, L8, w(q, 102, 'cava'), tam=74, sub='dizem os críticos', co=CIN))
@P3(I(104), 'pickaxe')
def f_pick1(q, m): return J(LT('PERTO DE NATANZ', 960, 200, w(q, 103, 'Perto'), tam=72), Rot(lambda t: m.a('ob2', t), 'OUTRA MONTANHA', -300, 130, w(q, 103, 'cava'), sub='escavada desde antes das bombas de 2025', tam=52))
@P(I(105), 'real')
def f_pick2(q):
    k = ((0, -400, -180, 900), (q.dur, -380, -170, 740)); b = w(q, 104, 'picareta') - .2
    return Desliza(Sat('pickaxe/v2020_2020-06-01.png', *k, ganho=1.05), Sat('pickaxe/outono26_2026-10-10.png', *k, ganho=1.05), .9, 1.2), J(Ate(1.3, DT('JUN 2020', 'satélite Sentinel')), DT('OUT 2026', 'satélite Sentinel', 1.5), LT('PICKAXE', 1480, 250, max(.3, w(q, 104, 'Pickaxe')), tam=92, sub='picareta, a ferramenta', ts=.5), LT('MAIS FUNDA QUE FORDOW', 960, L8, w(q, 104, 'mais'), tam=64))
@P(I(107), 'real')
def f_foto(q):
    s = Sat('terreno/agora_2026-12-24.png', (0, 300, -200, 520), (q.dur, 250, -190, 900), ganho=1.22, sat=.46); return s, J(DT('24 DEZ 2026', 'nossa última foto limpa', w(q, 105, 'última')), Rot(lambda t: s.xy(-150, -60, t), 'ESTRADA', -190, 120, w(q, 106, 'Estrada'), tam=50), Rot(lambda t: s.xy(0, -205, t), 'GALPÃO BRANCO', -160, 260, w(q, 106, 'galpão'), tam=50))
@P3(I(108), 'volta')
def f_volta(q, m): return None
@P3(TOTAL, 'fim')
def f_fim(q, m):
    b = w(q, 108, 'vídeo'); c_ = w(q, 109, 'Fordow'); d_ = w(q, 109, 'mudou') - .3; z = q.dur - .05
    return J(LT('FONTES NA DESCRIÇÃO', 960, L8, w(q, 108, 'fontes'), tam=60, t1=b - .05), LT('A GUERRA INTEIRA, NO VÍDEO COMPLETO', 960, L8, b, tam=62, sub='link na descrição', t1=c_ - .1), TI('FORDOW ACABOU?', 960, 300, c_, tam=190), TI('OU SÓ MUDOU DE ENDEREÇO?', 960, 500, d_, tam=130, co=AMB))
assert abs(_ult[0] - TOTAL) < .01
