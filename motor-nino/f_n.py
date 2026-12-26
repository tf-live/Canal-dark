"""Filme do El Nino de 1877 e de 2026: fotos e gravuras de epoca, mapa com a medicao real da NOAA, graficos nossos e o elenco 3D."""
import gn as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
from tt_n import T as TT
P0 = lambda n: TT[n][0]; P1 = lambda n: TT[n][1]
AZE = '#0f1738'; VEM = '#e5403c'; VER = '#22b45e'; CEU = '#35c4ff'; ESC = (8, 7, 12), (22, 15, 17)
_ult = [0.]
def P(fim, fps=30):
    """plano que comeca onde o anterior acabou e vai ate `fim`"""
    def d(f): a = _ult[0]; assert fim > a + .2, (f.__name__, a, fim); _ult[0] = fim; return plano(a, fim, fps)(f)
    return d
def PULA(t): _ult[0] = t
def TOON(n, ov=None):
    a, b = TT[n]; assert abs(_ult[0] - a) < .02, (n, _ult[0], a); f = lambda q: (toon(n)(q), ov(q) if ov else None); f.__name__ = n; plano(a, b)(f); _ult[0] = b
def FK(arq, q, a, b, br=1.): return FotoK(arq, (0, *a), (q.dur, *b), brilho=br)
def AN(arq, q, a, b, esc=1.): return tom(FK(arq, q, a, b), (1.06, .98, .82), .12, esc)
def BO(arq, q, e=.5, s=6., z=(1.05, 1.18), c=(.5, .5)): return Borra(FotoK(arq, (0, *c, z[0]), (q.dur, *c, z[1])), s, e)
def Carimbo_(t, x, y, t0_, tam=150, giro=-8, co='#e0252f'): return G.Carimbo(t, x, y, t0_, 99., tam, giro, co)
def T_(t, x, y, t0_, tam=150, co='#ffffff', t1_=99., giro=0.): return Pop(_tit(t, tam, co), x, y, t0_, t1_, giro)
PER = lambda s=1: (lambda t: pergaminho(s).copy())
class Ate:
    """sobreposicao que some em t1"""
    def __init__(s, t1, o): s.t, s.o = t1, o
    def __call__(s, im, t): return s.o(im, t) if t < s.t else im
class De:
    """sobreposicao que so vale a partir de t0 (com o relogio zerado ali)"""
    def __init__(s, t0_, o): s.t, s.o = t0_, o
    def __call__(s, im, t): return s.o(im, t - s.t) if t >= s.t else im
class Pulsa:
    """a tela ganha um vermelho que vai e volta devagar (parodia do mapa de alerta), sem piscar rapido"""
    def __init__(s, a, b, hz=1.4): s.p = (a, b, hz)
    def __call__(s, im, t):
        a, b, hz = s.p
        if not a <= t < b: return im
        k = (.10 + .20 * (.5 - .5 * math.cos((t - a) * hz * 6.2832))) * min(1., (t - a) / .3, (b - t) / .2); o = np.empty_like(im); o[:] = (235, 30, 30); return cv2.addWeighted(o, k, np.ascontiguousarray(im), 1 - k, 0)
