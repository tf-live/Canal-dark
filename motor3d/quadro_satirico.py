"""Pinta a cena do protesto como um quadro antigo (vai no cavalete do estudio)."""
import sys; sys.argv = ['x']
import numpy as np, cv2, motor as m, direcao as D, filme_ano as V
W = 960; T = m.Tela(W, 640, 4, 4096); D.ANIME['traco'] = 1.4; pl, _ = V.monta(V.acha('protesto')); im = pl.desenha(T, 3.0).copy()
b = im[..., ::-1]; b = cv2.stylization(b, sigma_s=32, sigma_r=.42); r = np.random.RandomState(3); n = cv2.GaussianBlur(r.randn(640, W).astype(np.float32), (0, 0), 1.1); n /= np.abs(n).max(); tela = (np.sin(np.arange(W) * 1.9)[None] + np.sin(np.arange(640) * 1.9)[:, None]) * .5; f = b.astype(np.float32) * (1 + .06 * n + .025 * tela)[..., None]; cz = f @ np.float32([.11, .59, .30]); f = f * .55 + (cz[..., None] * np.float32([.70, .92, 1.10])) * .45; yy, xx = np.mgrid[-1:1:640j, -1:1:W * 1j]; f *= (1 - .38 * np.clip(xx ** 2 + yy ** 2 - .35, 0, 1.6) / 1.6)[..., None]; cv2.imwrite('/home/claude/work/ano3d/quadro.png', np.clip(f * 1.04, 0, 255).astype(np.uint8)); print('quadro ok')
