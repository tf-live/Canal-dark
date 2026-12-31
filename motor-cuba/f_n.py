"""Filme EUA x Cuba (30/12/2026): o dossie em cima da mesa. Foto e mapa de verdade onde existem; onde nao ha foto livre
(o ataque de 28/12, o telefone de ouro, a gaveta de cheques), desenho nosso, sem fingir documento.
A tela repete quem disse cada coisa: azul e o lado de Washington, verde-azulado o de Havana, cinza a imprensa."""
import gn as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
from tt_n import T as TT
P0 = lambda n: TT[n][0]; P1 = lambda n: TT[n][1]
_ult = [0.]; TIPO = {}     # TIPO[plano] = 'real' (foto ou mapa de verdade em foco), 'fundo' (foto borrada), 'desenho', '3d'
def P(fim, tipo='desenho', fps=30):
    """plano que comeca onde o anterior acabou e vai ate `fim`"""
    def d(f): a = _ult[0]; assert fim > a + .2, (f.__name__, a, fim); _ult[0] = fim; TIPO[f.__name__] = tipo; return plano(a, fim, fps)(f)
    return d
def PULA(t): _ult[0] = t
def TOON(n, ov=None):
    a, b = TT[n]; assert abs(_ult[0] - a) < .02, (n, _ult[0], a); f = lambda q: (toon(n)(q), ov(q) if ov else None); f.__name__ = n; TIPO[n] = '3d'; plano(a, b)(f); _ult[0] = b
I = lambda b: t0(b) - .24          # corte um tico antes da primeira palavra do bloco b
RASC = os.environ.get('RASCUNHO') == '1'
def M(i):
    """arquivo da midia; no rascunho (antes de a midia chegar), um retangulo cinza com o nome"""
    try: return acha_midia(i)
    except FileNotFoundError:
        if not RASC: raise
        os.makedirs('/tmp/ph', exist_ok=True); f = f'/tmp/ph/{i}.jpg'
        if not os.path.exists(f): im = np.full((1200, 1920, 3), 96, np.uint8); im[::40] = 120; im[:, ::40] = 120; cv2.putText(im, i, (80, 620), 0, 4, (255, 255, 255), 8, cv2.LINE_AA); cv2.imwrite(f, im)
        return f
def FK(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.18), br=1.): return FotoK(M(arq), (0, *a), (q.dur, *b), brilho=br)
def AN(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.18), esc=1.): return tom(FK(arq, q, a, b), (1.06, .98, .82), .10, esc)     # foto antiga: sepia
def FR(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.18), esc=.86, sat=.8): return tom(FK(arq, q, a, b), (.94, .98, 1.06), sat, esc)   # foto de hoje, mais fria
def BO(arq, q, e=.46, s=8., z=(1.05, 1.16), c=(.5, .5)): return Borra(FotoK(M(arq), (0, *c, z[0]), (q.dur, *c, z[1])), s, e)
def PR(arq, q, **k): return Print(M(arq), q.dur, **k)
def SO(arq, x, y, t0_, **k): return Solta(M(arq), x, y, t0_, **k)
U = lambda a, b: (lambda t: min(1., max(0., (t - a) / (b - a))))
class Ate:
    def __init__(s, t1, o): s.t, s.o = t1, o
    def __call__(s, im, t): return s.o(im, t) if t < s.t else im
class De:
    def __init__(s, t0_, o): s.t, s.o = t0_, o
    def __call__(s, im, t): return s.o(im, t - s.t) if t >= s.t else im
# ---------------------------------------------------------------- mapas (NASA Blue Marble e Black Marble, com a costa por cima)
CUBM = Base('mapa_cuba.jpg', (-86, 19, -73, 26), 1., estados=0, paises=3, costa=2)
CAR = Base('mapa_caribe.jpg', (-104, 5, -56, 36), 1., estados=0, paises=3, costa=2)
AME = Base('mapa_americas.jpg', (-112, -42, -26, 42), 1., estados=0, paises=3, costa=2)
NOI = Base('noite_caribe.jpg', (-92, 17, -68, 32), 1., clara=1.25, gama=.80, estados=0, paises=0, costa=1)
def MAPA(base, q, k0, k1, esc=.10): return Mapa(base, (0, *k0), (q.dur, *k1), escuro=esc)
MUNDO = lambda q, k0, k1, esc=.12: Mapa(MUN, (0, *k0), (q.dur, *k1), escuro=esc)
VEU = lambda k=.35, t0_=0., t1_=99.: Escurece(k, t0_, t1_)
T_E, T_C = hexrgb(EUA), hexrgb(CUB)

