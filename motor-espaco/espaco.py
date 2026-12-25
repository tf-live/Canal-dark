"""Ponte Python <-> espaco.c: camera, ceu, malhas, fogo, fumaca e acabamento."""
import ctypes as C, os, subprocess, math
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__))
def _lib():
    so, src = os.path.join(AQ, 'libespaco.so'), os.path.join(AQ, 'espaco.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, src, '-lm'])
    return C.CDLL(so)
L = _lib(); f = C.c_float; i32 = C.c_int32; dbl = C.c_double
P = lambda a: a.ctypes.data_as(C.c_void_p)
class Mat(C.Structure): _fields_ = [('cor', f * 3), ('rug', f), ('metal', f), ('emi', f), ('tipo', i32), ('par', f * 9)]
class Inst(C.Structure): _fields_ = [('malha', i32), ('m', f * 12), ('par', f * 8), ('semsombra', i32), ('oculta', i32), ('pad', i32)]
class Quadro(C.Structure):
    _fields_ = [('cam', f * 3), ('r', f * 3), ('u', f * 3), ('f', f * 3), ('k', f), ('asp', f), ('sol', f * 3), ('csol', f * 3), ('zen', f * 3), ('hor', f * 3), ('amb', f * 3), ('fogd', f), ('fogmax', f), ('tempo', f), ('exp', f),
                ('sm', f * 12), ('smtam', f), ('tem_sm', i32), ('fundo', i32), ('nluz', i32), ('luz', (f * 8) * 8), ('nuv', f * 12), ('chao', f * 16), ('terra', dbl * 16), ('ttex', i32 * 8), ('trec', f * 8), ('estrela', f)]
L.e_cor.restype = C.c_void_p; L.e_prof.restype = C.c_void_p
L.e_final.argtypes = [C.c_void_p, C.c_void_p, C.c_int, C.c_int, f, f, f, f, C.c_int, f, f, C.c_void_p]; L.e_reduz.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int, f, C.c_void_p]
L.e_tufos.argtypes = [C.c_void_p, C.c_void_p, C.c_int, f, f, f, f]; L.e_plumas.argtypes = [C.c_void_p, C.c_void_p, C.c_int]
def lin(c):
    if isinstance(c, str): c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
_nm = [0]; MATS = {}
def material(nome, cor, rug=.5, metal=0., emi=0., tipo=0, par=()):
    m = Mat(); m.cor[:] = [float(x) for x in (lin(cor) if isinstance(cor, str) else cor)]; m.rug, m.metal, m.emi, m.tipo = rug, metal, emi, tipo
    for k, v in enumerate(par): m.par[k] = float(v)
    i = MATS.get(nome, _nm[0]); L.e_mat(i, C.byref(m)); 
    if nome not in MATS: MATS[nome] = i; _nm[0] += 1
    return i
def textura(img):
    img = np.ascontiguousarray(img, np.uint8); 
    if img.ndim == 2: img = img[..., None]
    return L.e_tex(P(img), img.shape[1], img.shape[0], img.shape[2])
def malha(g):
    p, n, a, t, m = [np.ascontiguousarray(x, d) for x, d in zip(g, (np.float32, np.float32, np.float32, np.int32, np.int32))]
    return L.e_malha(len(p), P(p), P(n), P(a), len(t), P(t), P(m))
un = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-12)
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = x, y, z; return m
def R(eixo, graus):
    a = math.radians(graus); c, s = math.cos(a), math.sin(a); e = un(dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)).get(eixo, eixo) if isinstance(eixo, str) else eixo); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); m = np.eye(4); m[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K; return m
def S(k): m = np.eye(4); m[0, 0], m[1, 1], m[2, 2] = (k, k, k) if np.isscalar(k) else k; return m
def olha(eixo_y, frente=(1, 0, 0)):
    """matriz que leva o eixo +y do modelo para eixo_y"""
    y = un(eixo_y); x = np.array(frente, float); x = x - (x @ y) * y; x = un(x); z = np.cross(x, y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, y, z; return m
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
mix = lambda a, b, t: np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t
class Tela:
    def __init__(s, w=1920, h=1080):
        s.w, s.h = w, h; L.e_ini(w, h); s.cor = np.ctypeslib.as_array(C.cast(L.e_cor(), C.POINTER(f)), (h, w, 4)); s.prof = np.ctypeslib.as_array(C.cast(L.e_prof(), C.POINTER(f)), (h, w)); s.q = Quadro(); s.zera()
    def zera(s):
        s.inst = []; s.plumas = []; s.tufos = []; s.luzes = []; q = s.q; q.nluz = 0; q.fundo = 0; q.tem_sm = 0; q.nuv[:] = [0] * 12; q.chao[:] = [-1] + [0] * 15; q.chao[4] = -1; q.estrela = 1.; q.ttex[:] = [-1] * 8; q.terra[14] = 1.; q.terra[15] = 1.
        s.ceu(); s.tempo = 0
    def ceu(s, sol=(-.635, .438, .635), csol=(3.3, 2.95, 2.45), zen=(.13, .30, .74), hor=(.60, .78, 1.02), amb=(.34, .31, .26), fogd=16000., fogmax=.96, exp=.62):
        q = s.q; q.sol[:] = un(sol); q.csol[:] = csol; q.zen[:] = zen; q.hor[:] = hor; q.amb[:] = amb; q.fogd, q.fogmax, q.exp = fogd, fogmax, exp
    def camera(s, olho, alvo, fov=35., rolo=0., cima=(0, 1, 0)):
        o = np.array(olho, float); fr = un(np.array(alvo, float) - o); r = un(np.cross(fr, cima)); u = np.cross(r, fr)
        if rolo: a = math.radians(rolo); r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
        q = s.q; q.cam[:] = o; q.r[:] = r; q.u[:] = u; q.f[:] = fr; q.k = 1 / math.tan(math.radians(fov) / 2); q.asp = s.w / s.h; s.olho = o; s.eixos = (r, u, fr)
    def projeta(s, p):
        d = np.asarray(p, float) - s.olho; r, u, fr = s.eixos; z = d @ fr; return ((d @ r) / z * s.q.k / s.q.asp * .5 + .5) * s.w, (.5 - (d @ u) / z * s.q.k * .5) * s.h, z
    def sombra(s, centro, raio, tam=3072):
        q = s.q; d = np.array(q.sol[:], float); up = np.array([0, 1, 0.]) if abs(d[1]) < .95 else np.array([1., 0, 0]); r = un(np.cross(up, d)); u = np.cross(d, r); k = tam / (2 * raio); c = np.array(centro, float); m = np.zeros((3, 4)); m[0, :3] = r * k; m[0, 3] = tam / 2 - r @ c * k; m[1, :3] = u * k; m[1, 3] = tam / 2 - u @ c * k; m[2, :3] = d; m[2, 3] = -d @ c; q.sm[:] = m.astype(np.float32).ravel(); q.smtam = tam; q.tem_sm = 1
    def poe(s, m, M=None, par=None, semsombra=0):
        i = Inst(); i.malha = m; i.m[:] = (np.eye(4) if M is None else M)[:3].astype(np.float32).ravel(); i.semsombra = semsombra
        if par:
            for k, v in (par.items() if isinstance(par, dict) else enumerate(par)): i.par[k] = float(v)
        s.inst.append(i); return i
    def luz(s, p, cor, raio, fum=1.): s.luzes.append(list(np.asarray(p, float)) + list(cor) + [raio, fum])
    def pluma(s, o, d, r0, abre, comp, inten, nucleo=(1., .82, .55), borda=(1., .42, .16), passo=8., mach=0., nesc=6., vel=6., sem=0., ruido=.6, chato=1., frio=0.): s.plumas.append(list(o) + list(un(d)) + [r0, abre, comp, inten] + list(nucleo) + list(borda) + [passo, mach, nesc, vel, sem, ruido, chato, frio])
    def desenha(s, bloom=.055, sat=1.06, con=.10, grao=.012, vin=.16, ks=.55, ksol=1.0, kceu=1., det=.55, semente=None, lim=1.1, cru=False):
        q = s.q; q.tempo = s.tempo; lz = s.luzes[:8]; q.nluz = len(lz)
        for a, l in enumerate(lz): q.luz[a][:] = l
        I = (Inst * max(len(s.inst), 1))(*s.inst); L.e_quadro(C.byref(q), I, len(s.inst))
        if s.plumas: a = np.ascontiguousarray(s.plumas, np.float32); L.e_plumas(C.byref(q), P(a), len(a))
        if len(s.tufos): a = np.ascontiguousarray(np.concatenate([np.atleast_2d(t) for t in s.tufos]), np.float32); L.e_tufos(C.byref(q), P(a), len(a), ks, ksol, kceu, det)
        return s.acaba(bloom, sat, con, grao, vin, semente, lim) if not cru else None
    def acaba(s, bloom=.055, sat=1.06, con=.10, grao=.012, vin=.16, semente=None, lim=1.1):
        b = np.empty((s.h // 4, s.w // 4, 3), np.float32); L.e_reduz(P(s.cor), s.w, s.h, 4, lim, P(b)); e = min(s.h, s.w) / 1080; bl = cv2.GaussianBlur(b, (0, 0), 3 * e); p = cv2.resize(b, (s.w // 16, s.h // 16), interpolation=cv2.INTER_AREA); m1 = cv2.GaussianBlur(p, (0, 0), 3.2 * e); m2 = cv2.GaussianBlur(p, (0, 0), 11 * e); bl = bl + cv2.resize(m1 * 1.1 + m2 * .8, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR); bl = np.ascontiguousarray(bl, np.float32)
        o = np.empty((s.h, s.w, 3), np.uint8); L.e_final(P(s.cor), P(bl), b.shape[1], b.shape[0], s.q.exp, bloom * 8, vin, grao, int(semente if semente is not None else round(s.tempo * 997)), sat, con, P(o)); return o
