"""Filme do MERS de 2026: o paradoxo (mata muito, contagia pouco), os tres casos de Urumqi,
a fechadura DPP4 desenhada por nos, o primo cearense e o elenco 3D."""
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
def FR(arq, q, a, b, es=.30): return tom(FK(arq, q, a, b), (.86, .95, 1.14), .22, es)   # tom frio, de laboratorio
def Carimbo_(t, x, y, t0_, tam=150, giro=-8, co='#e0252f'): return G.Carimbo(t, x, y, t0_, 99., tam, giro, co)
def T_(t, x, y, t0_, tam=150, co='#ffffff', t1_=99., giro=0.): return Pop(_tit(t, tam, co), x, y, t0_, t1_, giro)
class Ate:
    """sobreposicao que some em t1"""
    def __init__(s, t1, o): s.t, s.o = t1, o
    def __call__(s, im, t): return s.o(im, t) if t < s.t else im
class De:
    """sobreposicao que so vale a partir de t0 (com o relogio zerado ali)"""
    def __init__(s, t0_, o): s.t, s.o = t0_, o
    def __call__(s, im, t): return s.o(im, t - s.t) if t >= s.t else im
U = lambda a, b: (lambda t: min(1., max(0., (t - a) / (b - a))))   # rampa 0..1 para os graficos
MUNDO = lambda q, k0, k1: Mapa(MUN, (0, *k0), (q.dur, *k1), escuro=.10)

# ================================================================ 1. ABRE: o paradoxo
@P(t0(1) - .22)
def a_quatro(q):
    a = q.t(0, 'quase') - .25
    return Solido(*ESC), J(Anim(contatos(.15, a + .8, n=100, doentes=37, cols=20, x0=390, y0=300, dx=64, dy=86, rotulo='DE CADA 100 CASOS NOTIFICADOS', mostra='37')),
                           ET('QUASE 4 EM CADA 10 MORREM', 960, 845, a + .7, 99, VEM, '#ffffff', 72, '#ffffff'))
@P(t0(2) - .22)
def a_desde(q): return Fundo(), J(Anim(linha(.12, ((.15, '2012', 'o primeiro caso'), (max(.5, q.t(1, 'Catorze') - .3), '2026', 'catorze anos depois')))), ET('ELE CIRCULA DESDE 2012', 960, 150, .2, 99, '#ffffff', AZE, 66))
@P(t0(3) - .22)
def a_nunca(q): return Fundo(), J(Anim(linha(.0, ((0., '2012', 'o primeiro caso'), (0., '2026', 'catorze anos depois')))), T_('NUNCA VIROU PANDEMIA', 960, 170, .12, 104, '#ffd02e'), Carimbo_('NENHUMA VEZ', 960, 840, q.t(2, 'Nenhuma') - .1, 120, -5))
@P(t0(4) - .22)
def a_mesma(q):
    a = q.t(3, 'mesma') - .2
    return Fundo(), J(Anim(fechaduras(.12, cy=500)), ET('AS DUAS COISAS TÊM A MESMA EXPLICAÇÃO', 960, 130, a, 99, AM, AZE, 60), ET('UMA SÓ', 960, 845, q.t(3, 'Uma') - .05, 99, '#ffffff', AZE, 70))
@P(ABRE[0])
def a_tres(q): return BO('m_urumqi', q, .55, 7., c=(.5, .5)), J(ET('TRÊS PESSOAS', 960, 390, q.t(4, 'tres') - .15, 99, '#ffffff', AZE, 92), ET('NUMA CIDADE DA CHINA', 960, 530, q.t(4, 'cidade') - .1, 99, AM, AZE, 76))
PULA(ABRE[1])

# ================================================================ 2. TRES: o que aconteceu em Urumqi
@P(t0(6) - .25)
def b_morte(q): return FK('m_urumqi', q, (.5, .5, 1.05), (.52, .48, 1.22), .72), J(dia('DEZEMBRO', 2, '2026', 380, 440, .18, esc=1.25), ET('URUMQI, NOROESTE DA CHINA', 1330, 790, q.t(5, 'Urumqi') - .1, 99, '#ffffff', AZE, 54))
@P(t0(7) - .25)
def b_virus(q): return FR('m_virus', q, (.5, .5, 1.1), (.5, .5, 1.3)), J(ET('NÃO O DA COVID', 620, 180, q.t(6, 'Covid') - .25, 99, '#ffffff', AZE, 64), ET('O OUTRO', 1420, 180, q.t(6, 'outro') - .12, 99, VEM, '#ffffff', 84, '#ffffff'))
@P(t0(8) - .25)
def b_oms(q): a = q.t(7, 'tres') - .3; return FK('m_oms', q, (.5, .45, 1.05), (.5, .45, 1.2), .78), J(dia('DEZEMBRO', 18, '2026', 400, 300, .15, esc=1.0), ET('A CHINA AVISA A OMS', 960, 620, q.t(7, 'avisa') - .1, 99, '#ffffff', AZE, 70), T_('ERAM TRÊS', 960, 790, a, 140, '#ffd02e'))
@P(t0(10) - .25)
def b_esq(q):
    a, b_, c_ = q.t(8, 'viajado') - .35, q.t(8, 'camelo') - .35, q.t(9, 'conheciam') - .5
    return BO('m_urumqi', q, .62, 9., c=(.5, .5)), J(ET('A PARTE ESQUISITA', 960, 130, .15, 99, AM, AZE, 60),
                           Carimbo_('NINGUÉM VIAJOU', 580, 300, a, 78, -6), Carimbo_('NENHUM CHEGOU PERTO DE UM CAMELO', 960, 520, b_, 58, 3),
                           Carimbo_('NÃO SE CONHECIAM', 760, 730, c_, 78, -3))
