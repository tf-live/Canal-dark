"""Filme Projeto Meridian (31/12/2026): o dossie em cima da mesa, como no video de Cuba. Foto e mapa de verdade onde existem, com a data da foto na tela
quando ela nao e do dia narrado; onde nao ha foto livre (a sala protegida, o acordo, a ordem da juiza), desenho nosso, sem fingir documento.
A tela repete quem disse cada coisa: azul e o lado do Pentagono e de quem defende, verde-azulado o das entidades e dos criticos, cinza a imprensa e terceiros."""
import gm as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
from tt_m import T as TT
import gn as _gn_; ICS.setdefault('numero', _gn_._ic_numero)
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
def FR(arq, q, a=(.5, .5, 1.05), b=(.5, .5, 1.18), esc=.86, sat=.8): return Tom(FK(arq, q, a, b), (.94, .98, 1.06), sat, esc)   # foto de hoje, mais fria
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
NOITE = lambda: Solido((12, 14, 20), (24, 28, 38))        # fundo dos graficos
DT = lambda quando, onde='', t0_=.1: Ano(quando, t0_, sub=onde)      # carimbo com a data e o lugar da foto (quando ela nao e do dia narrado)
# ---------------------------------------------------------------- mapas (NASA Blue Marble, com a costa por cima)
LES = Base('mapa_leste.jpg', (-84, 34, -70, 43), 1., estados=0, paises=3, costa=2)
GOI = Base('mapa_goias.jpg', (-56, -20, -40, -8), 1., estados=3, paises=3, costa=2)
NOR = Base('mapa_norte.jpg', (-125, 0, -35, 52), 1., estados=0, paises=3, costa=2)
AME = Base('mapa_americas.jpg', (-112, -42, -26, 42), 1., estados=0, paises=3, costa=2)
def MAPA(base, q, k0, k1, esc=.10): return Mapa(base, (0, *k0), (q.dur, *k1), escuro=esc)
MUNDO = lambda q, k0, k1, esc=.12: Mapa(MUN, (0, *k0), (q.dur, *k1), escuro=esc)
VEU = lambda k=.35, t0_=0., t1_=99.: Escurece(k, t0_, t1_)
# onde esta cada um dos tres na foto oficial de 30/09 (fracao da foto): camisa florida, cabelo branco, terno preto
TRES = dict(luckey=(.145, .20), gingrich=(.245, .33), musk=(.455, .20))
def TF(q, **k): return PR('m_tres', q, **{**dict(y=455, w=1660, h=780, recorte=(0, .02, 1, .72), giro=-1.), **k})     # a foto oficial, sem o telao e a mureta de baixo
class Tom:
    """fonte tingida que ainda sabe onde fica cada ponto da foto (para o alfinete)"""
    def __init__(s, f, cor=(1., 1., 1.), sat=1., esc=1.): s.f, s.g = f, tom(f, cor, sat, esc)
    def __call__(s, t): return s.g(t)
    def xy(s, *a): return s.f.xy(*a)

# ================================================================ 1. GANCHO: a base, o minuto 30 e os tres de pe
@P(I(1), 'real')
def a_mapa(q):
    m_ = MAPA(LES, q, (-77.3, 38.7, 11.), (-77.29, 38.56, 3.4), .06)
    return m_, J(Pin(m_, 'washington', 'WASHINGTON', 150, -120, .35, co='#ffffff', tam=40), Pin(m_, 'quantico', 'QUANTICO', -300, 90, q.t(0, 'Quantico') - .25, co=AMB, tam=60, sub='Virgínia'), LT('30 DE SETEMBRO DE 2026', 960, 790, q.t(0, '30') - .25, tam=66))
@P(I(2))
def a_plateia(q):
    a = q.t(1, '600') - .3; b_ = q.t(1, 'chefe') - .3
    return NOITE(), J(Anim(grade(45, lambda t: 0., t0=.1, x=960, y=545, cols=15, passo=112, tam=42, base='#6b6352')), Num(ate(0, 600, a, a + .8), 960, 190, a, tam=200, sub='MILITARES AMERICANOS NA PLATEIA', subtam=.2, fmt=lambda n: f'UNS {int(round(n))}'), LT('FALA O CHEFE DO PENTÁGONO', 960, 790, b_, tam=60, co=GOV))
