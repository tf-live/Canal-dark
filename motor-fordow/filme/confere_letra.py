"""Procura letreiro em cima da legenda e letreiro em cima de letreiro, em todos os planos, a cada 0,25 s."""
import sys
alvo = sys.argv[1].split(',') if len(sys.argv) > 1 else None; sys.argv = ['x']
import numpy as np, filme as F, f_f as M
nada = lambda *a, **k: (lambda im, t: im)
M.VEU = M.AcendePais = nada
_J = M.J; M.J = lambda *o: list(o)
base = np.full((1080, 1920, 3), 96, np.uint8); tx_ = F.texto_(); ruim = 0
def caixa(m):
    if m.sum() < 60: return None
    y, x = np.nonzero(m); return x.min(), y.min(), x.max(), y.max()
for i, (n, a, z, f, fps) in enumerate(F.PL):
    if alvo and n not in alvo: continue
    try: s, ov, q = F.monta(i)
    except FileNotFoundError: print('sem clipe', n); continue
    if not ov: continue
    ov = [o for o in (ov if isinstance(ov, list) else [ov]) if o]; vistos = set()
    mapa = 'apa' in type(s).__name__ or 'Dupla' in type(s).__name__
    for t in np.arange(.1, q.dur, .25):
        if mapa: s(float(t))
        L_ = np.abs(tx_(base.copy(), a + t).astype(int) - 96).max(2) > 40; L_ = __import__('cv2').dilate(L_.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0; ms = []
        for k, o in enumerate(ov):
            try: m = np.abs(np.asarray(o(base.copy(), float(t))).astype(int) - 96).max(2) > 40
            except Exception as e: print('ERRO', n, k, type(o).__name__, repr(e)[:160]); ov[k] = nada(); continue
            ms.append((k, type(o).__name__, m)); c = (m & L_).sum()
            if c > 30 and ('L', k) not in vistos: vistos.add(('L', k)); ruim += 1; print(f'{n:10s} {t:5.2f}  LEGENDA x {k}:{type(o).__name__}  {c} pontos  caixa {caixa(m)}  legenda {caixa(L_)}', flush=True)
        for x in range(len(ms)):
            for y in range(x):
                if ms[x][1] in ('Mira', 'Planta', 'Pulsa', 'Silhueta', 'Anim') or ms[y][1] in ('Mira', 'Planta', 'Pulsa', 'Silhueta', 'Anim'): continue
                c = (ms[x][2] & ms[y][2]).sum(); ch = (ms[y][0], ms[x][0])
                if c > 120 and ch not in vistos: vistos.add(ch); ruim += 1; print(f'{n:10s} {t:5.2f}  {ms[y][0]}:{ms[y][1]} x {ms[x][0]}:{ms[x][1]}  {c} pontos  {caixa(ms[y][2])} {caixa(ms[x][2])}', flush=True)
print('encontros:', ruim)
