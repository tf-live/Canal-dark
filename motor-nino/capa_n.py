"""Capa do video do El Nino: a seca de 1877 de um lado, o Pacifico quente de 2026 do outro, e o TiCo no meio.
uso: capa_n.py recorte   (desenha o personagem recortado, uma vez)
     capa_n.py monta [variante]   (monta a capa)"""
import os, sys
QUAL = sys.argv[1]; VAR = sys.argv[2] if len(sys.argv) > 2 else 'a'; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
CP = '/home/claude/work/nino/capa'; os.makedirs(CP, exist_ok=True)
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
    MID = '/home/claude/work/nino/midia'
    def bon(arq, x, y, e, espelha=False, contorno=14):
        """personagem recortado, com contorno branco e sombra; (x, y) = meio da base"""
        q = cv2.imread(f'{CP}/{arq}.png', -1); q = q[:, ::-1] if espelha else q; ys, xs = np.where(q[..., 3] > 8); q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; q = cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); m_ = contorno + 30; q = cv2.copyMakeBorder(q, m_, m_, m_, m_, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = q[..., 3]; g = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * contorno + 1,) * 2)), (0, 0), 1.4); k = a.astype(np.float32)[..., None] / 255; cor_ = q[..., :3][..., ::-1].astype(np.float32) + 255 * (g[..., None] / 255. - k).clip(0, 1); sp = np.dstack([cor_.clip(0, 255).astype(np.uint8), np.maximum(g, a)]); return lambda im: cola(im, sombra2(sp, dy=10, s=18, f=.5), x, y - sp.shape[0] / 2 + m_, 1.)
    def tx(t, tam, co, x, y, giro=0., borda='#12091f'): sp = G.titulo(t, tam, co, borda, w=tam * .20); return lambda im: cola(im, sombra2(sp, dy=9, s=12, f=.55), x, y, 1., giro)
    def enche(im, w, h, fx=.5, fy=.5, z=1.):
        """recorta a foto para caber em w x h, com foco em (fx, fy) e zoom z"""
        k = max(w / im.shape[1], h / im.shape[0]) * z; q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); x0 = int(np.clip(fx * q.shape[1] - w / 2, 0, q.shape[1] - w)); y0 = int(np.clip(fy * q.shape[0] - h / 2, 0, q.shape[0] - h)); return np.ascontiguousarray(q[y0:y0 + h, x0:x0 + w])
    def salva(im, n): im = np.ascontiguousarray(im); cv2.imwrite(f'{CP}/{n}.jpg', im[..., ::-1], [1, 92, 2, 1]); print(n, os.path.getsize(f'{CP}/{n}.jpg') // 1024, 'KB')
    # lado de 1877: a canoa no chao rachado, em tom de foto antiga
    s_ = cv2.imread(f'{MID}/' + dict(a='c_rachada.jpg', b='c_rachada2.jpg')[VAR])[..., ::-1]; s_ = enche(s_, W, H, .5, dict(a=.62, b=.5)[VAR], dict(a=1.25, b=1.0)[VAR])
    y_ = cv2.cvtColor(s_, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; y_ = np.clip((y_ - .08) * 1.30, 0, 1) ** .92
    esq = np.clip(np.dstack([y_ * 1.12, y_ * .84, y_ * .52]) * 255 * .95, 0, 255).astype(np.uint8)
    # lado de 2026: o Pacifico com a agua quente medida em 24/12/2026
    b_ = cv2.imread(f'{MID}/pac_mundo2.jpg')[..., ::-1]; a_ = cv2.cvtColor(cv2.imread(f'{MID}/an_20261224.png', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); b_ = cv2.resize(b_, (a_.shape[1], a_.shape[0]), interpolation=cv2.INTER_CUBIC); al = (a_[..., 3:4].astype(np.float32) / 255) * .95; mp = np.clip(b_ * (1 - al) + a_[..., :3] * al, 0, 255).astype(np.uint8)
    LO0, LO1, LA1 = dict(a=(160, 290, 34), b=(170, 290, 31))[VAR]; px = lambda lo: int((lo - 95) / 250 * mp.shape[1]); py = lambda la: int((56 - la) / 112 * mp.shape[0]); wj = px(LO1) - px(LO0); hj = int(wj * H / W); dir_ = cv2.resize(mp[py(LA1):py(LA1) + hj, px(LO0):px(LO1)], (W, H), interpolation=cv2.INTER_AREA)
    dir_ = cv2.convertScaleAbs(dir_, alpha=1.08, beta=2)
    # corte inclinado entre os dois lados, com um fio branco
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); XC = 930; lim = XC + (H / 2 - yy) * .14; mk = np.clip((xx - lim) / 2.5 + .5, 0, 1)[..., None]; im = (esq * (1 - mk) + dir_ * mk).astype(np.uint8); fio = np.clip(1 - np.abs(xx - lim) / 7., 0, 1)[..., None]; im = np.clip(im * (1 - fio) + 255 * fio, 0, 255).astype(np.uint8)
    # escurece em cima e embaixo para o texto ler bem
    g_ = (np.clip(1 - yy / 290, 0, 1) ** 1.6 * .46 + np.clip((yy - 700) / 380, 0, 1) ** 1.3 * .70)[..., None]; im = np.ascontiguousarray((im * (1 - g_)).astype(np.uint8))
    quem = dict(a='tico_c', b='tico_d')[VAR]
    for f in (tx('1877', 170, '#ffffff', 290, 140), tx('2026', 170, '#ffffff', 1620, 140), bon(quem, 1632, 1080, .72), tx('ELE VOLTOU', 196, '#ffd02e', 745, 940)): im = f(im)
    salva(im, 'capa-el-nino-' + VAR)