@P(I(3))
def a_minuto(q):
    a = q.t(2, 'minuto') - .3; b_ = q.t(2, 'três') - .25; pe = q.t(2, 'fiquem') - .2
    ic = [Pop(icone('pessoa', 170, TIN, AMB), 760 + i * 200, 610 - 0, b_ + i * .12, 99., 0., 1., 2.) for i in range(3)]
    return Mesa(), J(Anim(fita(lambda t: 30.6 * sv(.2, a + .5, t), [(30.6, 'MINUTO 30', AMB, a + .3)])), *ic, LT('TRÊS HOMENS DA PLATEIA, DE PÉ', 960, 800, pe, tam=58))
@P(I(4))
def a_musk(q):
    return NOITE(), J(Anim(trio(sobe=(.10, .22, .34), cores=(AMB, '#b9b3a3', '#b9b3a3'))), LT('O PRIMEIRO', 1290, 150, .35, tam=52, co=CIN), FI('ELON MUSK', 630, 150, q.t(3, 'Elon') - .3, ('dono da SpaceX',), co=AMB, w=440, tam=60, tl=38))
@P(I(5), 'real')
def a_inventor(q):
    f = FR('m_fury2', q, (.5, .5, 1.02), (.55, .5, 1.14), .92, .9); a = q.t(4, 'caça') - .3
    return f, J(DT('SEM DATA', 'caça sem piloto YFQ-44A, em teste na Califórnia'), LT('O SEGUNDO: UM INVENTOR', 560, 300, q.t(4, 'inventor') - .3, tam=56), LT('FABRICA CAÇA SEM PILOTO', 1330, 780, a, tam=60))
@P(I(6), 'real')
def a_expres(q):
    f = FK('m_terra_lua', q, (.5, .5, 1.0), (.47, .52, 1.12)); a = q.t(5, 'base') - .3
    return f, J(DT('2016', 'a Lua passa na frente da Terra · câmera da NASA'), LT('O TERCEIRO: EX-PRESIDENTE DA CÂMARA', 1180, 260, q.t(5, 'ex') - .3, tam=48), LT('PROMETEU UMA BASE NA LUA', 1320, 790, a, tam=58))
@P(I(7))
def a_missao(q):
    a = q.t(6, '120') - .3; b_ = q.t(6, 'guerra') - .3
    ic = [Pop(icone('pessoa', 120, TIN, AMB), 840 + i * 120, 170, .15 + i * .1, 99., 0., 1., 2.) for i in range(3)]
    return Mesa(), J(*ic, Num(ate(0, 120, a, a + .9), 960, 470, a, tam=300, sub='DIAS', subtam=.26), LT('COMO VAI SER A GUERRA DO FUTURO', 960, 790, b_, tam=62))
@P(I(8))
def a_dominios(q):
    a, z = q.t(7, 'debaixo') - .2, q.t(7, 'Lua') - .1
    return NOITE(), J(Anim(dominios(lambda t: 6.3 * lp(a, z, t) + .01, meio='#8d8778')), LT('NAS PALAVRAS DO SECRETÁRIO', 560, 130, .2, tam=48, co=GOV))   # so as duas pontas sao palavras dele: os degraus do meio ficam em cinza
@P(I(9), 'fundo')
def a_detalhe(q): return BO('m_pentagono2', q, .30, 12.), TI('SÓ TEM UM DETALHE', 960, 480, .2, tam=130, co=AMB)
@P(ABRE[0])
def a_vendem(q):
    a = q.t(9, 'Dois') - .25; b_ = q.t(9, 'empresas') - .3; c_ = q.t(9, 'vendem') - .3; X = (520, 960, 1400)
    ic = [Pop(icone('pessoa', 170, TIN, PAP), x, 250, .12 + i * .1, a if i < 2 else 99., 0., 1., 2.) for i, x in enumerate(X)] + [Pop(icone('pessoa', 170, TIN, AMB), x, 250, a + i * .12, 99., 0., 1., 2.) for i, x in enumerate(X[:2])]
    return Mesa(), J(*ic, *[FI('EMPRESA', x, 470, b_ + i * .15, co=AMB, w=360, tam=62, giro=(-2, 2)[i]) for i, x in enumerate(X[:2])], Anim(setas([(520, 545, 660, 690, c_, AMB), (960, 545, 820, 690, c_ + .12, AMB)])),
                     FI('PENTÁGONO', 740, 770, c_ + .25, co=GOV, w=460, tam=70, letra='#ffffff'), LT('VENDEM PRO PRÓPRIO PENTÁGONO', 1390, 770, c_ + .5, tam=46))