@P(t0(11) - .25)
def b_semcam(q): return AN('m_camelo', q, (.5, .5, 1.05), (.48, .5, 1.22), .5), J(ET('O MESMO VÍRUS DE CAMELO', 960, 160, .15, 99, '#ffffff', AZE, 70), Carimbo_('NENHUM CAMELO', 960, 620, q.t(10, 'nenhum') - .1, 140, -7))

# ================================================================ 3. APOSTA
@P(P0('m00'))
def c_nome(q): return FR('m_virus', q, (.42, .5, 1.25), (.5, .5, 1.1)), J(T_('MERS', 960, 420, q.t(11, 'MERS') - .15, 300, '#ffd02e'), ET('ALERTA NO MUNDO INTEIRO', 960, 700, q.t(11, 'alerta') - .1, 99, VEM, '#ffffff', 66, '#ffffff'))
TOON('m00')
@P(t0(15) - .25)
def c_inter(q): return Fundo(), J(Anim(fechaduras(.1, cy=480)), ET('A MESMA COISA EXPLICA AS DUAS PONTAS', 960, 130, .2, 99, '#ffffff', AZE, 58), ET('MATA MUITO', 540, 840, q.t(13, 'matar') - .2, 99, VEM, '#ffffff', 66, '#ffffff'), ET('CONTAGIA POUCO', 1380, 840, q.t(13, 'contagiar') - .2, 99, VER, '#ffffff', 66, '#ffffff'))
@P(P0('m01'))
def c_telhado(q): return BO('m_morcego', q, .45, 8., c=(.5, .5)), J(ET('UM PARENTE MORANDO NO BRASIL', 960, 220, q.t(15, 'parente') - .2, 99, AM, AZE, 70), ET('NO TELHADO DA SUA CASA', 960, 700, q.t(15, 'telhado') - .2, 99, '#ffffff', AZE, 64))
TOON('m01')
@P(t0(18) - .25)
def c_promessa(q): return Solido(*ESC), J(ET('O QUE A OMS CONFIRMOU', 960, 330, .15, 99, '#ffffff', AZE, 64), ET('O QUE ELA AINDA NÃO SABE', 960, 480, q.t(17, 'sabe') - .3, 99, '#ffffff', AZE, 64), ET('E A DATA DE CADA NÚMERO', 960, 630, q.t(17, 'data') - .2, 99, AM, AZE, 64))

# ================================================================ 4. CIDADE: os tres casos e os 367
@P(t0(19) - .25)
def d_mapa(q):
    m_ = MUNDO(q, (92, 41, 150), (89, 43, 72)); a = q.t(18, 'Xinjiang') - .3
    return m_, J(Pino(m_, MUN.px(87.6, 43.8), 'URUMQI', 180, -130, .4, co='#ff5a4d', tam=58), ET('XINJIANG, NOROESTE DA CHINA', 960, 150, a, 99, '#ffffff', AZE, 60))
@P(t0(20) - .25)
def d_nov(q): return FR('m_uti', q, (.5, .5, 1.05), (.5, .5, 1.2), .25), ET('INTERNADOS EM NOVEMBRO', 960, 170, .15, 99, '#ffffff', AZE, 72)
@P(t0(23) - .25)
def d_tres(q):
    a, b_, c_ = .15, q.t(21, 'mulher') - .3, q.t(22, 'mulher') - .3
    def cartao(x, idade, quem, txt, t_, co):
        return J(ET(quem, x, 330, t_, 99, '#c3d0ec', AZE, 40), T_(idade, x, 470, t_ + .05, 150, co), ET(txt, x, 650, t_ + .18, 99, '#ffffff', AZE, 40))
    return Solido(*ESC), J(ET('OS TRÊS CASOS', 960, 150, .12, 99, AM, AZE, 58),
                           cartao(400, '54', 'HOMEM', 'SE RECUPEROU', a, VER),
                           cartao(960, '83', 'MULHER', 'SEGUIU INTERNADA', b_, AM),
                           cartao(1520, '79', 'MULHER', 'MORREU EM 2/12', c_, VEM))
@P(t0(24) - .25)
def d_perfil(q): return FR('m_uti', q, (.5, .5, 1.05), (.5, .5, 1.22), .3), J(ET('TODOS COM MAIS DE 50 ANOS', 960, 180, q.t(23, '50') - .4, 99, '#ffffff', AZE, 64), ET('TODOS COM DOENÇA CRÔNICA', 960, 300, q.t(23, 'cronica') - .25, 99, '#ffffff', AZE, 64), ET('NENHUM TRABALHAVA EM SAÚDE', 960, 840, q.t(23, 'saude') - .25, 99, AM, AZE, 58))
@P(t0(25) - .25)
def d_andares(q): return FR('m_uti', q, (.42, .5, 1.2), (.56, .5, 1.3), .3), J(ET('O MESMO HOSPITAL', 960, 160, .15, 99, '#ffffff', AZE, 70), ET('ANDARES DIFERENTES', 540, 840, q.t(24, 'andares') - .25, 99, AM, AZE, 58), ET('EQUIPES DIFERENTES', 1380, 840, q.t(24, 'equipes') - .25, 99, AM, AZE, 58))
@P(t0(27) - .25)
def d_367(q):
    a = q.t(25, 'rastreou') - .3
    return Fundo(), J(Anim(contatos(a, a + 2.6, y0=250, dy=40, rotulo='RASTREADAS EM VOLTA DOS TRÊS')), ET('O TRABALHO DE FORMIGA  ·  124 DE CONTATO PRÓXIMO  ·  81 DA SAÚDE', 960, 845, .15, 99, '#ffffff', AZE, 40))
