"""Ponte Python <-> renderizador em C (motor3d.c)."""
import ctypes as C, os, subprocess, math
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__))
def _lib():
    so = os.path.join(AQ, 'libm3d.so'); src = os.path.join(AQ, 'motor3d.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, src, '-lm'])
    return C.CDLL(so)
L = _lib()
f32 = C.c_float
class Mat(C.Structure):
    _fields_ = [('cor', f32 * 4), ('sombra', f32 * 3), ('rim', f32), ('spec', f32), ('specpow', f32), ('emi', f32), ('cont', f32), ('contcor', f32 * 3), ('corte', f32), ('recebe', f32), ('rampa0', f32), ('rampa1', f32), ('pele', f32),
                ('tex', C.c_int32), ('dupla', C.c_int32), ('camada', C.c_int32), ('semluz', C.c_int32), ('projeta', C.c_int32), ('texemi', C.c_int32), ('fundo', C.c_int32), ('pad', C.c_int32)]
class Quadro(C.Structure):
    _fields_ = [('vp', f32 * 16), ('cam', f32 * 3), ('L', f32 * 3), ('lc', f32 * 3), ('ceu', f32 * 3), ('chao', f32 * 3), ('sm', f32 * 12), ('smtam', f32), ('smbias', f32), ('smraio', f32), ('rimc', f32 * 3), ('rimp', f32),
                ('fogc', f32 * 3), ('fog0', f32), ('fog1', f32), ('fogmax', f32), ('exp', f32), ('tem_sombra', C.c_int32), ('contorno', C.c_int32)]
P = lambda a: a.ctypes.data_as(C.c_void_p)
for n, r in (('r_cor', C.c_void_p), ('r_prof', C.c_void_p), ('r_nor', C.c_void_p), ('r_fcor', C.c_void_p), ('r_fluz', C.c_void_p), ('r_grp', C.c_void_p)): getattr(L, n).restype = r
L.r_final.argtypes = [C.c_void_p, C.c_int, f32, C.c_void_p]; L.r_ssao.argtypes = [C.c_void_p] * 4 + [f32] * 3
L.r_desenho.argtypes = [C.c_int, f32]; L.r_desenho.restype = None; L.r_tinta.argtypes = [f32] * 4; L.r_tinta.restype = None; L.r_pintura.argtypes = [C.c_int, f32]; L.r_pintura.restype = None
L.r_fundo_sombra.argtypes = [C.c_void_p] * 6 + [C.c_int, C.c_void_p, f32]; L.ao_vert.argtypes = [C.c_int, C.c_void_p, C.c_void_p, C.c_int, C.c_void_p, C.c_int, C.c_void_p, C.c_void_p, f32, C.c_int, C.c_void_p]

def lin(c):
    """cor sRGB 0..255 ou '#rrggbb' -> linear 0..1"""
    if isinstance(c, str): c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def textura(img):
    """imagem RGBA uint8 -> id no motor"""
    img = np.ascontiguousarray(img, np.uint8)
    if img.shape[2] == 3: img = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
    return L.tex_add(P(np.ascontiguousarray(img)), img.shape[1], img.shape[0])

def troca(i, img):
    """repinta uma textura que ja esta no motor (mesmo tamanho)"""
    L.tex_troca(i, P(np.ascontiguousarray(img, np.uint8)))

def material(tex=-1, cor=(1, 1, 1, 1), sombra=(.62, .47, .55), rim=.5, spec=0, specpow=30, emi=0, cont=.0016, contcor=(.22, .14, .16), corte=0, recebe=1, rampa=(-.12, .38), pele=0, dupla=0, camada=0, semluz=0, projeta=1, texemi=-1, fundo=0):
    m = Mat(); c = list(cor) + [1] * (4 - len(cor)); m.cor[:] = c; m.sombra[:] = sombra; m.rim = rim; m.spec = spec; m.specpow = specpow; m.emi = emi; m.cont = cont; m.contcor[:] = contcor; m.corte = corte; m.recebe = recebe; m.rampa0, m.rampa1 = rampa; m.pele = pele
    m.tex = tex; m.dupla = dupla; m.camada = camada; m.semluz = semluz; m.projeta = projeta; m.texemi = texemi; m.fundo = fundo; return m

class Tela:
    def __init__(s, w=1920, h=1080, ns=4, sm=2048):
        s.w, s.h, s.ns, s.sm = w, h, ns, sm; L.r_ini(w, h, ns, sm)
        s.cor = np.ctypeslib.as_array(C.cast(L.r_cor(), C.POINTER(f32)), (h, w, 4)); s.prof = np.ctypeslib.as_array(C.cast(L.r_prof(), C.POINTER(f32)), (h, w)); s.nor = np.ctypeslib.as_array(C.cast(L.r_nor(), C.POINTER(f32)), (h, w, 3))
        s.fcor = np.ctypeslib.as_array(C.cast(L.r_fcor(), C.POINTER(f32)), (h, w, 4)); s.fluz = np.ctypeslib.as_array(C.cast(L.r_fluz(), C.POINTER(f32)), (h, w, 4))
        s.grp = np.ctypeslib.as_array(C.cast(L.r_grp(), C.POINTER(C.c_uint8)), (h, w)); s.q = Quadro(); s.luz()
    def luz(s, dire=(-.45, .85, .75), cor=(1.12, 1.04, .94), ceu=(1.02, 1.06, 1.16), chao=(.78, .70, .66), rim=(1.0, .93, .8), rimp=3.2, exp=1.0):
        q = s.q; d = np.array(dire, float); d /= np.linalg.norm(d); q.L[:] = d; q.lc[:] = cor; q.ceu[:] = ceu; q.chao[:] = chao; q.rimc[:] = rim; q.rimp = rimp; q.exp = exp; q.contorno = 1; q.fogmax = 0
    def camera(s, olho, alvo, fov=24., rolo=0.):
        o = np.array(olho, float); a = np.array(alvo, float); f = a - o; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
        if rolo: c, sn = math.cos(rolo), math.sin(rolo); r, u = r * c + u * sn, u * c - r * sn
        k = 1 / math.tan(math.radians(fov) / 2); asp = s.w / s.h
        V = np.eye(4); V[0, :3] = r; V[1, :3] = u; V[2, :3] = f; V[:3, 3] = -V[:3, :3] @ o
        PR = np.zeros((4, 4)); PR[0, 0] = k / asp; PR[1, 1] = k; PR[2, 2] = 1; PR[3, 2] = 1
        vp = PR @ V; s.q.vp[:] = vp.astype(np.float32).ravel(); s.q.cam[:] = o; s.fy = k * s.h / 2; s.eixos = (o, r, u, f, k, asp)
        # (nx*w, ny*w, w, 1) -> mundo
        iv = np.zeros((3, 4)); iv[:, 0] = r * asp / k; iv[:, 1] = u / k; iv[:, 2] = f; iv[:, 3] = o; s.ivp = iv.astype(np.float32)
    def sombra(s, centro, raio, liga=1, bias=.006, maciez=3.2):
        d = np.array(s.q.L[:], float); up = np.array([0, 1, 0.]) if abs(d[1]) < .95 else np.array([1., 0, 0]); r = np.cross(up, d); r /= np.linalg.norm(r); u = np.cross(d, r); k = s.sm / (2 * raio); c = np.array(centro, float)
        m = np.zeros((3, 4)); m[0, :3] = r * k; m[0, 3] = s.sm / 2 - r @ c * k; m[1, :3] = u * k; m[1, 3] = s.sm / 2 - u @ c * k; m[2, :3] = d; m[2, 3] = -d @ c
        # z cresce na direcao da luz: quem tem z maior esta mais perto da luz
        s.q.sm[:] = m.astype(np.float32).ravel(); s.q.smbias = bias; s.q.smraio = maciez * s.sm / 2048 / raio * 1.2; s.q.tem_sombra = liga
    def desenha(s, lote, modo=0):
        """lote = dict(p,n,uv,ao,tri,tm,mats)"""
        a = lote; mats = (Mat * len(a['mats']))(*a['mats'])
        return L.r_quadro(C.byref(s.q), len(a['p']), P(a['p']), P(a['n']), P(a['uv']), P(a['ao']), len(a['tri']), P(a['tri']), P(a['tm']), mats, modo)
    def ssao(s, raio=.05, forca=.9):
        o = np.empty((s.h // 2, s.w // 2), np.float32); L.r_ssao(P(s.prof), P(s.nor), P(s.cor), P(o), raio, s.fy, forca); o = cv2.blur(o, (5, 5)); o = cv2.resize(o, (s.w, s.h), interpolation=cv2.INTER_LINEAR); return o
    def final(s, img=None, exp=None):
        a = s.cor if img is None else np.ascontiguousarray(img, np.float32); o = np.empty((s.h, s.w, 3), np.uint8); L.r_final(P(a), s.h * s.w, exp or s.q.exp, P(o)); return o  # RGB

def junta(lotes):
    """emenda varios lotes num so"""
    lotes = [l for l in lotes if len(l['tri'])]; o = {}; nv = np.cumsum([0] + [len(l['p']) for l in lotes]); nm = np.cumsum([0] + [len(l['mats']) for l in lotes])
    for k in ('p', 'n', 'uv', 'ao'): o[k] = np.ascontiguousarray(np.concatenate([l[k] for l in lotes]), np.float32)
    o['tri'] = np.ascontiguousarray(np.concatenate([l['tri'] + nv[i] for i, l in enumerate(lotes)]), np.int32); o['tm'] = np.ascontiguousarray(np.concatenate([l['tm'] + nm[i] for i, l in enumerate(lotes)]), np.int32); o['mats'] = sum([list(l['mats']) for l in lotes], []); return o

def normais(p, tri):
    n = np.zeros_like(p); a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]; f = np.cross(b - a, c - a)
    for k in range(3): np.add.at(n, tri[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