PULA(ABRE[1])

# ================================================================ 2. PROMESSA: o nome, o post sem data, as perguntas e o aviso
@P(I(11))
def b_nome(q):
    a = q.t(10, 'Projeto') - .35; b_ = q.t(10, 'aconteceu') - .2
    return Mesa(), J(FO('PROJETO MERIDIAN', 860, 450, a, ('', '', 'PENTÁGONO', '30 DE SETEMBRO DE 2026', ''), sub='O FUTURO DA GUERRA', w=760, tam=78), CB('ACONTECEU', 1400, 690, b_, tam=104, sub='DE VERDADE'))
@P(I(13))
def b_post(q):
    a = q.t(11, 'notícia') - .35; b_ = q.t(11, 'sem') - .2; c_ = q.t(12, 'maior') - .3
    fl = [Pousa(folha('', ('', '', '', '', '', ''), w=430, h=560), 1250 + i * 62, 500 - i * 14, c_ + i * .16, 99., (-5, 3, -2, 4, -3)[i], (0, -80)) for i in range(5)]
    return Mesa(), J(Pousa(post_sp(), 560, 470, a, giro=-3.), LT('DEZEMBRO: O POST VOLTA A CIRCULAR', 560, 110, a + .2, tam=46, co=CIN), CB('SEM A DATA', 560, 700, b_, tam=84), *fl, LT('A HISTÓRIA É BEM MAIOR', 1380, 820, c_ + .7, tam=54))
@P(I(17))
def b_perguntas(q):
    L_ = [(q.t(13, 'projeto') - .8, 'O QUE É O PROJETO?', 'documento'), (q.t(13, 'Quem') - .25, 'QUEM SÃO OS TRÊS?', 'pessoa'), (q.t(14, 'podem') - .5, 'O QUE PODEM E NÃO PODEM?', 'cadeado'), (q.t(15, 'Justiça') - .6, 'POR QUE FOI PARAR NA JUSTIÇA?', 'martelo'), (q.t(16, 'Brasil') - .5, 'E O BRASIL COM ISSO?', 'globo')]
    pos = [(430, 300), (1030, 300), (1570, 330), (640, 640), (1290, 650)]; ov = []
    for i, ((ti, tx_, ic), (x, y)) in enumerate(zip(L_, pos)): ov += [FI(tx_, x, y, ti, co=(AMB, AMB, AMB, CRI, AMB)[i], w=(520, 480, 480, 620, 520)[i], tam=40, giro=(-2, 2, -3, 2, -2)[i]), IC(ic, x - (250, 230, 230, 300, 250)[i], y - 90, ti + .1, 110)]
    return Mesa(), J(LT('BORA POR PARTES', 960, 100, .2, tam=56), *ov)
@P(I(19))
def b_aviso(q):
    a = q.t(17, 'torcida') - .3; L_ = [(q.t(17, 'data') - .2, 'DATA', 'calendario'), (q.t(17, 'número') - .2, 'NÚMERO', 'numero'), (q.t(17, 'fonte') - .2, 'FONTE', 'papel')]; ov = []; v = q.t(18, 'vale') - .3
    for i, (ti, n, ic) in enumerate(L_): ov += [IC(ic, 460 + i * 300, 360, ti, 170, t1=v), FI(n, 460 + i * 300, 520, ti + .08, co=AMB, w=250, tam=56, t1=v)]
    return Mesa(), J(LT('AQUI NÃO TEM TORCIDA', 960, 130, a, tam=64, t1=v), *ov, dia('DEZEMBRO', 31, '2026', 620, 450, v + .1, esc=1.5, giro=-3.), LT('TUDO AQUI VALE ATÉ 31/12/2026', 1300, 400, v + .4, tam=48), LT('A HISTÓRIA TÁ ANDANDO', 1300, 540, q.t(18, 'história') - .3, tam=48, co=CIN))
