"""Filme dos 5 bichos refeito com fotos reais, mapa de satelite e o elenco 3D. Cada plano devolve (fonte, sobreposicao)."""
import os; os.environ['VIDEO'] = 'bichos'
import gk as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})   # traz tambem os nomes com _ na frente
from tt_b import T as TT
from rato_b_t import R as RR
P0 = lambda n: TT[n][0]; P1 = lambda n: TT[n][1]
AZE = '#0f1738'
def TOON(n, dic=TT):
    a, b = dic[n]; f = lambda q: (toon(n)(q), None); f.__name__ = n; plano(a, b)(f)
PER = lambda s=1: (lambda t: pergaminho(s).copy())
def cap(foto, num, nome, b, w_n, w_no, sub='', **k):
    def f(q): return foto(q), J(Numero(num, nome, q.t(b, w_n) - .10, q.t(b, w_no) - .12, q.dur + 9, sub))
    return f
# ================================================================ 1. GANCHO
@plano(0, p(0, 'publicar') - .10)
def a_desenha(q): return PER(), J(Tinta('gal_1847', 1010, 520, 880, .10, 2.3), Escreve('desenhado no Brasil...', 350, 300, 66, .5, 1.0))
@plano(p(0, 'publicar') - .10, p(0, 'e', 1) - .10)
def a_livro(q): return Lado('hnb_cor', q.dur + .3, 960, 1100, 1010, zoom=(1.0, 1.10), foco=(.5, .12), escuro=.55, borda=(120, 84, 48)), None
@plano(p(0, 'e', 1) - .10, p(0, 'confirmar') - .14)
def a_conta(q): a = q.t(0, 'trezentos') - .3; return Borra(FotoK('post_b', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.3)), 7., .50), J(Contador(960, 430, a, 1.5, 0, 358, 99, 400), ET('ANOS', 960, 700, q.t(0, 'anos') - .1, 99, AM, '#1b2350', 96))
@plano(p(0, 'confirmar') - .14, t0(1) - .12)
def a_macaco(q): f = FotoK('gal_b', (0, .62, .36, 1.5), (q.dur, .60, .40, 1.15)); return f, Clarao(0., .4)
@plano(t0(1) - .12, p(1, 'E', 1) - .12)
def a_brasil(q): m_ = Mapa(BRA, (0, -54, -14, 62), (q.dur, -50, -13, 48)); return m_, J(ET('AQUI NO BRASIL', 960, 150, q.t(1, 'aqui') - .1, 99, AM, '#1b2350', 78))
@plano(p(1, 'E', 1) - .12, p(1, 'escondido') - .12)
def a_mico(q): return FotoK('mico_c', (0, .5, .5, 1.0), (q.dur, .68, .42, 1.35)), None
@plano(p(1, 'escondido') - .12, P0('m00'))
def a_ninho(q): return FotoK('sold_ninho', (0, .5, .5, 1.0), (q.dur, .55, .52, 1.25)), None
TOON('m00'); TOON('m01')
# ================================================================ 2. PROMESSA
@plano(ABRE[1], p(3, 'Nada') - .12)
def b_mapa(q):
    m_ = Mapa(BRA, (0, -52, -14.5, 74), (q.dur, -47.5, -14.5, 58)); a = q.t(3, 'bichos') - .1; L_ = [('5', -39.35, -7.25), ('4', -48.15, -25.4), ('3', -41.5, -9.8), ('2', -43.0, -16.9), ('1', -35.2, -7.1)]; ps = [Pop(G.etiqueta(n, AM, AZE, 60), 0, 0, 0) for n, *_ in L_]
    class Pn:
        def __init__(s, n, lo, la, t): s.sp, s.p = G.etiqueta(n, AM, AZE, 58), (lo, la, t)
        def __call__(s, im, t):
            lo, la, a_ = s.p
            if t < a_: return im
            x, y = m_.ll(lo, la); k = pop(t, a_, 99, .3); r = int(16 * 8); im = np.ascontiguousarray(im); u = (t - a_) % 1.4 / 1.4; cv2.circle(im, (int(x * 8), int(y * 8)), int((16 + 44 * u) * 8), (255, 214, 90), 3, cv2.LINE_AA, 3) if u < .9 else None; cv2.circle(im, (int(x * 8), int(y * 8)), r, (255, 255, 255), -1, cv2.LINE_AA, 3); cv2.circle(im, (int(x * 8), int(y * 8)), int(11 * 8), (229, 64, 60), -1, cv2.LINE_AA, 3); return cola(im, s.sp, x + (74 if s is not L__[2] else -74), y - 46, k)
    L__ = [Pn(n, lo, la, a + .32 * i) for i, (n, lo, la) in enumerate(L_)]; return m_, J(*L__, ET('NOME CIENTÍFICO', 420, 210, q.t(3, 'nome') - .1, 99, '#ffffff', AZE, 60), ET('ENDEREÇO NO MAPA', 420, 330, q.t(3, 'endereco') - .1, 99, AM, AZE, 60))
@plano(p(3, 'Nada') - .12, p(3, 'A', 1) - .15)
def b_lenda(q): return FotoK('mico_a', (0, .56, .24, 1.9), (q.dur, .56, .24, 2.15)), J(Carimbo_('NÃO É LENDA', 1420, 760, q.t(3, 'lenda') - .05, 99, 110, -7))
def Carimbo_(t, x, y, t0_, t1_=99., tam=190, giro=-11, co='#e0252f'): return G.Carimbo(t, x, y, t0_, t1_, tam, giro, co)
@plano(p(3, 'A', 1) - .15, t1(3) + .45)
def b_fila(q):
    a = q.t(3, 'menos') - .2; m_ = q.t(3, 'macaco') - .25; return Borra(FotoK('mata_d', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.2)), 8., .55), Fila([('sold_a', (.40, .32, 1.9), '5', a), ('mico_a', (.56, .28, 1.6), '4', a + .30), ('tatu_a', (.40, .5, 1.25), '3', a + .60), ('rol_a', (.56, .42, 1.9), '2', a + .90), ('gal_a', (.6, .3, 1.35), '1', m_)], misterio=(4,), y=490)
