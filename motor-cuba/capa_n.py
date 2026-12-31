"""Capa do video EUA x Cuba: foto real de Havana (dominio publico ou CC0), um personagem nosso pensando e a pergunta do video.
uso: capa_n.py recorte        (desenha os personagens recortados, uma vez)
     capa_n.py monta [a|b]    (a = "LIBERTAR OU TOMAR?" com a Polly e a baia de Havana; b = "EUA x CUBA" com o TiCo, o porto em 1898 e hoje)
Regras: texto de ate 4 palavras, com 2026; nada importante no canto de baixo a direita; sem seta vermelha e sem tom de panico."""
import os, sys
QUAL = sys.argv[1]; VAR = sys.argv[2] if len(sys.argv) > 2 else 'a'; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
CP = '/home/claude/work/cuba/capa'; os.makedirs(CP, exist_ok=True)
if QUAL == 'recorte':
    from cena import *
    def recorte(nome, partes, vira, cam, cara, t, luz, arq, olha=None, seed=3, **k):
        c_ = lambda t: (np.array(cam[0]), np.array(cam[1]), cam[2]); a = ator(nome, 3., partes, 0, 0, vira, c_, olha, caras=[(0, cara)], seed=seed, **k); pl = D.Plano(None, [a], c_, 3., treme=0., luz=LUZ[luz], vin=.0, sat=1.08, brilho=.10); Tv = m.Tela(W, H, 2048); im = pl.desenha(Tv, t); al = np.clip(Tv.cor[..., 3] * 255, 0, 255).astype(np.uint8); cv2.imwrite(f'{CP}/{arq}.png', np.dstack([im[..., ::-1], al])); print(arq, flush=True)
    recorte('polly', [('rb:f_gestic_talk_neutral_02', .4, 5.)], -12, ((-.05, .95, 2.3), (0, .86, 0), 23), 'pensativo', 1.4, 'ocaso', 'polly_a', olha=lambda t: np.array([-1.3, 1.25, 1.2]))
    recorte('polly', [('rb:f_gestic_talk_neutral_02', .4, 5.)], -12, ((-.05, .95, 2.3), (0, .86, 0), 23), 'confuso', 2.2, 'ocaso', 'polly_b', olha=lambda t: np.array([-1.3, 1.25, 1.2]))
    recorte('tico', [('rb:m_gestic_listen_neutral_02', .4, 5.)], -10, ((-.05, .95, 2.3), (0, .86, 0), 23), 'pensativo', 1.5, 'dia', 'tico_a', cruza=0)
    recorte('tico', [('rb:m_gestic_listen_neutral_02', .4, 5.)], -10, ((-.05, .95, 2.3), (0, .86, 0), 23), 'confuso', 1.5, 'dia', 'tico_b', cruza=0)