@P(I(21))
def b_guarda(q):
    a = q.t(20, 'presidente') - .3; b_ = q.t(20, 'estudo') - .3
    return Mesa('noite'), J(LT('GUARDA ISSO PRO FINAL', 960, 120, .25, tam=60), Pop(icone('pessoa', 230, TIN, PAP), 560, 430, a, 99., 0., 1., 2.), TI('?', 560, 410, a + .2, tam=150, co=VRM), LT('UM PRESIDENTE AMERICANO', 560, 640, a + .3, tam=44, co=CIN),
                            FO('ESTUDO SECRETO', 1300, 450, b_, ('', '', '', ''), sub='O MAIS FAMOSO DESSE TIPO', w=600, tam=66), CB('SEGREDO MÁXIMO', 1300, 640, b_ + .5, tam=56))
@P(P0('t00'))
def b_guarda2(q):
    a = q.t(21, 'oito') - .3; b_ = q.t(21, 'avisou') - .3
    return Mesa('noite'), J(Pop(icone('pessoa', 230, TIN, PAP), 460, 430, -1., 99., 0., 1., 2.), TI('?', 460, 410, -1., tam=150, co=VRM), FO('ESTUDO SECRETO', 960, 300, -1., ('', ''), sub='O MAIS FAMOSO DESSE TIPO', w=520, tam=56, giro=2.), Anim(setas([(960, 420, 960, 560, a, AMB)])),
                            LT('8 ANOS DEPOIS', 1240, 490, a + .1, tam=56), FI('AVISOU DO PERIGO', 960, 660, b_, co=VRM, w=620, tam=68, letra='#ffffff'), LT('O MESMO HOMEM', 460, 640, q.t(21, 'mesmo') - .3, tam=44, co=CIN))
TOON('t00')
@P(I(24), 'fundo')
def b_naovai(q):
    return BO('m_pentagono2', q, .30, 11.), J(CB('NÃO VAI', 960, 400, q.t(23, 'Não') + .05, tam=190, giro=-4.), LT('A PRIMEIRA COISA PRA ENTENDER', 960, 720, q.t(23, 'primeira') - .3, tam=58))
# ================================================================ 3. QUANTICO: quem fala, pra quem, os seis anuncios e o segundo
@P(I(25), 'real')
def c_base(q):
    m_ = MAPA(LES, q, (-77.15, 38.72, 4.6), (-77.2, 38.68, 3.0), .06)
    return m_, J(Pin(m_, 'washington', 'WASHINGTON', 170, -110, q.t(24, 'Washington') - .3, co='#ffffff', tam=46), Pin(m_, 'quantico', 'QUANTICO', -330, 70, .3, co=AMB, tam=60, sub='base dos fuzileiros navais'))
@P(I(27), 'fundo')
def c_hegseth(q):
    b_ = q.t(26, 'secretário') - .35
    return BO('m_pentagono', q, .34, 9.), J(IC('megafone', 520, 440, .2, 250), LT('PETE HEGSETH', 1240, 420, q.t(25, 'Pete') - .3, tam=82, sub='secretário de Defesa de Donald Trump', co=GOV, t1=b_), LT('“SECRETÁRIO DA GUERRA”', 1240, 420, b_ + .05, tam=72, sub='o outro nome do cargo, usado pelo governo', co=GOV))
@P(I(28))
def c_plateia(q):
    a = q.t(27, 'sargentos') - .3
    return NOITE(), J(Anim(grade(45, lambda t: 0., t0=.1, x=960, y=360, cols=15, passo=112, tam=42, base='#6b6352')), LT('A PLATEIA DE QUANTICO', 960, 110, .2, tam=50, co=CIN), CB('SEM GENERAIS', 500, 690, q.t(27, 'generais') - .1, tam=70, giro=-4.), FI('SARGENTOS', 1090, 700, a, co=GOV, w=400, tam=62, letra='#ffffff', giro=-2.),
                      FI('CAPITÃES', 1520, 710, q.t(27, 'capitães') - .3, co=GOV, w=360, tam=62, letra='#ffffff', giro=2.))