# ================================================================ 1. GANCHO: a madrugada, os dois lados e o jornal
@P(I(1), 'real')
def a_noite(q):
    m_ = MAPA(NOI, q, (-80.6, 25.3, 15.), (-81.9, 23.9, 6.2), 0.); a = q.t(0, 'Faltam') - .2
    return m_, J(Apaga(m_, 'havana'), Apaga(m_, (-81.40, 23.10), rx=.50, ry=.14, dn=.05), AcendePais(m_, 'CUB', -1., co=(7, 10, 19), f=.95, borda=2), Pin(m_, 'havana', 'HAVANA', -170, -100, .45, co=AMB, tam=54), Pin(m_, 'miami', 'FLÓRIDA', 130, -70, .9, co=CIN, tam=40, t1=a + .2), Pousa(relogio_sp(), 1420, 600, a, de=(80, 0), giro=1.2))
@P(p(1, 'no') - .12, 'fundo')
def a_cacas(q):
    x0 = 610; ic = [IC('caca', x0 + i * 235, 430, .12 + i * .13, 190, '#e9edf5', None) for i in range(4)]
    return BO('c_f35', q, .40, 9.), J(*ic, LT('QUATRO CAÇAS AMERICANOS', 960, 690, .25, tam=78, co=EUA))
@P(I(2), 'real')
def a_porto(q):
    f = FK('c_iss', q, (.60, .46, 1.35), (.63, .44, 2.1), .92)
    return f, J(Pin(f, (.635, .43), 'PORTO DE HAVANA', -260, -170, .18, co=AMB, tam=60), LT('A CAPITAL DE CUBA', 400, 820, q.t(1, 'capital') - .3, tam=54, co=AMB))
@P(I(4), 'fundo')
def a_dizem(q):
    a1, a2, b1 = q.t(2, 'destruiu') - .25, q.t(2, 'quer') - .25, q.t(3, 'falso') - .55
    return BO('c_baia', q, .34, 10.), Anim(dois_lados([(a1, 'DESTRUIU UMA'), (a1 + .12, 'FÁBRICA DE DRONES'), (a2, 'QUER VER O POVO'), (a2 + .12, 'CUBANO LIVRE')], [(b1, '!É TUDO FALSO')], .12, y0=250, h=500, titulo_esq='O GOVERNO AMERICANO DIZ', titulo_dir='O GOVERNO CUBANO DIZ', tam=56))
@P(I(5))
def a_jornal(q):
    a = q.t(4, 'jornal') - .35
    return Mesa(), J(LT('DUAS SEMANAS ANTES DAS BOMBAS', 960, 130, .15, tam=64), Pousa(jornal_sp(), 960, 520, max(.3, a - .5), giro=-2.5, de=(0, -90)), LT('UM JORNAL AMERICANO', 620, 820, a, tam=56, co=CIN), CB('OUTRA HISTÓRIA', 1420, 760, q.t(4, 'outra') - .1, 76, 5))
@P(ABRE[0])
def a_mesa(q):
    a = q.t(5, 'segundo') - .3; nomes = (('PORTO', 'ancora'), ('MINA', 'picareta'), ('PETRÓLEO', 'gota'), ('TURISMO', 'palmeira')); ov = []
    for i, (n, ic) in enumerate(nomes):
        ti = q.t(5, n.lower()[:5]) - .12; x = 330 + i * 420; ov += [FI(n, x, 600, ti, co=AMB, w=360, tam=66, giro=(-3, 2, -2, 3)[i]), IC(ic, x, 440, ti + .1, 150)]
    e_ = q.t(5, 'entre') - .2
    return Mesa(), J(LT('MESES DE REUNIÃO SECRETA', 960, 130, .12, tam=66), FI('ESTADOS UNIDOS', 620, 470, e_, co=EUA, w=600, tam=74, letra='#ffffff', giro=-2.5, t1=a - .05), FI('CUBA', 1320, 470, e_ + .3, co=CUB, w=440, tam=74, letra='#ffffff', giro=2., t1=a - .05), LT('NA MESA, SEGUNDO O JORNAL', 960, 268, a, tam=44, co=CIN, claro=True), *ov)
PULA(ABRE[1])

