"""quadros em tamanho cheio: ver.py saida.jpg nome:t,t nome:t ... (duas colunas de 960); t negativo = do fim"""
import sys, cv2, numpy as np
import filme as M
o = []
for x in sys.argv[2:]:
    n, ts = x.split(':'); i = M.acha(n); s, ov, q = M.monta(i)
    for t in ts.split(','):
        t = float(t); t = t if t >= 0 else q.dur + t; im = cv2.resize(M.quadro(s, ov, q.a, t, True), (960, 540), interpolation=cv2.INTER_AREA); im = np.ascontiguousarray(im); cv2.putText(im, f'{n} {t:.1f}', (8, 22), 0, .6, (255, 255, 0), 2); o.append(im)
if len(o) % 2: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)])[..., ::-1], [1, 88])
