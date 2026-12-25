"""TiCo assustado, so o recorte, para a capa."""
import sys; sys.argv = ['x', 'nada']; from mirante import *
cam = D.caminho([(0, (.12, .90, 2.35), (0, .84, 0), 24), (3, (.12, .90, 2.35), (0, .84, 0), 24)])
a = ator('tico', 3., [('rb:m_gestic_talk_excited_01', .6, 6.)], 0, 0, 10, cam, troca((0, np.array([.42, .98, 2.0]))), caras=[(0, dict(base='surpresa', arregala=1., abre=.85, bico=.50, sobe=1.35, largo=-.30, sorriso=-.40, triste=.25))], seed=5)
pl = D.Plano(None, [a], cam, 3., treme=0, luz=dict(nome='dia', exp=.70), vin=.0, sat=1.14, brilho=.12); Tv = m.Tela(1920, 1080, 2048)
for t in (1.5, 2.0): im = pl.desenha(Tv, t); al = np.clip(Tv.cor[..., 3] * 255, 0, 255).astype(np.uint8); cv2.imwrite(f'{SD}/capa_tico_{t}.png', np.dstack([im[..., ::-1], al]))
