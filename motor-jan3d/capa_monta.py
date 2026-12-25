import os, sys; V_ = sys.argv[1]; os.environ['VIDEO'] = V_; sys.argv = ['x', 'nada']; sys.path.insert(0, '/home/claude/factory/jan3d')
import gk as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
CP = '/home/claude/work/jan3d/capas'
def bon(arq, x, y, e, espelha=False, contorno=14):
    """personagem recortado, com contorno branco e sombra"""
    q = cv2.imread(f'{CP}/{arq}.png', -1); q = q[:, ::-1] if espelha else q; ys, xs = np.where(q[..., 3] > 8); q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; q = cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); m_ = contorno + 30; q = cv2.copyMakeBorder(q, m_, m_, m_, m_, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = q[..., 3]; g = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * contorno + 1,) * 2)), (0, 0), 1.4); k = a.astype(np.float32)[..., None] / 255; cor_ = q[..., :3][..., ::-1].astype(np.float32) + 255 * (g[..., None] / 255. - k).clip(0, 1); sp = np.dstack([cor_.clip(0, 255).astype(np.uint8), np.maximum(g, a)]); return lambda im: cola(im, sombra2(sp, dy=10, s=18, f=.5), x, y - sp.shape[0] / 2 + m_, 1.)
def tx(t, tam, co, x, y, giro=0.): sp = G.titulo(t, tam, co, '#12091f', w=tam * .20); return lambda im: cola(im, sombra2(sp, dy=9, s=12, f=.55), x, y, 1., giro)
def cartao(f, x, y, giro): sp = np.dstack([f, np.full(f.shape[:2], 255, np.uint8)]); sp = cv2.copyMakeBorder(sp, 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=(255, 255, 255, 255)); sp = cv2.copyMakeBorder(sp, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); return lambda im: cola(im, sombra2(sp, dy=12, s=16, f=.55), x, y, 1., giro)
def vin(im, f=.5): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .72)); return np.clip(im * (1 - f * np.clip(d - .45, 0, 1))[..., None], 0, 255).astype(np.uint8)
def salva(im, n): im = np.ascontiguousarray(im); cv2.imwrite(f'{CP}/{n}.jpg', im[..., ::-1], [1, 92, 2, 1]); print(n, os.path.getsize(f'{CP}/{n}.jpg') // 1024, 'KB')
if V_ == 'bichos':
    p_ = pergaminho(1).copy(); p_ = Tinta('gal_1847', 960, 500, 900, -9., 1.)(p_, 5.)[40:1010, 520:1400]; p_ = cv2.resize(p_, (400, 441), interpolation=cv2.INTER_AREA)
    b = FotoK('gal_b', (0, .56, .46, 1.12))(0.); b = vin(cv2.LUT(b, np.clip((np.arange(256) / 255.) ** .80 * 255, 0, 255).astype(np.uint8)), .45); im = np.ascontiguousarray(b.copy())
    for f in (cartao(p_, 800, 285, -6), tx('1648', 84, '#ffffff', 800, 500, -6), bon('tico_a', 330, 1080, .92), tx('358 ANOS', 232, '#ffd02e', 1255, 775), tx('ESCONDIDO', 172, '#ffffff', 1255, 965)): im = f(im)
    salva(im, 'capa-bichos')
else:
    b = Luaz_ = None
    lua = cv2.imread(acha_midia('lua_a'))[..., ::-1]; k = 1180 / lua.shape[0]; lua = cv2.resize(lua, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); b = np.zeros((H, W, 3), np.uint8); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(xx - 561, yy - 523); b[:] = (12, 14, 44); b = np.clip(b + (np.exp(-np.maximum(d - 512, 0) / 260.) * .55)[..., None] * np.array((96, 88, 190), np.float32), 0, 255).astype(np.uint8); g = np.random.default_rng(3); [cv2.circle(b, (int(g.uniform(0, W)), int(g.uniform(0, H))), int(g.integers(1, 4)), tuple(int(v) for v in np.array((200, 210, 245)) * g.uniform(.3, 1)), -1, cv2.LINE_AA) for _ in range(240)]
    x0, y0 = 560 - lua.shape[1] // 2, 520 - lua.shape[0] // 2; q = np.zeros((H, W, 3), np.uint8); X0, Y0 = max(0, x0), max(0, y0); q[Y0:min(H, y0 + lua.shape[0]), X0:min(W, x0 + lua.shape[1])] = lua[Y0 - y0:min(H, y0 + lua.shape[0]) - y0, X0 - x0:min(W, x0 + lua.shape[1]) - x0]; q = np.clip((q.astype(np.float32) / 255) ** .60 * np.array((1.16, 1.07, .86)) * 255, 0, 255).astype(np.uint8); mk = np.zeros((H, W), np.uint8); cv2.circle(mk, (561 * 8, 523 * 8), int(1180 * .4335 * 8), 255, -1, cv2.LINE_AA, 3); mk = cv2.GaussianBlur(mk, (0, 0), 2)[..., None] / 255.; im = np.ascontiguousarray((b * (1 - mk) + q * mk).astype(np.uint8))
    import f_c
    im = f_c.Confete(0., 90)(im, 1.25)
    for f in (bon('lua_b', 480, 1080, .98), tx('QUEM MANDA', 134, '#ffffff', 1390, 150), tx('É A LUA', 236, '#ffd02e', 1390, 345)): im = f(im)
    im = cola(im, G.folha('FEVEREIRO', '29', 'Carnaval de 2028', '#c2185b'), 1390, 790, 1.18, 4); salva(im, 'capa-carnaval')
