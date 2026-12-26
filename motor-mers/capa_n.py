"""Capa do video do MERS: o virus de verdade ao fundo (NIAID, dominio publico), o TiCo de susto e o paradoxo escrito.
uso: capa_n.py recorte   (desenha o personagem recortado, uma vez)
     capa_n.py monta [a|b]   (a = virus, b = morcego)"""
import os, sys
QUAL = sys.argv[1]; VAR = sys.argv[2] if len(sys.argv) > 2 else 'a'; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
CP = '/home/claude/work/mers/capa'; os.makedirs(CP, exist_ok=True)
if QUAL == 'recorte':
    from cena import *
    def recorte(nome, partes, vira, cam, cara, t, luz, arq, olha=None, seed=3, **k):
        c_ = lambda t: (np.array(cam[0]), np.array(cam[1]), cam[2]); a = ator(nome, 3., partes, 0, 0, vira, c_, olha, caras=[(0, cara)], seed=seed, **k); pl = D.Plano(None, [a], c_, 3., treme=0., luz=LUZ[luz], vin=.0, sat=1.08, brilho=.10); Tv = m.Tela(W, H, 2048); im = pl.desenha(Tv, t); al = np.clip(Tv.cor[..., 3] * 255, 0, 255).astype(np.uint8); cv2.imwrite(f'{CP}/{arq}.png', np.dstack([im[..., ::-1], al])); print(arq, flush=True)
    SUSTO = dict(arregala=1.25, sobe=1.25, franze=.22, triste=.2, sorriso=-.45, abre=.66, bico=.32, pupila=-.16)
    recorte('tico', [('rb:m_gestic_talk_nervous_01', .4, 5.)], -14, ((-.05, .95, 2.3), (0, .86, 0), 23), SUSTO, 1.3, 'dia', 'tico_c', olha=lambda t: np.array([1.4, 1.2, 1.2]))
    recorte('tico', [('rb:m_gestic_talk_nervous_01', .4, 5.)], -14, ((-.05, .95, 2.3), (0, .86, 0), 23), SUSTO, 2.1, 'dia', 'tico_d', olha=lambda t: np.array([1.4, 1.2, 1.2]))
else:
    import gk as _m_
    globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
    MID = '/home/claude/work/mers/midia'
    def bon(arq, x, y, e, espelha=False, contorno=14):
        """personagem recortado, com contorno branco e sombra; (x, y) = meio da base"""
        q = cv2.imread(f'{CP}/{arq}.png', -1); q = q[:, ::-1] if espelha else q; ys, xs = np.where(q[..., 3] > 8); q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; q = cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); m_ = contorno + 30; q = cv2.copyMakeBorder(q, m_, m_, m_, m_, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = q[..., 3]; g = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * contorno + 1,) * 2)), (0, 0), 1.4); k = a.astype(np.float32)[..., None] / 255; cor_ = q[..., :3][..., ::-1].astype(np.float32) + 255 * (g[..., None] / 255. - k).clip(0, 1); sp = np.dstack([cor_.clip(0, 255).astype(np.uint8), np.maximum(g, a)]); return lambda im: cola(im, sombra2(sp, dy=10, s=18, f=.5), x, y - sp.shape[0] / 2 + m_, 1.)
    def tx(t, tam, co, x, y, giro=0., borda='#0a0f24'): sp = G.titulo(t, tam, co, borda, w=tam * .20); return lambda im: cola(im, sombra2(sp, dy=9, s=12, f=.55), x, y, 1., giro)
    def enche(im, w, h, fx=.5, fy=.5, z=1.):
        k = max(w / im.shape[1], h / im.shape[0]) * z; q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); x0 = int(np.clip(fx * q.shape[1] - w / 2, 0, q.shape[1] - w)); y0 = int(np.clip(fy * q.shape[0] - h / 2, 0, q.shape[0] - h)); return np.ascontiguousarray(q[y0:y0 + h, x0:x0 + w])
    def salva(im, n): im = np.ascontiguousarray(im); cv2.imwrite(f'{CP}/{n}.jpg', im[..., ::-1], [1, 92, 2, 1]); print(n, os.path.getsize(f'{CP}/{n}.jpg') // 1024, 'KB')
    arq, foco, zoom = dict(a=('m_virus.jpg', (.62, .46), 1.35), b=('m_morcego.jpg', (.52, .52), 1.30))[VAR]
    f_ = cv2.imread(f'{MID}/{arq}')[..., ::-1]; im = enche(f_, W, H, foco[0], foco[1], zoom)
    if VAR == 'a':   # realca o azul das particulas e puxa o fundo para o escuro
        im = cv2.convertScaleAbs(im, alpha=1.06, beta=-10)
        hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.int16); hsv[..., 1] = np.clip(hsv[..., 1] * 1.18, 0, 255); im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    else:
        im = cv2.convertScaleAbs(im, alpha=1.14, beta=-6)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # escurece a esquerda (onde vai o texto) e o rodape
    g_ = (np.clip(1 - xx / 1180, 0, 1) ** 1.25 * .72 + np.clip((yy - 820) / 300, 0, 1) ** 1.2 * .45 + np.clip(1 - yy / 220, 0, 1) ** 1.6 * .30)[..., None]
    im = np.ascontiguousarray(np.clip(im * (1 - np.clip(g_, 0, .88)), 0, 255).astype(np.uint8))
    quem = dict(a='tico_c', b='tico_d')[VAR]
    for f in (tx('MATA 37%', 210, '#ffd02e', 560, 300),
              tx('DOS CASOS', 110, '#ffffff', 470, 440),
              tx('E NUNCA VIROU', 118, '#ffffff', 540, 640),
              tx('PANDEMIA', 170, '#ff5a36', 500, 775),
              tx('2026', 96, '#ffffff', 1770, 80),
              bon(quem, 1560, 1080, .80)):
        im = f(im)
    salva(im, 'capa-mers-' + VAR)