@P(P0('m02'))
def d_281(q):
    a = q.t(27, '281') - .35
    return Fundo(), J(Anim(contatos(.1, .5, rotulo='RASTREADAS EM VOLTA DOS TRÊS')), Conta(conta_ate(0, 281, a, a + 1.0), 960, 560, a, 99., 240, '#ffd02e', sub='JÁ FECHARAM OS 14 DIAS ATÉ 16/12'),
                      ET('NENHUM CASO NOVO', 960, 845, q.t(28, 'Nenhum') - .15, 99, VER, '#ffffff', 76, '#ffffff'))
TOON('m02')

# ================================================================ 5. DONO: 2012, Zaki e o camelo
@P(t0(32) - .25)
def e_volta(q): return Solido(*ESC), J(Anim(linha(.1, ((.15, '2012', 'Jidá, Arábia Saudita'), (99., '2026', '')), y=540)), ET('CATORZE ANOS ATRÁS', 960, 170, .15, 99, '#ffffff', AZE, 70))
@P(t0(33) - .25)
def e_jida(q): return AN('m_jida', q, (.5, .5, 1.05), (.5, .48, 1.2), .45), J(dia('JUNHO', 24, '2012', 370, 330, .15, esc=1.0), ET('JIDÁ, ARÁBIA SAUDITA', 1330, 300, q.t(32, 'Jidá') - .15, 99, '#ffffff', AZE, 58), ET('UM HOMEM DE 60 ANOS', 1330, 840, q.t(32, 'homem') - .2, 99, VEM, '#ffffff', 60, '#ffffff'))
@P(t0(34) - .25)
def e_zaki(q): return FR('m_lab', q, (.5, .5, 1.08), (.5, .5, 1.24), .3), J(ET('ALI MOHAMED ZAKI', 960, 170, q.t(33, 'Zaki') - .25, 99, AM, AZE, 72), ET('VIROLOGISTA EGÍPCIO', 960, 290, q.t(33, 'egipcio') - .15, 99, '#ffffff', AZE, 52), ET('ISOLA UM CORONAVÍRUS QUE NINGUÉM TINHA VISTO', 960, 850, q.t(33, 'isola') - .2, 99, '#ffffff', AZE, 54))
@P(t0(36) - .25)
def e_mail(q):
    a = q.t(34, 'setembro') - .3
    return Solido(*ESC), J(Anim(cartao_msg('ProMED', 'Em setembro de 2012, um e-mail para uma lista de médicos do mundo inteiro.', a, 960, 480)) if hasattr(_m_, 'cartao_msg') else ET('ProMED', 960, 420, a, 99, AM, AZE, 110),
                           ET('UMA LISTA DE E-MAILS DE MÉDICOS', 960, 190, a + .25, 99, '#ffffff', AZE, 56), T_('UM E-MAIL', 960, 700, q.t(35, 'Um') - .1, 150, '#ffd02e'), ET('FOI ASSIM QUE O MUNDO SOUBE', 960, 845, q.t(35, 'assim') - .15, 99, VER, '#ffffff', 58, '#ffffff'))
@P(P0('m03'))
def e_jord(q): return BO('m_jida', q, .5, 8., c=(.5, .5)), ET('OS PRIMEIROS CASOS FORAM MESES ANTES, NA JORDÂNIA', 960, 500, q.t(36, 'Jordania') - .6, 99, AM, AZE, 58)
TOON('m03')
@P(t0(39) - .25)
def e_drom(q): return FK('m_camelo', q, (.5, .5, 1.08), (.48, .5, 1.25)), J(T_('O DROMEDÁRIO', 960, 170, q.t(38, 'dromedario') - .15, 130, '#ffd02e'), ET('O CAMELO DE UMA CORCOVA SÓ', 960, 850, q.t(38, 'corcova') - .3, 99, '#ffffff', AZE, 60))
@P(t0(40) - .25)
def e_90(q):
    a = q.t(39, '90') - .35
    return FK('m_camelo2', q, (.5, .5, 1.05), (.5, .5, 1.2), .78), J(Conta(conta_ate(0, 90, a, a + .9), 960, 420, a, 99., 260, '#ffd02e', sub='CAMELOS ADULTOS DO ORIENTE MÉDIO', subtam=.20, fmt=lambda n: f'+{int(round(n))}%'), ET('JÁ TIVERAM ESSE VÍRUS', 960, 850, q.t(39, 'tiveram') - .2, 99, '#ffffff', AZE, 60))
@P(P0('m04'))
def e_resf(q): return FK('m_camelo2', q, (.42, .45, 1.25), (.5, .5, 1.1), .9), J(ET('NO CAMELO É UM RESFRIADO', 960, 180, .15, 99, VER, '#ffffff', 72, '#ffffff'), ET('ESCORRE O NARIZ DO BICHO E PASSA', 960, 850, q.t(40, 'Escorre') - .15, 99, '#ffffff', AZE, 58))
TOON('m04')
@P(t0(43) - .25)
def e_2649(q):
    a = q.t(42, 'contou') - .35
    return Solido(*ESC), J(ET('NA GENTE É OUTRA HISTÓRIA', 960, 160, .15, 99, '#ffffff', AZE, 62), Conta(conta_ate(0, 2649, a, a + 1.3), 960, 480, a, 99., 300, '#ffffff', sub='CASOS CONFIRMADOS, ATÉ 20/12/2026', subtam=.22))
@P(t0(44) - .25)
def e_967(q):
    a = .12; b_ = q.t(43, 'perto') - .3
    return Solido(*ESC), J(Conta(conta_ate(0, 967, a, a + .9), 600, 460, a, 99., 230, VEM, sub='MORTES'), T_('37%', 1420, 430, b_, 300, '#e5403c'), ET('DOS CASOS NOTIFICADOS', 1420, 640, b_ + .2, 99, '#ffffff', AZE, 52))