@P(I(29))
def c_camiseta(q):
    a = q.t(28, 'camiseta') - .35; sd = [IC('soldado', 1060 + i * 150, 330, .2 + i * .08, 120, t1=99.) for i in range(5)]
    return Mesa(), J(LT('DE MANHÃ: EXERCÍCIO COM A TROPA', 1360, 170, .2, tam=46, co=CIN), *sd, Pousa(camiseta(), 520, 480, a, giro=-3.), LT('A FRASE NA CAMISETA DO SECRETÁRIO', 1360, 600, a + .4, tam=44))
@P(I(30))
def c_anoantes(q):
    a = q.t(29, 'cúpula') - .4
    return Mesa(), J(LT('QUANTICO, NO MESMO LUGAR', 960, 120, q.t(29, 'mesmo') - .3, tam=56), FI('2025', 560, 470, .2, ('PRA CÚPULA:', 'GENERAIS E ALMIRANTES'), co=CIN, w=640, tam=110, tl=44, giro=-2.), FI('2026', 1360, 470, .35, ('PRA BASE:', 'SARGENTOS E CAPITÃES'), co=GOV, w=640, tam=110, tl=44, giro=2., letra='#ffffff'), Anim(setas([(900, 470, 1020, 470, .6, AMB)])))
@P(I(31))
def c_discurso(q):
    a = q.t(30, '52') - .3; b_ = q.t(30, 'seis') - .3
    return NOITE(), J(Anim(fita(lambda t: 52 * sv(.2, a + 1.0, t), ())), Num(ate(0, 52, a, a + .8), 620, 560, a, tam=230, sub='MINUTOS', subtam=.26), Num(lambda t: 6, 1320, 560, b_, tam=230, co='#ffffff', sub='ANÚNCIOS', subtam=.26))
@P(I(33))
def c_comando(q):
    a = q.t(31, 'comando') - .3; b_ = q.t(32, 'Comando') - .3; c_ = q.t(32, 'volta') - .25
    return NOITE(), J(Anim(fita(lambda t: 21.934, [(21.934, '1º ANÚNCIO', GOV, .25)])), IC('drone', 780, 520, q.t(31, 'drones') - .2, 170, t1=b_), IC('robo', 1140, 520, q.t(31, 'robôs') - .2, 170, t1=b_), LT('UM COMANDO MILITAR NOVO', 960, 700, a, tam=58, t1=b_),
                     LT('COMANDO DE GUERRA AUTÔNOMA', 960, 540, b_ + .05, tam=92, co=GOV), FI('A GENTE VOLTA NELE', 1340, 730, c_, co=PAP, w=600, tam=56, giro=-2.))
@P(I(34))
def c_outros(q):
    L_ = [(q.t(33, 'base') - .3, 'BASE NOVA', (), 'predio'), (q.t(33, 'energia') - .3, 'ENERGIA PRÓPRIA', ('nos quartéis',), 'raio'), (q.t(33, 'escritório') - .3, 'ESCRITÓRIO', ('de assuntos religiosos',), 'papel')]; ov = []
    for i, (ti, n, l, ic) in enumerate(L_): ov += [IC(ic, 400 + i * 560, 320, ti, 180), FI(n, 400 + i * 560, 560, ti + .08, l, co=AMB, w=500, tam=58, tl=40, giro=(-2, 2, -2)[i])]
    return Mesa(), J(LT('TEM TAMBÉM', 960, 120, .2, tam=56), *ov)
@P(I(35))
def c_corte(q):
    a = q.t(34, '20') - .3; b_ = q.t(34, 'generais') - .3
    return Mesa(), J(LT('E UM CORTE', 960, 140, q.t(34, 'corte') - .3, tam=60), Num(ate(0, 20, a, a + .7), 960, 430, a, tam=330, co=VRM, fmt=lambda n: f'−{int(round(n))}%'), LT('DE GENERAIS E ALMIRANTES', 960, 720, b_, tam=62))
