"""procura quadro perdido: dois saltos grandes de imagem em menos de 8 quadros, e quadros iguais seguidos"""
import sys, subprocess, numpy as np
for v in sys.argv[1:]:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'scale=108:192:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE); a = None; d = []
    while True:
        b = p.stdout.read(108 * 192)
        if len(b) < 108 * 192: break
        f = np.frombuffer(b, np.uint8).astype(np.int16)
        if a is not None: d.append(float(np.abs(f - a).mean()))
        a = f
    d = np.array(d); c = np.nonzero(d > 14)[0]; print(v.split('/')[-2], len(d) + 1, 'quadros; cortes em', [round((i + 1) / 60, 2) for i in c]); print('   saltos colados:', [(round((i + 1) / 60, 2), round((j + 1) / 60, 2)) for i, j in zip(c, c[1:]) if j - i < 8] or 'nenhum'); z = d < .02; r = 0; m = 0; w = 0
    for i, q in enumerate(z):
        r = r + 1 if q else 0
        if r > m: m, w = r, i
    print('   maior trecho parado:', m, 'quadros, perto de', round(w / 60, 2), 's')