@P(t0(45) - .25)
def e_letal(q): return FR('m_virus', q, (.5, .5, 1.2), (.46, .5, 1.05), .22), J(ET('ENTRE OS CORONAVÍRUS QUE JÁ CHEGARAM NA GENTE,', 960, 440, .2, 99, AM, AZE, 54), ET('É O MAIS LETAL QUE A GENTE CONHECE', 960, 540, .35, 99, AM, AZE, 54))
@P(t0(46) - .25)
def e_super(q): return Solido(*ESC), J(T_('37%', 960, 330, .12, 240, '#e5403c'), ET('A OMS AVISA: PROVAVELMENTE SUPERESTIMADO', 960, 620, q.t(45, 'avisa') - .2, 99, '#ffffff', AZE, 58), ET('CASO LEVE ESCAPA DA CONTA', 960, 740, q.t(45, 'escapa') - .25, 99, '#ffffff', AZE, 52))
@P(t0(47) - .25)
def e_onde(q):
    a, b_ = q.t(46, 'camelo') - .3, q.t(46, 'hospital') - .3
    return Solido(*ESC), J(ET('ONDE ESSES CASOS ACONTECEM', 960, 150, .15, 99, '#ffffff', AZE, 60),
                           Fila([('m_camelo', (.5, .5, 1.1), '', a), ('m_uti', (.5, .5, 1.1), '', b_)], w=700, h=440, y=520, vao=90),
                           ET('EM VOLTA DE CAMELO', 580, 820, a + .25, 99, AM, AZE, 54), ET('DENTRO DE HOSPITAL', 1340, 820, b_ + .25, 99, VEM, '#ffffff', 54, '#ffffff'))
@P(P0('m05'))
def e_vac(q): return FR('m_lab', q, (.42, .5, 1.22), (.5, .5, 1.08), .3), J(Carimbo_('SEM REMÉDIO QUE ATAQUE O VÍRUS', 960, 420, q.t(47, 'remedio') - .2, 98, -6), ET('TEM VACINA EM TESTE. NENHUMA APROVADA.', 960, 780, q.t(48, 'teste') - .3, 99, '#ffffff', AZE, 58))
@P(P1('m05'))
def g_nara0(q):
    return Solido(*ESC), J(T_('MAS TEM UM NÚMERO', 960, 330, .12, 96, '#ffffff'), T_('QUE NÃO FECHA', 960, 480, .45, 120, '#ffd02e'))

# ================================================================ 6. COREIA: a virada
@P(t0(51) - .25)
def f_perg(q): return Solido(*ESC), J(ET('A DRA. NARA TEM RAZÃO', 960, 240, .15, 99, '#ffffff', AZE, 56), T_('POR QUE ELE NÃO TOMOU O MUNDO?', 960, 500, q.t(50, 'por') - .2, 74, '#ffd02e'))
@P(t0(52) - .25)
def f_tentou(q): return BO('m_coreia', q, .5, 8., c=(.5, .5)), J(ET('ELE JÁ TENTOU', 960, 400, .15, 99, '#ffffff', AZE, 86), ET('E QUASE CONSEGUIU', 960, 540, q.t(51, 'quase') - .15, 99, VEM, '#ffffff', 80, '#ffffff'))
@P(t0(53) - .25)
def f_volta(q): return FK('m_coreia', q, (.5, .5, 1.05), (.5, .5, 1.2), .8), J(dia('MAIO', 4, '2015', 380, 330, .15, esc=1.0), ET('UM HOMEM VOLTA PRA COREIA DO SUL', 1300, 820, q.t(52, 'homem') - .2, 99, '#ffffff', AZE, 54))
@P(t0(54) - .25)
def f_hosp(q):
    a = q.t(53, 'troca') - .35
    return FR('m_uti', q, (.5, .5, 1.05), (.5, .5, 1.25), .3), J(ET('HOSPITAL', 420, 500, a, 99, '#ffffff', AZE, 64), ET('HOSPITAL', 960, 500, a + .45, 99, '#ffffff', AZE, 64), ET('HOSPITAL', 1500, 500, a + .9, 99, VEM, '#ffffff', 64, '#ffffff'), ET('NINGUÉM DESCONFIOU', 960, 170, .15, 99, AM, AZE, 62))
@P(t0(55) - .25)
def f_diag(q): return FR('m_lab', q, (.5, .5, 1.1), (.5, .5, 1.26), .3), J(dia('MAIO', 20, '2015', 390, 450, .15, esc=1.15), ET('ALGUÉM PENSOU EM MERS', 1320, 500, q.t(54, 'pensou') - .2, 99, AM, AZE, 64))
@P(t0(57) - .25)
def f_num(q):
    a, b_, c_ = .15, q.t(55, 'mortes') - .3, q.t(56, 'quase') - .3
    return Solido(*ESC), J(Conta(conta_ate(0, 186, a, a + .8), 420, 440, a, 99., 220, '#ffffff', sub='CASOS'),
                           Conta(conta_ate(0, 38, b_, b_ + .7), 960, 440, b_, 99., 220, VEM, sub='MORTES'),
                           T_('~17 MIL', 1500, 420, c_, 150, '#ffd02e'), ET('EM QUARENTENA', 1500, 560, c_ + .15, 99, '#ffffff', AZE, 48),
                           ET('COREIA DO SUL, 2015', 960, 150, .12, 99, '#ffffff', AZE, 58))
