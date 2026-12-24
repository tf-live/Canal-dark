"""Capas do video da Starship (1920x1080 e 1280x720)."""
import sys, os; ARG = sys.argv[1:]; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme_star as V
from filme_star import *
def sai(nome, im): cv2.imwrite(f'{SD}/capa_{nome}_1080.png', im[..., ::-1]); s = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{SD}/capa_{nome}.jpg', s[..., ::-1], [1, 93]); print(nome, os.path.getsize(f'{SD}/capa_{nome}.jpg') // 1024, 'KB', flush=True)
def cor_viva(im, s=1.22, c=1.10): h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * s, 0, 255); o = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32); return np.clip((o - 128) * c + 128 + 4, 0, 255).astype(np.uint8)
def nave(tau=-1.1, cam=None, fogo=True):
    q = Q(0, 2); e = c_captura_nave(q, tau, cam or Cam((0, (40, 72, 58), (-7, 96, 0), 50), (2, (40, 72, 58), (-7, 96, 0), 50)), luz=TARDE, treme=0); return cor_viva(e(0.), 1.25, 1.12)
def titulo(im, t, x, y, tam, co='#ffd02e', giro=-3): return Cm.cola(im, G.titulo(t, tam, co, '#120c26'), x, y, 1., giro)
def seta(im, p0, p1, p2, co=(255, 48, 40), w=30):
    """seta curva grossa, com contorno branco"""
    t = np.linspace(0, 1, 60)[:, None]; P_ = (1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t ** 2 * np.array(p2); d = P_[-1] - P_[-6]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); tip = P_[-1] + d * 62; hd = np.array([tip, P_[-1] + n * 62 - d * 14, P_[-1] - n * 62 - d * 14])
    for ex, c in ((14, (255, 255, 255)), (0, co)): cv2.polylines(im, [np.round(P_ * 8).astype(np.int32)], False, c, w + ex, cv2.LINE_AA, 3); h_ = hd + (hd - hd.mean(0)) / np.linalg.norm(hd - hd.mean(0), axis=1)[:, None] * ex * 1.15; cv2.fillPoly(im, [np.round(h_ * 8).astype(np.int32)], c, cv2.LINE_AA, 3)
    return im
def junta(a, b, xt, xb, larg=14, co=(255, 255, 255)):
    """dois quadros com corte inclinado"""
    m_ = np.zeros((H, W), np.uint8); cv2.fillPoly(m_, [np.array([(xt, 0), (W, 0), (W, H), (xb, H)], np.int32)], 255, cv2.LINE_AA); k = (m_ / 255.)[..., None]; o = (a * (1 - k) + b * k).astype(np.uint8); cv2.line(o, (xt, -5), (xb, H + 5), co, larg, cv2.LINE_AA); return o
def noite_(camera, luz, menos=()):
    q = Q(0, 3); c = cl((0, *camera), (3.1, *camera)); al = np.array([-.6, 6., -9.]); g = FT._gente_rua(q, c, al, 180, menos=menos); return cor_viva(ToonCeu(Plano(FT.RUA(), g, c, q.dur, **NOITE_R), LuzNoCeu(lambda t: luz))(1.2), 1.15, 1.08)
def a():
    """a luz que o povo filmou x a nave na garra da torre"""
    n = noite_(((.55, .60, 4.0), (1.05, 2.55, -4), 46), (-14, 27.5, 52, -8, 1.9)); n = np.roll(n, 0, 1); b = nave(-1.0, Cam((0, (44, 66, 60), (-30, 97, 0), 46), (2, (44, 66, 60), (-30, 97, 0), 46))); im = junta(n, b, 1010, 860); cv2.imwrite('/tmp/f/cn.jpg', n[..., ::-1]); cv2.imwrite('/tmp/f/cb.jpg', b[..., ::-1]); return im
def b():
    """apresentador em choque com a nave agarrada"""
    b = nave(-.9, Cam((0, (44, 66, 60), (-36, 97, 0), 46), (2, (44, 66, 60), (-36, 97, 0), 46))); q = Q(0, 2); c = cl((0, (.52, 1.00, 1.75), (.50, .985, 0), 27), (2.1, (.52, 1.00, 1.75), (.50, .985, 0), 27)); x = ator('apresentador', (.02, .02), 2., 14, 'escuta', jeito='nervoso', olha=(1.6, 1.3, .9), seed=4, expr=[(0, dict(BRW_Surprised=1.2, EYE_Surprised=1., MTH_O=.35, MTH_A=.95))], acoes=[P.cabeca(-1, 9)])
    return Sobre(lambda t: b, Plano(None, [x], c, 2., **INTERNO))(1.).copy()
def bola(im, foto, cx, cy, r, zoom=1., ox=0, oy=0):
    """foto redonda com borda vermelha e branca"""
    h_, w_ = foto.shape[:2]; k = 2 * r / (h_ * zoom); f = cv2.resize(foto, None, fx=k * 1., fy=k * 1., interpolation=cv2.INTER_AREA) if k < 1 else cv2.resize(foto, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR); X, Y = int(f.shape[1] / 2 + ox - r), int(f.shape[0] / 2 + oy - r); f = f[max(0, Y):max(0, Y) + 2 * r, max(0, X):max(0, X) + 2 * r]
    m_ = np.zeros((H, W), np.uint8); cv2.circle(m_, (cx, cy), r, 255, -1, cv2.LINE_AA); t = np.zeros_like(im); y0, x0 = cy - r, cx - r; t[y0:y0 + f.shape[0], x0:x0 + f.shape[1]] = f; a_ = (m_ / 255.)[..., None]; sb = cv2.GaussianBlur(m_, (0, 0), 16)[..., None] / 255. * .55; im = (im * (1 - sb)).astype(np.uint8); im = (im * (1 - a_) + t * a_).astype(np.uint8); cv2.circle(im, (cx, cy), r + 9, (255, 255, 255), 10, cv2.LINE_AA); cv2.circle(im, (cx, cy), r + 1, (255, 48, 40), 13, cv2.LINE_AA); return im
def c():
    """apresentador em choque + nave na garra + a luz do ceu na bolinha"""
    k_ = ((46, 58, 64), (3, 90, 0), 51); b_ = nave(-.95, Cam((0, *k_), (2, *k_))); q = Q(0, 2); c = cl((0, (.60, 1.00, 1.78), (.58, .985, 0), 27), (2.1, (.60, 1.00, 1.78), (.58, .985, 0), 27)); x = ator('apresentador', (.02, .02), 2., 14, 'escuta', jeito='nervoso', olha=(1.6, 1.3, .9), seed=4, expr=[(0, dict(BRW_Surprised=1.2, EYE_Surprised=1., MTH_O=.35, MTH_A=.95))], acoes=[P.cabeca(-1, 9)])
    im = Sobre(lambda t: b_, Plano(None, [x], c, 2., **INTERNO))(1.).copy(); n = noite_(((.55, .60, 4.2), (1.05, 3.35, -4), 48), (-10, 33.0, 62, -14, 1.55)); cv2.imwrite('/tmp/f/cn.jpg', n[..., ::-1]); im = bola(im, n, 1640, 268, 232, .96, -10, 10); im = seta(im, (1420, 350), (1270, 470), (1130, 385)); cv2.imwrite(SD + '/capa_base.png', im[..., ::-1]); return im
if __name__ == '__main__':
    for n in (ARG or ['a', 'b']): sai(n, globals()[n]())