# ================================================================ 2. PROMESSA: as quatro perguntas e o aviso da data
@P(I(8))
def b_perguntas(q):
    ts = (q.t(6, 'Como') - .15, q.t(6, 'Tem') - .15, q.t(7, 'Quem') - .15, q.t(7, 'sobra') - .35); tx_ = ('COMO ESSA BRIGA COMEÇOU?', 'TEM DINHEIRO POR TRÁS?', 'QUEM ENTRA DO LADO DE CUBA?', 'O QUE SOBRA PRO BRASIL?')
    return Mesa(luz=(.5, .4)), J(LT('BORA POR PARTES', 960, 110, .12, tam=58), *[FI(t_, 960 + (i % 2 * 2 - 1) * 16, 270 + i * 158, ts[i], co=AMB, w=1180, tam=68, num=i + 1, giro=(-1., .8, -.6, 1.)[i], de=(-120, 0)) for i, t_ in enumerate(tx_)])
@P(I(9))
def b_aviso(q):
    ws = (('DATA', 'calendario', q.t(8, 'data') - .15), ('NÚMERO', 'cifrao', q.t(8, 'numero') - .15), ('FONTE', 'papel', q.t(8, 'fonte') - .15)); ov = []
    for i, (n, ic, ti) in enumerate(ws): x = 480 + i * 480; ov += [FI('TEM ' + n, x, 640, ti, co=AMB, w=400, tam=64, giro=(-2, 1.5, -1)[i]), IC(ic, x, 470, ti + .08, 150)]
    return Mesa(luz=(.5, .4)), J(LT('AQUI NÃO TEM TORCIDA', 960, 200, q.t(8, 'aqui') - .2, tam=80), *ov)
@P(P0('t00'))
def b_vale(q):
    return Mesa(luz=(.5, .4)), J(LT('TUDO AQUI VALE', 960, 250, .12, tam=62), CB('ATÉ 30/12/2026', 960, 500, q.t(9, 'ate') - .1, 150, -4), LT('A HISTÓRIA TÁ ANDANDO', 960, 770, q.t(9, 'historia') - .25, tam=58, co=CIN))
TOON('t00')

# ================================================================ 3. PORTO: 1898, a Emenda Platt, Guantanamo e o cheque
@P(I(13), 'real')
def c_volta(q):
    tb = q.t(12, 'So') - .25
    return Emenda(Seca(FK('c_iss', q, (.63, .44, 1.9), (.63, .44, 1.6), .92), .1, tb), PR('c_porto1898', q, w=1500, h=800, y=480, giro=-1.2, zoom=(1.02, 1.07)), tb, .55), J(LT('O MESMO PORTO DE HAVANA', 960, 800, .15, tam=60, t1=tb), De(tb + .25, Ano(1898, 0.)))
@P(I(14), 'real')
def c_colonia(q):
    return PR('c_1898_mambises', q, w=1420, h=760, y=470, giro=1., pb=True, recorte=(.02, .03, .98, .87)), J(Ano(1898, 0.), LT('COLÔNIA DA ESPANHA', 560, 820, .2, tam=60), LT('EM LUTA PELA INDEPENDÊNCIA', 1330, 820, q.t(13, 'lutava') - .2, tam=52, co=CUB))
@P(p(14, 'explode') - .3, 'real')
def c_maine(q):
    return AN('c_maine', q, (.42, .45, 1.12), (.38, .42, 1.42)), J(Ano(1898, 0., sub='fevereiro'), LT('USS MAINE', 1380, 800, q.t(14, 'Maine') - .2, tam=84, sub='navio de guerra americano'))
@P(p(15, 'Os') - .22, 'real')
def c_destroco(q):
    return AN('c_maine_destroco', q, (.5, .5, 1.04), (.48, .5, 1.2), .94), J(Ano(1898, 0., sub='15 de fevereiro'), LT('O ESTOPIM', 960, 790, q.t(15, 'estopim') - .25, tam=96, co=VRM))
@P(I(16), 'real')
def c_guerra(q):
    return AN('c_1898_tropas', q, (.5, .44, 1.30), (.52, .43, 1.46)), J(Ano(1898, 0.), LT('OS ESTADOS UNIDOS ENTRAM NA GUERRA', 960, 730, .15, tam=58, co=EUA), LT('A ESPANHA PERDE', 960, 822, q.t(15, 'Espanha') - .2, tam=58, co=CIN))