@P(t0(58) - .25)
def f_um(q): return BO('m_coreia2', q, .5, 7., c=(.5, .5)), J(T_('TUDO A PARTIR DE UM VIAJANTE', 960, 440, .15, 90, '#ffffff'), T_('UM', 960, 620, q.t(57, 'Um', 2) - .1, 200, '#ffd02e'))
@P(P0('m06'))
def f_1chi(q):
    a = q.t(58, 'foram') - .3; b_ = q.t(59, 'unico') - .3
    return Solido(*ESC), J(Conta(conta_ate(0, 185, .05, .85), 620, 420, .05, 99., 210, '#ffffff', sub='NA COREIA'), T_('1', 1340, 400, a, 240, '#ffd02e'), ET('NA CHINA', 1340, 600, a + .15, 99, '#ffffff', AZE, 56),
                           ET('ERA O ÚNICO CASO QUE A CHINA TINHA', 960, 845, b_, 99, AM, AZE, 58))
TOON('m06')
@P(t0(62) - .25)
def f_onde(q): return FR('m_uti', q, (.45, .5, 1.25), (.55, .5, 1.1), .3), ET('REPARA ONDE: HOSPITAL', 960, 500, .15, 99, VEM, '#ffffff', 80, '#ffffff')
@P(t0(63) - .25)
def f_vira(q): return Solido(*ESC), T_('E É AQUI QUE ESSA HISTÓRIA VIRA', 960, 500, .15, 92, '#ffd02e')

# ================================================================ 7. PORTA: a fechadura e o andar do predio
@P(t0(64) - .25)
def g_fech(q): return Fundo(), J(Anim(fechaduras(.12, cy=500)), ET('TODO VÍRUS PRECISA DE UMA FECHADURA', 960, 140, .2, 99, '#ffffff', AZE, 60), ET('UMA PROTEÍNA NA SUPERFÍCIE DA CÉLULA', 960, 845, q.t(63, 'proteina') - .25, 99, '#c3d0ec', AZE, 48))
@P(t0(66) - .25)
def g_nomes(q):
    b_ = q.t(65, 'Chama') - .25
    return Fundo(), J(Anim(fechaduras(.0, cy=500)), Carimbo_('É ESSA QUE INTERESSA', 1340, 190, b_, 60, 5, '#ffd02e'))
@P(P0('m07'))
def g_errado(q): return Fundo(), J(Anim(predio('gente', U(.25, 1.9), .1)), ET('NO LUGAR ERRADO, PRO VÍRUS', 960, 845, q.t(66, 'errado') - .25, 99, VEM, '#ffffff', 50, '#ffffff'))
@P(P1('m07'))
def g_nara1(q):
    a = q.t(67, 'embaixo') - .3
    return Fundo(), J(Anim(predio('gente', U(.05, 1.05), .0, titulo=' ')), ET('QUASE NÃO APARECE NO NARIZ E NA GARGANTA', 960, 96, .15, 99, '#ffffff', AZE, 46), ET('MORA LÁ EMBAIXO, NO FIM DO PULMÃO', 960, 845, a, 99, AM, AZE, 52))
@P(t0(69) - .25)
def g_predio(q): return Fundo(), Anim(predio('gente', U(.1, 1.6), .0))
@P(t0(70) - .25)
def g_cima(q): return Fundo(), J(Anim(predio('gente', U(0., .35), .0)), ET('A PARTE DE CIMA É A QUE ESPIRRA, TOSSE E FALA', 960, 845, .2, 99, AM, AZE, 48))
@P(t0(71) - .25)
def g_dific(q): return Fundo(), J(Anim(predio('gente', U(0., .35), .0)), Carimbo_('SEM FECHADURA', 960, 300, q.t(70, 'dificuldade') - .3, 96, -6))
@P(t0(72) - .25)
def g_muito(q):
    a = q.t(71, 'muito') - .25
    return Fundo(), J(Anim(predio('gente', U(.1, 1.5), .0)), ET('MUITO VÍRUS  ·  MUITO PERTO  ·  MUITO TEMPO', 960, 852, a, 99, '#ffffff', AZE, 44))
@P(P0('m08'))
def g_quarto(q): return FR('m_uti', q, (.5, .5, 1.05), (.5, .5, 1.22), .32), ET('TIPO UM QUARTO DE HOSPITAL', 960, 500, .15, 99, '#ffffff', AZE, 72)
@P(P1('m08'))
def g_nara3(q):
    a = q.t(73, 'pneumonia') - .3
    return Fundo(), J(Anim(predio('gente', U(0., .25), .0, titulo=' ')), ET('QUANDO ELE CHEGA LÁ NO FUNDO', 960, 96, .12, 99, '#ffffff', AZE, 50), ET('NÃO É RESFRIADO. É PNEUMONIA.', 960, 845, a, 99, VEM, '#ffffff', 56, '#ffffff'))
@P(t0(75) - .25)
def g_dono(q): return Fundo(), J(Anim(predio('gente', U(.1, 1.3), .0)), ET('OS PESQUISADORES QUE MAPEARAM ESSA FECHADURA ACHAM O SEGUINTE', 960, 845, .2, 99, AM, AZE, 40))
@P(t0(76) - .25)
def g_duas(q):
    a, b_ = q.t(75, 'Mata') - .2, q.t(75, 'Contagia') - .2
    return Fundo(), J(Anim(predio('gente', U(0., .3), .0, titulo=' ')), ET('MATA MUITO PORQUE VAI FUNDO', 960, 96, a, 99, VEM, '#ffffff', 52, '#ffffff'), ET('CONTAGIA POUCO PORQUE VAI FUNDO', 960, 852, b_, 99, VER, '#ffffff', 56, '#ffffff'))
@P(P0('m09'))
def g_camelo(q): return Fundo(), J(Anim(predio('camelo', U(.2, 1.1), .1)), ET('NO CAMELO, A FECHADURA FICA EM CIMA', 960, 845, q.t(77, 'cima') - .3, 99, AM, AZE, 50))
TOON('m09')
@P(t0(81) - .25)
def g_andar(q):
    return Fundo(), J(Anim(predio('gente', U(0., .25), .0, cx=520, largura=560)), Anim(predio('camelo', U(0., .25), .15, cx=1400, largura=560)),
                      ET('É O ANDAR DO PRÉDIO', 960, 838, q.t(80, 'andar') - .3, 99, '#ffd02e', AZE, 58))

