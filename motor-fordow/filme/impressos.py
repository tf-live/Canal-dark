"""Tres fotos impressas da sala-cofre (2009): relevo medido por satelite, com curvas de nivel, e duas imagens de satelite de verdade (ASTER, julho de 2001 e junho de 2004)."""
import cv2, numpy as np, os
T = '/home/claude/work/fordow/'; O = T + 'impressos/'; os.makedirs(O, exist_ok=True)
def sat(arq, cx, cn, meia, saida, w=1200, h=900, ganho=1.25):
    im = cv2.imread(T + arq); n = im.shape[0]; c = n / 2; ry, rx = meia / 10, meia / 10 * w / h; x, y = c + cx / 10, c - cn / 10; q = im[int(y - ry):int(y + ry), int(x - rx):int(x + rx)]; print(saida, q.shape)
    q = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32); b = cv2.GaussianBlur(q, (0, 0), 6); q = np.clip((q + .7 * (q - b)) * ganho, 0, 255); g = q.mean(2, keepdims=True); q = g + (q - g) * .55; cv2.imwrite(O + saida, np.clip(q, 0, 255).astype(np.uint8), [1, 93])
def relevo(saida, cx=300, cn=-200, meia=900, w=1200, h=900):
    z = np.load(T + 'terreno2/relevo.npz')['z'].astype(np.float32); n = z.shape[0]; c = n / 2; ry, rx = meia / 10, meia / 10 * w / h; x, y = c + cx / 10, c - cn / 10; q = z[int(y - ry) - 2:int(y + ry) + 2, int(x - rx) - 2:int(x + rx) + 2]; q = cv2.resize(cv2.GaussianBlur(q, (0, 0), .8), (w, h), interpolation=cv2.INTER_CUBIC)
    m = meia * 2 / h; gy, gx = np.gradient(q, m); nx, ny, nz = -gx * 1.6, -gy * 1.6, np.ones_like(q); L = np.sqrt(nx * nx + ny * ny + 1); s = np.clip((nx * -.55 + ny * -.55 + nz * .63) / L, 0, 1); im = np.stack([(60 + 175 * s) * k for k in (.86, .95, 1.0)], -1)
    for passo, al, lg in ((10, .35, 1), (50, .85, 2)):
        f = q / passo; d = np.abs(f - np.round(f)) * passo / np.maximum(np.hypot(gx, gy) * m, 1e-3); a = np.clip(lg * .9 + .6 - d, 0, 1)[..., None] * al; im = im * (1 - a) + np.array([38, 52, 70], np.float32) * a
    cv2.imwrite(O + saida, np.clip(im, 0, 255).astype(np.uint8), [1, 93])
def aster(arq, saida, cx=200, cn=-80, meia=1000, w=1200, h=900):
    """ASTER (NASA/METI), 15 m por ponto, em preto e branco, como copia de relatorio"""
    b = np.load(T + 'terreno3/' + arq)['b'].astype(np.float32); g = b[:2].mean(0); n = g.shape[0]; c = n / 2; ry, rx = meia / 10, meia / 10 * w / h; x, y = c + cx / 10, c - cn / 10; q = g[int(y - ry):int(y + ry), int(x - rx):int(x + rx)]; lo, hi = np.percentile(q, .8), np.percentile(q, 99.8); q = np.clip((q - lo) / (hi - lo), 0, 1); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); q = q + .6 * (q - cv2.GaussianBlur(q, (0, 0), 5)); q = np.clip(q, 0, 1) ** .9 * 225 + 14; im = np.stack([q * k for k in (.97, 1., 1.02)], -1); cv2.imwrite(O + saida, np.clip(im, 0, 255).astype(np.uint8), [1, 93])
relevo('v_relevo.jpg'); aster('a2001_2001-07-28_bruto.npz', 'v_sat01.jpg'); aster('a2004_2004-06-02_bruto.npz', 'v_sat04.jpg', 120, 0, 620)