@P(I(17), 'real')
def c_ocupa(q):
    a = q.t(16, 'fica') - .3
    return Emenda(PR('c_1898_embarque', q, w=1300, h=800, y=440, giro=-1., pb=True, recorte=(.085, .06, .495, .90)), PR('c_rough', q, w=1300, h=800, y=440, giro=1., pb=True, recorte=(.07, .07, .80, .93)), a, .5), J(Ano(1898, -1.), LT('CUBA SE LIVRA DOS ESPANHÓIS...', 960, 730, .15, tam=56, co=CUB, t1=a + .1), LT('...E FICA OCUPADA POR TROPAS AMERICANAS', 960, 800, a, tam=58, co=EUA))
@P(I(18))
def c_cond(q):
    return Papel(2), J(Escreve('Pra tropa ir embora...', 960, 390, 110, .15, .9, it=True), CB('UMA CONDIÇÃO', 960, 620, q.t(17, 'condicao') - .3, 130, -4))
@P(I(19))
def c_copia(q):
    return Papel(3, (214, 198, 164)), Anim(copia(.1, q.t(18, 'copiar') - .1, q.dur - .4))
@P(I(20))
def c_platt(q):
    a, b_ = q.t(19, 'intervir') - .45, q.t(19, 'bases') - .45
    return Papel(1), J(Escreve('Emenda Platt', 960, 250, 190, .12, .7, it=False, neg=True), Escreve('texto escrito em Washington', 960, 390, 54, .5, .6), FI('DIREITO DE INTERVIR NA ILHA', 960, 560, a, co=EUA, w=1240, tam=70, letra='#ffffff', giro=-1.), FI('BASES NAVAIS', 960, 730, b_, co=EUA, w=760, tam=70, letra='#ffffff', giro=1.2))
@P(P0('t01') if False else I(21))
def c_aceita(q):
    a, b_, c_ = q.t(20, 'recusaram') - .2, q.t(20, 'aceitaram') - .2, q.t(20, 'Era') - .2
    return Papel(1), J(Escreve('Emenda Platt', 960, 250, 190, 0., .01, it=False, neg=True), CB('RECUSADA', 600, 500, a, 110, -8, t1=b_ + .25), CB('ACEITA EM 1901', 1100, 540, b_, 120, 5, co='#2f5d46'), LT('ERA ISSO, OU A TROPA FICAVA', 960, 800, c_, tam=60, co=EUA))
@P(P0('t01'), 'real')
def c_gtmo(q):
    m_ = MAPA(CUBM, q, (-79.6, 21.6, 12.6), (-76.2, 20.6, 6.), .06); a = q.t(21, 'Aluguel') - .2; b_ = q.t(21, '2') - .25
    return m_, J(Ano(1903, .15), Pin(m_, 'guantanamo', 'BASE DE GUANTÁNAMO', -40, -330, q.t(21, 'Guantanamo') - .4, co=EUA, tam=54), Ate(q.dur, Escurece(.35, a, 99.)), LT('ALUGUEL COMBINADO', 600, 600, a, tam=50, co=CIN), Num(ate(0, 2000, b_, b_ + .7), 600, 730, b_, tam=170, sub='DÓLARES POR ANO', subtam=.22), Anim(moedas(q.t(21, 'moedas') - .2, 1610, 800), 0), LT('EM MOEDAS DE OURO', 1590, 610, q.t(21, 'moedas') - .2, tam=50))
TOON('t01')
@P(I(24), 'real')
def c_4085(q):
    a = q.t(23, 'Da') - .2; b_ = q.t(23, 'base') - .5
    return FK('c_gtmo1', q, (.5, .5, 1.05), (.52, .48, 1.2), .82), J(Num(ate(2000, 4085, .08, .95), 960, 330, .05, tam=260, sub='DÓLARES POR ANO', subtam=.20), LT('MENOS DE R$ 2 MIL POR MÊS', 960, 690, a, tam=70), LT('POR UMA BASE MILITAR', 960, 820, b_, tam=56, co=EUA))
def _cheques(t_ini, n=11, d=.22, selo=''):
    pos = [(-420, -150), (-140, -170), (150, -150), (430, -165), (-430, 20), (-150, 5), (140, 25), (420, 10), (-290, 170), (10, 185), (300, 170), (-80, -60), (220, -70)]
    return tuple((cheque(1974 + i * 5 if i < n - 1 else 2026, carimbo=selo), pos[i % len(pos)][0], pos[i % len(pos)][1] - 30, (-7, 4, -3, 6, 3, -5)[i % 6], t_ini + i * d) for i in range(n))
