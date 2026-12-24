"""Capas do video dos 445 dias com o elenco novo (1920x1080 e 1280x720)."""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme_ano as V, palco as P, motor as m, direcao as D, camadas as Cm, graficos as G
from palco import ator, lugar, Plano
SD = V.SD; T = m.Tela(1920, 1080, 4, 4096); D.ANIME['traco'] = 3.4
def sai(nome, im):
    cv2.imwrite(f'{SD}/capa_{nome}_1080.png', im[..., ::-1]); s = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{SD}/capa_{nome}.jpg', s[..., ::-1], [1, 93]); print(nome, os.path.getsize(f'{SD}/capa_{nome}.jpg') // 1024, 'KB')
def a():
    """Cesar aponta para a folhinha de 445 dias"""
    c = P.cam_livre((0, (.50, .98, 1.62), (.47, .975, 0), 27), (1, (.50, .98, 1.62), (.47, .975, 0), 27)); al = np.array([1.30, 1.18, .55])
    x = ator('cesar', (.02, .02), 2., 14, 'escuta', jeito='firme', olha=P.nas_cam(c), seed=4, expr=[(0, dict(MTH_Joy=.35, MTH_Sorriso=1., BRW_Angry=.35, EYE_Surprised=.15))], acoes=[P.aponta(-1, 9, 'left', al, .34)])
    pl = Plano(lugar('vazio', cor_ceu='#ffb020', baixo='#ff7a1e'), [x], c, 2., extras=P.raios(c1='#ffd66a', x=.6, y=1.0), luz=dict(dire=(-.5, .6, .9), cor=(1.12, 1.04, .96), ceu=(1., 1., 1.08), chao=(.85, .78, .74))); im = pl.desenha(T, 1.0).copy()
    f = G.folha('1 ANO', '445', 'DIAS!', G.VM); im = Cm.cola(im, f, 1440, 600, 1.66, 5); im = Cm.cola(im, G.titulo('ACONTECEU!', 122, '#ffffff', '#1b2350'), 1440, 100, 1., -2); return im
def b():
    """o cidadao romano em choque com o numero"""
    c = P.cam_livre((0, (.50, 1.00, 1.70), (.47, .975, 0), 27), (1, (.50, 1.00, 1.70), (.47, .975, 0), 27))
    x = ator('povo', (.02, .02), 2., 12, 'escuta', jeito='nervoso', olha=(1.6, 1.25, .9), seed=4, expr=[(0, dict(BRW_Surprised=1.2, EYE_Surprised=1., MTH_O=.4, MTH_A=.9))], acoes=[P.cabeca(-1, 9)])
    pl = Plano(lugar('vazio', cor_ceu='#2f8fe8', baixo='#1b4fb8'), [x], c, 2., extras=P.raios(c1='#7fc6ff', x=.6, y=1.0)); im = pl.desenha(T, 1.0).copy()
    im = Cm.cola(im, G.titulo('445', 430, '#ffd02e', '#1a1230'), 1370, 430, 1., -4); im = Cm.cola(im, G.titulo('DIAS?!', 250, '#ffffff', '#1a1230'), 1390, 780, 1., -4); return im
if __name__ == '__main__':
    for n in (sys.argv[1:] or ['a', 'b']): sai(n, globals()[n]())