# ================================================================ 8. AQUI: o Brasil
@P(t0(82) - .25)
def h_brasil(q): return BO('m_ceara', q, .5, 8., c=(.5, .5)), T_('E O BRASIL NISSO TUDO?', 960, 480, q.t(81, 'Brasil') - .25, 104, '#ffd02e')
@P(t0(84) - .25)
def h_27(q):
    m_ = MUNDO(q, (48, 26, 178), (62, 30, 140)); a = q.t(83, 'notificou') - .35
    return m_, J(Pino(m_, MUN.px(45.0, 24.0), 'ARÁBIA SAUDITA', 0, -130, .3, co=VEM, tam=46),
                 ET('27 PAÍSES JÁ NOTIFICARAM CASOS', 960, 130, .18, 99, '#ffffff', AZE, 58),
                 Conta(conta_ate(0, 84, a, a + .8), 400, 690, a, 99., 160, '#e5403c', sub='SÓ DA ARÁBIA SAUDITA', fmt=lambda n: f'{int(round(n))}%'))
@P(P0('m10'))
def h_zero(q):
    m_ = Mapa(BRA, (0, -53, -14, 86), (q.dur, -53, -14, 80), escuro=.08); a = q.t(84, 'nenhum') - .3
    return m_, J(Ponto(m_, -47.9, -15.8, 'BRASIL', 150, -120, .3, co=VER, tam=56), T_('0', 960, 480, a, 320, '#22b45e'), ET('CASO CONFIRMADO AQUI, ATÉ HOJE', 960, 760, a + .2, 99, '#ffffff', AZE, 58))
TOON('m10')
@P(t0(87) - .25)
def h_mora(q): return BO('m_morcego', q, .45, 9., c=(.5, .5)), ET('MAS TEM UMA COISA QUE MORA AQUI', 960, 500, .15, 99, AM, AZE, 72)
@P(t0(88) - .25)
def h_estudo(q): return FR('m_lab', q, (.5, .5, 1.05), (.5, .5, 1.2), .3), J(dia('JANEIRO', 18, '2025', 380, 330, .15, esc=1.0), ET('SÃO PAULO  ·  CEARÁ  ·  HONG KONG', 1300, 500, q.t(87, 'Pesquisadores') - .15, 99, '#ffffff', AZE, 54))
@P(t0(89) - .25)
def h_423(q):
    a = q.t(88, 'amostras') - .35
    return FR('m_ceara', q, (.5, .5, 1.1), (.5, .5, 1.25), .3), J(Conta(conta_ate(0, 423, a, a + 1.0), 960, 440, a, 99., 260, '#ffd02e', sub='AMOSTRAS DE MORCEGO NO CEARÁ'), ET('2022 E 2023  ·  16 ESPÉCIES', 960, 845, q.t(88, 'Dezesseis') - .3, 99, '#ffffff', AZE, 54))
@P(t0(90) - .25)
def h_7(q): return FK('m_morcego2', q, (.5, .5, 1.05), (.5, .5, 1.22), .82), J(T_('7', 620, 420, .15, 260, '#ffd02e'), ET('CORONAVÍRUS DISTINTOS', 620, 620, .3, 99, '#ffffff', AZE, 50), T_('5', 1340, 420, q.t(89, 'cinco') - .2, 260, '#ffd02e'), ET('MORCEGOS', 1340, 620, q.t(89, 'cinco') - .05, 99, '#ffffff', AZE, 50))
@P(P0('m11'))
def h_genoma(q): return FK('m_morcego2', q, (.46, .5, 1.22), (.5, .5, 1.08), .82), J(ET('DA MESMA TURMA DO MERS', 960, 160, .15, 99, AM, AZE, 66), J(ET('O PRIMEIRO GENOMA DE UM PARENTE DO MERS', 960, 755, q.t(90, 'primeiro') - .25, 99, '#ffffff', AZE, 46), ET('MONTADO NA AMÉRICA DO SUL', 960, 825, q.t(90, 'primeiro') - .05, 99, '#ffffff', AZE, 46)))
TOON('m11')
@P(t0(93) - .25)
def h_nome(q): return FK('m_morcego3', q, (.5, .5, 1.05), (.5, .5, 1.2)), J(T_('MOLOSSUS MOLOSSUS', 960, 170, .15, 110, '#ffd02e'), ET('MORA EM FORRO DE TELHADO NO NORDESTE', 960, 845, q.t(92, 'forro') - .3, 99, '#ffffff', AZE, 56))
@P(P0('m12'))
def h_come(q): return FK('m_morcego3', q, (.44, .5, 1.2), (.52, .5, 1.06)), J(Carimbo_('NÃO É VAMPIRO', 960, 330, .15, 110, -6, '#22b45e'), ET('COME INSETO. MOSQUITO, INCLUSIVE.', 960, 620, q.t(93, 'inseto') - .25, 99, VER, '#ffffff', 62, '#ffffff'))
TOON('m12')
@P(t0(96) - .25)
def h_nao(q): return BO('m_morcego', q, .45, 8., c=(.5, .5)), ET('NÃO SAIA CAÇANDO MORCEGO', 960, 500, q.t(95, 'cacar') - .25, 99, VEM, '#ffffff', 76, '#ffffff')
@P(t0(97) - .25)
def h_zoo(q): return FK('m_morcego', q, (.5, .5, 1.05), (.5, .5, 1.18), .85), J(ET('O MANUAL DOS CENTROS DE ZOONOSES', 960, 160, .15, 99, '#ffffff', AZE, 58), ET('FECHAR A ENTRADA DEPOIS QUE ELES SAEM PRA CAÇAR', 960, 772, q.t(96, 'fechar') - .25, 99, AM, AZE, 52), ET('COM GENTE TREINADA', 960, 852, q.t(96, 'treinada') - .25, 99, '#ffffff', AZE, 48))
@P(t0(98) - .25)
def h_calma(q): return Solido(*ESC), ET('NÃO QUER DIZER QUE ESSE PRIMO INFECTA GENTE', 960, 480, .18, 99, '#ffffff', AZE, 66)
@P(t0(99) - .25)
def h_72(q):
    a = q.t(98, 'bate') - .3
    return Solido(*ESC), J(ET('PRIMO É FORÇA DE EXPRESSÃO', 960, 200, .15, 99, AM, AZE, 60), T_('72%', 960, 500, a, 280, '#ffd02e'), ET('DE SEMELHANÇA COM O GENOMA DO MERS', 960, 740, a + .2, 99, '#ffffff', AZE, 54))