@P(I(36), 'real')
def c_segundo(q):
    m_ = MUNDO(q, (-40., 18., 170.), (-20., 10., 232.), .2)
    return m_, J(TI('O 2º ANÚNCIO', 960, 430, q.t(35, 'segundo') - .5, tam=170, co=AMB), LT('O QUE RODOU O MUNDO', 960, 650, q.t(35, 'rodou') - .3, tam=56))
@P(I(37), 'fundo')
def c_longe(q):
    return BO('m_pentagono', q, .40, 9.), J(LT('HEGSETH DIZ', 960, 250, .2, tam=52, co=GOV), TI('DÉCADAS À FRENTE', 960, 480, q.t(36, 'Décadas') - .25, tam=150))
@P(I(38), 'fundo')
def c_sozinho(q):
    return BO('m_pentagono', q, .36, 10., (1.16, 1.24)), CT('O Pentágono não pode prever sozinho a guerra do futuro', 'O ARGUMENTO DE HEGSETH', 960, 470, q.t(37, 'Pentágono') - .5, co=GOV, w=1240, tam=62, aspas=False)
@P(I(40))
def c_mesmas(q):
    a = q.t(38, 'mesmas') - .4; f_ = q.t(39, 'fora') - .5
    return NOITE(), J(Anim(ciclo(a, f_)), LT('O MOTIVO, SEGUNDO O SECRETÁRIO', 960, 130, .25, tam=50, co=GOV, t1=q.i(39)), LT('POR ISSO, GENTE DE FORA', 960, 130, q.i(39) + .05, tam=54))
@P(I(41))
def c_futurista(q):
    return Mesa(), J(LT('O ESTUDO, NAS PALAVRAS DE HEGSETH', 960, 160, .25, tam=56, co=GOV), CT('futurista de propósito', 'PETE HEGSETH', 960, 500, q.t(40, 'futurista') - .3, quando='sobre o estudo, em 30/09/2026', co=GOV, w=1100, tam=84))
@P(I(42))
def c_prazo(q):
    a = q.t(41, '120') - .3; b_ = q.t(41, '28') - .3; d30 = dia_n(30, 9)
    return NOITE(), J(Anim(linha([(d30, '30/09 · ANÚNCIO', GOV, .25, -1), (dia_n(28, 1), '28/01/2027 · PRAZO', AMB, b_, -1)], faixa=(d30, lambda t: d30 + 120 * sv(a, a + 1.4, t), AMB), y=330)), Num(ate(0, 120, a, a + 1.2), 960, 640, a, tam=210, sub='DIAS', subtam=.26))
@P(I(43))
def c_relatorio(q):
    a = q.t(42, 'relatório') - .35; b_ = q.t(42, 'anexo') - .35
    return Mesa(), J(FO('RELATÓRIO', 620, 470, a, ('', '', '', '', ''), sub='PÚBLICO', w=520, tam=70, giro=-3.), FO('ANEXO', 1300, 480, b_, ('', '', '', '', ''), sub='SÓ PRO GOVERNO', w=520, tam=70, giro=2.5), CB('SECRETO', 1300, 560, b_ + .45, tam=100))
@P(I(45))
def c_sala(q):
    a = q.t(43, 'primeira') - .3; b_ = q.t(44, 'sala') - .4
    return NOITE(), J(LT('A PRIMEIRA REUNIÃO: LOGO DEPOIS DO DISCURSO', 960, 130, a, tam=50), Anim(planta(max(.1, q.t(43, 'ali') - .4), b_)))
@P(I(46))
def c_segunda(q):
    a = q.t(45, 'segunda') - .3; b_ = q.t(45, 'dois') - .3
    return Mesa(), J(dia('OUTUBRO', 1, '2026', 520, 460, .2, esc=1.5, giro=-3.), LT('A SEGUNDA REUNIÃO', 1260, 250, a, tam=60), *[Pop(icone('pessoa', 170, TIN, PAP), 1120 + i * 280, 470, b_ + i * .12, 99., 0., 1., 2.) for i in range(2)], LT('DOIS SENADORES NA MESA', 1260, 670, b_ + .3, tam=52, co=CIN))

