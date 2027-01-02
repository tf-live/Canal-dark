"""Prepara o terreno da maquete: relevo de verdade (Copernicus, 30 m) com detalhe fino sintetico por cima e a cor do satelite (Sentinel-2).
Saida em dados/: perto.bin (alturas float32, N x N), longe.bin, perto.jpg, longe.jpg, terreno.json
Sistema: x = leste, n = norte, em metros a partir do centro do pedido; altura em metros menos 900."""
import json, sys, numpy as np, cv2
T2 = '/home/claude/work/fordow/terreno2/'; T1 = '/home/claude/work/fordow/terreno/'; SAI = 'dados/'
LOCAL = sys.argv[1] if len(sys.argv) > 1 else 'fordow'; PX = LOCAL == 'pickaxe'; PK = '/home/claude/work/fordow/pickaxe/'; PRE = 'p_' if PX else ''
FOTO = PK + 'agora_2026-12-11.png' if PX else T1 + 'nov26_2026-11-12.png'
z = np.load((PK if PX else T2) + 'relevo.npz')['z'].astype('float32'); c = z.shape[0] // 2
# emenda das duas folhas do relevo (51 graus leste): refaz 5 colunas por interpolacao
a, b = c + 36, c + 41
if not PX:
    for k in range(a + 1, b): u = (k - a) / (b - a); z[:, k] = z[:, a] * (1 - u) + z[:, b] * u
    z[:, a - 3:b + 4] = cv2.GaussianBlur(z, (0, 0), 1.0)[:, a - 3:b + 4]
z = cv2.GaussianBlur(z, (0, 0), .6)
H0 = 1350. if PX else 900.
rng = np.random.default_rng(7)
def ruido(n, lado, comp, oit=5, crista=False, sem=0):
    """ruido fractal: lado em metros, comp = comprimento de onda da primeira oitava"""
    r = np.random.default_rng(sem); o = np.zeros((n, n), 'float32'); am = 1.; tot = 0
    for k in range(oit):
        m = max(4, int(round(lado / (comp / 2 ** k))) + 3); g = r.normal(size=(m, m)).astype('float32'); q = cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC)
        q = (1 - np.abs(q) * 1.1) if crista else q; o += q * am; tot += am; am *= .52
    return o / tot
def amostra(campo, cx, cn, lado, n, passo=10., inter=cv2.INTER_CUBIC):
    """recorta um quadrado (centro cx, cn; lado em m) do campo de 10 m e amostra em n x n"""
    cc = campo.shape[0] / 2; s = lado / n; xs = (cx - lado / 2 + (np.arange(n) + .5) * s) / passo + cc - .5; ys = -(cn + lado / 2 - (np.arange(n) + .5) * s) / passo + cc - .5
    mx, my = np.meshgrid(xs.astype('float32'), ys.astype('float32')); return cv2.remap(campo, mx, my, inter, borderMode=cv2.BORDER_REPLICATE)
def sombra(h, s, az=162, el=34, k=1.):
    gy, gx = np.gradient(h * k, s); nx, ny, nz = -gx, gy, np.ones_like(h); q = np.sqrt(nx * nx + ny * ny + 1); a, e = np.radians(az), np.radians(el)
    return (nx * np.sin(a) * np.cos(e) + ny * np.cos(a) * np.cos(e) + nz * np.sin(e)) / q
def cor(img):
    """cor de satelite mais natural: tira o excesso de laranja e assenta o contraste"""
    f = (img[..., ::-1].astype('float32') / 255) ** 2.2; l = f @ np.array([.2126, .7152, .0722], 'float32'); f = l[..., None] + (f - l[..., None]) * .62
    f = f * np.array([.96, 1.0, 1.08], 'float32'); return np.clip(f, 0, 1)
CX, CN, LADO = (-350., -350., 3600.) if PX else (260., -90., 3200.)
def perto(ntex=4096, nmalha=480):
    s = LADO / ntex; h = amostra(z, CX, CN, LADO, ntex) - H0
    d = cv2.GaussianBlur(h, (0, 0), 12 / s); gy, gx = np.gradient(d, s); inc = np.clip(np.sqrt(gx ** 2 + gy ** 2), 0, .9)
    fino = ruido(ntex, LADO, 90, 6, True, 3) * 5.5 * np.clip(inc * 2.2, .04, 1.1) + ruido(ntex, LADO, 22, 5, False, 5) * .9 * np.clip(inc * 1.6 + .12, 0, 1)
    fino -= cv2.GaussianBlur(fino, (0, 0), 70 / s); hh = h + fino
    im = cv2.imread(FOTO); n10 = im.shape[0]
    f = cor(im); base = np.stack([amostra(f[..., k].copy(), CX, CN, LADO, ntex) for k in range(3)], -1)
    # realca o que o satelite ja mostra (ravinas de 10 m) e soma a sombra do detalhe fino, com o sol na mesma direcao da foto
    bl = cv2.GaussianBlur(base, (0, 0), 26 / s); base = np.clip(bl + (base - bl) * 1.10, 0.02, 1); base = base + .030 * np.exp(-base.mean(-1, keepdims=True) / .05)   # levanta a sombra dura da foto de inverno
    sg, sf = sombra(h, s), sombra(hh, s); r = np.clip(sf / np.maximum(sg, .16), .45, 1.8); oc = np.clip(1 + (hh - cv2.GaussianBlur(hh, (0, 0), 5 / s)) * .16, .6, 1.25)
    gr = 1 + ruido(ntex, LADO, 9, 4, False, 11)[..., None] * .10; t = base * (r * oc)[..., None] * gr
    t = np.clip(t * 1.30, 0, 1) ** (1 / 2.2); cv2.imwrite(SAI + PRE + 'perto.jpg', (t[..., ::-1] * 255).astype('uint8'), [1, 91])
    m = cv2.resize(hh, (nmalha, nmalha), interpolation=cv2.INTER_AREA); m.astype('<f4').tofile(SAI + PRE + 'perto.bin'); return m
def longe(ntex=2048, nmalha=300):
    L = 9900. if PX else 11900.; h = amostra(z, 0, 0, L, nmalha) - H0; h.astype('<f4').tofile(SAI + PRE + 'longe.bin'); im = cv2.imread(FOTO); f = cor(im)   # a foto cobre 10 km; o resto repete a borda
    t = np.stack([amostra(f[..., k].copy(), 0, 0, L, ntex) for k in range(3)], -1); t = np.clip(t * 1.30, 0, 1) ** (1 / 2.2); cv2.imwrite(SAI + PRE + 'longe.jpg', (t[..., ::-1] * 255).astype('uint8'), [1, 90]); return L, nmalha
if __name__ == '__main__':
    m = perto(); L, nl = longe(); json.dump({'cx': CX, 'cn': CN, 'lado': LADO, 'n': m.shape[0], 'longe_lado': L, 'longe_n': nl, 'h0': H0}, open(SAI + PRE + 'terreno.json', 'w')); print(m.min(), m.max())