PAC = BasePac('pac_mundo2.jpg', (95, -56, 345, 56), 1.4)
@functools.lru_cache(4)
def camada(n): return cv2.cvtColor(cv2.imread(f'{MID}/{n}.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
def AN24(m_, t0_=-1., t1_=99., f=1., ent=1.0): return Tinge(m_, camada('an_20261224'), t0_, t1_, f, ent)
SUL = ['Rio Grande do Sul', 'Santa Catarina', 'Paraná']; NORTE = ['Amazonas', 'Pará', 'Acre', 'Rondônia', 'Roraima', 'Amapá', 'Tocantins']; NORD = ['Maranhão', 'Piauí', 'Ceará', 'Rio Grande do Norte', 'Paraíba', 'Pernambuco', 'Alagoas', 'Sergipe', 'Bahia']
BRT = lambda q, z=84: Mapa(BRA, (0, -53, -17.7, z), (q.dur, -53, -17.7, z - 4))
def miniaturas(t0_):
    """parodia de capas alarmistas (desenho nosso, sem copiar ninguem)"""
    def f(c, t):
        for i in range(12):
            ti = t0_ + i * .055; u = pop(t, ti, 99., .3) if t >= ti else 0
            if u <= 0: continue
            c.save(); c.translate(270 + (i % 4) * 460, 215 + (i // 4) * 265); c.scale(u, u); c.rotate(((i * 37) % 7 - 3) * .012)
            redondo(c, -205, -112, 410, 224, 18); g = C.LinearGradient(0, -112, 0, 112); g.add_color_stop_rgba(0, *cor('#ff3b2f')); g.add_color_stop_rgba(1, *cor('#7a0c0c')); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*cor('#ffffff')); c.set_line_width(5); c.stroke()
            texto(c, ('ALERTA!', 'URGENTE', 'É O FIM?', 'O PIOR')[i % 4], 0, -34, 54, '#ffffff', contorno='#1a1230', w=8)
            c.move_to(-36, 84); c.line_to(36, 84); c.line_to(0, 24); c.close_path(); c.set_source_rgba(*cor(AM)); c.fill(); texto(c, '!', 0, 62, 40, AZ); c.restore()
    return f
def multidao(ta, tb):
    """a cidade (um bloco de gente) e mais tres blocos chegando"""
    def f(c, t):
        for j in range(4):
            tj = ta if j == 0 else tb + (j - 1) * .28
            if t < tj: continue
            u = max(.02, pop(t, tj, 99., .3)); x0_ = 250 + j * 400; co_ = '#ffffff' if j == 0 else AM
            for i in range(12):
                x = x0_ + (i % 4) * 78; y = 430 + (i // 4) * 122; c.save(); c.translate(x, y); c.scale(u * .62, u * .62)
                for e_, k_ in ((1.16, AZ), (1., co_)): c.save(); c.scale(e_, e_); c.set_source_rgba(*cor(k_)); c.arc(0, -72, 30, 0, 6.2832); c.fill(); redondo(c, -40, -34, 80, 118, 34); c.fill(); c.restore()
                c.restore()
    return f
def caderno(t0_, linhas=7, x=250, y=250, dy=92, t_marca=None):
    """folha de contas: fileiras de numeros escritos a mao, uma depois da outra"""
    r = np.random.default_rng(7); L = ['   '.join(f'{29.5 + r.random() * .9:.2f}' for _ in range(7)) for _ in range(linhas)]
    return J(*[Escreve(l, 960, y + i * dy, 64, t0_ + i * .42, 1.5, co='#3a2618') for i, l in enumerate(L)])
# ================================================================ 1. GANCHO
@P(p(0, 'Num') - .15)
def a_fort(q): return AN('m_fort_a', q, (.5, .43, 1.18), (.5, .42, 1.32)), J(faixa('FORTALEZA, CEARÁ', '', .25), dia('DEZEMBRO', 10, '1878', 1540, 420, q.t(0, '10') - .12, esc=1.15))
@P(t0(1) - .2)
def a_mil(q): a = q.t(0, 'recebeu') - .25; return Borra(AN('m_fort_a', q, (.5, .42, 1.32), (.5, .42, 1.45), .40), 9., 1.), J(ET('NUM ÚNICO DIA', 960, 230, .12, 99, '#ffffff', AZE, 64), Conta(conta_ate(0, 1004, a, q.t(0, '1.004') + .5), 960, 470, a, 99., 300, sub='CORPOS NO CEMITÉRIO'))
@P(t0(2) - .25)
def a_cov(q): return Borra(AN('m_fort_a', q, (.5, .42, 1.45), (.5, .42, 1.6), .34), 9., 1.), J(T_('DEZENAS', 470, 380, q.t(1, 'Dezenas') - .1, 150), ET('DE COVEIROS', 470, 545, q.t(1, 'coveiros') - .1, 99, '#ffffff', AZE, 72), T_('+230', 1400, 380, q.t(1, '230') - .1, 300, '#ffd02e'), ET('PARA O DIA SEGUINTE', 1400, 610, q.t(1, 'dia') - .1, 99, AM, AZE, 58))
@P(t0(3) - .3)
def a_nome(q): return Borra(AN('m_fort_a', q, (.5, .42, 1.6), (.5, .42, 1.72), .34), 9., lambda t: max(.06, 1 - t / 1.5)), J(T_('O DIA DOS', 960, 380, q.t(2, 'Dia', 2) - .12, 130), T_('MIL MORTOS', 960, 590, q.t(2, 'Mil') - .08, 240, '#e5403c'))
@P(p(3, 'Bem') - .2)
def a_culp(q): return Solido(*ESC), J(ET('O CULPADO', 960, 300, q.t(3, 'culpado') - .1, 99, '#ffffff', AZE, 90), T_('?', 960, 560, q.t(3, 'culpado') + .2, 330, '#ffd02e'), ET('SÓ 90 ANOS DEPOIS', 960, 830, q.t(3, 'noventa') - .1, 99, AM, AZE, 66))
@P(t0(4) - .25)
def a_longe(q): m_ = Mapa(PAC, (0, 316, -6, 74), (q.dur * .86, 214, 0, 192), (q.dur, 213, 0, 188)); return m_, J(Ate(q.t(3, 'No') - .15, Ponto(m_, 321.5, -3.73, 'FORTALEZA', -250, -110, .08, co='#ff5a4d', tam=60)), ET('OCEANO PACÍFICO', 960, 190, q.t(3, 'Oceano') - .1, 99, '#ffffff', AZE, 84))
@P(ABRE[0])
def a_volta(q): m_ = Mapa(PAC, (0, 213, 0, 188), (q.dur, 228, -1, 150)); a = q.t(4, 'voltou') - .7; return m_, J(AN24(m_, a, 99., 1., 1.6), ET('NOME DE CRIANÇA', 960, 190, q.t(4, 'nome') - .1, a, '#ffffff', AZE, 76), ET('NATAL DE 2026', 960, 190, a + .25, 99, AM, AZE, 84))
PULA(ABRE[1])
# ================================================================ 2. PROMESSA
@P(t0(6) - .2)
def b_nome(q): m_ = Mapa(PAC, (0, 228, -1, 150), (q.dur, 232, -1, 140)); return m_, J(AN24(m_), T_('EL NIÑO', 960, 300, q.t(5, 'El') - .12, 280))
@P(p(6, 'Disso') - .2)
def b_pisca(q):
    m_ = Mapa(PAC, (0, 232, -1, 140), (q.dur, 236, -1, 128)); a = q.t(6, 'mapa') - .15; c_ = q.t(6, 'nem') - .12
    return m_, J(AN24(m_), Pulsa(a, c_), ET('ALERTA MÁXIMO!!!', 960, 260, a, c_, VEM, '#ffffff', 96, '#ffffff', -4), Ate(c_, Pop(G.marca(False, 360), 960, 520, q.t(6, 'piscando') + .25)), De(c_, Escurece(.5, 0., 99., .25)),
                 onda(560, 330, 800, 200, c_ + .05), ET('TRILHA DE FIM DO MUNDO', 960, 640, q.t(6, 'trilha') - .05, 99, '#ffffff', AZE, 64), Pop(G.marca(False, 330), 960, 440, q.t(6, 'fim') + .05))
@P(t0(7) - .2)
def b_cheio(q): return Solido((14, 10, 14), (30, 14, 16)), Anim(miniaturas(.04))
@P(t0(8) - .2)
def b_det(q): return Fundo(), J(T_('HISTÓRIA DE DETETIVE', 960, 140, q.t(7, 'historia') - .1, 104, '#ffd02e'), Fila([('m_fort_a', (.5, .42, 1.25), '', q.t(7, 'vitima') - .15), ('m_paita_a', (.55, .6, 1.1), '', q.t(7, 'pista') - .15), ('m_mar', (.5, .7, 1.), '', q.t(7, 'culpado') - .15)], w=440, h=470, y=520, vao=60, misterio=(2,)),
                               ET('VÍTIMA', 460, 830, q.t(7, 'vitima') + .1, 99, '#ffffff', AZE, 54), ET('PISTA', 960, 830, q.t(7, 'pista') + .1, 99, '#ffffff', AZE, 54), ET('CULPADO', 1460, 830, q.t(7, 'culpado') + .1, 99, VEM, '#ffffff', 54, '#ffffff'))
@P(p(8, 'Em') - .2)
def b_perg(q): return BO('m_mar', q, .5, 6., c=(.5, .6)), ET('A PERGUNTA QUE INTERESSA', 960, 470, q.t(8, 'pergunta') - .1, 99, AM, AZE, 84)
@P(p(8, 'O') - .2)
def b_vinte(q): a = q.t(8, 'um') - .05; return Fundo(), J(T_('1877', 960, 150, .15, 150, '#ffd02e'), Anim(gente(max(.1, a - 1.3), a, y0=420)), ET('1 EM CADA 20 BRASILEIROS', 960, 850, q.t(8, 'vinte') - .1, 99, VEM, '#ffffff', 66, '#ffffff'))
@P(P0('n00'))
def b_agora(q): m_ = Mapa(PAC, (0, 236, -1, 128), (q.dur, 240, -1, 116)); return m_, J(AN24(m_), ET('E O DE AGORA?', 960, 200, q.t(8, 'agora') - .1, 99, AM, AZE, 90))
TOON('n00')
# ================================================================ 3. A SECA DE 1877
@P(t0(12) - .2)
def c_sj(q): return FK('m_saojose', q, (.5, .36, 1.0), (.5, .30, 1.18)), J(dia('MARÇO', 19, '1877', 400, 430, q.t(11, '19') - .1, esc=1.3), ET('DIA DE SÃO JOSÉ', 1330, 800, q.t(11, 'Dia') - .1, 99, AM, AZE, 76))
@P(t0(13) - .25)
def c_regra(q): return FK('m_cisterna', q, (.45, .55, 1.05), (.55, .5, 1.22)), J(ET('CHOVEU ATÉ SÃO JOSÉ?', 960, 170, q.t(12, 'Choveu') - .1, 99, '#ffffff', AZE, 76), ET('VAI TER ROÇA', 620, 800, q.t(12, 'roca') - .1, 99, VER, '#ffffff', 64, '#ffffff'), ET('VAI TER COMIDA', 1300, 800, q.t(12, 'comida') - .1, 99, VER, '#ffffff', 64, '#ffffff'))
@P(t0(14) - .3)
def c_77(q): return Seca(FK('m_seca_a', q, (.5, .5, 1.05), (.5, .47, 1.2)), .1, q.dur), J(T_('1877', 960, 280, q.t(13, '77') - .1, 260), Carimbo_('NÃO CHOVEU', 960, 600, q.t(13, 'nao') - .04, 150, -6))
@P(t0(15) - .25)
def c_7879(q): return tom(FK('m_seca_d', q, (.5, .58, 1.05), (.5, .55, 1.22)), (1.05, .97, .84), .25), J(T_('1878', 560, 300, q.t(14, '78') - .1, 230), T_('1879', 1360, 300, q.t(14, '79') - .1, 230), Carimbo_('NADA', 560, 520, q.t(14, '78') + .25, 120, -8), Carimbo_('NADA', 1360, 520, q.t(14, '79') + .25, 120, 7))
@P(p(15, 'Depois') - .15)
def c_plant(q): return tom(FK('m_seca_b', q, (.45, .55, 1.05), (.55, .52, 1.2)), (1.05, .97, .84), .3), ET('PRIMEIRO, A PLANTAÇÃO', 960, 170, q.t(15, 'plantacao') - .5, 99, '#ffffff', AZE, 70)
@P(p(15, 'Aí') - .15)
def c_gado(q): return tom(FK('m_seca_c', q, (.5, .62, 1.0), (.5, .55, 1.15)), (1.05, .97, .84), .3), ET('DEPOIS, O GADO', 960, 170, .15, 99, '#ffffff', AZE, 70)
@P(t0(16) - .25)
def c_estrada(q):
    m_ = Mapa(NEB, (0, -39.5, -5.6, 8.5), (q.dur, -39.1, -4.9, 7.2), escuro=.12); F_ = (-38.54, -3.73); a = q.t(15, 'estrada') - .4
    return m_, J(*[Reta(m_, o, F_, '', a + i * .22, 1.1) for i, o in enumerate([(-39.01, -4.97), (-40.35, -3.69), (-38.86, -6.40), (-40.29, -5.18)])], Ponto(m_, *F_, 'FORTALEZA', 150, -120, a + .5, co='#ff5a4d', tam=60), ET('A PÉ, NA DIREÇÃO DO MAR', 960, 840, q.t(15, 'pe') - .1, 99, AM, AZE, 64))
@P(p(16, 'Em') - .15)
def c_30(q): return AN('m_fort_a', q, (.5, .42, 1.18), (.52, .42, 1.3)), J(T_('30 MIL', 960, 250, q.t(16, '30') - .1, 220), ET('MORADORES', 960, 430, q.t(16, 'moradores') - .1, 99, '#ffffff', AZE, 70))
@P(t0(17) - .25)
def c_100(q): a = q.t(16, '100') - .25; return AN('m_fort_c', q, (.5, .6, 1.05), (.5, .55, 1.2), .42), J(ET('EM POUCO TEMPO, MAIS DE', 960, 200, .12, 99, '#ffffff', AZE, 60), Conta(conta_ate(30000, 100000, a, a + 1.2), 960, 450, a, 99., 280, sub='RETIRANTES EM VOLTA DA CIDADE', subtam=.26))
@P(t0(18) - .25)
def c_pensa(q): b = q.t(17, 'tres') - .2; return Fundo(), J(Anim(multidao(.2, b)), ET('A SUA CIDADE', 367, 300, .3, 99, '#ffffff', AZE, 50), ET('+ TRÊS VEZES MAIS GENTE', 1167, 300, b + .1, 99, AM, AZE, 54), ET('TODO MUNDO COM FOME', 960, 850, q.t(17, 'fome') - .5, 99, VEM, '#ffffff', 64, '#ffffff'))
@P(t0(19) - .3)
def c_variola(q): return tom(FK('m_virus', q, (.5, .5, 1.05), (.5, .5, 1.3)), (.9, .85, 1.1), .25, .55), T_('VARÍOLA', 960, 480, q.t(18, 'variola') - .1, 280, '#e5403c')
@P(t0(20) - .3)
def c_vacina(q): return FK('m_vacina', q, (.5, .46, 1.05), (.5, .44, 1.22)), J(ET('A VACINA JÁ EXISTIA', 960, 150, q.t(19, 'vacina') - .1, 99, AM, AZE, 84), ET('GRAVURA DE 1802', 1500, 850, q.t(19, 'Fazia') - .1, 99, '#ffffff', AZE, 50))
@P(p(20, 'Foi') - .15)
def c_25(q): a = q.t(20, 'quase') - .2; return AN('m_fort_a', q, (.48, .42, 1.4), (.48, .42, 1.55), .32), J(T_('1878', 960, 170, .15, 140), Conta(conta_ate(0, 24884, a, a + 1.1), 960, 430, a, 99., 300, '#e5403c', sub='MORTOS DE VARÍOLA'), ET('SÓ EM FORTALEZA', 960, 800, q.t(20, 'Fortaleza') - .2, 99, '#ffffff', AZE, 60))
@P(t0(21) - .25)
def c_mil2(q): return Solido(*ESC), J(dia('DEZEMBRO', 10, '1878', 350, 470, .15, esc=1.2), T_('O DIA DOS', 1250, 380, q.t(20, 'Dia') - .12, 110), T_('MIL MORTOS', 1250, 560, q.t(20, 'Mil', 2) - .08, 150, '#e5403c'))
@P(p(21, 'e') - .3)
def c_foto(q): a = q.t(21, 'fotografo') - .1; return Borra(AN('m_fort_a', q, (.4, .42, 1.6), (.6, .42, 1.75), .62), 10., 1.), J(ET('UM FOTÓGRAFO REGISTROU', 960, 150, a, 99, '#ffffff', AZE, 66), Anim(maquina(a + .12, q.t(21, 'retratou') + .05)))
@P(P0('n01'))
def c_besouro(q): return Lado('m_besouro', q.dur + .3, 560, 640, 900, zoom=(1.0, 1.07), foco=(.5, .33), escuro=.35, borda=(236, 220, 190), y=500), J(ET('JORNAL DO RIO, 1878', 1400, 280, q.t(21, 'jornal') - .1, 99, '#ffffff', AZE, 56), T_('O BESOURO', 1400, 440, q.t(21, 'Besouro') - .1, 120, '#ffd02e'), ET('A FOME CHEGOU IMPRESSA', 1400, 640, q.t(21, 'fome') - .1, 99, '#ffffff', AZE, 54), ET('NA CAPITAL DO IMPÉRIO', 1400, 760, q.t(21, 'capital') - .1, 99, AM, AZE, 54))
TOON('n01')
@P(t0(24) - .2)
def c_mandou(q): return Lado('m_pedro', q.dur + .3, 540, 640, 900, zoom=(1.0, 1.06), foco=(.5, .26), escuro=.35, borda=(236, 220, 190), y=500), J(ET('GOVERNO DO IMPÉRIO', 1400, 300, .25, 99, '#ffffff', AZE, 56), T_('MANDOU COMIDA', 1400, 460, q.t(23, 'Mandou') - .05, 104, '#ffd02e'), ET('E AÍ...', 1400, 660, q.t(23, 'ai') - .1, 99, '#ffffff', AZE, 60))
@P(t0(25) - .2)
def c_denuncia(q): return BO('m_besouro', q, .42, 7., (1.3, 1.45), (.5, .3)), J(faixa('OS JORNAIS DENUNCIARAM', '', .2), ET('CARNE PODRE', 520, 360, q.t(24, 'carne') - .1, 99, '#ffffff', AZE, 80, giro=-3), ET('FARINHA MISTURADA COM CAL', 1260, 520, q.t(24, 'farinha') - .1, 99, '#ffffff', AZE, 66, giro=2), ET('SACA MAIS LEVE', 760, 700, q.t(24, 'saca') - .1, 99, '#ffffff', AZE, 76, giro=-2))
@P(P0('n02'))
def c_cpi(q): return AN('m_senado_b', q, (.5, .62, 1.12), (.5, .60, 1.3), .62), J(ET('SENADO DO IMPÉRIO', 960, 150, .3, 99, '#ffffff', AZE, 60), T_('CPI DA SECA', 960, 400, q.t(25, 'CPI') - .1, 170, '#ffd02e'), T_('1880', 960, 620, q.t(25, '1880') - .1, 150))
TOON('n02', lambda q: Carimbo_('NÃO APROVADA', 1512, 640, q.t(27, 'Nao') - .02, 70, -8))
@P(p(29, 'E') - .15)
def c_prov(q): return Lado('m_sinimbu', q.dur + .3, 540, 620, 900, zoom=(1.0, 1.06), foco=(.5, .28), escuro=.35, borda=(236, 220, 190), y=500), J(ET('O CHEFE DO GOVERNO', 1400, 250, q.t(29, 'chefe') - .1, 99, '#ffffff', AZE, 56), ET('A SOLUÇÃO?', 1400, 400, q.t(29, 'solucao') - .1, 99, '#ffffff', AZE, 64), T_('PROVIDÊNCIA', 1400, 570, q.t(29, 'Providencia') - .1, 108, '#ffd02e'), T_('DIVINA', 1400, 710, q.t(29, 'Divina') - .08, 108, '#ffd02e'))
@P(t0(30) - .2)
def c_chover(q): return AN('m_senado_a', q, (.5, .62, 1.15), (.5, .6, 1.4), .55), J(ET('OUTRO SENADOR', 960, 170, .15, 99, '#ffffff', AZE, 56), T_('GOVERNO NÃO FAZ CHOVER', 960, 430, q.t(29, 'governo', 2) - .1, 112, '#ffffff'))
@P(t0(31) - .25)
def c_acude(q): return FK('m_cedro_a', q, (.5, .55, 1.05), (.55, .5, 1.2)), J(ET('MAS FAZ AÇUDE', 560, 180, q.t(30, 'acude') - .1, 99, AM, AZE, 70), ET('E FAZ ARMAZÉM', 1360, 180, q.t(30, 'armazem') - .1, 99, AM, AZE, 70), Carimbo_('NÃO TINHA FEITO', 960, 560, q.t(30, 'nao', 2) - .04, 140, -6))
@P(t0(32) - .25)
def c_navios(q):
    m_ = Mapa(BRA, (0, -46, -9, 66), (q.dur, -50, -11, 74)); F_ = (-38.54, -3.73)
    return m_, J(Ponto(m_, *F_, 'CEARÁ', 130, -110, .2, co='#ff5a4d', tam=56), ET('EMBARCADOS DE GRAÇA', 960, 150, q.t(31, 'embarcada') - .1, 99, '#ffffff', AZE, 62), Reta(m_, F_, (-46.3, -23.95), 'CAFEZAIS', q.t(31, 'cafezais') - .5, 1.1, co=(255, 199, 46)), Reta(m_, F_, (-60.02, -3.1), 'SERINGAIS', q.t(31, 'seringais') - .5, 1.1, co=(255, 199, 46)))
@P(t0(33) - .25)
def c_500(q): a = q.t(32, 'perto') - .1; return Solido(*ESC), J(ET('A CONTA FINAL', 960, 150, .15, 99, '#ffffff', AZE, 60), Conta(conta_ate(0, 500000, a, q.t(32, 'mortos') + .2), 960, 400, a, 99., 290, '#e5403c', sub='MORTOS, PELAS ESTIMATIVAS'), ET('5% DE TODO O BRASIL', 960, 830, q.t(32, 'Cinco') - .1, 99, AM, AZE, 70))
@P(P0('n03'))
def c_10mi(q): return BO('m_fort_b', q, .42, 7.), J(ET('NA PROPORÇÃO DE HOJE', 960, 220, .2, 99, '#ffffff', AZE, 66), T_('+10 MILHÕES', 960, 480, q.t(33, '10') - .15, 230, '#ffd02e'), ET('DE PESSOAS', 960, 700, q.t(33, 'pessoas') - .1, 99, '#ffffff', AZE, 66))
TOON('n03')
@P(t0(36) - .35)
def c_naoera(q): return Solido(*ESC), T_('NÃO ERA.', 960, 480, q.t(35, 'Nao') - .05, 220)
# ================================================================ 4. O MUNDO
@P(t0(37) - .2)
def d_mundo(q):
    m_ = Mapa(MUN, (0, 40, 9, 236), (q.dur, 46, 9, 226)); V = '#ff5a4d'
    return m_, J(ET('1876 A 1879', 960, 130, .2, 99, '#ffffff', AZE, 60), Ponto(m_, -39.5, -5., 'CEARÁ', 110, 120, .25, co=V, tam=54), Ponto(m_, 78.5, 15., 'ÍNDIA', -150, 150, q.t(36, 'India') - .15, co=V, tam=54), Ponto(m_, 113., 36., 'CHINA', 110, -110, q.t(36, 'China') - .15, co=V, tam=54), Ponto(m_, 30., -12., 'ÁFRICA', -40, 180, q.t(36, 'Africa') - .15, co=V, tam=54))
@P(p(37, 'É') - .2)
def d_50(q): m_ = Mapa(MUN, (0, 46, 9, 226), (q.dur, 50, 9, 218), escuro=.5); return m_, J(ET('SOMANDO TUDO, ATÉ', 960, 180, .15, 99, '#ffffff', AZE, 60), T_('50 MILHÕES', 960, 440, q.t(37, 'chegam') - .1, 250, '#e5403c'), ET('DE MORTOS, PELAS ESTIMATIVAS', 960, 660, q.t(37, 'mortos') - .1, 99, '#ffffff', AZE, 58))
@P(t0(38) - .2)
def d_escola(q): return AN('m_india_b', q, (.5, .42, 1.12), (.55, .42, 1.3)), J(ET('UMA DAS MAIORES TRAGÉDIAS DA HISTÓRIA', 960, 150, q.t(37, 'maiores') - .3, 99, '#ffffff', AZE, 54), ET('E QUASE NINGUÉM APRENDE NA ESCOLA', 960, 840, q.t(37, 'quase') - .1, 99, AM, AZE, 54))
@P(P0('n04'))
def d_dono(q): m_ = Mapa(PAC, (0, 222, 0, 196), (q.dur, 215, 0, 178), escuro=.2); return m_, J(ET('CADA PAÍS CHOROU SOZINHO', 960, 170, .2, q.t(38, 'sem') - .1, '#ffffff', AZE, 64), ET('O MESMO DONO', 960, 170, q.t(38, 'mesmo') - .3, 99, AM, AZE, 84), T_('?', 960, 520, q.t(38, 'dono') - .1, 300))
TOON('n04')
# ================================================================ 5. A CACADA
@P(p(40, 'Em') - .15)
def e_walker(q): return PER(3), J(Escreve('Gilbert Walker', 960, 400, 230, q.t(40, 'chamado') - .15, .9), Escreve('matemático inglês', 960, 640, 104, .2, .7, co='#8a2a20'))
@P(t0(41) - .2)
def e_india(q): m_ = Mapa(MUN, (0, 60, 24, 130), (q.dur, 77, 23, 62)); return m_, J(T_('1904', 420, 230, q.t(40, '1904') - .1, 210, '#ffd02e'), Ponto(m_, 78.5, 22.5, 'ÍNDIA', 170, -120, q.t(40, 'India') - .15, co='#ff5a4d', tam=64), ET('MISSÃO: PREVER A CHUVA', 960, 840, q.t(40, 'missao') - .1, 99, '#ffffff', AZE, 64))
@P(t0(42) - .2)
def e_conta(q): return PER(4), J(ET('SEM COMPUTADOR', 960, 120, q.t(41, 'Sem') - .05, 99, AZE, '#ffffff', 64, '#ffffff'), caderno(q.t(41, 'Era') - .2))
@P(t0(43) - .2)
def e_esq(q): return PER(4), J(caderno(-9.), Anim(elipses(q.t(42, 'apareceu') - .1)), ET('UMA COISA ESQUISITA', 960, 120, q.t(42, 'coisa') - .1, 99, VEM, '#ffffff', 64, '#ffffff'))
@P(t0(44) - .2)
def e_gang(q):
    m_ = Mapa(PAC, (0, 213, -4, 190), (q.dur, 213, -6, 180), escuro=.5); a = q.t(43, 'subia') - .2; b = q.t(43, 'Depois') - .1; c_ = q.t(43, 'Igual') - .1
    ang = lambda t: float(rampa(t, (a, 0.), (a + .7, 13.), (b, 13.), (b + .7, -13.), (c_, -13.), (c_ + .5, 9.), (c_ + 1.0, -6.), (c_ + 1.5, 3.)))
    return m_, J(Anim(gangorra(ang, .25, cy=470)), ET('PRESSÃO DO AR', 960, 140, q.t(43, 'pressao') - .1, 99, '#ffffff', AZE, 66))
@P(t0(45) - .25)
def e_osc(q): m_ = Mapa(PAC, (0, 213, -6, 180), (q.dur, 213, -6, 176), escuro=.5); return m_, J(Anim(gangorra(lambda t: 3 + 9 * math.sin(t * 1.5), -1., cy=470)), T_('OSCILAÇÃO SUL', 960, 150, q.t(44, 'Oscilacao') - .1, 150, '#ffd02e'), T_('?', 960, 790, q.t(44, 'empurrava') - .1, 190))
@P(t0(46) - .3)
def e_morreu(q): return tom(PER(3), (1., 1., 1.), 0., .84), J(Escreve('Gilbert Walker', 960, 400, 230, -9., 1.0), Escreve('1868 – 1958', 960, 640, 130, q.t(45, '1958') - .3, .8, co='#8a2a20'), ET('SEM ESSA RESPOSTA', 960, 850, q.t(45, 'sem') - .1, 99, AZE, '#ffffff', 56, '#ffffff'))
@P(p(46, 'os') - .15)
def e_metade(q): m_ = Mapa(PAC, (0, 213, -6, 176), (q.dur, 250, -5, 112), escuro=.25); return m_, ET('A OUTRA METADE DA RESPOSTA', 960, 170, q.t(46, 'outra') - .2, 99, '#ffffff', AZE, 64)
@P(t0(47) - .2)
def e_peru(q): m_ = Mapa(BRA, (0, -72, -8, 46), (q.dur, -79.2, -5.6, 22)); return m_, J(Ponto(m_, -81.11, -5.09, 'PAITA', 180, -110, q.t(46, 'Paita') - .15, co='#ff5a4d', tam=64), ET('NORTE DO PERU', 960, 840, q.t(46, 'norte') - .1, 99, '#ffffff', AZE, 60))
@P(t0(48) - .2)
def e_natal(q):
    a = q.t(47, 'agua') - .3; niv = lambda t: float(rampa(t, (a, .3), (a + 1.6, .78)))
    return FK('m_pesca_c', q, (.5, .55, 1.05), (.55, .55, 1.2)), J(dia('DEZEMBRO', 25, 'Natal', 380, 400, q.t(47, 'Natal') - .3, esc=1.15), Anim(termometro(niv, a - .2, x=1560, ya=230, yb=640)), ET('A ÁGUA ESQUENTAVA', 1150, 300, q.t(47, 'esquentava') - .4, 99, VEM, '#ffffff', 56, '#ffffff'), ET('O PEIXE SUMIA', 960, 850, q.t(47, 'peixe') - .1, 99, '#ffffff', AZE, 64))
@P(t0(49) - .25)
def e_menino(q): return FK('m_pesca_b', q, (.5, .5, 1.05), (.5, .45, 1.2), .8), J(T_('EL NIÑO', 960, 260, q.t(48, 'El') - .1, 250), ET('O MENINO', 960, 520, q.t(48, 'Menino') - .1, 99, AM, AZE, 90), ET('O MENINO JESUS', 960, 700, q.t(48, 'Menino', 2) - .1, 99, '#ffffff', AZE, 76))
@P(P0('n05'))
def e_1892(q): return PER(5), J(Escreve('corriente del Niño', 960, 400, 190, q.t(49, 'botou') - .2, 1.2), Escreve('1892', 960, 650, 150, q.t(49, '1892') - .1, .6, co='#8a2a20'), ET('E NINGUÉM LIGOU UMA COISA NA OUTRA', 960, 860, q.t(49, 'ninguem') - .1, 99, AZE, '#ffffff', 52, '#ffffff'))
TOON('n05')
@P(t0(52) - .2)
def e_bjerk(q): return Lado('m_bjerknes', q.dur + .3, 540, 640, 900, zoom=(1.0, 1.06), foco=(.5, .32), escuro=.35, y=500), J(ET('UM NORUEGUÊS', 1400, 270, q.t(51, 'noruegues') - .2, 99, '#ffffff', AZE, 58), T_('JACOB BJERKNES', 1390, 430, q.t(51, 'Jacob') - .1, 88, '#ffd02e'), T_('1969', 1400, 640, q.t(51, '1969') - .1, 210))
@P(t0(53) - .2)
def e_metades(q):
    a = q.t(52, 'menino') - .3; b = q.t(52, 'duas') - .2
    return Fundo(), J(Anim(gangorra(lambda t: 9 * math.sin(t * 1.5), .1, cx=520, cy=380, L=330)), ET('O AR', 520, 735, .35, 99, '#ffffff', AZE, 64), Anim(termometro(lambda t: .55 + .2 * math.sin(t * 1.5), a, x=1400, ya=190, yb=510)), ET('O MAR', 1400, 735, a + .2, 99, '#ffffff', AZE, 64), T_('+', 960, 420, b - .3, 200, '#ffd02e'), ET('DUAS METADES DO MESMO BICHO', 960, 855, b, 99, AM, AZE, 54))
@P(t0(54) - .2)
def e_92(q): return Fundo(), J(T_('92 ANOS', 960, 210, q.t(53, 'Noventa') - .1, 220, '#ffd02e'), G.LinhaTempo([('1877', 'a seca', .3, VEM), ('1892', 'pescadores', .7, '#35c4ff'), ('1904', 'Walker', 1.1, '#35c4ff'), ('1969', 'Bjerknes', q.t(53, 'culpado') - .3, AM)], .2, y=520), Carimbo_('NOME COMPLETO', 960, 790, q.t(53, 'nome') - .04, 104, -5, '#15803d'))
@P(P0('n06'))
def e_cena(q):
    b = q.t(54, 'Em') - .15
    return Passa((0, AN('m_fort_a', q, (.5, .42, 1.2), (.5, .42, 1.3), .5)), (b, Mapa(PAC, (0, 230, -1, 150), (q.dur - b, 236, -1, 132), escuro=.15)), fus=.4), J(Ate(b, ET('DE VOLTA À CENA DO CRIME', 960, 480, q.t(54, 'cena') - .3, 99, '#ffffff', AZE, 70)),
        De(b, J(T_('1877', 960, 170, .15, 170, '#ffd02e'), ET('UM DOS EL NIÑOS MAIS FORTES', 960, 380, q.t(54, 'um') - b - .1, 99, VEM, '#ffffff', 64, '#ffffff'), ET('DE QUE SE TEM NOTÍCIA', 960, 500, q.t(54, 'noticia') - b - .5, 99, '#ffffff', AZE, 56))))
TOON('n06')
# ================================================================ 6. O MOTOR
@P(t0(56) - .2)
def f_sopa(q): a = q.t(55, 'assopra') - .05; b = q.t(55, 'amontoa') - .2; so = lambda t: float(rampa(t, (a, 0.), (b + .5, 1.))); return Fundo(), J(Anim(prato(so, -1., cy=500, R=560)), ET('ASSOPRA...', 430, 200, a + .1, b, '#ffffff', AZE, 56), ET('...E ELA SE AMONTOA NA OUTRA BORDA', 1100, 850, b + .1, 99, AM, AZE, 54))
@P(t0(57) - .2)
def f_normal(q): a = q.t(56, 'Empurra') - .2; return Fundo(), J(Anim(corte(lambda t: float(rampa(t, (a, .45), (a + 1.6, 0.))), lambda t: sv(.2, 1.1, t), -1.)), ET('O VENTO', 1480, 180, q.t(56, 'vento') - .1, 99, '#ffffff', AZE, 54))
@P(t0(58) - .2)
def f_nino(q): a = q.t(57, 'cansa') - .25; b = q.t(57, 'escorre') - .2; return Fundo(), J(Anim(corte(lambda t: float(rampa(t, (b, 0.), (b + 2.4, 1.))), lambda t: float(rampa(t, (a, 1.), (a + 1.0, .1))), -1.)), ET('O VENTO', 1480, 180, -1., a + .1, '#ffffff', AZE, 54), ET('O VENTO CANSA', 1580, 180, a + .15, 99, AM, AZE, 50))
@P(t0(59) - .2)
def f_oceano(q):
    m_ = Mapa(PAC, (0, 213, 0, 196), (q.dur, 218, 0, 176)); a = q.t(58, 'muda') - .4; b = q.t(58, 'chuva') - .3; xn = lambda t: float(rampa(t, (b, 330.), (b + 2.2, 1010.)))
    return m_, J(AN24(m_, a, 99., .95, 1.8), ET('DO TAMANHO DE UM OCEANO', 960, 150, q.t(58, 'tamanho') - .1, a, '#ffffff', AZE, 64), Anim(lambda c, t: nuvem(c, xn(t), 330, 1.5, 1., t), b - .3), ET('A CHUVA MUDA DE ENDEREÇO', 960, 840, q.t(58, 'endereco') - .8, 99, AM, AZE, 62))
@P(t0(60) - .25)
def f_brasil(q): m_ = BRT(q); return m_, J(Acende(m_, SUL, q.t(59, 'chuva') - .3, co=(53, 150, 255), f=.5), Acende(m_, NORTE + NORD, q.t(59, 'chuva', 2) - .3, co=(255, 150, 40), f=.42), ET('RACHADO AO MEIO', 400, 170, q.t(59, 'rachado') - .1, 99, '#ffffff', AZE, 64), ET('CHUVA DEMAIS', 1430, 820, q.t(59, 'demais') - .2, 99, CEU, AZE, 60), ET('CHUVA DE MENOS', 1450, 330, q.t(59, 'menos') - .2, 99, AM, AZE, 60))
# ================================================================ 7. AGORA
@P(t0(61) - .2)
def g_2026(q): return Fundo(), Conta(conta_ate(1969, 2026, .15, q.t(60, '2026') + .1), 960, 470, .1, 99., 400, fmt=lambda n: str(int(round(n))))
@P(p(61, 'este') - .15)
def g_omm(q): return FK('m_omm', q, (.55, .45, 1.05), (.6, .42, 1.22)), None
@P(t0(62) - .2)
def g_forte(q): m_ = Mapa(PAC, (0, 226, -1, 150), (q.dur, 238, -2, 112)); return m_, J(AN24(m_), T_('O MAIS FORTE', 960, 160, q.t(61, 'mais') - .1, 150), T_('DESDE 1950', 960, 330, q.t(61, '1950') - .1, 180, '#ffd02e'))
@P(t0(63) - .2)
def g_pico(q):
    m_ = Mapa(PAC, (0, 238, -2, 112), (q.dur, 240, -2, 104), escuro=.3); a = q.t(62, 'passar') - .3; niv = lambda t: float(rampa(t, (a, .30), (a + 1.4, .80)))
    return m_, J(AN24(m_), ET('PICO PREVISTO: JANEIRO', 620, 170, q.t(62, 'pico') - .1, 99, '#ffffff', AZE, 58), Anim(termometro(niv, q.t(62, 'No') - .2, x=1500, ya=200, yb=620, marca=(.30, 'NORMAL'))), T_('+3,6 °C', 620, 470, q.t(62, 'tres') - .1, 250, '#e5403c'), ET('ACIMA DO NORMAL (PREVISÃO)', 620, 680, q.t(62, 'acima') - .1, 99, '#ffffff', AZE, 50))
@P(t0(64) - .2)
def g_prato(q): m_ = Mapa(PAC, (0, 240, -2, 104), (q.dur, 226, -1, 150)); return m_, J(AN24(m_), ET('PARECE POUCO?', 960, 170, .12, q.t(63, 'Num') - .1, '#ffffff', AZE, 70), ET('NUM PRATO DESSE TAMANHO...', 960, 170, q.t(63, 'Num'), 99, AM, AZE, 64))
@P(p(64, 'Entre') - .15)
def g_cara(q): m_ = Mapa(BRA, (0, -53, -17.7, 84), (q.dur, -52.5, -27.3, 36)); return m_, ET('O ANO JÁ TÁ COM A CARA DELE', 960, 170, q.t(64, 'cara') - .6, 99, '#ffffff', AZE, 62)
@P(t0(65) - .2)
def g_torn(q): m_ = Mapa(BRA, (0, -52.5, -27.3, 36), (q.dur, -52.5, -27.6, 31)); return m_, J(Acende(m_, SUL, .1, co=(53, 150, 255), f=.3), ET('2 A 7 DE NOVEMBRO', 960, 150, q.t(64, '2') - .1, 99, '#ffffff', AZE, 60), T_('7 TORNADOS', 960, 400, q.t(64, 'sete') - .1, 230, '#ffd02e'), ET('NO SUL DO BRASIL', 960, 610, q.t(64, 'Sul') - .1, 99, '#ffffff', AZE, 60))
@P(p(65, 'Cinco') - .15)
def g_tupa(q): m_ = Mapa(RSB, (0, -53.5, -30.2, 9.6), (q.dur, -53.8, -29.5, 6.)); return m_, J(dia('NOVEMBRO', 20, '2026', 330, 330, q.t(65, '20') - .15, esc=1.05), Ponto(m_, -53.84, -29.08, 'TUPANCIRETÃ', 190, -110, q.t(65, 'Tupancireta') - .15, co='#ff5a4d', tam=62))
@P(t0(66) - .25)
def g_tupa2(q): return FK('goes_20261120', q, (.45, .52, 1.25), (.45, .52, 1.6), .7), J(T_('5 MORTOS', 960, 380, q.t(65, 'Cinco') - .05, 190), ET('BOA PARTE DA CIDADE ATINGIDA', 960, 600, q.t(65, 'boa') - .1, 99, '#ffffff', AZE, 58))
@P(t0(67) - .2)
def g_rio(q):
    b = q.t(66, 'bateu') - .2; m_ = Mapa(BRA, (0, -46, -21.5, 30), (b + .3, -43.6, -22.7, 17))
    return Passa((0, m_), (b, BO('m_ipanema', q, .5, 5., (1.05, 1.2), (.5, .55))), fus=.35), J(dia('DEZEMBRO', 23, '2026', 330, 360, q.t(66, 'Dois') - .1, esc=1.05), Ate(b, Ponto(m_, -43.2, -22.9, 'RIO DE JANEIRO', -250, 150, q.t(66, 'Rio') - .15, co='#ff5a4d', tam=60)),
        T_('NÍVEL 5', 1300, 400, q.t(66, 'topo') - .1, 200, '#e5403c'), ET('O TOPO DA ESCALA DE CALOR DO RIO', 1300, 590, q.t(66, 'escala') - .1, 99, '#ffffff', AZE, 46), ET('ESCALA CRIADA EM 2024', 1300, 710, q.t(66, 'existe') - .1, 99, AM, AZE, 46))
@P(t0(68) - .2)
def g_itaipu(q): b = q.t(67, 'Chuva') - .15; return Passa((0, Video('v_itaipu', 18.2, b + .1, recorte=(.45, .5, 1.05))), (b, Video('v_itaipu', 31., q.dur - b + .1, recorte=(.5, .5, 1.1))), fus=.3), J(Ate(b, faixa('ITAIPU, DEZEMBRO DE 2026', '', .25)), ET('CHUVA DEMAIS NO SUL: A MARCA DELE', 960, 150, b + .2, 99, '#ffffff', AZE, 56), ET('TEM VÍDEO SÓ DISSO NO CANAL', 960, 840, q.t(67, 'Tem') - .1, 99, AM, AZE, 58))
@P(P0('n07'))
def g_dado(q): b = q.t(68, 'vicia') - .1; return Fundo(), J(ET('NÃO FABRICA TORNADO NEM ONDA DE CALOR', 960, 170, q.t(68, 'nao') - .1, b, '#ffffff', AZE, 56), T_('ELE VICIA O DADO', 960, 170, b + .1, 110, '#ffd02e'), Anim(faces(.25, q.t(68, 'com') - .2)), ET('O TEMPO RUIM SAI MAIS VEZES', 960, 820, q.t(68, 'tempo') - .2, 99, AM, AZE, 60))
TOON('n07')
@P(t0(71) - .25)
def g_nao(q): a = q.t(70, 'canais') - .3; return Solido(*ESC), J(T_('NÃO.', 960, 430, q.t(70, 'Nao') - .05, 320, t1_=a), Anim(miniaturas(a), a), De(a, Escurece(.45, .5, 99., .3)), Pop(G.marca(False, 420), 960, 480, q.t(70, 'mundo') - .1))
# ================================================================ 8. A VIRADA
@P(t0(72) - .25)
def h_quem(q): return AN('m_fort_a', q, (.5, .42, 1.2), (.5, .42, 1.34), .55), J(T_('1877', 960, 220, q.t(71, '1877') - .1, 220), ET('QUEM MATOU NÃO FOI O OCEANO', 960, 800, q.t(71, 'nao') - .1, 99, AM, AZE, 64))
@P(t0(73) - .25)
def h_surpresa(q): return AN('m_fort_a', q, (.5, .42, 1.34), (.5, .42, 1.5), .3), J(T_('A SURPRESA', 960, 210, q.t(72, 'surpresa') - .1, 210, '#e5403c'), ET('NINGUÉM SABIA', 960, 440, q.t(72, 'Ninguem') - .1, 99, '#ffffff', AZE, 66), ET('NINGUÉM GUARDOU COMIDA', 960, 580, q.t(72, 'Ninguem', 2) - .1, 99, '#ffffff', AZE, 66), ET('QUASE NINGUÉM VACINADO', 960, 720, q.t(72, 'Quase') - .1, 99, '#ffffff', AZE, 66))
@P(p(73, 'Em') - .15)
def h_demorou(q): m_ = Mapa(PAC, (0, 213, 0, 188), (q.dur, 216, 0, 180), escuro=.2); return m_, ET('A CIÊNCIA DEMOROU PRA APRENDER', 960, 170, q.t(73, 'ciencia') - .2, 99, '#ffffff', AZE, 62)
@P(t0(74) - .2)
def h_1982(q): m_ = Mapa(PAC, (0, 216, 0, 180), (q.dur, 226, -1, 150), escuro=.3); return m_, J(T_('1982', 960, 230, q.t(73, '1982') - .1, 260, '#ffd02e'), ET('UM EL NIÑO GIGANTE', 960, 470, q.t(73, 'gigante') - .3, 99, '#ffffff', AZE, 66), ET('SÓ NOTARAM MESES DEPOIS', 960, 640, q.t(73, 'notaram') - .2, 99, VEM, '#ffffff', 60, '#ffffff'))
@P(t0(75) - .2)
def h_erro(q): niv = lambda t: float(rampa(t, (.2, .35), (1.8, .92))); return Fundo(), J(Anim(termometro(niv, .05, x=620, ya=200, yb=660, marca=(.35, 'NORMAL'))), ET('ÁGUA QUENTE DEMAIS', 1300, 300, q.t(74, 'quente') - .2, 99, VEM, '#ffffff', 60, '#ffffff'), Carimbo_('ERRO DO APARELHO?', 1230, 560, q.t(74, 'erro') - .04, 84, -7))
@P(p(75, 'Depois') - .15)
def h_verg(q): return FK('m_boia_b', q, (.45, .5, 1.05), (.6, .55, 1.3)), ET('A VERGONHA QUE FALTAVA', 960, 170, q.t(75, 'vergonha') - .2, 99, '#ffffff', AZE, 62)
@P(p(75, 'presas') - .2)
def h_boias(q): m_ = Mapa(PAC, (0, 205, 2, 196), (q.dur, 205, 1, 170)); return m_, J(Boias(m_, q.t(75, 'espalharam') - .2, 1.8), T_('QUASE 70 BOIAS', 960, 170, q.t(75, '70') - .1, 150, '#ffd02e'))
@P(t0(76) - .2)
def h_boia2(q): return FK('m_boia_a', q, (.55, .55, 1.0), (.6, .5, 1.25)), J(ET('PRESAS NO FUNDO DO MAR', 960, 160, .15, 99, '#ffffff', AZE, 58), ET('MEDINDO DIA E NOITE', 960, 840, q.t(75, 'medindo') - .1, 99, AM, AZE, 62))
@P(t0(77) - .25)
def h_aviso(q): m_ = Mapa(PAC, (0, 205, 1, 170), (q.dur, 222, 0, 150)); return m_, J(AN24(m_, q.t(76, 'aviso') - .6, 99., .9, 1.2), Boias(m_, -9., .1), ET('DESTA VEZ', 960, 95, q.t(76, 'desta') - .1, 99, '#ffffff', AZE, 64), T_('AVISO COM MESES', 960, 225, q.t(76, 'aviso') - .1, 104, '#ffd02e'), T_('DE ANTECEDÊNCIA', 960, 342, q.t(76, 'meses') - .1, 104, '#ffd02e'))
@P(t0(78) - .25)
def h_variola(q): return Lado('m_erradic', q.dur + .3, 520, 900, 710, zoom=(1.0, 1.07), foco=(.5, .5), escuro=.3, borda=(240, 240, 240), y=460), J(T_('VARÍOLA', 1450, 280, .2, 150), G.Risco(1110, 286, 1790, 274, q.t(77, 'perdeu') - .05), ET('SUMIU DO PLANETA', 1450, 480, q.t(77, 'Sumiu') - .1, 99, VER, '#ffffff', 60, '#ffffff'), T_('EM 1980', 1450, 650, q.t(77, '1980') - .1, 130, '#ffd02e'))
@P(p(78, 'Seca') - .15)
def h_hoje(q): return Paineis([(FotoK('m_acude_a', (0, .4, .45, 1.2), (9., .45, .45, 1.3)), .12, '', 'AÇUDE'), (FotoK('m_cisterna', (0, .5, .42, 1.5), (9., .52, .42, 1.6)), q.t(78, 'cisterna') - .35, '', 'CISTERNA'), (FotoK('m_estrada', (0, .5, .5, 1.1), (9., .5, .5, 1.2)), q.t(78, 'estrada') - .5, '', 'ESTRADA')]), None
@P(t0(79) - .2)
def h_machuca(q): return FK('m_seca_e', q, (.5, .5, 1.05), (.5, .45, 1.2)), J(ET('SECA AINDA MACHUCA', 960, 170, .15, 99, '#ffffff', AZE, 64), ET('MAS NÃO LEVA MAIS MEIO MILHÃO', 960, 830, q.t(78, 'Mas') - .1, 99, AM, AZE, 60))
@P(P0('n08'))
def h_2027(q): m_ = BRT(q); return m_, J(T_('2027', 330, 190, q.t(79, '2027') - .1, 190, '#ffd02e'), Acende(m_, SUL, q.t(79, 'temporal') - .3, co=(53, 150, 255), f=.5), ET('TEMPORAL NO SUL', 1430, 820, q.t(79, 'temporal') - .1, 99, CEU, AZE, 58), ET('CALOR DE RACHAR', 1450, 520, q.t(79, 'calor') - .1, 99, VEM, '#ffffff', 58, '#ffffff'), Acende(m_, NORTE, q.t(79, 'rio') - .3, co=(255, 150, 40), f=.42), ET('RIO BAIXO NO NORTE', 430, 400, q.t(79, 'rio') - .1, 99, AM, AZE, 58))
TOON('n08')
@P(t0(82) - .25)
def h_sms(q): return Fundo(), J(Anim(celular(q.t(81, '40199') - .4, q.t(81, 'CEP') - .2, q.t(81, 'graca') - .7, q.t(81, 'avisa') - .2, x=560, y=470, t0=.05)), ET('UMA COISA BEM PRÁTICA', 1330, 170, .2, 99, '#ffffff', AZE, 58), ET('SMS COM O SEU CEP PARA', 1330, 330, q.t(81, 'SMS') - .1, 99, '#ffffff', AZE, 54), T_('40199', 1330, 500, q.t(81, '40199') - .1, 250, '#ffd02e'), ET('É DE GRAÇA', 1330, 720, q.t(81, 'graca') - .3, 99, VER, '#ffffff', 70, '#ffffff'))
@P(t0(83) - .3)
def h_bolso(q):
    b = q.t(82, 'Hoje') - .2; x = lambda t: float(rampa(t, (b, 1.), (b + .6, .5)))
    return Cortina(AN('m_fort_a', q, (.5, .42, 1.2), (.5, .42, 1.3), .7), Tela2(Fundo(), celular(-9., -9., -9., q.t(82, 'toca') - .15, x=1330, y=470, t0=-9.)), x), J(T_('1877', 480, 170, q.t(82, '1877') - .1, 150), Ate(b, ET('NENHUM AVISO', 960, 800, q.t(82, 'aviso') - .2, 99, VEM, '#ffffff', 64, '#ffffff')), T_('HOJE', 1745, 200, b + .4, 96, '#ffd02e'))
# ================================================================ 9. FECHO
@P(t0(84) - .2)
def i_paita(q): return AN('m_paita_a', q, (.45, .6, 1.1), (.55, .55, 1.3)), J(faixa('PAITA, PERU', '', .2), ET('MENINO, PORQUE CHEGAVA NO NATAL', 960, 840, q.t(83, 'Menino') - .1, 99, AM, AZE, 56))
@P(t0(85) - .2)
def i_2026(q): m_ = Mapa(PAC, (0, 240, -2, 104), (q.dur, 228, -1, 150)); a = q.t(84, 'E') - .3; return m_, J(AN24(m_, a, 99., 1., 1.5), dia('DEZEMBRO', 25, '2026', 340, 360, q.t(84, 'Natal') - .3, esc=1.05), ET('E O MENINO VEIO DE NOVO', 1150, 840, a + .3, 99, AM, AZE, 60))
@P(t0(86) - .25)
def i_dif(q): m_ = Mapa(PAC, (0, 228, -1, 150), (q.dur, 213, 0, 188)); return m_, J(AN24(m_), ET('SABE O NOME', 260, 160, q.t(85, 'nome') - .3, 99, '#ffffff', AZE, 46), ET('SABE ONDE MORA', 790, 160, q.t(85, 'mora') - .4, 99, '#ffffff', AZE, 46), ET('MEDE TODO SANTO DIA', 1440, 160, q.t(85, 'mede') - .1, 99, AM, AZE, 46), Boias(m_, q.t(85, 'mede') - .2, 1.2))
@P(P0('n09'))
def i_mil(q):
    b = q.t(86, 'E') - .25
    return Passa((0, FK('m_seca_a', q, (.5, .5, 1.2), (.5, .46, 1.3))), (b, AN('m_fort_a', q, (.5, .42, 1.45), (.5, .43, 1.18), .5)), fus=.5), J(Ate(b, J(ET('PREVISÃO NÃO SEGURA CHUVA', 960, 170, q.t(86, 'Previsao') + .2, 99, '#ffffff', AZE, 60), ET('MAS DÁ TEMPO DE SE PREPARAR', 960, 830, q.t(86, 'Mas') - .1, 99, VER, '#ffffff', 60, '#ffffff'))),
        De(b, J(T_('O DIA DOS', 960, 380, q.t(86, 'Dia') - b - .12, 120), T_('MIL MORTOS', 960, 570, q.t(86, 'Mil') - b - .08, 210, '#e5403c'))))
TOON('n09')
@P(p(88, 'E') - .2)
def i_coment(q): return BO('m_mar', q, .5, 6., c=(.5, .6)), J(ET('ME CONTA NOS COMENTÁRIOS', 960, 250, .2, 99, '#ffffff', AZE, 64), T_('VOCÊ JÁ CONHECIA', 960, 470, q.t(88, 'voce') - .1, 120, '#ffd02e'), T_('O DIA DOS MIL MORTOS?', 960, 640, q.t(88, 'Dia') - .2, 120, '#ffd02e'))
@P(TOTAL)
def i_fim(q): return Fim(Borra(FotoK('m_mar', (0, .5, .6, 1.05), (q.dur, .5, .6, 1.25)), 7., .42)), J(ET('INSCREVA-SE', 560, 690, .25, 99, VEM, '#ffffff', 84, '#ffffff'), ET('HISTÓRIA NOVA DE 5 EM 5 DIAS', 560, 830, q.t(88, 'cinco') - .1, 99, AM, AZE, 50), Preto(q.dur - .7, q.dur - .05))
