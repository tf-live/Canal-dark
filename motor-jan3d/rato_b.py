"""Planos do rato-candango em 3D (nao existe foto livre dele vivo): boneco de vinil em cima de foto de 1959."""
import os; os.environ['VIDEO'] = 'bichos'
from cena import *
import bichinho as Bi
from fb import p, t0, t1
q_ = lambda t: round(t * FPS) / FPS
R = {k: (q_(a), q_(b)) for k, (a, b) in dict(r01=(p(52, 'apareceram') - .15, p(52, 'Coletaram') - .12), r02=(p(52, 'Coletaram') - .12, t0(53) - .20), r03=(t0(53) - .20, p(53, 'Juscelino', 2) - .15), r06=(p(55, 'ratinho') - .20, t0(56) - .18), r07=(p(56, 'O') - .20, t0(57) - .30)).items()}
class CenaRato(Cena):
    """lotes(t) -> [(x, z, giro, escala, sobe)] ; o fundo e mais nitido; sombra de contato no chao"""
    def __init__(s, nome, dur, cam, ratos, foto, rec=(.5, .5, 1.1), borra=3., luz='ocaso', clara=.9, tinge=(1.1, .95, .76), alfa=None, chao=None): s.nome, s.dur, s.cam, s.r, s.par, s.conf = nome, dur, cam, ratos, .05, 0; s.f = (foto, rec, borra, clara, tinge); s.bg = None; s.nt = lambda k, t: math.sin(t * 1.3 + k) * .6 + math.sin(t * 2.7 + k * 2.1) * .4; s.l = Bi.rato(); s.luz = LUZ[luz]; s.al = alfa; s.at = []
    def quadro(s, Tv, t):
        b = s.paisagem(t, Tv.w, Tv.h); o, al, fv = s.cam(t); o = np.array(o, float); rs = s.r(t); lo = [Bi.poe(s.l, x, y, z, g, e) for x, z, g, e, y in rs]; ce = np.mean([[x, .08 * e, z] for x, z, g, e, y in rs], 0); ra = max(.30, float(max(np.hypot(x - ce[0], z - ce[2]) + .3 * e for x, z, g, e, y in rs))); im, a = Bi.desenha(Tv, lo, o, al, fv, s.luz, raio=ra, centro=ce); m_ = np.zeros((Tv.h // 2, Tv.w // 2), np.float32)
        for x, z, g, e, y in rs:
            an = np.linspace(0, 2 * np.pi, 40, endpoint=False); c, sn = math.cos(math.radians(g)), math.sin(math.radians(g)); lx, lz = .120 * e * np.cos(an) - .01 * e, .062 * e * np.sin(an); q = Tv.projeta(np.stack([x + lx * c + lz * sn, 0 * lx, z - lx * sn + lz * c], 1)); cv2.fillConvexPoly(m_, np.round(q[:, :2] / 2 * 8).astype(np.int32), 1., cv2.LINE_AA, 3)
        k = Tv.h / 1080; m_ = .62 * cv2.GaussianBlur(m_, (0, 0), 9 * k) + .28 * cv2.GaussianBlur(m_, (0, 0), 30 * k); f = 1. if s.al is None else float(s.al(t)); m_ = cv2.resize(m_, (Tv.w, Tv.h), interpolation=cv2.INTER_LINEAR); sh = 255 - (np.clip(m_ * f, 0, .9) * 255).astype(np.uint8); b = cv2.multiply(b, cv2.merge([sh] * 3), scale=1 / 255.)
        if f < 1: a = cv2.convertScaleAbs(a, alpha=f); im = cv2.convertScaleAbs(im, alpha=f)
        k_ = 255 - a; return cv2.add(cv2.multiply(b, cv2.merge([k_, k_, k_]), scale=1 / 255.), im)
def pulinho(t, v=4.2, h=.016): return h * abs(math.sin(t * v * math.pi / 2))
PR = {}
def rp(f): PR[f.__name__] = f; return f
dq = lambda n: R[n][1] - R[n][0]
@rp
def r01():
    d = dq('r01'); cam = D.caminho([(0, (.02, .20, 1.02), (.0, .105, 0), 27), (d, (.05, .18, .86), (.02, .10, 0), 27)])
    def ra(t): u = min(1., t / 1.5); e = 1 - (1 - u) ** 2; x = -.62 + .60 * e; an = u < 1; return [(x, 0., (-16 + 5 * math.sin(t * 1.7)) if not an else -4 * math.sin(t * 9), 1., pulinho(t) if an else .0012 * math.sin(t * 13))]
    return CenaRato('r01', d, cam, ra, 'bsb_g', (.5, .62, 1.2), borra=5.)
@rp
def r02():
    d = dq('r02'); cam = D.caminho([(0, (.0, .80, 2.35), (0, .05, -.05), 27), (d, (.0, .76, 2.20), (0, .05, -.05), 27)]); r = np.random.default_rng(2); P_ = [(-.74 + .37 * i + r.uniform(-.02, .02), .20, r.uniform(-25, 25) + (180 if i % 2 else 0)) for i in range(5)] + [(-.56 + .37 * i + r.uniform(-.02, .02), -.26, r.uniform(-25, 25) + (180 if i % 2 == 0 else 0)) for i in range(4)]
    def ra(t): o = [(x, z, g + 3 * math.sin(t * 2 + i), min(1., max(.02, (t - .08 * i + .12) / .16)) * .86, .0012 * math.sin(t * 13 + i)) for i, (x, z, g) in enumerate(P_)]; return [q for q in o if q[3] > .05]
    return CenaRato('r02', d, cam, ra, 'bsb_g', (.5, .66, 1.25), borra=5.)
@rp
def r03():
    d = dq('r03'); cam = D.caminho([(0, (-.16, .20, .98), (-.115, .095, 0), 25), (d, (-.08, .17, .86), (-.105, .092, 0), 25)]); return CenaRato('r03', d, cam, lambda t: [(.0, 0., -26 + 40 * t / d, 1., .0012 * math.sin(t * 13))], '_mesa', (.5, .5, 1.04), borra=5., luz='dia', clara=.92, tinge=(1., 1., 1.))
@rp
def r06():
    d = dq('r06'); cam = D.caminho([(0, (.03, .19, .98), (.0, .10, 0), 26), (d, (.0, .19, 1.10), (.0, .10, 0), 26)]); a, b = p(55, 'construiu') - R['r06'][0] - .3, p(55, 'não') - R['r06'][0] + .15; return CenaRato('r06', d, cam, lambda t: [(.0, 0., -22, 1., .001 * math.sin(t * 13))], 'cer_a', (.42, .55, 1.2), borra=4., luz='ocaso', clara=.85, tinge=(1., .96, .9), alfa=lambda t: 1 - suav((t - a) / (b - a)))
@rp
def r07():
    d = dq('r07'); cam = D.caminho([(0, (.0, .22, 1.05), (.0, .11, -.1), 26), (d, (.0, .26, 1.18), (.0, .11, -.2), 26)])
    def ra(t): u = max(0., t - .5) / (d - .5); return [(.06 * math.sin(u * 2), -.85 * u, 92 + 7 * math.sin(t * 5), 1., pulinho(t, 3.6) if t > .5 else 0.)]
    return CenaRato('r07', d, cam, ra, 'cer_a', (.5, .52, 1.15), borra=4., luz='ocaso', clara=.72, tinge=(1., .95, .9))
if __name__ == '__main__': main(PR)