@P(t0(100) - .25)
def h_spike(q): return FR('m_virus', q, (.5, .5, 1.1), (.5, .5, 1.28), .25), ET('UM PEDAÇO DA PROTEÍNA DE ENCAIXE', 960, 180, .15, 99, '#ffffff', AZE, 62)
@P(P0('m13'))
def h_hk(q): return FR('m_lab', q, (.5, .5, 1.08), (.5, .5, 1.22), .3), J(ET('LABORATÓRIO DE ALTA SEGURANÇA, EM HONG KONG', 960, 170, .15, 99, '#ffffff', AZE, 54), T_('ELE ENTRA NUMA CÉLULA HUMANA?', 960, 560, q.t(100, 'Esse') - .2, 78, '#ffd02e'))
@P(P1('m13'))
def g_nara2(q):
    a = q.t(101, 'boa') - .3
    return FK('m_morcego2', q, (.5, .5, 1.06), (.5, .5, 1.2), .82), J(ET('ISSO É VIGILÂNCIA FUNCIONANDO', 960, 170, .15, 99, '#ffffff', AZE, 62), ET('NOTÍCIA BOA, NÃO RUIM', 960, 820, a, 99, VER, '#ffffff', 58, '#ffffff'))

# ================================================================ 9. FONTE: de onde vieram
@P(t0(103) - .25)
def i_pergunta(q): return BO('m_urumqi', q, .5, 8., c=(.5, .5)), T_('DE ONDE SAÍRAM OS TRÊS CASOS?', 960, 500, q.t(102, 'onde') - .2, 92, '#ffd02e')
@P(t0(104) - .25)
def i_pista(q): return Solido(*ESC), J(ET('EXISTE UMA PISTA', 960, 440, .15, 99, '#ffffff', AZE, 86), ET('UMA SÓ', 960, 600, q.t(103, 'Uma') - .1, 99, AM, AZE, 76))
@P(t0(105) - .25)
def i_gen(q): return Fundo(), Anim(genoma(.12, q.t(104, 'identico') - .2))
@P(t0(106) - .25)
def i_3000(q):
    m_ = MUNDO(q, (69, 43, 90), (68, 43, 74)); a = q.t(105, 'tres') - .35
    return m_, J(Pino(m_, MUN.px(87.6, 43.8), 'URUMQI', 150, -120, .25, co=VEM, tam=46), Pino(m_, MUN.px(51.2, 43.6), 'MANGYSTAU', 150, 130, .5, co=AM, tam=46),
                 ET('UNS 3.000 QUILÔMETROS', 960, 845, a, 99, '#ffffff', AZE, 62))
@P(t0(107) - .25)
def i_prova(q): return Solido(*ESC), J(Carimbo_('PARECIDO NÃO É PROVA DE ORIGEM', 960, 480, .18, 92, -4), ET('A OMS FALA ISSO COM TODAS AS LETRAS', 960, 760, q.t(106, 'fala') - .25, 99, '#ffffff', AZE, 56))
@P(t0(109) - .25)
def i_reuniao(q): return FK('m_oms', q, (.5, .45, 1.08), (.5, .45, 1.22), .75), J(dia('DEZEMBRO', 23, '2026', 380, 320, .15, esc=1.0), ET('O GRUPO DE ESPECIALISTAS EM VÍRUS DA OMS', 1270, 500, q.t(107, 'grupo') - .2, 99, '#ffffff', AZE, 42), ET('A CHINA APRESENTOU OS RESULTADOS', 960, 845, q.t(108, 'apresentou') - .25, 99, AM, AZE, 54))
@P(t0(111) - .25)
def i_quem(q):
    a, b_ = .15, q.t(110, 'especialista') - .3
    return FK('m_camelo2', q, (.5, .5, 1.05), (.5, .5, 1.18), .62), J(ET('ARÁBIA SAUDITA: A EXPERIÊNCIA DE LÁ', 960, 180, a, 99, '#ffffff', AZE, 58), ET('CAZAQUISTÃO: O MERS NOS CAMELOS', 960, 850, b_, 99, AM, AZE, 58))