# ================================================================ 4. O ESTUDO: o que nao e, quem chefia, quem escreve e o que os tres fazem
@P(I(49))
def d_naoe(q):
    a = q.t(47, 'comando') - .3; a2 = q.t(47, 'Nenhum') - .3; b_ = q.t(48, 'programa') - .3; c_ = q.t(48, 'estudo') - .3
    return Mesa(), J(LT('O QUE O PROJETO MERIDIAN NÃO É', 960, 110, .25, tam=56), FI('UM COMANDO', 520, 380, a, ('nenhum dos três', 'manda em tropa'), co=CIN, w=520, tam=60, tl=40, giro=-2.), CB('NÃO', 520, 560, a + .35, tam=90), FI('UM PROGRAMA DE ARMAS', 1400, 360, b_, co=CIN, w=600, tam=52, giro=2.), CB('NÃO', 1400, 500, b_ + .35, tam=90),
                     FI('É UM ESTUDO', 960, 720, c_, co=AMB, w=640, tam=84, giro=-1.))
@P(I(50), 'fundo')
def d_aviso(q):
    a = q.t(49, 'estratégia') - .3; b_ = q.t(49, 'política') - .3
    return BO('m_pentagono', q, .34, 10.), J(LT('O PRÓPRIO HEGSETH AVISOU', 960, 150, .2, tam=56, co=GOV), FI('ESCREVER ESTRATÉGIA', 560, 470, a, co=PAP, w=600, tam=52, giro=-2.), CB('NÃO', 560, 620, a + .3, tam=96), FI('FAZER POLÍTICA NOVA', 1360, 470, b_, co=PAP, w=600, tam=52, giro=2.), CB('NÃO', 1360, 620, b_ + .3, tam=96))
@P(I(52))
def d_duas(q):
    a = q.t(51, 'terrenos') - .35; b_ = q.t(51, 'capacidades') - .35
    return Mesa(), J(LT('É PRA APONTAR DUAS COISAS', 960, 120, .2, tam=58), FI('1. TERRENOS', 540, 460, a, ('onde os Estados Unidos', 'precisam mandar'), co=AMB, w=680, tam=72, tl=42, giro=-2.), FI('2. CAPACIDADES', 1380, 460, b_, ('que os Estados Unidos', 'precisam dominar'), co=AMB, w=680, tam=72, tl=42, giro=2.))
@P(I(53))
def d_horizonte(q):
    return NOITE(), J(LT('O HORIZONTE DO ESTUDO', 960, 140, .2, tam=56, sub='segundo o Pentágono', co=GOV, ts=.58), Anim(regua(.2, q.t(52, 'dez') - .3, y=520)))
@P(I(54))
def d_chefe(q):
    return NOITE(), J(Anim(trio()), LT('QUEM CHEFIA O ESTUDO?', 960, 120, .25, tam=80), CB('NENHUM DOS TRÊS', 960, 390, q.t(53, 'nenhum') - .2, tam=110))
@P(I(56), 'fundo')
def d_michael(q):
    a = q.t(54, 'Emil') - .3; b_ = q.t(55, 'Vale') - .3
    return BO('m_pentagono2', q, .34, 9.), J(FI('EMIL MICHAEL', 960, 290, a, ('diretor de tecnologia do Pentágono',), co=GOV, w=940, tam=90, tl=46, letra='#ffffff', giro=-1.), LT('VEIO DO VALE DO SILÍCIO', 620, 600, b_ + .05, tam=54), LT('FOI EXECUTIVO DO UBER', 1300, 730, q.t(55, 'executivo') - .3, tam=54))
@P(I(57), 'fundo')
def d_senado(q):
    a = q.t(56, '54') - .3; b_ = q.t(56, '43') - .3
    return BO('m_capitolio', q, .36, 9.), J(LT('2025: O SENADO APROVA O NOME DELE', 960, 150, .2, tam=56), Anim(barras([(a, 'A FAVOR', 54, GOV, '54'), (b_, 'CONTRA', 43, CIN, '43')], x0=420, y0=330, w=1100, hb=120, vao=90, maxv=60., tam=48)))