@P(I(25))
def c_gaveta(q):
    a = q.t(24, 'So') - .2
    return Mesa('cinza', (.5, .55), .9), J(Gaveta(lambda t: sv(.05, .85, t), _cheques(.75, 11, max(.12, (a - .9) / 11))), LT('O CHEQUE SAI TODO ANO', 520, 832, .5, tam=56, t1=a + .1), CB('CUBA NÃO DESCONTA', 1470, 806, a, 76, -3))
@P(P0('t02'))
def c_fidel(q):
    a = q.t(25, 'so') - .2; b_ = q.t(25, 'resto') - .2; its = list(_cheques(-9., 11)); c59 = (cheque(1959, carimbo='DESCONTADO', co_c='#2f5d46', valor=''), 0, 40, -4, a)
    return Mesa('cinza', (.5, .55), .9), J(Gaveta(lambda t: 1., tuple(its) + (c59,)), LT('FIDEL CASTRO CONTOU', 420, 832, .15, tam=56, co=CUB), LT('SÓ O DE 1959 · POR CONFUSÃO', 1300, 832, a + .25, tam=50, t1=b_ + .1), CB('O RESTO FICOU GUARDADO', 1330, 822, b_, 66, -2))
TOON('t02')
@P(I(28))
def c_guarda(q):
    a = q.t(27, 'Guarda') - .1
    return Mesa('cinza', (.5, .55), .9), J(Gaveta(lambda t: 1 - sv(a + .5, q.dur - .15, t), _cheques(-1, 11)), LT('PAGAM.', 500, 829, .1, tam=66, t1=a), LT('GUARDA ESSA GAVETA', 960, 829, a, tam=66))

# ================================================================ 4. DONO: Kennedy faz a conta, o telefone de ouro, a revolucao e o embargo
@P(I(29), 'real')
def d_anos50(q):
    return FK('c_havana50b', q, (.5, .5, 1.04), (.48, .52, 1.2)), J(Ano('ANOS 50', .1, sub='Havana'), TI('QUEM ERA O DONO DE CUBA?', 960, 760, q.t(28, 'Quem') - .2, 104, AMB))
@P(I(30), 'real')
def d_kennedy(q):
    a = q.t(29, 'John') - .35
    return PR('c_kennedy60', q, x=640, w=900, h=820, y=470, giro=-1.5, pb=True), J(Ano(1960, .1), LT('UM SENADOR EM CAMPANHA', 1380, 420, .25, tam=54, co=EUA), LT('JOHN KENNEDY', 1380, 600, a, tam=96))
@P(I(32))
def d_conta(q):
    a, b_, c_, d_ = q.t(30, '40') - .3, q.t(31, '90') - .3, q.t(31, '80') - .3, q.t(31, 'quase') - .25
    return Mesa(), J(LT('A CONTA DE KENNEDY, NUM DISCURSO DE 1960', 960, 110, .12, tam=52, sub='o que as empresas americanas tinham em Cuba', co=EUA),
                     Anim(barras([(a, 'DAS TERRAS DE CANA', 40, AMB, '40%'), (b_, 'DAS MINAS', 90, AMB, '90%'), (c_, 'DOS SERVIÇOS: LUZ E TELEFONE', 80, AMB, '80%')], x0=330, y0=300, w=1260, hb=84, vao=86, tam=40)), LT('E QUASE TODO O PETRÓLEO', 960, 820, d_, tam=60))
@P(I(33), 'real')
def d_batista(q):
    a = q.t(32, 'presente') - .3
    return PR('c_batista', q, x=640, w=1000, h=780, y=460, giro=1.5, pb=True), J(Ano('ANOS 50', 0.), LT('FULGENCIO BATISTA', 1400, 400, q.t(32, 'ditador') - .3, tam=70, sub='ditador de Cuba'), LT('UM PRESENTE', 1400, 620, a, tam=60, sub='da companhia telefônica, americana', co=EUA))
@P(P0('t03'))
def d_telefone(q):
    a = q.t(33, 'Agradecimento') - .2
    return Mesa(luz=(.5, .45)), J(Anim(telefone(.1, 960, 470, 1.)), LT('UM TELEFONE DE OURO', 960, 130, .3, tam=76), LT('AGRADECIMENTO POR UM AUMENTO NA TARIFA', 960, 800, a, tam=54, sub='contado por Kennedy, no mesmo discurso', co=EUA))