@P(t0(112) - .25)
def i_com(q): return Solido(*ESC), J(dia('DEZEMBRO', 24, '2026', 380, 420, .15, esc=1.15), T_('FONTE DESCONHECIDA', 1150, 480, q.t(111, 'fonte') - .25, 84, '#ffd02e'))
@P(P0('m14'))
def i_frase(q): return Solido(*ESC), J(ET('COMO NINGUÉM SABE DE ONDE VEIO,', 960, 360, q.t(113, 'Como') - .2, 99, '#ffffff', AZE, 56), ET('NÃO DÁ PRA DESCARTAR QUE EXISTA', 960, 470, q.t(113, 'Como') + .05, 99, '#ffffff', AZE, 56), ET('ALGUMA TRANSMISSÃO PASSANDO DESPERCEBIDA', 960, 580, q.t(113, 'descartar') - .1, 99, AM, AZE, 56))
TOON('m14')
@P(t0(116) - .25)
def i_serio(q): return Solido(*ESC), J(T_('É SÉRIO', 960, 330, .05, 160, '#ffd02e'), T_('NÃO É O MESMO QUE GRAVE', 960, 620, q.t(115, 'mesmo') - .2, 84, '#ffffff'))
@P(t0(117) - .25)
def i_viagem(q): return FK('m_oms', q, (.46, .45, 1.2), (.52, .45, 1.06), .78), ET('NENHUMA RESTRIÇÃO DE VIAGEM OU DE COMÉRCIO', 960, 500, .18, 99, VER, '#ffffff', 62, '#ffffff')
@P(t0(118) - .25)
def i_reve(q): return FR('m_uti', q, (.5, .5, 1.06), (.5, .5, 1.22), .3), J(ET('A CHINA ESTÁ REVENDO AS PNEUMONIAS', 960, 170, .15, 99, '#ffffff', AZE, 62), ET('PRA VER SE ESCAPOU ALGUÉM', 960, 845, q.t(117, 'escapou') - .3, 99, AM, AZE, 58))
@P(t0(119) - .25)
def i_mudaria(q): return Fundo(), J(Anim(predio('camelo', U(.1, .9), .1)), ET('SE ELE APRENDESSE A MORAR NO NARIZ', 960, 845, q.t(118, 'aprendesse') - .3, 99, VEM, '#ffffff', 52, '#ffffff'))
@P(t0(120) - .25)
def i_enquanto(q): return Fundo(), J(Anim(predio('gente', U(0., .3), .0)), ET('ELE MATA QUEM ALCANÇA. E PARA.', 960, 845, q.t(119, 'mata') - .25, 99, '#ffd02e', AZE, 56))

# ================================================================ 10. VOLTA: o fecho
@P(t0(123) - .25)
def j_367(q):
    a = q.t(121, '281') - .35
    return Fundo(), J(Anim(contatos(.12, 1.8, rotulo='RASTREADAS EM VOLTA DOS TRÊS')), Conta(conta_ate(0, 281, a, a + .9), 960, 560, a, 99., 220, '#ffd02e', sub='FECHARAM OS 14 DIAS ATÉ 16/12'), ET('NENHUM CASO NOVO', 960, 845, q.t(122, 'Nenhum') - .15, 99, VER, '#ffffff', 80, '#ffffff'))
@P(t0(124) - .25)
def j_sorte(q): return Solido(*ESC), J(Carimbo_('NÃO É SORTE', 960, 330, .15, 120, -6, '#22b45e'), ET('METADE BIOLOGIA', 500, 640, q.t(123, 'biologia') - .25, 99, '#ffffff', AZE, 50), ET('METADE GENTE TRABALHANDO', 1400, 640, q.t(123, 'gente') - .2, 99, AM, AZE, 50))
@P(t0(125) - .25)
def j_liga(q):
    a = .15
    return FR('m_lab', q, (.5, .5, 1.1), (.5, .5, 1.25), .3), J(ET('DIA 1', 420, 500, a, 99, '#ffffff', AZE, 70), ET('DIA 2', 960, 500, a + .4, 99, '#ffffff', AZE, 70), ET('DIA 14', 1500, 500, q.t(124, 'catorze') - .2, 99, AM, AZE, 70))
@P(t0(127) - .25)
def j_quem(q): return BO('m_ceara', q, .45, 8., c=(.5, .5)), J(ET('QUEM LIGA: A VIGILÂNCIA EPIDEMIOLÓGICA', 960, 380, .15, 99, '#ffffff', AZE, 58), ET('QUEM FAZ O EXAME: O LACEN', 960, 620, q.t(126, 'exame') - .25, 99, AM, AZE, 58))
@P(P0('m15'))
def j_ceara(q): return FK('m_morcego2', q, (.5, .5, 1.05), (.5, .5, 1.2), .8), J(ET('FOI DE UM DELES, NO CEARÁ', 960, 170, .15, 99, '#ffffff', AZE, 62), ET('A MESMA CIÊNCIA QUE DESCOBRE O VÍRUS É A QUE SEGURA ELE', 960, 845, q.t(128, 'mesma') - .25, 99, '#ffd02e', AZE, 52))
TOON('m15')
@P(t0(131) - .25)
def j_data(q): return Solido(*ESC), J(ET('OS NÚMEROS SÃO OS QUE A OMS TINHA PUBLICADO', 960, 400, .15, 99, '#ffffff', AZE, 56), T_('ATÉ 26 DE DEZEMBRO DE 2026', 960, 560, q.t(130, 'ate') - .2, 86, '#ffd02e'))
@P(TOTAL)
def j_fim(q):
    return Fim(Borra(FotoK('m_camelo', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.25)), 7., .42)), J(T_('VOCÊ JÁ TINHA OUVIDO FALAR', 960, 132, .2, 66, '#ffffff'), T_('EM GRIPE DO CAMELO?', 960, 198, q.t(131, 'gripe') - .2, 80, '#ffd02e'),
        ET('INSCREVA-SE', 560, 720, q.t(131, 'inscreve') - .2, 99, VEM, '#ffffff', 84, '#ffffff'), ET('HISTÓRIA NOVA DE 5 EM 5 DIAS', 560, 850, q.t(131, 'cinco') - .1, 99, AM, AZE, 50), Preto(q.dur - .7, q.dur - .05))