# ================================================================ 3. SOLDADINHO
@plano(t1(3) + .45, t0(5) - .20)
def c_cinco(q): return FotoK('sold_b', (0, .62, .50, 1.05), (q.dur, .50, .42, 1.35)), J(Numero('5', 'Soldadinho-\ndo-araripe', q.t(4, 'cinco') - .10, q.t(4, 'soldadinho') - .12, q.dur + 9))
@plano(t0(5) - .20, p(5, 'a', 1) - .10)
def c_ceara(q): m_ = Mapa(NEB, (0, -40, -7, 9.5), (.4, -39.6, -6.6, 8.4), (q.dur, -39.4, -6.9, 6.6)); return m_, J(Acende(m_, 'Ceará', .15), Ponto(m_, -39.4, -7.35, 'CHAPADA DO ARARIPE', 170, 90, q.t(5, 'Chapada') - .15), ET('CEARÁ', 760, 300, q.t(5, 'Ceara') - .1, 99, AM, AZE, 76))
@plano(p(5, 'a', 1) - .10, t0(6) - .20)
def c_agua(q): b = q.t(5, 'forma') - .1; return Passa((0, FotoK('ara_d', (0, .5, .55, 1.0), (b + .3, .5, .45, 1.15))), (b, FotoK('mata_a', (0, .5, .6, 1.02), (q.dur - b, .5, .5, 1.22))), fus=.35), None
@plano(t0(6) - .20, p(6, 'dois') - .12)
def c_dez96(q): return FotoK('ara_b', (0, .5, .5, 1.0), (q.dur, .62, .55, 1.25)), J(faixa('DEZEMBRO DE 1996', 'Chapada do Araripe', .2))
@plano(p(6, 'dois') - .12, p(6, 'quando') - .15)
def c_arajara(q): m_ = Mapa(NEB, (0, -39.4, -6.9, 5.2), (q.dur, -39.35, -7.25, 2.6)); return m_, J(Acende(m_, 'Ceará', -.4, f=.22), Ponto(m_, -39.4, -7.37, 'ARAJARA', -190, 120, q.t(6, 'Arajara') - .15, co='#ff5a4d', tam=56), Ponto(m_, -39.30, -7.31, 'BARBALHA', 210, -130, q.t(6, 'Barbalha') - .15, tam=50))
@plano(p(6, 'quando') - .15, P0('m02'))
def c_bino(q):
    a = q.t(6, 'passarinho') - .15; f = FotoK('sold_a', (0, .80, .62, 2.4), (a - .1, .70, .40, 2.2), (a + .55, .36, .245, 1.9), (q.dur, .37, .255, 2.0)); return Binoculo(f, 410), None
TOON('m02')
@plano(P1('m02'), P0('m03'))
def c_ficha(q): f = FotoK('sold_a', (0, .42, .38, 1.22), (q.dur, .43, .37, 1.32)); return f, J(ponta(f, .32, .40, 'BRANCO', -330, 90, -.2, tam=54), ponta(f, .475, .47, 'ASA PRETA', 330, 130, .02, tam=54), ponta(f, .35, .150, 'TOPETE VERMELHO', 440, 60, q.t(7, 'vermelho') - .22, co='#ff4d4d', tam=54))
TOON('m03')
@plano(P1('m03'), p(8, 'e', 3) - .12 if False else p(8, 'hoje') - .15)
def c_1998(q): return FotoK('sold_c', (0, .45, .40, 1.05), (q.dur, .42, .34, 1.4)), J(faixa('ESPÉCIE NOVA: 1998', 'Antilophia bokermanni', q.t(8, 'descrito') - .1))
@plano(p(8, 'hoje') - .15, t0(9) - .20)
def c_unica(q): m_ = Mapa(BRA, (0, -46, -9, 34), (q.dur, -40.5, -6, 15), escuro=.35); return m_, J(Acende(m_, 'Ceará', q.t(8, 'so') - .5, f=.55), Boneca(sprite(recorta('sold_c', MID + '/_sold.png', (.24, .08, .84, .99)), 420), lambda t: (1420, 560 + 8 * math.sin(t * 2), pop(t, q.t(8, 'ave') - .2, 99, .35), 0, 1)), ET('SÓ EXISTE AQUI', 560, 180, q.t(8, 'existe') - .15, 99, AM, AZE, 74))
@plano(t0(9) - .20, p(9, 'onde') - .12)
def c_ninho(q): return FotoK('sold_ninho', (0, .5, .5, 1.05), (q.dur, .56, .50, 1.35)), None
@plano(p(9, 'onde') - .12, p(9, 'Em') - .15)
def c_seca(q): a = q.t(9, 'some') - .2; return Seca(FotoK('mata_a', (0, .5, .5, 1.05), (q.dur, .5, .56, 1.2)), a, a + 1.1, fim=.62), J(Boneca(sprite(recorta('sold_c', MID + '/_sold.png', (.24, .08, .84, .99)), 520), lambda t: (1330, 520, 1., 0, 1 - sv(q.t(9, 'some', 2) - .15, q.t(9, 'some', 2) + .6, t))))
@plano(p(9, 'Em') - .15, t0(10) - .20)
def c_refugio(q): return FotoK('ara_c', (0, .5, .70, 1.0), (q.dur, .5, .38, 1.12)), J(faixa('2019', '', .15), Pop(placa_verde(('REFÚGIO DE VIDA SILVESTRE', 'SOLDADINHO-DO-ARARIPE'), 1120, 78), 960, 560, q.t(9, 'refugio') - .2, 99))
@plano(t0(10) - .20, p(10, 'Mas') - .15)
def c_seculo(q): a, b = q.t(10, 'atravessou') - .2, q.t(10, 'escondido') + .2; return FotoK('sold_b', (0, .50, .45, 1.9), (q.dur, .50, .45, 1.25)), J(Conta(lambda t: 1900 + 96 * lp(a, b, t), 420, 250, a - .15, 99, 200, fmt=lambda n: str(int(n))))
@plano(p(10, 'Mas') - .15, t0(11) - 1.35)
def c_sp(q): m_ = Mapa(PRSP, (0, -46.8, -24.0, 7.2), (q.dur, -47.3, -24.3, 5.6)); return m_, J(Ponto(m_, -46.63, -23.55, 'SÃO PAULO', 200, -120, q.t(10, 'poucas') - .5, tam=56), Pop(_tit('?', 210, '#ffd02e'), *m_.xy(m_.b.px(-48.6, -25.3)) if False else (560, 640), q.t(10, 'escondeu') - .1))
# ================================================================ 4. MICO
@plano(t0(11) - 1.35, t0(12) - .15)
def d_quatro(q): return FotoK('mico_a', (0, .70, .40, 1.05), (q.dur, .60, .34, 1.35)), J(Numero('4', 'Mico-leão-de-\ncara-preta', q.t(11, 'quatro') - .10, q.t(11, 'mico') - .12, q.dur + 9))
@plano(t0(12) - .15, p(12, 'Praia') - .15)
def d_mapa(q): m_ = Mapa(PRSP, (0, -47.4, -24.65, 8.4), (q.dur, -47.35, -24.62, 6.6)); return m_, J(Acende(m_, 'Paraná', q.t(12, 'Parana') - .2, f=.22), Reta(m_, (-46.63, -23.55), (-48.15, -25.45), '250 km', q.t(12, 'duzentos') - .2, .9), Ponto(m_, -48.15, -25.45, 'SUPERAGUI', 230, 110, q.t(12, 'Superagui') - .15, co='#ff5a4d', tam=60), Ponto(m_, -46.63, -23.55, 'SÃO PAULO', 200, -110, q.t(12, 'duzentos') - .5, tam=54))
@plano(p(12, 'Praia') - .15, t0(13) - .20)
def d_vila(q): a, b = q.t(12, 'Mata') - .1, q.t(12, 'uma') - .1; return Passa((0, FotoK('sup_praia', (0, .5, .6, 1.05), (2., .55, .6, 1.2))), (a, FotoK('mata_c', (0, .5, .5, 1.05), (2., .5, .5, 1.2))), (b, FotoK('sup_a', (0, .32, .72, 1.5), (3., .40, .66, 1.15)))), None
TOON('m04')
@plano(P1('m04'), p(14, 'quando') - .15)
def d_1990(q): return FotoK('mico_b', (0, .46, .28, 1.2), (q.dur, .50, .30, 1.5)), J(Pop(_tit('1990', 300, '#ffd02e'), 1390, 300, q.t(14, 'mil') - .1))
@plano(p(14, 'quando') - .15, p(14, 'E', 2) - .15)
def d_duas(q): return FotoK('mico_c', (0, .30, .55, 1.3), (q.dur, .66, .42, 1.6)), J(ET('ESPÉCIE NOVA', 520, 200, q.t(14, 'descreveram') - .1, 99, '#22b45e', '#ffffff', 78, '#ffffff'))
@plano(p(14, 'E', 2) - .15, t0(15) - .20)
def d_nome(q): return FotoK('sup_pesc', (0, .5, .5, 1.05), (q.dur, .52, .60, 1.3)), J(ET('CAIÇARAS', 960, 170, q.t(14, 'caicaras') - .1, 99, AM, AZE, 84), Pop(G.titulo('Leontopithecus', 112, '#ffffff'), 960, 560, q.t(14, 'Leonto') - .05), Pop(G.titulo('caissara', 132, '#ffd02e'), 960, 715, q.t(14, 'caissara') - .05))
class Coisas:
    """objetos de 1990 em cartoes brancos"""
    def __init__(s, its):
        s.it = []
        for a, x, w, h, t, neg in its: im = cv2.imread(acha_midia(a))[..., ::-1]; k = min(w / im.shape[1], h / im.shape[0]) * .92; q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); c = np.zeros((h, w, 3), np.uint8); c[:] = (8, 8, 9) if neg else (255, 255, 255); y0, x0 = (h - q.shape[0]) // 2, (w - q.shape[1]) // 2; c[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = q; sp = np.zeros((h + 60, w + 60, 4), np.uint8); sp[22:h + 38, 22:w + 38] = (255, 199, 46, 255); sp[30:h + 30, 30:w + 30, :3] = c; s.it.append((Cm.sombra(sp, dy=10, s=12, f=.45), x, t))
    def __call__(s, im, t):
        im = np.ascontiguousarray(im)
        for i, (sp, x, t0_) in enumerate(s.it): im = cola(im, sp, x, 560 + 4 * math.sin(t * 1.7 + i), pop(t, t0_, 99, .3), (-2.2, 0, 2.2)[i]) if t > t0_ else im
        return im
