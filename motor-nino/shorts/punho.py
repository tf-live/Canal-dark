"""Conserto do punho da Dra. Nara (pego pelo Doutor em 26/12/2026): o forro da manga abre e aparece um pedaco branco dentro. Pinta esse pedaco com a cor do forro ao redor.
Uso: punho.py ver <jpg> <quadros> | punho.py conserta"""
import cv2, numpy as np, subprocess, sys, os
ARQ = '/home/claude/work/nino/shorts/toon/v_nara.mp4'; BRUTO = ARQ.replace('.mp4', '_bruto.mp4'); Y0, Y1 = 1080, 1440
def buraco(im):
    """im em RGB -> mascara do branco que ficou dentro da boca escura da manga"""
    h = cv2.cvtColor(im[Y0:Y1], cv2.COLOR_RGB2HSV); V, S = h[..., 2], h[..., 1]; pele = (S > 70) & (V > 70); esc = ((V < 90) & (S < 100)).astype(np.uint8); esc = cv2.morphologyEx(esc, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); k, l, st, ce = cv2.connectedComponentsWithStats(esc); m = np.zeros(esc.shape, np.uint8)
    for lado in (range(60, 430), range(620, 1020)):                       # um punho de cada lado
        q = [i for i in range(1, k) if st[i, 4] > 160 and lado[0] < ce[i][0] < lado[-1] and st[i, 1] + st[i, 3] < Y1 - Y0 - 2 and st[i, 2] < 260]
        if not q: continue
        g = max(q, key=lambda i: st[i, 4])
        if st[g, 4] < 1500: continue
        junto = [i for i in q if abs(ce[i][0] - ce[g][0]) < 130 and abs(ce[i][1] - ce[g][1]) < 110]; p = np.vstack([np.argwhere(l == i)[:, ::-1] for i in junto]).astype(np.int32)
        if len(p) < 30: continue
        el = cv2.fitEllipse(cv2.convexHull(p)); z = np.zeros(esc.shape, np.uint8); cv2.ellipse(z, (el[0], (el[1][0] - 8, el[1][1] - 8), el[2]), 1, -1); kp, lp, sp_, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(pele.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))); solta = np.isin(lp, [i for i in range(1, kp) if sp_[i, 4] < 1500]); solta = cv2.dilate(solta.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; verde = (S > 90) & (h[..., 0] > 70) & (h[..., 0] < 100) & (V > 70); b = ((z > 0) & (((V > 128) & (S < 62)) | solta | verde)).astype(np.uint8); b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n_, l_, s_, c_ = cv2.connectedComponentsWithStats(b)
        for i in range(1, n_):
            if s_[i, 4] >= 12: m |= (l_ == i).astype(np.uint8)
    o = np.zeros(im.shape[:2], np.uint8); o[Y0:Y1] = m; return o
def pinta(im):
    m = buraco(im)
    if not m.any(): return im, 0
    g = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); g[(h[..., 1] > 80) & (h[..., 2] > 60) & (m == 0)] = 0; y, x = np.nonzero(g); a, b, c, d = max(0, y.min() - 40), y.max() + 40, max(0, x.min() - 40), x.max() + 40; q = im[a:b, c:d]; f = g[a:b, c:d]; viz = (cv2.dilate(f, np.ones((25, 25), np.uint8)) > 0) & (f == 0) & (h[a:b, c:d, 2] < 80) & (h[a:b, c:d, 1] < 100); cor = np.median(q[viz], 0) if viz.sum() > 20 else np.array([44, 41, 42]); w = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.3)[..., None]; o = im.copy(); o[a:b, c:d] = np.clip(q * (1 - w) + (cor + np.random.default_rng(0).normal(0, 1.5, f.shape)[..., None]) * w, 0, 255).astype(np.uint8); return o, int(m.sum())
def quadros(arq):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', arq, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(1080 * 1920 * 3)
        if len(b) < 1080 * 1920 * 3: return
        yield np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)
if __name__ == '__main__':
    src = BRUTO if os.path.exists(BRUTO) else ARQ
    if sys.argv[1] == 'ver':
        al = [int(x) for x in sys.argv[3].split(',')]; o = []
        for k, im in enumerate(quadros(src)):
            if k in al: n, a = pinta(im); m = buraco(im); v = im.copy(); v[cv2.dilate(m, np.ones((3, 3), np.uint8)) - m > 0] = (255, 0, 0); ya, yb = (1090, 1330) if len(sys.argv) < 5 else (1180, 1440); r = np.hstack([v[ya:yb, 120:460], n[ya:yb, 120:460], v[ya:yb, 640:980], n[ya:yb, 640:980]]).copy(); cv2.putText(r, f'{k} area {a}', (6, 20), 0, .6, (255, 0, 255), 2); o.append(r)
        cv2.imwrite(sys.argv[2], np.vstack(o)[..., ::-1], [1, 90])
    else:
        os.path.exists(BRUTO) or os.rename(ARQ, BRUTO); tmp = ARQ.replace('.mp4', '.t.mp4'); f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE); q = []
        for k, im in enumerate(quadros(BRUTO)): n, a = pinta(im); n = pinta(n)[0]; f.stdin.write(np.ascontiguousarray(n).tobytes()); a and q.append((k, a))
        f.stdin.close(); assert f.wait() == 0; os.replace(tmp, ARQ); print('quadros pintados:', len(q), q[:6], '...')
