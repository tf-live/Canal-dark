"""Ponte entre o Python e o motor em C (motor.c): materiais, luz, câmera, sombra e acabamento da imagem."""
import ctypes as C, os, subprocess, math
import numpy as np, cv2
AQ = os.path.dirname(os.path.abspath(__file__))
def _lib():
    so = os.path.join(AQ, 'libvangogh.so'); src = os.path.join(AQ, 'motor.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, src, '-lm'])
    return C.CDLL(so)
L = _lib(); f32 = C.c_float; i32 = C.c_int32
class Mat(C.Structure):
    _fields_ = [('cor', f32 * 4), ('rug', f32), ('f0', f32), ('metal', f32), ('pele', f32), ('verniz', f32), ('veludo', f32), ('fio', f32), ('emi', f32), ('relevo', f32), ('relesc', f32), ('corte', f32), ('manchas', f32),
                ('tex', i32), ('tiporel', i32), ('dupla', i32), ('camada', i32), ('semluz', i32), ('projeta', i32), ('recebe', i32), ('grupo', i32)]
class Quadro(C.Structure):
    _fields_ = [('vp', f32 * 16), ('cam', f32 * 3), ('exp', f32)] + [(n, f32 * 3) for n in ('kd', 'kc', 'fd', 'fc', 'r1d', 'r1c', 'r2d', 'r2c', 'ceu', 'chao')] + [('cx', f32 * 12 * 5), ('cxc', f32 * 3 * 5), ('sm', f32 * 12), ('smbias', f32), ('smraio', f32), ('smtex', f32), ('smluz', f32), ('fogc', f32 * 3), ('fog0', f32), ('fog1', f32), ('fogmax', f32), ('pxang', f32), ('ncx', i32), ('sombra', i32), ('p0', i32), ('p1', i32)]
P = lambda a: a.ctypes.data_as(C.c_void_p)
for n, r in (('r_cor', C.c_void_p), ('r_prof', C.c_void_p), ('r_nor', C.c_void_p), ('r_grp', C.c_void_p), ('r_smz', C.c_void_p)): getattr(L, n).restype = r
L.r_ssao.argtypes = [C.c_void_p] * 3 + [f32] * 3; L.r_ssao.restype = None
L.r_aplica_ao.argtypes = [C.c_void_p, f32]; L.r_aplica_ao.restype = None
L.r_acaba.argtypes = [C.c_void_p, C.c_void_p, C.c_int, C.c_int] + [f32] * 4 + [C.c_void_p, f32, C.c_void_p]; L.r_acaba.restype = None
L.pano.argtypes = [C.c_int] * 2 + [C.c_void_p] * 5 + [C.c_int, C.c_void_p] * 2 + [C.c_int]; L.pano.restype = None
L.ao_vert.argtypes = [C.c_int, C.c_void_p, C.c_void_p, C.c_int, C.c_void_p, C.c_void_p, f32, C.c_int, C.c_void_p]; L.ao_vert.restype = None
L.tex_ret.restype = None

def lin(c):
    """cor '#rrggbb' ou 0..255 em sRGB -> linear 0..1"""
    if isinstance(c, str): c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def rgba(img):
    img = np.asarray(img, np.uint8)
    if img.shape[2] == 3: img = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
    return np.ascontiguousarray(img)
def textura(img):
    """imagem RGB(A) uint8 -> número da textura no motor"""
    img = rgba(img); return L.tex_add(P(img), img.shape[1], img.shape[0])
def troca(i, img, x0=0, y0=0, w=None, h=None):
    """repinta um retângulo de uma textura que já está no motor. img = textura inteira"""
    H, W = img.shape[:2]; w = W if w is None else w; h = H if h is None else h; r = np.ascontiguousarray(img[y0:y0 + h, x0:x0 + w]); L.tex_ret(i, P(r), x0, y0, w, h, r.strides[0])

REL = dict(liso=0, couro=1, tecido=2, camurca=3, pele=4, fio=5, trico=6, nylon=7, trico_m=8)
def material(cor=(1, 1, 1), alfa=1., rug=.5, f0=.04, metal=0., pele=0., verniz=0., veludo=0., fio=0., emi=0., rel='liso', relevo=0., relesc=300., manchas=0., corte=0., tex=-1, dupla=0, camada=0, semluz=0, projeta=1, recebe=1, grupo=0):
    m = Mat(); c = lin(cor) if isinstance(cor, str) else cor; m.cor[:] = (*[float(x) for x in c[:3]], alfa)
    for k, v in dict(rug=rug, f0=f0, metal=metal, pele=pele, verniz=verniz, veludo=veludo, fio=fio, emi=emi, relevo=relevo, relesc=relesc, corte=corte, manchas=manchas, tex=tex, tiporel=REL[rel], dupla=dupla, camada=camada, semluz=semluz, projeta=projeta, recebe=recebe, grupo=grupo).items(): setattr(m, k, v)
    return m

def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def caixa_luz(dire, larg, alt, forca, cor=(1, 1, 1)):
    """caixa de luz que aparece no reflexo (como num estúdio de foto)"""
    d = _u(dire); up = np.array([0, 1., 0]) if abs(d[1]) < .95 else np.array([0, 0, 1.]); s = _u(np.cross(up, d)); u = np.cross(d, s); return np.concatenate([d, s, u, [larg, alt, forca]]), np.asarray(cor, float)

LUZES = dict(
    # estúdio escuro das imagens de referência: caixa grande na frente e no alto, enchimento suave, dois contraluzes frios
    estudio=dict(kd=(-.40, .64, .95), kc=(1.36, 1.29, 1.24), fd=(.66, -.10, .80), fc=(.40, .395, .41), r1d=(-.85, .45, -.75), r1c=(.70, .80, .98), r2d=(.90, .40, -.70), r2c=(.74, .77, .90), ceu=(.33, .34, .38), chao=(.27, .25, .245), exp=.72,
                 cx=[((-.55, .75, .80), .50, .42, 3.2, (1, .97, .92)), ((.95, .30, .55), .22, .75, 1.3, (.92, .96, 1.)), ((-.95, .15, -.35), .16, .9, 1.7, (.85, .93, 1.)), ((.90, .25, -.55), .16, .9, 1.6, (.9, .95, 1.)), ((.05, 1., .10), .55, .35, 1.2, (1, 1, 1))]),
    # fim de tarde / rua
    dia=dict(kd=(-.55, .85, .70), kc=(2.55, 2.32, 2.0), fd=(.7, .3, .7), fc=(.42, .46, .55), r1d=(-.8, .5, -.7), r1c=(.7, .7, .7), r2d=(.85, .5, -.7), r2c=(.95, .85, .7), ceu=(.72, .80, .95), chao=(.42, .37, .32), exp=.80,
             cx=[((-.55, .80, .65), .35, .35, 3.0, (1, .95, .88)), ((.2, 1., .1), 1.2, 1.2, .8, (.85, .93, 1.)), ((.95, .2, .5), .3, .6, .8, (1, 1, 1)), ((-.9, .2, -.4), .2, .8, 1.0, (.9, .95, 1)), ((.9, .3, -.5), .2, .8, 1.2, (1, .92, .8))]),
)

class Tela:
    def __init__(s, w=1920, h=1080, sm=2048):
        s.sm = sm; L.r_ini(w, h, sm); s.q = Quadro(); s.tamanho(w, h); s.luz('estudio')
    def tamanho(s, w, h):
        """muda o tamanho do desenho sem criar outra tela (só para menor). Chame camera() de novo depois"""
        a = lambda f, t, sh: np.ctypeslib.as_array(C.cast(f(), C.POINTER(t)), sh); s.w, s.h = w, h; L.r_tam(w, h); s.cor = a(L.r_cor, f32, (h, w, 4)); s.prof = a(L.r_prof, f32, (h, w)); s.nor = a(L.r_nor, f32, (h, w, 3)); s.grp = a(L.r_grp, C.c_uint8, (h, w))
    def luz(s, nome='estudio', **k):
        d = {**LUZES[nome], **k}; q = s.q
        for n in ('kd', 'fd', 'r1d', 'r2d'): getattr(q, n)[:] = _u(d[n])
        for n in ('kc', 'fc', 'r1c', 'r2c', 'ceu', 'chao'): getattr(q, n)[:] = d[n]
        q.exp = d['exp']; q.ncx = len(d['cx'])
        for i, (di, a, b, f, c) in enumerate(d['cx']): v, cc = caixa_luz(di, a, b, f, c); q.cx[i][:] = v; q.cxc[i][:] = cc
        q.fogmax = 0; return s
    def nevoa(s, cor, a, b, mx): q = s.q; q.fogc[:] = cor; q.fog0, q.fog1, q.fogmax = a, b, mx
    def camera(s, olho, alvo, fov=24., rolo=0.):
        o = np.array(olho, float); f = _u(np.array(alvo, float) - o); r = _u(np.cross(f, [0, 1, 0])); u = np.cross(r, f)
        if rolo: c, sn = math.cos(rolo), math.sin(rolo); r, u = r * c + u * sn, u * c - r * sn
        k = 1 / math.tan(math.radians(fov) / 2); asp = s.w / s.h; V = np.eye(4); V[0, :3] = r; V[1, :3] = u; V[2, :3] = f; V[:3, 3] = -V[:3, :3] @ o
        PR = np.zeros((4, 4)); PR[0, 0] = k / asp; PR[1, 1] = k; PR[2, 2] = 1; PR[3, 2] = 1; s.vp = PR @ V; s.q.vp[:] = s.vp.astype(np.float32).ravel(); s.q.cam[:] = o; s.fy = k * s.h / 2; s.q.pxang = 1 / s.fy; s.olho = o; s.eixos = (r, u, f)
    def projeta(s, p):
        """pontos do mundo -> pixels"""
        p = np.atleast_2d(p); h = np.c_[p, np.ones(len(p))] @ s.vp.T; return np.stack([(h[:, 0] / h[:, 3] * .5 + .5) * s.w, (.5 - h[:, 1] / h[:, 3] * .5) * s.h, h[:, 3]], 1)
    def area_sombra(s, centro, raio, luz=.22, procura=.05, bias=.0022, liga=1):
        """centro e raio (m) da área com sombra; luz = tamanho da fonte (maior = sombra mais macia)"""
        d = np.array(s.q.kd[:], float); up = np.array([0, 1, 0.]) if abs(d[1]) < .95 else np.array([1., 0, 0]); r = _u(np.cross(up, d)); u = np.cross(d, r); k = s.sm / (2 * raio); c = np.array(centro, float); m = np.zeros((3, 4))
        m[0, :3] = r * k; m[0, 3] = s.sm / 2 - r @ c * k; m[1, :3] = u * k; m[1, 3] = s.sm / 2 - u @ c * k; m[2, :3] = d; m[2, 3] = -d @ c; q = s.q; q.sm[:] = m.astype(np.float32).ravel(); q.smtex = 1 / k; q.smbias = max(bias, 1.4 / k); q.smraio = procura * k; q.smluz = luz; q.sombra = liga
    def projeta_sombra(s, l, limpa=1): mats = (Mat * len(l['mats']))(*l['mats']); L.r_sombra(C.byref(s.q), len(l['p']), P(l['p']), len(l['tri']), P(l['tri']), P(l['tm']), mats, limpa)
    def desenha(s, l): mats = (Mat * len(l['mats']))(*l['mats']); return L.r_quadro(C.byref(s.q), len(l['p']), P(l['p']), P(l['n']), P(l['uv']), P(l['cor']), P(l['p0']), P(l['n0']), len(l['tri']), P(l['tri']), P(l['tm']), mats)
    def oclusao(s, raio=.07, forca=.95, aplica=.85):
        o = np.empty((s.h // 2, s.w // 2), np.float32); L.r_ssao(P(s.prof), P(s.cor), P(o), raio, s.fy, forca); o = cv2.blur(o, (4, 4)); L.r_aplica_ao(P(np.ascontiguousarray(o)), aplica)
    def acaba(s, fundo=None, brilho=.35, vin=.22, sat=1.10, tinta=(1.01, 1., .985), contraste=.12, exp=None, limiar=1.15):
        w4, h4 = s.w // 4, s.h // 4; b = cv2.resize(s.cor, (w4, h4), interpolation=cv2.INTER_AREA)[..., :3]
        if fundo is not None: b = b + cv2.resize(fundo, (w4, h4), interpolation=cv2.INTER_AREA)[..., :3] * (1 - cv2.resize(s.cor[..., 3], (w4, h4), interpolation=cv2.INTER_AREA))[..., None]
        l = b.max(2, keepdims=True); b = b * np.clip((l - limiar) / np.maximum(l, 1e-3), 0, 1); b = np.minimum(b, 3.); k = s.h / 1080; b = cv2.GaussianBlur(b, (0, 0), 4 * k) * .6 + cv2.GaussianBlur(b, (0, 0), 16 * k) * .4; b = np.ascontiguousarray(b.astype(np.float32)); o = np.empty((s.h, s.w, 3), np.uint8); t = np.asarray(tinta, np.float32); L.r_acaba(None if fundo is None else P(fundo), P(b), w4, h4, brilho, s.q.exp if exp is None else exp, vin, sat, P(t), contraste, P(o)); return o

def junta(lotes):
    """emenda vários lotes num só"""
    lotes = [l for l in lotes if l is not None and len(l['tri'])]
    if len(lotes) == 1: return lotes[0]
    o = {}; nv = np.cumsum([0] + [len(l['p']) for l in lotes]); nm = np.cumsum([0] + [len(l['mats']) for l in lotes])
    for k in ('p', 'n', 'uv', 'cor', 'p0', 'n0'): o[k] = np.ascontiguousarray(np.concatenate([l[k] for l in lotes]), np.float32)
    o['tri'] = np.ascontiguousarray(np.concatenate([l['tri'] + nv[i] for i, l in enumerate(lotes)]), np.int32); o['tm'] = np.ascontiguousarray(np.concatenate([l['tm'] + nm[i] for i, l in enumerate(lotes)]), np.int32); o['mats'] = sum([list(l['mats']) for l in lotes], []); return o
def oclui(p, n, tri, dist=.16, raios=64):
    """oclusão por vértice (0 = tampado, 1 = aberto)"""
    p = np.ascontiguousarray(p, np.float32); n = np.ascontiguousarray(n, np.float32); t = np.ascontiguousarray(tri, np.int32); o = np.ones(len(p), np.float32); L.ao_vert(len(t), P(p), P(t), len(p), P(p), P(n), dist, raios, P(o)); return o