BF = lambda q, c_: Passa((0, Borra(FotoK('mico_b', (0, .37, .30, 1.1), (c_ + .4, .37, .30, 1.3)), 7., .5)), (c_, Fundo()), fus=.3)
@plano(t0(15) - .20, p(15, 'E', 3) - .15)
def d_coisas(q): c_ = q.t(15, 'computador') - .3; return BF(q, c_), J(Pop(_tit('1990', 380, '#ffd02e'), 960, 470, .05, c_), Pop(_tit('1990', 170, '#ffd02e'), 960, 150, c_), Coisas([('pc', 370, 560, 500, q.t(15, 'computador') - .12, 0), ('game', 960, 560, 500, q.t(15, 'videogame') - .12, 0), ('cel', 1550, 560, 500, q.t(15, 'celular') - .15, 1)]))
@plano(p(15, 'E', 3) - .15, t0(16) - .20)
def d_volta(q): m_ = Mapa(PRSP, (0, -47.4, -24.62, 7.0), (q.dur, -47.35, -24.62, 6.2)); a = q.t(15, 'macaco') - .1; return m_, J(Reta(m_, (-46.63, -23.55), (-48.15, -25.45), '', a, .8), Reta(m_, (-48.15, -25.45), (-46.63, -23.55), 'BATE-VOLTA', q.t(15, 'bate') - .1, .7, co=(255, 208, 46), dy=-60), Ponto(m_, -46.63, -23.55, 'SÃO PAULO', 200, -110, -.3, tam=54), Ponto(m_, -48.15, -25.45, 'MACACO NOVO', -170, 90, a + .5, co='#ff5a4d', tam=54))
@plano(t0(16) - .20, p(16, 'E', 1) - .15 if False else p(16, 'rarissimo') - .35)
def d_ficha(q): f = FotoK('mico_a', (0, .56, .36, 1.35), (q.t(16, 'cara') - .2, .56, .32, 1.55), (q.t(16, 'cara') + .8, .53, .29, 1.5), (q.t(16, 'tamanho') - .2, .53, .30, 1.5), (q.dur, .56, .42, 1.2)); a = q.t(16, 'tamanho') - .15; return f, J(ponta(f, .60, .40, 'CORPO DOURADO', 160, -90, q.t(16, 'dourado') - .15, a, co='#ffc72e', tam=54), ponta(f, .53, .20, 'CARA E JUBA PRETAS', -270, 170, q.t(16, 'cara') + .05, a, tam=54), ET('TAMANHO DE UM ESQUILO', 1440, 190, a, 99, AM, AZE, 56))
@plano(p(16, 'rarissimo') - .35, t0(17) - .20)
def d_400(q): return Fundo((8, 12, 30), (18, 28, 66), False), J(Tapete('mico_a', (.555, .30, .58), 400, 32, q.t(16, 'estimativas') - .2, 1.7), ET('UNS 400 NO MUNDO INTEIRO', 960, 500, q.t(16, 'quatrocentos') - .1, 99, AM, AZE, 88))
@plano(t0(17) - .20, p(17, 'Agora') - .15)
def d_novos(q): a = q.t(17, 'dois') - .2; return Borra(FotoK('mata_c', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.15)), 8., .5), J(Fila([('sold_a', (.40, .36, 1.25), '', a), ('mico_a', (.56, .30, 1.15), '', a + .3)], w=640, h=640, y=470, vao=70), ET('NOVOS PRA CIÊNCIA', 960, 860, q.t(17, 'novos') - .1, 99, '#22b45e', '#ffffff', 66, '#ffffff'))
@plano(p(17, 'Agora') - .15, t0(18) - 1.35)
def d_mortos(q): return Seca(FotoK('mus_a', (0, .5, .5, 1.02), (q.dur, .45, .52, 1.4)), q.t(17, 'mortos') - .5, q.t(17, 'mortos') + .2, fim=.7), J(Carimbo_('MORTOS?', 960, 480, q.t(17, 'mortos') - .05, 99, 210))
# ================================================================ 5. TATU-BOLA
@plano(t0(18) - 1.35, t0(19) - .15)
def e_tres(q): return FotoK('tatu_a', (0, .60, .50, 1.05), (q.dur, .50, .45, 1.3)), J(Numero('3', 'Tatu-bola', q.t(18, 'tres') - .10, q.t(18, 'tatu') - .12, q.dur + 9))
@plano(t0(19) - .15, p(19, 'conseguem') - .15)
def e_dois(q): return FotoK('tatu_b', (0, .5, .52, 1.0), (q.dur, .42, .50, 1.25)), J(ET('1 DE 2 NO MUNDO', 1420, 230, q.t(19, 'dois') - .1, 99, AM, AZE, 72))
@plano(p(19, 'conseguem') - .15, t0(20) - .20)
def e_bola(q): b = q.t(19, 'bola') - .25; return Passa((0, FotoK('tatu_mus', (0, .5, .42, 1.05), (b + .3, .5, .44, 1.12))), (b, FotoK('tatu_bola', (0, .5, .42, 1.12), (q.t(19, 'armadura') - b, .5, .42, 1.12), (q.dur - b, .5, .40, 1.45))), fus=.30), J(ET('ARMADURA REDONDA', 960, 150, q.t(19, 'armadura') - .1, 99, AM, AZE, 70))
@plano(t0(20) - .20, p(20, 'basta') - .15)
def e_gente(q): return FotoK('tatu_c', (0, .30, .45, 1.05), (q.dur, .34, .50, 1.35)), None
@plano(p(20, 'basta') - .15, t0(21) - .20)
def e_pega(q): sp = sprite(recorta('tatu_bola', MID + '/_bola.png', (.18, .04, .90, .80)), 560); a, b = q.t(20, 'pegar') - .05, q.t(20, 'ir') - .1; return FotoK('_mesa', (0, .5, .5, 1.02), (q.dur, .5, .5, 1.06)), J(Boneca(sp, lambda t: (960 + 1500 * sv(b, b + .9, t) ** 1.4, 560 - 210 * sv(a, a + .5, t) - 90 * sv(b, b + .9, t) + 6 * math.sin(t * 6) * sv(a, a + .5, t), 1., -14 * sv(a, a + .5, t) - 60 * sv(b, b + .9, t), 1)))
@plano(t0(21) - .20, p(21, 'o', 1) - .15)
def e_caat(q): return Lado('caat', q.dur + .4, 960, 1360, 910, zoom=(1.0, 1.08), escuro=.5), None
@plano(p(21, 'o', 1) - .15, t0(22) - .25)
def e_extinto(q): a = q.t(21, 'tanto') - .2; return Seca(FotoK('tatu_a', (0, .45, .5, 1.25), (q.dur, .45, .48, 1.05)), a, a + 1.6, fim=.58), J(Carimbo_('EXTINTO', 960, 470, q.t(21, 'extinto') - .05, 99, 230))
@plano(t0(22) - .25, P0('m05'))
def e_1988(q): a = q.t(22, 'reapareceu') - .1; return Seca(FotoK('tatu_a', (0, .45, .48, 1.05), (q.dur, .38, .50, 1.6)), a, a + .7, volta=True, fim=.58), J(Pop(_tit('1988', 280, '#ffd02e'), 1440, 260, q.t(22, 'mil') - .1), Clarao(a, .45, .6))
TOON('m05')
@plano(P1('m05'), p(24, 'o', 1) - .15)
def e_2012(q): return FotoK('est_c', (0, .5, .5, 1.0), (q.dur, .55, .45, 1.18)), J(faixa('2012', 'sai a escolha do mascote da Copa', q.t(24, 'dois') - .15))
@plano(p(24, 'o', 1) - .15, P0('m06'))
def e_mascote(q): sp = sprite(recorta('tatu_b', MID + '/_tatu.png', (.06, .10, .96, .92)), 520); a = q.t(24, 'tatu') - .15; return FotoK('est_a', (0, .15, .5, 1.0), (q.dur, .62, .5, 1.0)), J(Boneca(sp, lambda t: (-500 + 1460 * sv(a, a + 1.2, t), 640 - 26 * abs(math.sin((t - a) * 7)) * (t < a + 1.2), 1., 0, 1)), ET('MASCOTE DA COPA DE 2014', 960, 170, q.t(24, 'mascote') - .1, 99, '#22b45e', '#ffffff', 82, '#ffffff'))
TOON('m06')
@plano(P1('m06'), p(26, 'mas', 2) - .15)
def e_fama(q): return FotoK('est_b', (0, .25, .5, 1.0), (q.dur, .40, .5, 1.06)), None
@plano(p(26, 'mas', 2) - .15, p(26, 'A', 1) - .15)
def e_verdade(q): return FotoK('tatu_a', (0, .5, .5, 1.05), (q.dur, .34, .55, 1.5)), J(ET('AMEAÇADO DE EXTINÇÃO', 1180, 180, q.t(26, 'ameacado') - .1, 99, '#e5403c', '#ffffff', 76, '#ffffff'))
@plano(p(26, 'A', 1) - .15, t0(27) - .20)
def e_dono(q): return FotoK('tatu_c', (0, .34, .35, 1.5), (q.dur, .32, .40, 1.1)), None
@plano(t0(27) - .20, t0(28) - 1.35)
def e_75(q): a = q.t(27, 'setenta') - .7; return Borra(Seca(FotoK('rol_grav', (0, .5, .45, 1.05), (q.dur, .55, .40, 1.3)), -1, -.5, fim=.8), 6., .52), J(Contador(960, 420, a, 1.2, 0, 75, 99, 420), ET('ANOS SUMIDO', 960, 710, q.t(27, 'anos') - .1, 99, AM, AZE, 92))
# ================================================================ 6. ROLINHA
@plano(t0(28) - 1.35, t0(29) - .15)
def g_dois(q): return FotoK('rol_b', (0, .60, .50, 1.05), (q.dur, .52, .44, 1.30)), J(Numero('2', 'Rolinha-\ndo-planalto', q.t(28, 'dois') - .10, q.t(28, 'rolinha') - .12, q.dur + 9))
@plano(t0(29) - .15, p(29, 'um') - .12)
def g_ficha(q): f = FotoK('rol_c', (0, .45, .52, 1.05), (q.t(29, 'manchas') - .2, .43, .54, 1.12), (q.dur, .44, .58, 1.3)); return f, J(ponta(f, .30, .55, 'COR DE CANELA', 330, -330, q.t(29, 'canela') - .15, co='#ff9a4d', tam=54), ponta(f, .40, .615, 'MANCHAS AZUIS', 430, 120, q.t(29, 'azuis') - .3, co='#4d8dff', tam=54))
@plano(p(29, 'um') - .12, t0(30) - .15)
def g_olho(q): f = FotoK('rol_grav', (0, .55, .35, 1.1), (q.t(29, 'olhos') - .2, .60, .27, 1.8), (q.dur, .64, .24, 3.0)); return f, J(ET('OLHOS AZUIS', 520, 200, q.t(29, 'olhos') - .1, 99, '#2f7fd0', '#ffffff', 88, '#ffffff'))
@plano(t0(30) - .15, p(30, 'Ela') - .15)
def g_1941(q): return antiga(FotoK('rol_grav', (0, .5, .5, 1.0), (q.dur, .5, .42, 1.15))), J(Pop(_tit('1941', 300, '#ffd02e'), 440, 280, q.t(30, 'mil') - .1), ET('ÚLTIMO REGISTRO', 440, 500, q.t(30, 'mil') + .2, 99, '#ffffff', AZE, 56))
@plano(p(30, 'Ela') - .15, t0(31) - .20)
def g_museu(q): return FotoK('mus_a', (0, .30, .5, 1.1), (q.dur, .52, .5, 1.3)), None
@plano(t0(31) - .20, t0(32) - .20)
def g_talvez(q): return Seca(FotoK('rol_grav', (0, .55, .4, 1.3), (q.dur, .55, .42, 1.1)), .3, 2., fim=.55), J(Carimbo_('EXTINTA?', 960, 470, q.t(31, 'extinta') - .05, 99, 220))
@plano(t0(32) - .20, p(32, 'e', 2) - .12)
def g_botu(q): m_ = Mapa(MGB, (0, -44, -17.2, 14.), (q.dur, -43.4, -17.2, 9.6)); return m_, J(Acende(m_, 'Minas Gerais', q.t(32, 'Botumirim') - .4, f=.24), Ponto(m_, -43.01, -16.87, 'BOTUMIRIM', 240, -130, q.t(32, 'Botumirim') - .1, co='#ff5a4d', tam=60), faixa('JUNHO DE 2015', '', .2))
class Atalho:
    """caminho comprido x atalho, visto de cima"""
    def __init__(s, q): s.m = Borra(Mapa(MGB, (0, -43.0, -16.9, 1.2), (q.dur, -43.0, -16.9, 1.1)), 2., .8); s.a, s.b = .05, q.t(32, 'atalho') - .15; t = np.linspace(0, 1, 160); s.L = np.stack([420 + 1080 * t, 700 - 470 * np.sin(np.pi * t) ** .8 - 90 * np.sin(3 * np.pi * t)], 1); s.C = np.stack([420 + 1080 * t, 700 + 30 * np.sin(2 * np.pi * t)], 1)
    def __call__(s, t):
        im = s.m(t); im = np.ascontiguousarray(im).copy(); u = sv(s.a, s.a + 1.0, t); k = max(2, int(160 * u)); f = lambda P_, k, w, c: cv2.polylines(im, [np.round(P_[:k] * 8).astype(np.int32)], False, c, w, cv2.LINE_AA, 3); f(s.L, k, 22, (15, 23, 56)); f(s.L, k, 12, (235, 235, 240)); v = sv(s.b, s.b + .8, t)
        if v > 0:
            n = int(26 * v)
            for i in range(n): q = s.C[i * 6:i * 6 + 4]; cv2.polylines(im, [np.round(q * 8).astype(np.int32)], False, (15, 23, 56), 26, cv2.LINE_AA, 3); cv2.polylines(im, [np.round(q * 8).astype(np.int32)], False, (255, 208, 46), 15, cv2.LINE_AA, 3)
        for P_ in (s.L[0], s.L[-1]): cv2.circle(im, tuple(int(z * 8) for z in P_), 24 * 8, (255, 255, 255), -1, cv2.LINE_AA, 3); cv2.circle(im, tuple(int(z * 8) for z in P_), 16 * 8, (229, 64, 60), -1, cv2.LINE_AA, 3)
        return im
