"""Elenco feito no molde. Todos usam o mesmo esqueleto (esqueleto.py) e a mesma cabeça-base (cabeca.py):
um movimento feito para um serve em todos."""
import functools
import numpy as np
import esqueleto as E, cabeca as Cb, rosto as Ro, cabelo as K, roupa as Rp, pecas as Pc
from boneco import Boneco

def _monta(nome, esq, cab, rosto, pecas, soltos=(), escala=1., pele='#f0c0a5', mats=None, orelha=1., pescoco=1., cor_orelha=(1., .985, .975), orelha_alta=.014, orelha_fora=0., cor_pescoco=(1, .97, .95)):
    o = Cb.orelha(cab, cor_orelha, orelha, cab.r['olho'][1] - .030 + orelha_alta, orelha_fora); fixos = [o, o.espelha(), Cb.pescoco(esq, cor=cor_pescoco, raio=.052 * pescoco, topo=esq.J[esq.idx['head']][1] + .085, base=esq.J[esq.idx['neck']][1] - .040)] + pecas; return Boneco(nome, esq, cab, rosto, fixos, soltos, mats, escala, pele)

@functools.lru_cache(None)
def tico():
    pele = '#f0c0a5'; e = E.Esq(); c = Cb.Cabeca(); r = Ro.Rosto(c, pele=pele, blush='#e0705f', blush_f=.55, blush_p=(.138, .830, .044, .030), barba=dict(cor='#2b1e17', cor2='#6b5a4d', tinta=.80, comp=.55, fio=11000, fundo=.70, n=2600, bigode=.55), labio='#e88f80', labio_c='#b4604c', labio_f=1., boca=dict(y=.8224, w=.0520, dip=.0145, baixo=.0125, cima=.0066, macio=1.25, cima_f=.80, brilho=.55, canto=.45, sombra=.7), sobr=dict(p=((.0570, 1.0140), (.0700, 1.0172), (.0860, 1.0182), (.1000, 1.0186), (.1150, 1.0172), (.1300, 1.0140), (.1440, 1.0078), (.1585, .9985)), esp=(.0074, .0084, .0085, .0085, .0084, .0082, .0072, .0030), cor='#2e211a', serra=0.)); cab, _ = K.topete(c)
    pc = Rp.maos(e) + Rp.calca(e, 'jeans', Rp.Hx('#141519'), barra=.100, folga=.99, semente=1, dobra=False, amassa=.85, costura=(.16, .165, .18)) + Rp.tenis(e, cadarco='#4a4d56') + Rp.camiseta(e, cor='#232326', hem=.350) + Rp.puffer(e) + Rp.relogio(e) + Rp.oculos(c, cor='#2c3a25', mat='acetato', grossa=1.16, rebite=False, placa=True) + cab  # óculos próprios do TiCo (25/12/2026): acetato verde-oliva fumê, plaquinha TF com o símbolo do canal. O preto das imagens: Rp.oculos(c, grossa=1.16)
    return _monta('TiCo', e, c, r, pc, pele=pele, orelha=.98, orelha_alta=.012, orelha_fora=.004, cor_pescoco=(.44, .66, .72))  # o pescoço dele é curto e fica todo na sombra do queixo

def curta(tab, olho=.9085, k=.9486): return [(y if y > olho else olho - (olho - y) * k, r) for y, r in tab]  # encurta o rosto dos olhos para baixo
@functools.lru_cache(None)
def polly():
    pele = '#f4c0a2'; e = E.Esq(dict(ombro=.90, quadril=.98, braco=.97, mao=.93), dict(neck=(0, .686, -.014), head=(0, .747, -.006))); c = Cb.Cabeca(topo=.905, rosto=dict(nariz=(0., .8595, .0132, .0168), olho=(.0985, .9085), boca_y=.8160, bochecha=.009), frente=curta(Cb.FRENTE), nuca=curta(Cb.NUCA), larg=[(.7535, 0), (.7560, .040), (.7640, .078), (.7885, .128), (.8235, .1640), (.8597, .1810), (.8913, .1900), (.930, .2000), (.980, .2080), (1.030, .2120), (1.080, .2090), (1.130, .1985), (1.180, .1760), (1.220, .1430), (1.250, .1000), (1.267, .0500), (1.272, 0)])
    r = Ro.Rosto(c, pele=pele, sexo='f', cilios=1., vinco=1., labio='#e6787a', labio_c='#ae4a44', labio_f=.82, linha='#94281a', linha_c='#3f0f08', blush='#e0655c', blush_f=.46, blush_p=(.110, .833, .052, .036), boca=dict(y=.8188, w=.0428, dip=.0120, grossa=.0018, baixo=.0118, cima=.0068, arco=.26, macio=.62, cima_f=.90, brilho=1., canto=1., sombra=1.), olho=dict(x=.0985, y=.9085, w=.0480, u=.0415, l=.0410, desv=.0090, dy=.002, iris=(.0352, .0405), cima='#1a0b07', meio='#64301b', baixo='#bf825f', cilio=.0100, brilhos=((-.48, .43, .225, 1.), (.58, .43, .135, .95), (-.60, -.47, .095, .9))), sobr=dict(p=((.0500, .9880), (.0710, .9946), (.0890, .9978), (.1090, .9965), (.1260, .9920), (.1425, .9870)), esp=(.0062, .0076, .0074, .0060, .0038, .0012), cor='#3d2316', serra=.45))
    cab, sol = K.coque(c); go = Rp.couro_ombro(e); pc = Rp.maos(e, gordo=.95) + [Rp.esconde(Rp.colo(e), next(x for x in go if 'topo' in x.extra), e)] + Rp.corpete(e) + Rp.calca(e, 'couro', Rp.Hx('#31221a'), folga=.95, barra=.086, boca_larga=.010, dobra=False, amassa=.26, costura=(.42, .28, .20), semente=2, cinto=dict(cor='#2e1c13')) + Rp.bota(e, cano=.102) + go + Rp.argola(c, e, mat='ouro_claro', r=.0204, g=.0053, x=.190, alto=.0205, vira=.50) + [Rp.anel_dedo(e)] + cab
    B = _monta('Polly', e, c, r, pc, sol, escala=.955, pele=pele, pescoco=.92, orelha_alta=.022); B.cruza_desce = (-.013, -.022); return B  # (mão direita, mão esquerda): na imagem dela os braços cruzam mais baixo, embaixo da gola