TOON('t03')
@P(I(36), 'real')
def d_rev(q):
    a = q.t(35, 'E') - .12
    return Passa((0, Tela2(Mesa(luz=(.5, .45)), telefone(-1., 960, 470, 1.))), (a, PR('c_fidel59', q, w=1380, h=800, y=470, giro=-1., pb=True))), J(LT('DE OURO.', 960, 800, .05, tam=70, t1=a), De(a, J(Ano(1959, .1), LT('A REVOLUÇÃO DE FIDEL CASTRO', 960, 760, .3, tam=58, co=CUB), LT('DERRUBA BATISTA', 960, 860, q.t(35, 'derruba') - a - .2, tam=58, co=CIN))))
@P(I(37))
def d_toma(q):
    ns = (('USINA', 'predio'), ('REFINARIA', 'gota'), ('BANCO', 'cifrao'), ('HOTEL', 'predio')); ov = []
    for i, (n, ic) in enumerate(ns):
        ti = q.t(36, n.lower()[:5]) - .15; x = 330 + i * 420; ov += [FI(n, x, 620, ti, co=EUA, w=360, tam=62, letra='#ffffff', giro=(-3, 2, -2, 3)[i]), IC(ic, x, 460, ti + .08, 140), CB(('TOMADA', 'TOMADA', 'TOMADO', 'TOMADO')[i], x + 30, 720, ti + .4, 50, (-9, 7, -6, 8)[i])]
    return Mesa(), J(Ano(1959, 0., sub='e 1960'), LT('O NOVO GOVERNO TOMA AS EMPRESAS AMERICANAS', 1060, 200, .15, tam=50, co=CUB), *ov)
@P(I(38))
def d_5913(q):
    a = q.t(37, '5.913') - .35
    return Mesa(luz=(.5, .4)), J(LT('LISTA OFICIAL DO GOVERNO AMERICANO', 960, 130, .12, tam=58, co=EUA), Num(ate(0, 5913, a, a + 1.0), 960, 470, a, tam=320, sub='PEDIDOS DE INDENIZAÇÃO ACEITOS', subtam=.17))
@P(I(40))
def d_19bi(q):
    a = q.t(38, '1') - .3; b_ = q.t(39, 'Nunca') - .1; c_ = q.t(39, 'Anota') - .2
    return Mesa(luz=(.5, .4)), J(LT('VALOR DA ÉPOCA', 960, 190, .12, tam=58, co=CIN), TI('US$ 1,9 BILHÃO', 960, 440, a, 230, AMB), CB('NUNCA FOI PAGO', 960, 690, b_, 120, -5), LT('ANOTA ESSE NÚMERO TAMBÉM', 960, 860, c_, tam=46, co=CIN))
@P(I(41), 'real')
def d_embargo(q):
    m_ = MAPA(CAR, q, (-81.5, 25.0, 17.), (-81.5, 24.6, 15.), .22); a, b_ = q.t(40, 'comprar') - .5, q.t(40, 'vender') - .5
    return m_, J(TI('EMBARGO', 430, 310, q.t(40, 'embargo') - .2, 150, '#ffffff'), Rota(m_, CID['havana'], (-81.4, 28.4), a, .6, co=CUB, corta=a + .75, curva=-.22), Rota(m_, (-80.2, 27.0), (-80.6, 22.6), b_, .6, co=EUA, corta=b_ + .75, curva=-.22),
                 LT('PROIBIDO COMPRAR DE CUBA', 520, 760, a + .3, tam=50, co=VRM), LT('PROIBIDO VENDER PRA CUBA', 1400, 760, b_ + .3, tam=50, co=VRM))
@P(I(42), 'real')
def d_kennedy2(q):
    a = q.t(41, 'aquele') - .3
    return PR('c_kennedy_pres', q, x=600, w=820, h=820, y=470, giro=1.2), J(Ano(1962, .1, sub='fevereiro'), LT('EMBARGO TOTAL', 1370, 400, q.t(41, 'embargo') - .2, tam=84, co=EUA), LT('AQUELE MESMO KENNEDY', 1370, 600, a, tam=58, sub='já presidente'))
@P(I(43), 'real')
def d_salinger(q):
    return PR('c_salinger', q, x=620, w=820, h=820, y=470, giro=-1.5, pb=True), J(LT('UM DETALHE', 1380, 330, .15, tam=64, co=CIN), LT('PIERRE SALINGER', 1380, 520, q.t(42, 'assessor') - .4, tam=72, sub='assessor de imprensa de Kennedy'), LT('CONTADO ANOS DEPOIS', 1380, 730, q.t(42, 'anos') - .2 if False else q.t(42, 'contado') - .15, tam=44, co=CIN))
