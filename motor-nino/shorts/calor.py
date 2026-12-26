"""Le os mapas oficiais de anomalia da temperatura do mar e devolve o calor em graus, para vestir o globo.
NASA (GHRSST MUR, 20 pontos por grau, satura em +3 C) da o desenho fino; NOAA (Coral Reef Watch, ate +5 C) da o miolo mais quente.
Uso: python3 calor.py   -> grava calor_<data>.npy (float16, graus C acima do normal, terra = 0), lon -270 a 90, lat 90 a -90"""
import sys, os, numpy as np, cv2
MID = '/home/claude/work/shnino/midia'; OUT = '/home/claude/work/shnino/calor'
# cor -> graus, medido nas escalas dos proprios mapas (lado quente)
MUR = [((200, 200, 180), 0.), ((232, 232, 148), .30), ((248, 235, 100), .60), ((248, 208, 35), .90), ((248, 184, 0), 1.2), ((248, 144, 0), 1.5), ((248, 88, 0), 1.8), ((248, 8, 0), 2.16), ((237, 0, 79), 2.46), ((190, 0, 104), 2.7), ((128, 0, 0), 3.05)]
def tabela(pts, n=24):
    c, v = [], []
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        for k in range(n): u = k / n; c.append([a[i] + (b[i] - a[i]) * u for i in range(3)]); v.append(va + (vb - va) * u)
    c.append(pts[-1][0]); v.append(pts[-1][1]); return np.array(c, np.float32), np.array(v, np.float32)
def le(im, c, v, longe=52):
    """cada cor vira graus pela cor mais perto da escala; cor fora da escala (frio, terra, letra) vira 0"""
    q = (im >> 2).astype(np.int32); k = q[..., 0] * 4096 + q[..., 1] * 64 + q[..., 2]; u, inv = np.unique(k, return_inverse=True); cu = np.stack([u // 4096, u // 64 % 64, u % 64], 1).astype(np.float32) * 4 + 2; d = np.sqrt(((cu[:, None] - c[None]) ** 2).sum(-1)); i = d.argmin(1); r = v[i]; r[d.min(1) > longe] = 0; return r[inv].reshape(im.shape[:2])
def mur(arq, larg=7200):
    im = cv2.imread(arq)[..., ::-1]; g = le(im, *tabela(MUR)); g = cv2.medianBlur(g.astype(np.float32), 5); return np.roll(g, g.shape[1] // 4, 1)          # -180..180 -> -270..90
def crw(arq):
    """mapa da NOAA: caixa 20E..380E x 90N..90S dentro da figura; a escala de cor sai da propria legenda"""
    im = cv2.imread(arq)[..., ::-1]; y0, y1, x0, x1 = 111, 937, 68, 1720; L = im[1018:1044, :]; xs = np.arange(963, 1597); lin = np.median(L[4:20], 0)[xs].astype(np.float32); ok = lin.sum(1) > 60; vals = (xs - 961) / (1598 - 961) * 5.; c = np.r_[lin[ok], [[58, 0, 0], [40, 0, 0]]]; v = np.r_[vals[ok], [5.2, 5.3]].astype(np.float32)
    m = cv2.medianBlur(im[y0:y1, x0:x1].copy(), 5); g = le(m, c, v, 40); cinza = (np.abs(m.astype(int) - m.mean(-1, keepdims=True)).max(-1) < 10); g[cinza] = np.nan; g = g.astype(np.float32); b = np.isnan(g); q = np.where(b, 0, g); w = (~b).astype(np.float32); q = cv2.GaussianBlur(q, (0, 0), 1.1) / np.maximum(cv2.GaussianBlur(w, (0, 0), 1.1), 1e-3); q[cv2.GaussianBlur(w, (0, 0), 1.1) < .05] = 0; return q   # lon 20..380
def junta(m, c):
    """onde a NASA satura (3 C), manda a NOAA"""
    h, w = m.shape; lon = -270 + (np.arange(w) + .5) / w * 360; x = ((lon - 20) % 360) / 360 * c.shape[1] - .5; y = (np.arange(h) + .5) / h * c.shape[0] - .5; X, Y = np.meshgrid(x.astype(np.float32), y.astype(np.float32)); cc = np.hstack([c, c[:, :2]]); q = cv2.remap(cc, X, Y, cv2.INTER_CUBIC); s = np.clip((m - 2.6) / .4, 0, 1); return np.where(s > 0, m * (1 - s) + np.maximum(m, q) * s, m)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); m = mur(f'{MID}/g_an_1224.jpg'); c = crw(f'{MID}/crw_atual.jpg'); g = junta(m, c); np.save(f'{OUT}/calor_1224.npy', g.astype(np.float16)); print(g.shape, g.max(), (g > 3).mean())
    v = cv2.resize(g, (1800, 900), interpolation=cv2.INTER_AREA); im = cv2.applyColorMap(np.clip(v / 5.3 * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO); cv2.imwrite('/tmp/calor.jpg', im); n = g[int((90 - 5) / 180 * 3600):int(95 / 180 * 3600), int((-170 + 270) / 360 * 7200):int((-120 + 270) / 360 * 7200)]; print('media Nino 3.4 lida no mapa:', round(float(n.mean()), 2))