else:
    import gk as _m_
    globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
    MID = '/home/claude/work/cuba/midia'
    def bon(arq, x, y, e, espelha=False, contorno=14):
        """personagem recortado, com contorno branco e sombra; (x, y) = meio da base"""
        q = cv2.imread(f'{CP}/{arq}.png', -1); q = q[:, ::-1] if espelha else q; ys, xs = np.where(q[..., 3] > 8); q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; q = cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); m_ = contorno + 30; q = cv2.copyMakeBorder(q, m_, m_, m_, m_, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = q[..., 3]; g = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * contorno + 1,) * 2)), (0, 0), 1.4); k = a.astype(np.float32)[..., None] / 255; cor_ = q[..., :3][..., ::-1].astype(np.float32) + 255 * (g[..., None] / 255. - k).clip(0, 1); sp = np.dstack([cor_.clip(0, 255).astype(np.uint8), np.maximum(g, a)]); return lambda im: cola(im, sombra2(sp, dy=10, s=18, f=.5), x, y - sp.shape[0] / 2 + m_, 1.)
    def tx(t, tam, co, x, y, giro=0., borda='#0a0f24'): sp = G.titulo(t, tam, co, borda, w=tam * .20); return lambda im: cola(im, sombra2(sp, dy=9, s=12, f=.55), x, y, 1., giro)
    def enche(im, w, h, fx=.5, fy=.5, z=1.):
        k = max(w / im.shape[1], h / im.shape[0]) * z; q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); x0 = int(np.clip(fx * q.shape[1] - w / 2, 0, q.shape[1] - w)); y0 = int(np.clip(fy * q.shape[0] - h / 2, 0, q.shape[0] - h)); return np.ascontiguousarray(q[y0:y0 + h, x0:x0 + w])
    def salva(im, n): im = np.ascontiguousarray(im); cv2.imwrite(f'{CP}/{n}.jpg', im[..., ::-1], [1, 92, 2, 1]); print(n, os.path.getsize(f'{CP}/{n}.jpg') // 1024, 'KB')
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if VAR == 'a':   # a baia de Havana ao entardecer (CC0), a Polly pensando e a pergunta que o proprio Trump fez
        f_ = cv2.imread(f'{MID}/c_baia.jpg')[..., ::-1]; im = enche(f_, W, H, .40, .50, 1.12); im = cv2.convertScaleAbs(im, alpha=1.12, beta=-8)
        hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.int16); hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255); im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        g_ = (np.clip(1 - xx / 1250, 0, 1) ** 1.2 * .70 + np.clip((yy - 800) / 300, 0, 1) ** 1.2 * .45 + np.clip(1 - yy / 200, 0, 1) ** 1.6 * .25)[..., None]; im = np.ascontiguousarray(np.clip(im * (1 - np.clip(g_, 0, .88)), 0, 255).astype(np.uint8))
        for f in (tx('CUBA 2026', 112, '#ffffff', 400, 150), tx('LIBERTAR', 190, '#22c3a6', 600, 400), tx('OU TOMAR?', 190, '#ffd02e', 650, 640), bon('polly_a', 1560, 1080, .80)): im = f(im)
    else:            # o mesmo porto em dois tempos: o Maine entrando em Havana em 1898 e o porto visto do espaco (os dois de dominio publico)
        a_ = cv2.imread(f'{MID}/c_maine.jpg')[..., ::-1]; b_ = cv2.imread(f'{MID}/c_iss.jpg')[..., ::-1]; e_ = enche(a_, W // 2, H, .42, .46, 1.25); d_ = enche(b_, W // 2, H, .62, .44, 1.9)
        e_ = cv2.cvtColor(cv2.cvtColor(e_, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); e_ = np.clip(e_ * np.array([1.06, .98, .84]) * .92, 0, 255).astype(np.uint8); d_ = cv2.convertScaleAbs(d_, alpha=1.45, beta=-70); hs = cv2.cvtColor(d_, cv2.COLOR_RGB2HSV).astype(np.int16); hs[..., 1] = np.clip(hs[..., 1] * 1.5, 0, 255); d_ = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2RGB)
        im = np.ascontiguousarray(np.hstack([e_, d_])); cv2.line(im, (W // 2, 0), (W // 2, H), (255, 255, 255), 10)
        g_ = (np.clip(1 - yy / 420, 0, 1) ** 1.2 * .72 + np.clip((yy - 780) / 300, 0, 1) ** 1.2 * .5)[..., None]; im = np.ascontiguousarray(np.clip(im * (1 - np.clip(g_, 0, .88)), 0, 255).astype(np.uint8))
        for f in (tx('EUA', 215, '#5b93ea', 500, 185), tx('x', 120, '#ffffff', 860, 200), tx('CUBA', 215, '#22c3a6', 1290, 185), tx('1898', 110, '#f1e7d0', 300, 900), tx('2026', 110, '#ffd02e', 1500, 900), bon('tico_a', 960, 1080, .62)): im = f(im)
    salva(im, 'capa-cuba-' + VAR)
