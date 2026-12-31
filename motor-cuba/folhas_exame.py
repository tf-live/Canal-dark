"""Folhas de contato do MP4 final para o exame: (1) um quadro por plano, em tamanho legivel (8 por folha);
(2) um quadro a cada 2 s, com a hora escrita (30 por folha). Uso: folhas_exame.py pronto.mp4 tempos.txt pasta"""
import sys, os, cv2, numpy as np
mp4, tempos, pasta = sys.argv[1:4]
os.makedirs(pasta + '/planos', exist_ok=True); os.makedirs(pasta + '/folhas', exist_ok=True)
c = cv2.VideoCapture(mp4); fps = c.get(5); N = int(c.get(7)); dur = N / fps
def hora(t): return f'{int(t // 60)}:{t % 60:04.1f}'
def quadro(t, w, h, rot):
    c.set(cv2.CAP_PROP_POS_MSEC, max(0, min(dur - .05, t)) * 1000); ok, im = c.read()
    if not ok: im = np.zeros((1080, 1920, 3), np.uint8)
    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); k = .62 if w > 600 else .42
    cv2.putText(im, rot, (6, int(26 * k / .62)), 0, k, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(im, rot, (6, int(26 * k / .62)), 0, k, (0, 255, 255), 1, cv2.LINE_AA); return im
def folha(fs, cols, arq):
    while len(fs) % cols: fs.append(np.zeros_like(fs[0]))
    cv2.imwrite(arq, np.vstack([np.hstack(fs[i:i + cols]) for i in range(0, len(fs), cols)]), [1, 86])
P = [(float(l.split()[0]), float(l.split()[1]), l.split()[3]) for l in open(tempos) if l.strip()]
fs = []; k = 0
for a, z, n in P:
    t = (a + z) / 2 if n == 'ABERTURA' else z - .35
    fs.append(quadro(t, 960, 540, f'{n} {hora(a)}-{hora(z)} (quadro em {hora(t)})'))
    if len(fs) == 8: folha(fs, 2, f'{pasta}/planos/p{k:02d}.jpg'); fs = []; k += 1
if fs: folha(fs, 2, f'{pasta}/planos/p{k:02d}.jpg'); k += 1
fs = []; j = 0; t = 1.
while t < dur:
    fs.append(quadro(t, 384, 216, hora(t))); t += 2.
    if len(fs) == 30: folha(fs, 5, f'{pasta}/folhas/f{j:02d}.jpg'); fs = []; j += 1
if fs: folha(fs, 5, f'{pasta}/folhas/f{j:02d}.jpg'); j += 1
print(k, 'folhas de planos,', j, 'folhas de 2 em 2 s; video', round(dur, 2), 's,', N, 'quadros a', fps)
