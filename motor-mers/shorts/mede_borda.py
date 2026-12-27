"""Mede a largura real de tudo que e desenhado por cima (letreiro, placa, grafico),
sem a foto do fundo, e reprova o que encosta na borda. Uso: mede_borda.py fechadura|ceara"""
import sys, os, importlib
import numpy as np
n = sys.argv[1]; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
V = importlib.import_module(n); S = V.S; S.confere()
W, H = 1080, 1920; MARGEM = 4          # tinta a menos de 4 px da borda ja e corte na pratica
preto = np.zeros((H, W, 3), np.uint8)
ruim = []
for i, (nome, a, z, f, fps) in enumerate(S.pl):
    src, ov, q = S.monta(i)
    if ov is None: continue
    pior = 0
    for t in np.linspace(.02, q.dur - .02, 14):
        im = ov(preto.copy(), float(t))
        col = (im.max(2) > 24).any(0)
        xs = np.flatnonzero(col)
        if not len(xs): continue
        larg = xs[-1] - xs[0] + 1; pior = max(pior, larg)
        if xs[0] < MARGEM or xs[-1] > W - 1 - MARGEM:
            ruim.append((nome, round(a + float(t), 3), int(xs[0]), int(xs[-1])))
    print(f'{nome:12} mais largo {pior:4d} px' + ('  <-- ESTOURA' if pior > W - 2 * MARGEM else ''))
if ruim:
    print('\nENCOSTA NA BORDA:')
    for x in ruim: print('  %-12s %6.2f s   x %d..%d' % x)
    sys.exit(1)
print('\nnenhuma tinta de grafico encosta na borda')