@P(I(44), 'fundo')
def d_charutos(q):
    a = q.t(43, 'mil') - .3; b_ = q.t(43, 'Pra') - .2
    return BO('c_charutos2', q, .42, 7., (1.05, 1.18)), J(Ano(1962, 0., sub='na véspera'), LT('KENNEDY PEDIU UM FAVOR', 960, 190, q.t(43, 'pediu') - .2, tam=56, co=EUA), Num(ate(0, 1000, a, a + .7), 960, 470, a, tam=280, sub='CHARUTOS CUBANOS', subtam=.19), LT('PRA MANHÃ SEGUINTE', 960, 830, b_, tam=56))
@P(p(44, 'Ai') - .2, 'fundo')
def d_1200(q):
    a = q.t(44, '1.200') - .3
    return BO('c_charutos2', q, .42, 7., (1.18, 1.30)), J(LT('O ASSESSOR RODOU AS LOJAS DE WASHINGTON', 960, 190, .12, tam=50, co=CIN), Num(ate(1000, 1200, a, a + .7), 960, 480, .05, tam=300, sub='CHARUTOS', subtam=.18))
@P(P0('t04'))
def d_assina(q):
    a = q.t(44, 'assinou') - .25
    return Mesa('cinza', (.5, .55), .9), J(Gaveta(lambda t: sv(.02, .6, t), ((decreto_sp(), 0, -20, -2.5, -1),), risco=(40, 108, 250, 104, a, a + .7)), LT('AÍ KENNEDY ABRIU A GAVETA', 520, 850, .2, tam=52, co=EUA, t1=a), CB('ASSINADO', 1340, 850, a + .55, 84, -4, co='#2f3d6e'))
TOON('t04')
@P(I(47))
def d_poise(q):
    return Mesa('cinza', (.5, .55), .9), Gaveta(lambda t: 1 - sv(.05, q.dur - .25, t), ((decreto_sp(), 0, -20, -2.5, -1),), risco=(40, 108, 250, 104, -2, -1))

# ================================================================ 5. MISSEIS: a Baia dos Porcos, o U-2 e o general brasileiro
@P(I(48), 'real')
def e_porcos(q):
    m_ = MAPA(CUBM, q, (-79.6, 21.6, 12.6), (-80.8, 22.0, 7.5), .08)
    return m_, J(Ano(1961, .1), Pin(m_, 'porcos', 'BAÍA DOS PORCOS', 180, 150, q.t(47, 'Baia') - .5, co=AMB, tam=58), Pin(m_, 'havana', 'HAVANA', 160, -70, .5, co=CIN, tam=40), LT('EXILADOS TREINADOS PELA CIA', 640, 800, q.t(47, 'exilados') - .2, tam=54, co=EUA))
@P(I(49), 'real')
def e_derrota(q):
    a = q.t(48, 'Fidel') - .3
    return PR('c_porcos', q, x=700, w=1160, h=760, y=460, giro=-1.2, pb=True), J(Ano(1961, 0.), CB('DERROTADOS EM DOIS DIAS', 700, 800, q.t(48, 'derrotados') - .3, 70, -3), SO('c_kruschev', 1470, 430, a, w=600, h=520, giro=3., pb=True), LT('MAIS PERTO DA UNIÃO SOVIÉTICA', 1440, 770, a + .35, tam=40, co=VRM, sub='Fidel e Kruschev, em 1960'))
@P(I(50), 'real')
def e_u2(q):
    a = q.t(49, 'fotografa') - .15
    return Emenda(FK('c_u2', q, (.5, .5, 1.05), (.5, .5, 1.2), .9), AN('c_misseis', q, (.52, .50, 1.30), (.50, .50, 1.46)), a, .4), J(De(a + .35, Ano(1962, 0.)), LT('AVIÃO ESPIÃO AMERICANO', 960, 800, q.t(49, 'aviao') - .2, tam=58, co=EUA, t1=a + .2), LT('MÍSSEIS SOVIÉTICOS EM CUBA', 960, 800, a + .4, tam=64, co=VRM))   # a foto do U-2 e de hoje: cor natural e sem selo de ano; o selo so entra com a foto de 1962
