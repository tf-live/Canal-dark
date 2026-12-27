"""Short 1 do MERS: por que ele mata muito e contagia pouco (a fechadura DPP4).
Uso: fechadura.py tempos | folha <jpg> [planos] [n] | foto <plano> <t,t> <pasta> | render [planos]"""
from mers_v import *
S = Short('fechadura'); L = S.L; p, t0, t1, TOT = L.p, L.t0, L.t1, L.dur

# predio: titulo em y=96, andares de 140 a 808, cx=960. Em pe: cx -> 540, titulo -> 300, pe -> 1140.
EP = 1.18; TX, TY = 540 - EP * 1045, 300 - EP * 96      # tinta real: x 639..1451, y 96..838
PRED = lambda qual, u, a=0., z=99., tit=None: Anim(em_pe(predio(qual, u, a, 960, z, tit, 620), TX, TY, EP))

c_dez = t0(1) - .14; c_pan = t0(2) - .14; c_chi = p(2, 'Em') - .06; c_exp = t0(3) - .14
c_fec = t0(4) - .14; c_nar = t0(5) - .14; c_fun = t0(6) - .14; c_tos = t0(7) - .14
c_uti = t0(8) - .14; c_cam = t0(9) - .14; c_cor = t0(10) - .14
S.leg.fora = [(0, p(0, 'De') - .02)]

@S.plano(0, c_dez)
def abre(q):
    m = q.t(0, 'morrem') - .06; a = q.t(0, 'dez') - .05
    return Foto('m_virus', q.dur, (.50, .50, 1.04), (.52, .48, 1.30), brilho=1.06), J(
        Vert(.46, .34),
        T_('ESSE VÍRUS', -.4, tam=92, y=240, co='#ffffff'),
        T_('QUASE 4', a, tam=204, y=450),
        T_('EM CADA 10', q.t(0, 'quase') - .04, tam=118, y=645, co='#ffffff'),
        EV_('DOS DIAGNOSTICADOS', m - .10, tam=54, y=790, giro=2),
        Pancada(a, f=.7), Pancada(m, f=1.))

@S.plano(c_dez, c_pan)
def pandemia(q):
    a = q.t(1, 'catorze') - .05; n = q.t(1, 'nunca') - .06
    return Fundo(), J(
        Anim(dez_bonecos(a, n)),
        T_('14 ANOS', a, tam=150, y=250),
        EV_('E NUNCA VIROU PANDEMIA', n, tam=60, y=1100, giro=-2),
        Pancada(n, f=.8))

@S.plano(c_pan, c_chi)
def nome(q):
    return Foto('m_virus', q.dur, (.46, .52, 1.26), (.44, .54, 1.46), brilho=1.04), J(
        Vert(.40, .30), T_('MERS', q.t(2, 'MERS') - .08, tam=300, y=380),
        EV_('SÍNDROME RESPIRATÓRIA', q.t(2, 'MERS') + .30, tam=54, y=600, giro=1.5),
        EV_('DO ORIENTE MÉDIO', q.t(2, 'MERS') + .42, tam=54, y=694, giro=-1.5))

@S.plano(c_chi, c_exp)
def china(q):
    tr = q.t(2, 'três') - .06
    return FotoF(acha_midia('m_urumqi'), q.dur + .3, (.50, .52, 1.02), (.46, .50, 1.16),
                 y0=360, y1=1500, pena=190, brilho=1.04, fundo=.70), J(
        Vert(.38, .30),
        EV_('URUMQI, CHINA', .10, tam=62, y=250, giro=-2),
        T_('3 CASOS', tr, tam=190, y=890),
        EV_('DEZEMBRO DE 2026', tr + .22, tam=50, y=1100, co=VM, letra='#ffffff', giro=2),
        Pancada(tr, f=.8))

@S.plano(c_exp, c_fec)
def explica(q):
    b = q.t(3, 'passar') - .06
    return Fundo(), J(
        T_('MATAR MUITO', .10, tam=120, y=560, co='#ffffff'),
        T_('PASSAR POUCO', b, tam=120, y=760),
        EV_('A MESMA EXPLICAÇÃO', q.t(3, 'mesma') - .06, tam=70, y=980, giro=-2),
        ET('É O QUE PROPÕE QUEM MAPEOU O RECEPTOR', 540, 1100, q.t(3, 'mesma') + .40, 99., AZE, '#ffffff', 38, '#ffffff'),
        Pancada(b, f=.6), Pancada(q.t(3, 'mesma'), f=.9))