@plano(p(32, 'e', 2) - .12, t0(33) - .15)
def g_atalho(q): return Atalho(q), J(ET('ATALHO', 960, 830, q.t(32, 'atalho') - .05, 99, AM, AZE, 84))
@plano(t0(33) - .15, P0('m07'))
def g_meio(q): return FotoK('rol_hab', (0, .5, .5, 1.0), (q.dur + .3, .5, .52, 1.18)), None
TOON('m07'); TOON('m08')
@plano(P1('m08'), p(35, 'E', 2) - .12)
def g_toca(q): return FotoK('cer_d', (0, .5, .5, 1.02), (q.dur, .5, .48, 1.18)), J(onda(960, 470, 900, 230, q.t(35, 'tocou') - .15))
@plano(p(35, 'E', 2) - .12, p(35, 'que') - .12)
def g_ela(q): return FotoK('rol_a', (0, .50, .45, 1.75), (q.dur, .50, .42, 1.15)), Clarao(q.t(35, 'ela') - .05, .45, .7)
@plano(p(35, 'que') - .12, t0(36) - .20)
def g_desde(q): return FotoK('rol_b', (0, .46, .42, 1.6), (q.dur, .48, .44, 1.25)), J(ET('1941', 1330, 250, q.t(35, 'mil') - .1, 99, '#ffffff', AZE, 96), ET('2015', 1330, 420, q.t(35, 'mil') + .75, 99, AM, AZE, 96))
@plano(t0(36) - .20, p(36, 'No') - .15)
def g_segredo(q): return Mosaico(FotoK('rol_d', (0, .5, .45, 1.05), (q.dur, .5, .42, 1.12)), 22, .27, .73, .05, .88), J(Carimbo_('SEGREDO', 960, 460, q.t(36, 'segredo') - .05, 99, 200, -8))
class Doze:
    def __init__(s, arq, foco, t0_): im = cv2.imread(acha_midia(arq))[..., ::-1]; h, w = im.shape[:2]; z = int(foco[2] * h); x, y = int(foco[0] * w - z / 2), int(foco[1] * h - z / 2); q = cv2.resize(im[max(0, y):y + z, max(0, x):x + z], (250, 250), interpolation=cv2.INTER_AREA); m_ = np.zeros((290, 290), np.uint8); cv2.circle(m_, (145 * 8, 145 * 8), 124 * 8, 255, -1, cv2.LINE_AA, 3); b = np.zeros((290, 290, 3), np.uint8); b[20:270, 20:270] = q; an = np.zeros((290, 290), np.uint8); cv2.circle(an, (145 * 8, 145 * 8), 134 * 8, 255, -1, cv2.LINE_AA, 3); c = np.where(m_[..., None] > 127, b, 255); s.sp = np.dstack([cv2.multiply(c.astype(np.uint8), cv2.merge([an] * 3), scale=1 / 255.), an]); s.t = t0_
    def __call__(s, im, t):
        im = np.ascontiguousarray(im)
        for i in range(12): a = s.t + .07 * i; im = cola(im, s.sp, 960 + (i % 6 - 2.5) * 285, 330 + (i // 6) * 290, pop(t, a, 99, .25)) if t > a else im
        return im
@plano(p(36, 'No') - .15, p(36, 'Hoje') - .15)
def g_doze(q): return Borra(FotoK('cer_d', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.15)), 7., .55), J(Doze('rol_a', (.50, .36, .62), .12), ET('SÓ 12 AVES', 960, 800, q.t(36, 'doze') - .1, 99, AM, AZE, 86))
@plano(p(36, 'Hoje') - .15, P0('m09'))
def g_placa(q): return Lado('rol_placa', q.dur + .3, 960, 1300, 960, zoom=(1.0, 1.10), foco=(.48, .42), escuro=.35, y=540), None
TOON('m09')
@plano(P1('m09'), t0(38) - 1.35)
def g_misterio(q): a = q.t(37, 'tres') - .3; return Borra(Seca(FotoK('gal_a', (0, .6, .3, 1.05), (q.dur, .6, .28, 1.3)), -1, -.5, fim=.6), 16., .62), J(Pop(_tit('?', 430, '#ffffff'), 960, 400, q.t(37, 'bicho') - .1), ET('MAIS DE 3 SÉCULOS', 960, 760, a, 99, AM, AZE, 86))
# ================================================================ 7. O MACACO DE 1648
@plano(t0(38) - 1.35, p(38, 'Volta') - .15)
def h_um(q): return Borra(FotoK('gal_a', (0, .6, .3, 1.15), (q.dur, .6, .28, 1.4)), 14., .5), J(Pop(G.titulo('Nº 1', 380, '#ffd02e'), 960, 480, q.t(38, 'Numero') + .1))
@plano(p(38, 'Volta') - .15, t0(39) - .20)
def h_volta(q): a, b = .15, q.t(38, 'mil') + .25; return antiga(FotoK('post_c', (0, .5, .5, 1.6), (q.dur, .5, .5, 1.02))), J(Conta(lambda t: 2027 - 379 * sv(a, b, t), 960, 430, .02, 99, 330, fmt=lambda n: str(int(round(n)))))
@plano(t0(39) - .20, p(39, 'Boa') - .15)
def h_livrao(q): return Lado('hnb_cor', q.dur + .3, 700, 760, 960, zoom=(1.0, 1.05), foco=(.5, .3), escuro=.5, borda=(120, 84, 48), y=520), J(Pop(_tit('1648', 210, '#ffd02e'), 1420, 330, .25), ET('um livrão sobre o Brasil', 1420, 540, q.t(39, 'livrao') - .1, 99, '#ffffff', AZE, 54))
@plano(p(39, 'Boa') - .15, p(39, 'que', 1) - .15)
def h_paginas(q): return PER(), J(Fila([('hnb_tuc', (.42, .45, 1.0), '', .1), ('hnb_sapo', (.45, .5, 1.0), '', .4), ('hnb_abac', (.5, .5, 1.0), '', .7), ('hnb_pic', (.55, .45, 1.0), '', 1.0)], w=400, h=520, y=440, vao=36), Escreve('Georg Marcgrave', 960, 810, 110, q.t(39, 'Gueorg') - .1, 1.2))
@plano(p(39, 'que', 1) - .15, P0('m10'))
def h_post(q): return FotoK('post_a', (0, .40, .45, 1.05), (q.dur, .55, .52, 1.3)), J(faixa('NORDESTE', 'nas mãos dos holandeses', q.t(39, 'Nordeste') - .1))
TOON('m10')
@plano(P1('m10'), t0(41) - .20)
def h_anota(q): return PER(), J(Tinta('gal_1847', 620, 500, 820, -9., 1.), Escreve('caitaia', 1400, 480, 230, q.t(40, 'caitaia') - .15, .75), Escreve('anno 1648', 1400, 660, 84, -1., .1))
@plano(t0(41) - .20, p(41, 'Simia') - .20)
def h_schreber(q):
    a = q.t(41, 'outro') - .2; L_ = ['sch_d', 'sch_c', 'sch_b', 'sch_e']; d = (q.dur - a) / 4; return Passa(*[(0 if i == 0 else a + d * i, Lado(n, 3., 640, 760, 960, zoom=(1.0, 1.04), foco=(.5, .45), escuro=.35, borda=(236, 220, 190), y=520)) for i, n in enumerate(L_)]), J(Pop(_tit('1774', 230, '#ffd02e'), 1420, 330, q.t(41, 'mil') - .1), ET('SCHREBER', 1420, 560, q.t(41, 'Schreber') - .1 if False else q.t(41, 'Xraiber') - .1, 99, '#ffffff', AZE, 70))
@plano(p(41, 'Simia') - .20, p(41, 'So') - .15)
def h_simia(q): return PER(2), J(Tinta('gal_1847', 600, 500, 820, -9., 1.), Escreve('Simia flavia', 1380, 420, 190, q.t(41, 'Simia') - .1, 1.0), Escreve('o macaco amarelo', 1380, 610, 96, q.t(41, 'macaco', 2) - .1, .7))
@plano(p(41, 'So') - .15, t0(42) - .15)
def h_nenhum(q): return FotoK('mus_a', (0, .75, .5, 1.4), (q.dur, .60, .5, 1.15)), J(ET('NENHUM EXEMPLAR GUARDADO', 960, 200, q.t(41, 'exemplar') - .1, 99, '#e5403c', '#ffffff', 76, '#ffffff'))
@plano(t0(42) - .15, p(42, 'Sem') - .15)
def h_some(q): a = q.t(42, 'sumiu') - .15; T1 = Tinta('gal_1847', 960, 500, 860, -9., 1.); cheio_ = PER(2); com = T1(cheio_(0).copy(), 5.).copy(); return (lambda t: cv2.addWeighted(cheio_(t), sv(a, a + .9, t), com, 1 - sv(a, a + .9, t), 0)), J(ET('SUMIU DA CIÊNCIA', 960, 480, q.t(42, 'da', 2) - .1, 99, '#e5403c', '#ffffff', 96, '#ffffff'))
@plano(p(42, 'Sem') - .15, t0(43) - .20)
def h_impossivel(q): return PER(2), J(Tinta('gal_1847', 960, 480, 820, -9., 1., cor_=(176, 152, 112), k=.55), *[Escreve('?', 470 + 330 * i + (40 if i % 2 else 0), 330 + 210 * (i % 2), 330, q.t(42, 'especialistas') + .30 * i, .25) for i in range(4)], Carimbo_('IMPOSSÍVEL SABER', 960, 500, q.t(42, 'impossivel') - .05, 99, 150))
@plano(t0(43) - .20, p(43, 'Ate') - .15)
def h_350(q): a = q.t(43, 'tres') - .1; return Borra(FotoK('post_b', (0, .5, .5, 1.1), (q.dur, .5, .5, 1.25)), 7., .5), J(Conta(lambda t: 1648 + 352 * sv(a, a + 1.4, t), 960, 450, a - .1, 99, 330, fmt=lambda n: str(int(round(n)))))
class Grade_:
    """barras de um recinto por cima da foto"""
    def __init__(s, n=9, w=34): s.n, s.w = n, w
    def __call__(s, im, t):
        im = np.ascontiguousarray(im).copy(); dx = 14 * math.sin(t * .5)
        for i in range(s.n): x = int((i + .5) * W / s.n + dx); q = im[:, max(0, x - s.w // 2 - 10):x + s.w // 2 + 10]; q[:] = cv2.convertScaleAbs(q, alpha=.72); cv2.line(im, (x, 0), (x, H), (58, 62, 70), s.w, cv2.LINE_AA); cv2.line(im, (x - s.w // 5, 0), (x - s.w // 5, H), (124, 130, 140), max(3, s.w // 5), cv2.LINE_AA)
        return im
@plano(p(43, 'Ate') - .15, p(43, 'alguns') - .15)
def h_resgate(q): return FotoK('gal_h', (0, .5, .5, 1.05), (q.dur, .46, .42, 1.5)), J(Grade_(), faixa('ANOS 2000', 'macacos resgatados do tráfico', q.t(43, 'anos') - .15))
@plano(p(43, 'alguns') - .15, p(43, 'e', 2) - .15)
def h_dourado(q): return FotoK('gal_a', (0, .54, .30, 1.05), (q.dur, .54, .28, 1.35)), J(ET('PELAGEM DOURADA', 430, 200, q.t(43, 'pelagem') - .1, 99, AM, AZE, 72))
@plano(p(43, 'e', 2) - .15, t0(44) - .20)
def h_regiao(q): m_ = Mapa(NEB, (0, -37.6, -7.6, 8.4), (q.dur, -36.4, -7.6, 6.0)); return m_, J(Acende(m_, ['Paraíba', 'Pernambuco', 'Alagoas', 'Rio Grande do Norte'], q.t(43, 'mesma') - .3, f=.42), ET('SEMPRE DAQUI', 620, 180, q.t(43, 'mesma') - .1, 99, AM, AZE, 78))
@plano(t0(44) - .20, p(44, 'no') - .15)
def h_2006(q): return FotoK('gal_c', (0, .47, .40, 1.2), (q.dur, .46, .38, 1.55)), J(Pop(_tit('2006', 270, '#ffd02e'), 400, 230, q.t(44, 'dois') - .1))
@plano(p(44, 'no') - .15, P0('m11'))
def h_equipe(q): return FotoK('gal_d', (0, .55, .42, 1.1), (q.dur, .62, .38, 1.55)), J(ET('ESPÉCIE NOVA!', 480, 200, q.t(44, 'especie') - .1, 99, '#22b45e', '#ffffff', 86, '#ffffff'), ET('Cebus queirozi', 480, 340, q.t(44, 'nome') - .1, 99, '#ffffff', AZE, 62))
TOON('m11')
class Compara:
    """esquerda: desenho antigo; direita: bicho de verdade"""
    def __init__(s, q): s.a = Tinta('gal_1847', 480, 510, 800, -9., 1.); s.p = s.a(pergaminho(1).copy(), 5.).copy(); s.f = FotoK('gal_b', (0, .64, .40, 1.12), (q.dur, .64, .40, 1.25)); s.t = q.t(46, 'comparou') - .4
    def __call__(s, t): o = s.p.copy(); x = int(W - W / 2 * sv(s.t, s.t + .6, t)); o[:, x:] = s.f(t)[:, W // 4:W // 4 + W - x] if x < W else o[:, x:]; x < W and cv2.line(o, (x, 0), (x, H), (255, 255, 255), 9, cv2.LINE_AA); return o
@plano(P1('m11'), P0('m12'))
def h_bateu(q): return Compara(q), J(ET('1648', 480, 130, q.t(46, 'mil') - .1, 99, AM, AZE, 88), ET('2006', 1440, 130, q.t(46, 'mil') - .1, 99, AM, AZE, 88), Pop(G.marca(True, 300), 960, 500, q.t(46, 'bateu') - .05))
TOON('m12')
@plano(P1('m12'), p(48, 'Na') - .15)
def h_mesmo(q): return FotoK('gal_b', (0, .60, .36, 1.5), (q.dur, .58, .38, 1.25)), None
class Nomes:
    """vale o nome mais antigo: a placa nova leva um xis"""
    def __init__(s, q):
        def pl(ano, nome, co): st, c = _tela(860, 330); redondo(c, 30, 30, 800, 250, 30); c.set_source_rgba(*cor('#ffffff')); c.fill_preserve(); c.set_source_rgba(*cor(co)); c.set_line_width(10); c.stroke(); texto(c, ano, 430, 104, 88, co); texto(c, nome, 430, 208, 76, AZE); return Cm.sombra(_img(st), dy=10, s=12, f=.4)
        s.a, s.b = pl('2006', 'Cebus queirozi', '#8b9ac2'), pl('1774', 'Simia flavia', '#22b45e'); s.t = (q.t(48, 'nome', 2) - .15, q.t(48, 'antigo') - .3, q.t(48, 'descartado') - .05)
    def __call__(s, im, t): ta, tb, tx = s.t; im = np.ascontiguousarray(im); u = sv(tx, tx + .5, t); im = cola(im, s.b, 960, 300, pop(t, tb, 99, .3)) if t > tb else im; im = cola(im, s.a, 960, 640 + 900 * sv(tx + .9, tx + 1.7, t), pop(t, .12, 99, .3), 10 * u, 1 - .25 * u) if t > .12 else im; return cola(im, G.marca(False, 200), 1330, 590 + 900 * sv(tx + .9, tx + 1.7, t), pop(t, tx, 99, .2)) if t > tx else im
@plano(p(48, 'Na') - .15, p(48, 'Hoje') - .15)
def h_nome(q): return Borra(FotoK('hnb_cor', (0, .5, .16, 1.05), (q.dur, .5, .20, 1.2)), 8., .5), Nomes(q)
@plano(p(48, 'Hoje') - .15, t0(49) - .20)
def h_hoje(q): return FotoK('gal_a', (0, .62, .32, 1.05), (q.dur, .56, .30, 1.3)), J(Pop(G.titulo('Macaco-prego-galego', 124, '#ffd02e'), 960, 690, q.t(48, 'macaco') - .1), Pop(G.titulo('Sapajus flavius', 84, '#ffffff'), 960, 820, q.t(48, 'Sapajus') - .1))
class Linha358:
    def __init__(s, q): s.a, s.b = q.t(49, 'trezentos') - .2, q.t(49, 'confirmacao') - .3; s.q = q
    def __call__(s, im, t):
        u = sv(s.a, s.b, t); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); x = int(300 + 1320 * u); cv2.line(im, (300, 720), (1620, 720), (70, 84, 130), 10, cv2.LINE_AA); cv2.line(im, (300, 720), (x, 720), (255, 208, 46), 16, cv2.LINE_AA)
        for X in (300, x): cv2.circle(im, (X, 720), 24, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (X, 720), 15, (229, 64, 60), -1, cv2.LINE_AA)
        im = cola(im, _tit('1648', 84, '#ffffff'), 300, 820, 1.); im = cola(im, _tit('2006', 84, '#ffffff'), 1620, 820, pop(t, s.b - .2, 99, .2)) if t > s.b - .2 else im; return cola(im, _tit(f'{int(round(358 * u))} ANOS', 260, '#ffd02e'), 960, 430, 1.)
@plano(t0(49) - .20, p(49, 'E', 4) - .15)
def h_358(q): return Borra(FotoK('gal_e', (0, .5, .45, 1.05), (q.dur, .5, .45, 1.2)), 8., .45), Linha358(q)
@plano(p(49, 'E', 4) - .15, t0(50) - .20)
def h_cana(q): b = q.t(49, 'cercados') - .1; return Passa((0, FotoK('gal_g', (0, .5, .40, 1.05), (b, .58, .32, 1.4))), (b, FotoK('gal_cana', (0, .5, .5, 1.02), (q.dur - b, .68, .72, 1.75)))), J(ET('NO MEIO DO CANAVIAL', 620, 180, q.t(49, 'canaviais') - .1, 99, AM, AZE, 72))
@plano(t0(50) - .20, p(50, 'Foi') - .15)
def h_perigo(q): return FotoK('gal_f', (0, .5, .5, 1.02), (q.dur, .47, .46, 1.2)), J(ET('CRITICAMENTE EM PERIGO', 960, 845, q.t(50, 'criticamente') - .1, 99, '#e5403c', '#ffffff', 82, '#ffffff'))
@plano(p(50, 'Foi') - .15, t0(51) - .55)
def h_denovo(q): a = q.t(50, 'sumir') - .4; return Seca(FotoK('gal_e', (0, .45, .42, 1.55), (q.dur, .5, .45, 1.1)), a, a + 1.3, fim=.45), None
# ================================================================ 8. O RATO-CANDANGO
@plano(t0(51) - .55, p(51, 'Volta') - .15)
def i_final(q): return Borra(FotoK('cer_a', (0, .5, .5, 1.1), (q.dur, .5, .5, 1.2)), 5., lambda t: .20 + .35 * sv(0, 1.2, t)), None
@plano(p(51, 'Volta') - .15, t0(52) - .20)
def i_1960(q): b = q.t(51, 'meio') - .15; return Passa((0, FotoK('bsb_e', (0, .5, .55, 1.25), (b, .5, .50, 1.05))), (b, FotoK('bsb_d', (0, .4, .5, 1.0), (q.dur - b, .5, .5, 1.12)))), J(faixa('1960', 'Brasília em obras', q.t(51, 'mil') - .1))
@plano(t0(52) - .20, RR['r01'][0])
def i_obra(q): b = q.t(52, 'terreno') - .15; m_ = Mapa(MGB, (0, -47.0, -16.0, 7.), (q.dur - b, -47.5, -15.9, 3.4)); return Passa((0, FotoK('bsb_f', (0, .5, .40, 1.05), (b, .52, .62, 1.3))), (b, m_)), J(Ponto(_Atraso(m_, b), -47.94, -15.85, 'ZOOLÓGICO DE BRASÍLIA', 150, -140, q.t(52, 'zoologico') - .15, co='#ff5a4d', tam=54))
class _Atraso:
    def __init__(s, m_, b): s.m, s.b = m_, b
    def ll(s, *a): return s.m.ll(*a)
def _r01(q): s = toon('r01')(q); return s, J(ET('PELO ESCURO', 1420, 230, q.t(52, 'escuros') - .1, 99, AM, AZE, 64), ET('RABO CURTO E GROSSO', 460, 850, q.t(52, 'rabo') - .1, 99, AM, AZE, 60))
_r01.__name__ = 'r01'; plano(*RR['r01'])(_r01)
def _r02(q): return toon('r02')(q), J(ET('SÓ 9 COLETADOS', 960, 170, q.t(52, 'nove') - .1, 99, AM, AZE, 84))
_r02.__name__ = 'r02'; plano(*RR['r02'])(_r02)
def _r03(q): return toon('r03')(q), J(ET('DESCRITA EM 1965', 470, 200, q.t(53, 'mil') - .1, q.t(53, 'dupla') - .1, '#ffffff', AZE, 60), Pop(G.titulo('Juscelinomys', 128, '#ffffff'), 560, 170, q.t(53, 'Juscelinomis') - .1), Pop(G.titulo('candango', 128, '#ffd02e'), 560, 310, q.t(53, 'candango') - .1))
_r03.__name__ = 'r03'; plano(*RR['r03'])(_r03)
@plano(RR['r03'][1], p(53, 'e', 3) - .12)
def i_jk(q): return FotoK('jk', (0, .5, .5, 1.2), (q.dur, .48, .45, 1.65)), J(ET('JUSCELINO', 460, 180, .15, 99, '#ffffff', AZE, 78))
@plano(p(53, 'e', 3) - .12, P0('m13'))
def i_cand(q): return FotoK('cand_pb', (0, .5, .5, 1.05), (q.dur, .60, .50, 1.35)), J(ET('CANDANGO', 460, 180, q.t(53, 'candango', 2) - .1, 99, AM, AZE, 78))
TOON('m13')
@plano(P1('m13'), p(55, 'Hoje') - .15)
def i_procura(q): f = FotoK('mata_d', (0, .5, .6, 1.1), (q.dur, .5, .55, 1.25)); return Lanterna(f, lambda t: (960 + 560 * math.sin(t * 1.25), 560 + 190 * math.sin(t * 1.9 + .8)), 330), J(Pop(_tit('?', 260, '#ffffff'), 960, 420, q.t(55, 'nada') - .1))
@plano(p(55, 'Hoje') - .15, p(55, 'A', 1) - .15)
def i_extinto(q): v = Video(f'{SD}/toon/r03.mp4', 2.6, q.dur) if os.path.exists(f'{SD}/toon/r03.mp4') else FotoK('_mesa', (0, .5, .5, 1.)); return tom(v, (.86, .86, .88), 0., .9), J(Carimbo_('EXTINTO', 900, 430, q.t(55, 'extinto') - .05, 99, 220))
@plano(p(55, 'A', 1) - .15, RR['r06'][0])
def i_capital(q): return FotoK('cand_a', (0, .5, .5, 1.02), (q.dur, .5, .46, 1.12)), None
TOON('r06', RR)
@plano(RR['r06'][1], RR['r07'][0])
def i_chance(q): d = q.dur / 5; L_ = [('sold_a', .42, .36, 1.35), ('mico_b', .37, .28, 1.35), ('tatu_a', .45, .48, 1.15), ('rol_a', .50, .42, 1.35), ('gal_a', .58, .30, 1.15)]; return Passa(*[(d * i, FotoK(n, (0, x, y, z), (d, x, y, z * 1.10))) for i, (n, x, y, z) in enumerate(L_)]), J(ET('SEGUNDA CHANCE', 960, 845, q.t(56, 'segunda') - .1, 99, AM, AZE, 84))
def _r07(q): return toon('r07')(q), Preto(q.dur - .9, q.dur + .1)
_r07.__name__ = 'r07'; plano(*RR['r07'])(_r07)
# ================================================================ 9. FECHO
TOON('m14')
@plano(P1('m14'), t0(58) - .20)
def j_qual(q): return Borra(FotoK('mata_c', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.2)), 8., .55), J(Fila([('sold_a', (.40, .32, 1.9), '5', q.t(57, 'passarinho') - .2), ('mico_a', (.56, .28, 1.6), '4', q.t(57, 'mico') - .2), ('tatu_a', (.40, .5, 1.25), '3', q.t(57, 'tatu') - .2), ('rol_a', (.56, .42, 1.9), '2', q.t(57, 'rolinha') - .2), ('gal_a', (.6, .3, 1.35), '1', q.t(57, 'macaco') - .2)], y=450), ET('CONTA AÍ NOS COMENTÁRIOS', 960, 830, q.t(57, 'Conta') - .1, 99, '#e5403c', '#ffffff', 72, '#ffffff'))
@plano(t0(58) - .20, p(58, 'Vai') - .15)
def j_onde(q):
    m_ = Mapa(BRA, (0, -52, -15, 74), (q.dur, -50, -15.5, 64)); L_ = [(-39.4, -7.3), (-48.1, -25.4), (-41.5, -9.8), (-43., -16.9), (-35.2, -7.1), (-64.5, -9.6), (-55, -21), (-56, -13)]; return m_, J(*[Boneca(_tit('?', 120, '#ffd02e'), (lambda lo, la, a: (lambda t: (*m_.ll(lo, la), pop(t, a, 99, .25), 0, 1)))(lo, la, .3 + .22 * i)) for i, (lo, la) in enumerate(L_)], ET('ONDE VOCÊ VIU?', 470, 200, q.t(58, 'conta') - .1, 99, AM, AZE, 78))
@plano(p(58, 'Vai') - .15, P0('m15'))
def j_acha(q): return Binoculo(FotoK('mico_c', (0, .30, .45, 1.9), (.9, .42, .40, 1.8), (1.8, .70, .23, 1.9), (q.dur, .705, .22, 2.1)), 410), None
TOON('m15')
@plano(P1('m15'), TOTAL)
def j_fim(q): return Fim(Borra(FotoK('mata_b', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.25)), 7., .42)), J(ET('INSCREVA-SE', 560, 690, .25, 99, '#e5403c', '#ffffff', 84, '#ffffff'), Preto(q.dur - .7, q.dur - .05))
