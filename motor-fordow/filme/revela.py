"""Revela as fotos do Sentinel de junho e julho de 2025 a partir das bandas brutas, com a MESMA curva nas duas datas (sem estourar o claro): assim a poeira aparece e a comparacao e honesta."""
import numpy as np, cv2
T = '/home/claude/work/fordow/terreno/'
B = {a: np.load(T + a + '_bruto.npz')['b'].astype(np.float32)[:3] / 1e4 for a in ('antes_2025-06-20', 'depois_2025-07-05')}
WB = np.array([.90, 1.01, 1.14], np.float32)[:, None, None]; Y = np.array([.2126, .7152, .0722], np.float32)
c = 500; J = (slice(c - 70, c + 110), slice(c - 90, c + 150)); lum = {a: np.tensordot(Y, b * WB, 1) for a, b in B.items()}
lo = min(np.percentile(l[J], .6) for l in lum.values()); hi = max(np.percentile(l[J], 99.7) for l in lum.values()); print('curva', lo, hi)
for a, b in B.items():
    b = b * WB; l = lum[a]; u = np.clip((l - lo) / (hi - lo), 0, 1.25); u = u / (1 + .18 * np.maximum(0, u - .8)); k = (.022 + .72 * u ** 1.7) / np.maximum(l, 1e-3); o = b * k; m = np.tensordot(Y, o, 1)[None]; o = m + (o - m) * 1.30; o = np.clip(o, 0, 1) ** (1 / 2.2) * 255; cv2.imwrite(T + a + '_r.png', np.moveaxis(o, 0, -1)[..., ::-1].astype(np.uint8))
# Landsat de 2001 e de 2004 (com as faixas do Landsat 7 completadas por outras passagens de outubro de 2004), tambem na mesma curva
import os
P = {'l2001_r': T + 'l2000_2001-09-15.png', 'l2004_r': '/home/claude/work/fordow/terreno3/l2004b_2004-10-08.png'}; I = {}
for k, f in P.items():
    im = cv2.imread(f)[..., ::-1].astype(np.float32); c = im.shape[0] // 2; I[k] = im
def costura(im, o_):
    """o remendo veio de outra passagem do satelite (mesmo mes), com tom um pouco diferente: emenda pelas bordas, sem mexer no desenho de dentro (Poisson)"""
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    m = o_ > 0; h, w = m.shape; ids = -np.ones((h, w), int); ys, xs = np.nonzero(m); ids[ys, xs] = np.arange(len(ys)); n = len(ys); A = sp.lil_matrix((n, n)); b = np.zeros((n, 3)); o = im.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        yy, xx = np.clip(ys + dy, 0, h - 1), np.clip(xs + dx, 0, w - 1); dentro = m[yy, xx]; k = np.arange(n)
        for i in k: A[i, i] += 1
        d = k[dentro]; A[d, ids[yy[d], xx[d]]] = -1; b[d] += (im[ys[d], xs[d]] - im[yy[d], xx[d]]) * (o_[ys[d], xs[d]] == o_[yy[d], xx[d]])[:, None]; f = k[~dentro]; b[f] += im[yy[f], xx[f]]
    A = A.tocsr(); o[ys, xs] = np.stack([sl.spsolve(A, b[:, i]) for i in range(3)], -1); return o
_o = np.load('/home/claude/work/fordow/terreno3/l2004b_2004-10-08_origem.npz')['o']; _q = (slice(500 - 130, 500 + 130),) * 2; print('origens', np.bincount(_o[_q].ravel()))
_a = I['l2004_r']; assert _a.shape[:2] == _o.shape; _a[_q] = costura(_a[_q], _o[_q]); ref = None
for k, im in I.items():
    c = im.shape[0] // 2; q = im[c - 75:c + 80, c - 75:c + 85].reshape(-1, 3); m, d = np.median(q, 0), q.std(0)
    if ref is None: ref = (m, d)
    im = (im - m) / d * ref[1] + ref[0]; l = im @ Y; q = l[c - 75:c + 80, c - 75:c + 85]; lo, hi = np.percentile(q, .5), np.percentile(q, 99.8) if k == 'l2004_r' else None
    I[k] = (im, l, lo)
    print(k, m, d, lo)
hi = np.percentile(I['l2004_r'][1][c - 75:c + 80, c - 75:c + 85], 99.8); lo = min(v[2] for v in I.values())
for k, (im, l, _) in I.items():
    u = np.clip((l - lo) / (hi - lo), 0, 1.1); g = (20 + 205 * u ** 1.05)[..., None]; o = g + (im - l[..., None]) * .55; cv2.imwrite(T + k + '.png', np.clip(o, 0, 255)[..., ::-1].astype(np.uint8))