@P(I(59), 'real')
def d_mitre(q):
    # exame de 01/01/2027: o carimbo e o predio respondiam a pergunta antes da voz. Agora a pergunta vai em cima do predio fora de foco,
    # e a foto nitida (recortada abaixo do letreiro da fachada: tela sem marca de ninguem) so entra quando a voz diz o nome
    a = I(58) - q.a; f = Corta((0, BO('m_mitre_l', q, .42, 18.)), (a, FR('m_mitre_l', q, (.45, .5, 1.02), (.42, .5, 1.12), .92, .9)))
    return f, J(LT('QUEM ESCREVE O RELATÓRIO?', 960, 330, .25, tam=64, t1=a), CB('TAMBÉM NÃO SÃO OS TRÊS', 960, 570, q.t(57, 'não') - .15, tam=84, giro=-3., t1=a), DT('MAR 2017', 'sede da MITRE, em McLean, na Virgínia', a + .2),
                LT('MITRE', 1300, 560, q.t(58, 'MITRE') - .08, tam=110, sub='entidade sem fins lucrativos', co=CIN), LT('FAZ PESQUISA PRO GOVERNO', 1300, 760, q.t(58, 'pesquisa') - .3, tam=52))
@P(P0('t01'))
def d_mitre2(q):
    a = q.t(59, '30') - .35; b_ = q.t(60, 'MITRE') - .15
    return Mesa(), J(FO('RELATÓRIO PÚBLICO', 500, 470, a, ('', '', '', '', '', ''), sub='ATÉ 30 PÁGINAS', w=560, tam=58, giro=-3.), CT('A MITRE responde pela análise e pelas recomendações', 'O PENTÁGONO', 1260, 480, b_, co=GOV, w=900, tam=52, aspas=False))
TOON('t01')
@P(I(64))
def d_codir(q):
    a = q.t(62, 'codiretores') - .3; b_ = q.t(62, '21') - .3; c_ = q.t(63, 'ideias') - .5
    return NOITE(), J(Anim(grade(21, lambda t: 3 * sv(a, a + .5, t), t0=b_ - .2, x=640, y=480, passo=140, tam=54, n_b=0)), LT('3 CODIRETORES', 640, 130, a, tam=60), Num(lambda t: 21, 1450, 330, b_, tam=250, co='#ffffff', sub='PESSOAS NO GRUPO', subtam=.17),
                     CT('As ideias do grupo orientam o relatório', 'A MITRE', 1440, 720, c_, co=CIN, w=800, tam=46, aspas=False))
@P(I(65))
def d_forcas(q):
    return NOITE(), J(Anim(rede(.3, centro='MERIDIAN', nos=('soldado', 'navio', 'caca', 'satelite', 'foguete', 'submarino'))), LT('AVISO ÀS FORÇAS ARMADAS', 400, 130, .2, tam=48, co=GOV, sub='liguem as suas pesquisas ao Meridian', ts=.65))
@P(I(66))
def d_chamada(q):
    a = q.t(65, 'chamada') - .35; b_ = q.t(65, '12') - .3
    return Mesa(), J(IC('megafone', 300, 330, .2, 180), LT('ATÉ O PÚBLICO PÔDE MANDAR IDEIA', 960, 130, .3, tam=52), FO('CHAMADA DE IDEIAS', 780, 540, a, ('', '', '', ''), sub='ABERTA PELA MITRE', w=600, tam=58, giro=-2.), dia('NOVEMBRO', 12, '2026', 1440, 560, b_, esc=1.3, giro=3.), LT('PRAZO:', 1440, 290, b_ + .2, tam=46, co=CIN))
@P(I(67))
def d_21(q):
    return NOITE(), J(TI('21', 960, 430, q.t(66, '21') - .3, tam=430, co=AMB), LT('GUARDA ESSE NÚMERO', 960, 150, .2, tam=58), CB('ELE VOLTA', 1400, 700, q.t(66, 'volta') - .15, tam=90, co=CIN))

# ---------------------------------------------------------------- as outras partes do filme moram em arquivos proprios, lidos aqui em ordem
PARTES = ('f_m2', 'f_m3', 'f_m4', 'f_m5')
for _parte in PARTES:
    _arq = os.path.join(AQ, _parte + '.py')
    if os.path.exists(_arq): exec(compile(open(_arq).read(), _arq, 'exec'))