@P(I(51), 'real')
def e_semanas(q):
    a = q.t(50, 'mundo') - .2
    return PR('c_kennedy_quar', q, x=760, w=900, h=480, y=330, giro=-1., pb=False), J(Ano(1962, 0., sub='outubro'), Anim(dias(15, 28, lambda t: 14 * sv(.3, q.dur - .9, t), .15, y=740, mes='OUTUBRO DE 1962')), LT('O MUNDO ESPERANDO', 1470, 270, a, tam=56, co=CIN), LT('UMA GUERRA NUCLEAR', 1470, 350, a + .25, tam=60, co=VRM))
@P(P0('t05'), 'fundo')
def e_acordo(q):
    a, b_ = q.t(51, 'sovieticos') - .3, q.t(51, 'Estados') - .5
    return Borra(AN('c_misseis', q, (.5, .5, 1.1), (.5, .5, 1.2)), 9., .42), J(Ano(1962, 0., sub='28 de outubro'), LT('A CRISE TERMINA EM ACORDO', 1220, 130, .12, tam=64), Anim(dois_lados([(a, 'TIRA OS MÍSSEIS'), (a + .15, 'DE CUBA')], [(b_, 'PROMETEM NÃO'), (b_ + .15, 'ATACAR A ILHA')], .12, y0=270, h=430, titulo_esq='UNIÃO SOVIÉTICA', titulo_dir='ESTADOS UNIDOS', tam=62, cores=(VRM, EUA))))
TOON('t05')
@P(I(54), 'real')
def e_jango(q):
    return PR('c_jango', q, x=620, w=860, h=820, y=470, giro=-1.2, pb=True), J(Ano(1962, .1), LT('JOÃO GOULART', 1390, 430, q.t(53, 'Joao') - .2, tam=84, sub='presidente do Brasil'), LT('O JANGO', 1390, 640, q.t(53, 'Jango') - .15, tam=64, co=CIN))
@P(I(55), 'real')
def e_rota(q):
    m_ = MUNDO(q, (-62., 3., 150.), (-62., 3., 138.), .12); a = q.t(54, 'manda') - .3
    return m_, J(Ano(1962, 0., sub='fim de outubro'), AcendePais(m_, 'CUB', .15, co=T_C, f=.9, borda=4), Pin(m_, 'brasilia', 'BRASIL', 110, -70, .2, co=AMB, tam=44), LT('A ILHA AINDA CERCADA POR NAVIOS', 1330, 330, q.t(54, 'cercada') - .3, tam=46, co=EUA, t1=a + .2), Rota(m_, CID['brasilia'], CID['havana'], a, 1.6, co=AMB, curva=-.14), Pin(m_, 'havana', 'HAVANA', 150, -75, a + 1.4, co=CUB, tam=50), LT('UM GENERAL BRASILEIRO VAI FALAR COM FIDEL', 1330, 330, max(a + .35, q.t(54, 'general') - .2), tam=46))
@P(I(56), 'real')
def e_albino(q):
    m_ = MAPA(CUBM, q, (-80.5, 22.2, 9.), (-76.6, 20.8, 6.5), .10); a = q.t(55, 'assuntos') - .5
    return m_, J(Ano(1962, 0., sub='Havana'), LT('GENERAL ALBINO SILVA', 1060, 250, q.t(55, 'Albino') - .2, tam=80, sub='enviado de Jango a Havana'), Pin(m_, 'guantanamo', 'BASE DE GUANTÁNAMO', -330, -130, a, co=EUA, tam=52, sub='um dos assuntos da conversa'))
@P(I(57))
def e_telegramas(q):
    a = q.t(56, 'abertos') - .3
    return Mesa(), J(Pousa(telegrama_sp(sub='BRASIL, 1962', sem=2), 560, 470, .1, giro=-5), Pousa(telegrama_sp(sub='HAVANA, 1962', sem=1), 1040, 420, .3, giro=3), Pousa(telegrama_sp(sub='WASHINGTON, 1962', sem=4), 1400, 560, .5, giro=-2), LT('TELEGRAMAS DIPLOMÁTICOS DA ÉPOCA', 960, 110, .2, tam=56), CB('ABERTOS PRA QUEM QUISER LER', 960, 800, a, 76, -3, co='#2f5d46'))

# ---------------------------------------------------------------- as outras partes do filme moram em arquivos proprios, lidos aqui em ordem
PARTES = ('f_meio', 'f_mesa', 'f_fim')     # falas 57-86 (padrinho, torneira) | 87-119 (mesa) | 120-160 (aliados, brasil, volta)
for _parte in PARTES:
    _arq = os.path.join(AQ, _parte + '.py')
    if os.path.exists(_arq): exec(compile(open(_arq).read(), _arq, 'exec'))