# ---------------------------------------------------------------- elenco de apoio, no mesmo molde
@functools.lru_cache(None)
def nino():
    """Vô Nino: o historiador. Careca, bigodão branco, óculos redondos, cardigã e gravata borboleta"""
    pele = '#ecc3a7'; e = E.Esq(dict(perna=.94, ombro=.97, braco=.97)); c = Cb.Cabeca(topo=.94, rosto=dict(nariz=(0., .876, .0275, .0260), bochecha=.009)); r = Ro.Rosto(c, pele=pele, rugas=.75, blush='#d9765c', blush_f=.42, labio_f=.30, boca=dict(y=.8170, w=.0400), olho=dict(w=.0370, u=.0325, l=.0325, iris=(.0272, .0310), cima='#1a120d', meio='#4a3526', baixo='#b7936f', cilio=.0070, cor_cilio='#3b332e'), sobr=dict(p=((.0480, 1.0080), (.0700, 1.0220), (.0980, 1.0265), (.1320, 1.0150), (.1580, .9930)), esp=(.0070, .0115, .0120, .0095, .0030), cor='#aba79f'))
    cab, sol = K.calvo(c); pc = Rp.maos(e, gordo=1.02) + Rp.meias(e, '#8a3b34') + Rp.calca(e, 'tecido', Rp.Hx('#4f443b'), folga=1.04, barra=.084, dobra=False, amassa=.8, semente=6) + Rp.tenis(e, cor='#553a2a', sola='#2c221b', cadarco='#3a281d', mat='couro') + Rp.camiseta(e, 'tecido', '#dedad0', folga=1.02, hem=.36, gola=None) + Pc.gola_camisa(e, '#dedad0') + Pc.borboleta(e) + Pc.cardiga(e, '#a37f48', '#7a5a30', '#5d4231') + Rp.oculos(c, '#7a6238', 'ouro', 'redondo', grossa=.55, rebite=False) + cab + K.bigode(c)
    return _monta('Vô Nino', e, c, r, pc, sol, escala=.985, pele=pele, orelha=1.08)
@functools.lru_cache(None)
def nara():
    """Dra. Nara: a cientista. Cabelão cacheado, jaleco, blusa azul-petróleo e brinquinho"""
    pele = '#8a6b57'; e = E.Esq(dict(ombro=.92, quadril=1., braco=.98, mao=.94, perna=1.03)); c = Cb.Cabeca(topo=.93, rosto=dict(nariz=(0., .8620, .0225, .0180), olho=(.0985, .9130), boca_y=.8110, bochecha=.008)); r = Ro.Rosto(c, pele=pele, sexo='f', cilios=1., vinco=1., labio='#a04c44', labio_f=.75, linha='#4a1e19', blush='#a84f40', blush_f=.30, blush_p=(.126, .842, .048, .031), boca=dict(y=.8120, w=.0420, dip=.0150, grossa=.0019), olho=dict(x=.0985, y=.9130, w=.0465, u=.0405, l=.0400, desv=.0090, dy=.002, iris=(.0362, .0410), cima='#120804', meio='#4a2413', baixo='#a96a3e', cilio=.0098, brilhos=((-.50, .42, .225, 1.), (.50, .40, .115, .95), (-.60, -.50, .09, .9), (.70, -.45, .095, .8))), sobr=dict(p=((.0460, .9960), (.0690, 1.0090), (.0960, 1.0130), (.1250, 1.0030), (.1470, .9850)), esp=(.0050, .0074, .0070, .0050, .0010), cor='#1c100a'))
    cab, sol = K.cachos(c); pc = Rp.maos(e, gordo=.95, cor=(1.0, .99, .98), unha=(1.12, .86, .82)) + Rp.meias(e, '#cfccc6') + Rp.camiseta(e, 'malha', '#2b6f72', sexo='f', folga=1.03, hem=.36, amassa=.7, gola='careca') + Rp.calca(e, 'jeans', Rp.Hx('#2a2d35'), folga=.97, barra=.084, boca_larga=.004, dobra=False, amassa=.6, semente=7, cinto=dict(cor='#17181c')) + Rp.tenis(e, cor='#c3c0ba', sola='#d6d3cd', cadarco='#b3b0a9', listra='#2b6f72') + Pc.jaleco(e, '#cfd0ce', sexo='f') + cab
    for sg in (1, -1): b = K.M.esfera((sg * .2230, .8420, .012), (.0085,) * 3, 20, 'ouro'); pc.append(b)
    return _monta('Dra. Nara', e, c, r, pc, sol, escala=.985, pele=pele, pescoco=.92, cor_orelha=(1., .97, .95), mats=dict(pele=dict(pele=.6), rosto=dict(pele=.6)))
