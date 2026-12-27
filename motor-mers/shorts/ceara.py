"""Short 2 do MERS: o primo do vírus que mora em morcego no Ceará.
Fotos: só as nítidas (m_virus 8659, m_morcego2 622, m_lab 244 de nitidez pelo laplaciano).
m_morcego e m_morcego3 ficaram de fora (86 e 44: viram borrão na tela do celular),
e m_ceara está deitada 90 graus dentro do arquivo.
Uso: ceara.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]"""
from mers_v import *
S = Short('ceara'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur

c_mor = t0(1) - .14; c_bic = t0(2) - .14; c_gen = t0(3) - .14; c_tri = t0(4) - .14
c_pri = t0(5) - .14; c_num = t0(6) - .14; c_cal = t0(7) - .14; c_nin = t0(8) - .14
c_boa = t0(9) - .14; c_amo = t0(10) - .14; c_fim = t0(11) - .14
S.leg.fora = [(0, p(0, 'Tem') - .02)]

@S.plano(0, c_mor)
def abre(q):
    b = q.t(0, 'Brasil') - .06
    # a base br2 cobre lat -40..10: em pe, largura 24 com centro -15 cabe sem borrar a borda
    m_ = Mapa(BRA, (0, -47, -13, 24), (q.dur, -45, -12, 22), escuro=.10)
    return m_, J(
        Vert(.44, .30),
        Ponto(m_, -39.3, -4.4, 'CEARÁ', -210, 170, b - .25, co=AM, tam=58),
        T_('UM PARENTE', .06, tam=118, y=250, co='#ffffff'),
        T_('DO MERS', q.t(0, 'MERS') - .06, tam=186, y=400),
        EV_('MORANDO NO BRASIL', b, tam=72, y=1100, giro=-2),
        Pancada(b, f=.9))

@S.plano(c_mor, c_bic)
def morcego(q):
    m = q.t(1, 'morcego') - .06
    return FotoF(acha_midia('m_morcego2'), q.dur + .3, (.60, .58, 1.10), (.57, .56, 1.28),
                 y0=350, y1=1480, pena=190, brilho=1.06, fundo=.62), J(
        Vert(.40, .30),
        EV_('NÃO VEIO DE CAMELO', .08, tam=62, y=250, co=VEM, letra='#ffffff', giro=-2),
        T_('UM MORCEGO', m, tam=114, y=960),
        EV_('DO CEARÁ', m + .26, tam=70, y=1100, giro=2),
        Pancada(m, f=.8))

@S.plano(c_bic, c_gen)
def bicho(q):
    n = q.t(2, 'Molossus') - .06
    return Fundo(), J(
        EV_('MORA EM FORRO DE TELHADO', .08, tam=52, y=300, giro=2),
        EV_('COME MOSQUITO', .44, tam=62, y=430, co=VER, letra='#ffffff', giro=-2),
        EV_('NÃO É VAMPIRO', .80, tam=62, y=560, co=VEM, letra='#ffffff', giro=1.5),
        T_('MOLOSSUS', n, tam=128, y=760, co='#ffffff'),
        T_('MOLOSSUS', n + .20, tam=128, y=900),
        ET('ACHOU UM EM CASA? NÃO MEXA', 540, 1075, 1.30, 99., AZE, '#ffffff', 46, '#ffffff'),
        Pancada(n + .20, f=.7))

@S.plano(c_gen, c_tri)
def genoma_(q):
    g = q.t(3, 'genoma') - .06
    return Foto('m_lab', q.dur, (.52, .48, 1.02), (.48, .46, 1.18), brilho=1.04), J(
        Vert(.44, .32),
        T_('2025', .06, tam=200, y=250),
        EV_('SAIU O GENOMA DELE', g, tam=66, y=1100, giro=-2),
        Pancada(g, f=.7))

@S.plano(c_tri, c_pri)
def trio(q):
    return Fundo(), J(
        ET('QUEM ACHOU', 540, 230, .08, 99., AZE, '#ffffff', 62, '#ffffff'),
        EV_('UNIFESP', q.t(4, 'Unifesp') - .08, tam=84, y=480, giro=-2),
        EV_('LACEN DO CEARÁ', q.t(4, 'Lacen') - .06, tam=80, y=680, co=VER, letra='#ffffff', giro=2),
        EV_('UNIVERSIDADE DE HONG KONG', q.t(4, 'Hong') - .06, tam=52, y=880, co=CEU, letra='#0f1738', giro=-1.5))

@S.plano(c_pri, c_num)
def primeiro(q):
    s_ = q.t(5, 'Sul') - .06
    return FotoF(acha_midia('m_morcego2'), q.dur + .3, (.48, .46, 1.42), (.52, .50, 1.60),
                 y0=350, y1=1480, pena=190, brilho=1.02, fundo=.60), J(
        Vert(.44, .30),
        T_('O PRIMEIRO', .06, tam=124, y=250, co='#ffffff'),
        EV_('PARENTE PRÓXIMO DO MERS', .34, tam=56, y=420, giro=2),
        EV_('NA AMÉRICA DO SUL', s_, tam=68, y=1100, co=AM, giro=-2),
        Pancada(s_, f=.9))

@S.plano(c_num, c_cal)
def numero(q):
    n = q.t(6, 'setenta') - .08
    return Fundo(), J(
        Anim(barra_genoma(n - .55, .719, 120, 980, 840, 130)),
        T_('O GENOMA BATE', .08, tam=92, y=300, co='#ffffff'),
        T_('72%', n + .30, tam=280, y=520),
        EV_('COM O DO MERS', n + .70, tam=62, y=830, giro=2),
        Pancada(n + .30, f=.8))

@S.plano(c_cal, c_nin)
def calma(q):
    v = q.t(7, 'vírus') - .06
    return Fundo(), J(
        Anim(barra_genoma(-2.4, .719, 120, 980, 840, 130)),
        T_('SEGURA A ONDA', .08, tam=96, y=290),
        EV_('72% É PRIMO DISTANTE', q.t(7, 'primo') - .08, tam=60, y=480, giro=-2),
        EV_('NÃO É O VÍRUS', v, tam=78, y=660, co=VEM, letra='#ffffff', giro=2),
        Pancada(v, f=1.))

@S.plano(c_nin, c_boa)
def ninguem(q):
    c = q.t(8, 'caso') - .06
    return Fundo(), J(
        EV_('NINGUÉM PEGOU DE MORCEGO AQUI', .08, tam=42, y=260, giro=-2),
        T_('0', q.t(8, 'América') - .10, tam=360, y=560, co=VER),
        EV_('CASO NOTIFICADO', c, tam=64, y=890, co=VER, letra='#ffffff', giro=-2),
        EV_('NA AMÉRICA DO SUL', c + .18, tam=64, y=1035, co=VER, letra='#ffffff', giro=-2),
        Pancada(c, f=.9))

@S.plano(c_boa, c_amo)
def boa(q):
    b = q.t(9, 'boa') - .08
    return Foto('m_lab', q.dur, (.44, .44, 1.22), (.48, .46, 1.38), brilho=1.06), J(
        Vert(.46, .32),
        T_('ISSO É', .06, tam=104, y=330, co='#ffffff'),
        T_('NOTÍCIA BOA', b, tam=126, y=480, co=VER),
        Pancada(b, f=1.))

@S.plano(c_amo, c_fim)
def amostras_(q):
    a = q.t(10, 'quatrocentas') - .08; pr = q.t(10, 'procurando') - .30
    return Fundo(), J(
        Anim(amostras(a + .10, y0=600, dy=28)),
        T_('423', a, tam=240, y=250),
        EV_('AMOSTRAS DE MORCEGO', a + .40, tam=62, y=480, giro=2),
        EV_('ALGUÉM PROCURAVA', pr, tam=64, y=1100, co=AM, giro=-2),
        Pancada(a, f=.8))

@S.plano(c_fim, TOT)
def fim(q):
    o = q.t(11, 'olhando') - .10
    return Fundo(), J(
        T_('O VÍRUS QUE', .06, tam=100, y=420, co='#ffffff'),
        T_('ASSUSTA', .30, tam=170, y=560),
        T_('É O QUE NINGUÉM', q.t(11, 'ninguém') - .10, tam=84, y=800, co='#ffffff'),
        T_('ESTÁ OLHANDO', o, tam=106, y=930, co=VEM),
        Pancada(o, f=1.))

if __name__ == '__main__': roda(S)