@S.plano(c_fec, c_nar)
def fechadura_(q):
    f = q.t(4, 'fechadura') - .08; d = q.t(4, 'dê') - .06
    return Fundo(), J(
        Anim(em_pe(fechaduras(f, 520, 99.), 540 - .86 * 960.5, 760 - .86 * 593, .86)),
        T_('A FECHADURA', .10, tam=92, y=250, co='#ffffff'),
        T_('DPP4', d, tam=250, y=1140),
        Pancada(d, f=.9))

@S.plano(c_nar, c_fun)
def nariz(q):
    g = q.t(5, 'garganta') - .08
    return Fundo(), J(
        PRED('gente', 0., .0, tit=' '),
        ET('QUASE NÃO EXISTE NO NARIZ', 540, 130, .12, 99., AZE, '#ffffff', 56, '#ffffff'),
        EV_('NEM NA GARGANTA', g, tam=64, y=245, giro=2))

@S.plano(c_fun, c_tos)
def fundo_(q):
    f = q.t(6, 'pulmão') - .10
    return Fundo(), J(
        PRED('gente', 0., .0, tit=' '),
        ET('ELA MORA LÁ EMBAIXO', 540, 130, .10, 99., AZE, '#ffffff', 58, '#ffffff'),
        EV_('NO FIM DO PULMÃO', f, tam=66, y=245, co=AM, giro=-2),
        Pancada(f, f=.7))

@S.plano(c_tos, c_uti)
def tosse(q):
    f = q.t(7, 'fundo') - .06
    return Fundo(), J(
        PRED('gente', U(f - 2.0, f), .0, tit=' '),
        ET('PRECISAVA ESTAR EM CIMA', 540, 130, .10, 99., AZE, '#ffffff', 54, '#ffffff'),
        EV_('ELE MORA NO FUNDO', f, tam=66, y=245, co=VM, letra='#ffffff', giro=2),
        Pancada(f, f=.9))

@S.plano(c_uti, c_cam)
def uti(q):
    r = q.t(8, 'resfriado') - .06; fr = q.t(8, 'frente') - .06
    return FotoF(acha_midia('m_uti'), q.dur + .3, (.50, .48, 1.04), (.54, .50, 1.20),
                 y0=380, y1=1480, pena=190, brilho=1.02, fundo=.64), J(
        Vert(.40, .30),
        EV_('NÃO É RESFRIADO', r, tam=74, y=260, co=VM, letra='#ffffff', giro=-2),
        EV_('E NÃO PASSA PRA FRENTE', fr, tam=62, y=1100, giro=2),
        Pancada(r, f=.7))

@S.plano(c_cam, c_cor)
def camelo(q):
    n = q.t(9, 'nariz') - .06
    return FotoF(acha_midia('m_camelo'), q.dur + .3, (.52, .46, 1.06), (.48, .44, 1.22),
                 y0=350, y1=1470, pena=190, brilho=1.06, fundo=.68), J(
        Vert(.40, .30),
        T_('NO CAMELO', .10, tam=108, y=250, co='#ffffff'),
        EV_('A FECHADURA FICA NO NARIZ', n, tam=58, y=1100, co=AM, giro=-2),
        Pancada(n, f=.8))

@S.plano(c_cor, TOT)
def coriza(q):
    c = q.t(10, 'coriza') - .08
    return FotoF(acha_midia('m_camelo'), q.dur + .3, (.48, .44, 1.22), (.46, .43, 1.42),
                 y0=350, y1=1470, pena=190, brilho=1.08, fundo=.68), J(
        Vert(.42, .30),
        T_('LÁ, É SÓ', .06, tam=104, y=300, co='#ffffff'),
        T_('UMA CORIZA', c, tam=148, y=470),
        Pancada(c, f=1.))

if __name__ == '__main__': roda(S)
