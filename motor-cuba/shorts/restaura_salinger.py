"""Restauro do negativo c_salinger62 (Anefo, 09/05/1962): tira o dano de emulsao da parede acima da cabeca e o risco branco por cima do cabelo.
Nao mexe em rosto, roupa, maos nem objeto: fora da caixa x 729-957, y 745-1107 a foto sai igual ao original, ponto por ponto.
Uso: restaura_salinger.py [folha.jpg]"""
import sys, cv2, numpy as np
D = '/home/claude/work/cuba/midia/'; im = cv2.imread(D + 'c_salinger62.jpg'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); H, W = g.shape; gf = g.astype(np.float32)
esc = (cv2.GaussianBlur(g, (0, 0), 2.5) < 140).astype(np.uint8); n, lab = cv2.connectedComponents(esc); cab = (lab == lab[1080, 1000]).astype(np.uint8)      # o cabelo de verdade
cabelo = cv2.dilate(cab, np.ones((3, 3), np.uint8)); fech = cv2.morphologyEx(cab, cv2.MORPH_CLOSE, np.ones((17, 17), np.uint8))
pol = np.array([[738, 770], [790, 748], [885, 746], [950, 790], [956, 880], [950, 1004], [900, 1030], [870, 1058], [846, 1104], [786, 1106], [768, 1040], [740, 1000], [730, 900]], np.int32)
m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [pol], 255); m[cabelo > 0] = 0
# o tom da parede no lugar do dano: superficie suave (2o grau) ajustada no anel de parede limpa em volta, mais o grao do filme
anel = (cv2.dilate(m, np.ones((121, 121), np.uint8)) > 0) & (m == 0) & (cv2.dilate(cab, np.ones((27, 27), np.uint8)) == 0)
ys, xs = np.nonzero(anel); v = gf[ys, xs]; ok = np.abs(v - np.median(v)) < 25; ys, xs, v = ys[ok], xs[ok], v[ok]
def base(x, y): x = (x - 850) / 200.; y = (y - 900) / 200.; return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)
co, *_ = np.linalg.lstsq(base(xs.astype(np.float32), ys.astype(np.float32)), v, rcond=None); Y, X = np.mgrid[700:1150, 650:1100].astype(np.float32)
p = gf[500:700, 1100:1400].copy(); p -= cv2.GaussianBlur(p, (0, 0), 6); nz = cv2.GaussianBlur(np.random.default_rng(62).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .5); nz *= float(p.std()) / nz.std()
novo = gf.copy(); novo[700:1150, 650:1100] = (base(X, Y) @ co).astype(np.float32); novo += nz; pena = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2.5); pena[cabelo > 0] = 0
r = np.clip(gf * (1 - pena) + novo * pena, 0, 255).astype(np.uint8)
# o risco branco por cima do cabelo: so os pontos claros dentro de uma faixa de 19 px em cima dele
faixa = np.zeros((H, W), np.uint8); cv2.polylines(faixa, [np.array([[840, 1086], [872, 1074], [900, 1061], [934, 1042]], np.int32)], False, 255, 19); zona = (faixa > 0) & (fech > 0)
risco = ((r > 128) & zona).astype(np.uint8) * 255; risco = cv2.dilate(risco, np.ones((3, 3), np.uint8)); risco[fech == 0] = 0; r = cv2.inpaint(r, risco, 3, cv2.INPAINT_TELEA)
r = np.clip(r.astype(np.float32) + nz * cv2.GaussianBlur(risco.astype(np.float32) / 255, (0, 0), 1.2), 0, 255).astype(np.uint8)
cx = np.zeros((H, W), bool); cx[745:1108, 729:958] = True; r[~cx] = g[~cx]                               # fora da caixa, o original
out = cv2.cvtColor(r, cv2.COLOR_GRAY2BGR); d = np.abs(im.astype(int) - out.astype(int)).max(2); ys, xs = np.nonzero(d > 0)
print('mudou so de x', xs.min(), 'a', xs.max(), 'e de y', ys.min(), 'a', ys.max(), '|', int((d > 6).sum()), 'pontos;', 'cor do original = cinza puro:', bool((im[..., 0] == im[..., 2]).all()))
cv2.imwrite(D + 'c_salinger62r.png', out)
if len(sys.argv) > 1:
    k = 3.2; a = im[960:1130, 760:980]; b = out[960:1130, 760:980]; cv2.imwrite(sys.argv[1], np.hstack([cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)]), [1, 90])