@functools.lru_cache(None)
def mel():
    """Mel: a curiosa de 9 anos. Maria-chiquinha que balança, sardas, macacão e camiseta listrada"""
    pele = '#f2ccaf'; e = E.Esq(dict(perna=.84, tronco=.88, ombro=.88, braco=.88, quadril=.94, mao=.92)); c = Cb.Cabeca(topo=.95, rosto=dict(nariz=(0., .8580, .0165, .0150), olho=(.1000, .9100), boca_y=.8080, bochecha=.010)); r = Ro.Rosto(c, pele=pele, sexo='f', cilios=.55, vinco=.6, sardas=26, labio='#e27f6e', labio_f=.45, linha='#8a3426', blush='#e06a55', blush_f=.55, blush_p=(.128, .842, .050, .032), boca=dict(y=.8105, w=.0420, dip=.0160), olho=dict(x=.1000, y=.9110, w=.0490, u=.0440, l=.0430, desv=.0085, dy=.001, iris=(.0385, .0432), cima='#1c1206', meio='#4f3a12', baixo='#a9a04e', cilio=.0088, brilhos=((-.50, .42, .24, 1.), (.50, .40, .12, .95), (-.60, -.50, .10, .9), (.70, -.45, .10, .8))), sobr=dict(p=((.0500, .9960), (.0720, 1.0060), (.0970, 1.0095), (.1230, 1.0010), (.1420, .9870)), esp=(.0036, .0056, .0054, .0038, .0009), cor='#4a2b18'))
    def listras(m): y = m.p[:, 1]; k = Pc.ss(-.25, .25, np.sin((y - .40) * 2 * np.pi / .046)); m.pinta(Rp.Hx('#dcd7cb'), k); return m
    cab, sol = K.chiquinhas(c); pc = Rp.maos(e, gordo=1.04) + Rp.bracos(e) + Rp.meias(e, '#dcd7cb') + Rp.camiseta(e, 'malha', '#cf9f3e', folga=1.03, hem=.425, manga=.078, estampa=listras, amassa=.7) + Pc.macacao(e, '#4f6a8c', '#c99a55') + Rp.tenis(e, cor='#a8372f', sola='#d8d4cc', cadarco='#d8d4cc') + cab
    return _monta('Mel', e, c, r, pc, sol, escala=.90, pele=pele, pescoco=.90, orelha=.94)
@functools.lru_cache(None)
def teo():
    """Téo: o aventureiro desconfiado. Gorro, barba cheia, moletom com cordão e bota"""
    pele = '#c09777'; e = E.Esq(dict(perna=1.06, tronco=1.05, ombro=1.10, braco=1.07, mao=1.08, quadril=1.05)); c = Cb.Cabeca(rosto=dict(nariz=(0., .878, .0245, .0215))); r = Ro.Rosto(c, pele=pele, blush='#b9634a', blush_f=.32, linha='#6b2a1c', labio='#b5614c', labio_f=.40, barba=dict(cor='#1b120d', cor2='#4b3324', comp=1.75, fio=8200, tinta=.42, tipo='cheia'), olho=dict(cima='#120a05', meio='#3c2413', baixo='#9c6a42'), sobr=dict(p=((.0520, 1.0130), (.0750, 1.0235), (.1010, 1.0270), (.1340, 1.0150), (.1560, .9930)), esp=(.0060, .0108, .0112, .0084, .0018), cor='#1d130d'))
    cab, _ = K.raspado(c); mo, sol = Pc.moletom(e, '#565f48', '#3a4131', '#c9c1ae'); pc = Rp.maos(e, gordo=1.06) + Rp.meias(e, '#3a3f38') + [Rp.recolhe(x, Pc.superf(e, Pc.MOLETOM), e, .350) for x in Rp.calca(e, 'jeans', Rp.Hx('#6f6250'), folga=1.12, barra=.112, semente=9)] + Rp.bota(e, cor='#4a3528', sola='#241b15', cano=.124) + mo + Pc.gorro(c, '#9d5b43', '#7f4634', '#3a281d') + cab
    return _monta('Téo', e, c, r, pc, sol, escala=1.0, pele=pele, pescoco=1.08)
ELENCO = dict(tico=tico, polly=polly, nino=nino, nara=nara, mel=mel, teo=teo)
