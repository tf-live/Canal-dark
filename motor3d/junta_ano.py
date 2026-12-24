"""Junta as cenas prontas + a abertura num video mudo so (sem recomprimir)."""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme_ano as V
D_ = V.SD + '/v60'; FPS = 60; A0, A1 = V.ABRE; na = round((A1 - A0) * FPS)
ab = D_ + '/abertura.mp4'
if not os.path.exists(ab):
    import abertura_infinito as AB
    tmp = D_ + '/abertura.tmp.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE)
    for i in range(na): p.stdin.write(np.ascontiguousarray(AB.quadro(min(i / FPS, AB.DUR - 1e-3))).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, ab)
def quadros(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
L = []; t = 0
for i, (n, a, z, f) in enumerate(V.PL):
    if abs(a - A1) < .05: assert abs(t - round(A0 * FPS)) <= 1, t; L.append(ab); t += quadros(ab)
    arq = f'{D_}/{i:03d}_{n}.mp4'
    if not os.path.exists(arq): print('FALTA', arq); sys.exit(1)
    q = quadros(arq); esp = round(z * FPS) - round(a * FPS)
    if abs(q - esp) > 0: print('atencao', n, 'tem', q, 'esperado', esp)
    if abs(t - round(a * FPS)) > 0: print('desvio antes de', n, t - round(a * FPS), 'quadros')
    L.append(arq); t += q
open(D_ + '/lista.txt', 'w').write(''.join(f"file '{x}'\n" for x in L)); out = V.SD + '/mudo.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', D_ + '/lista.txt', '-c', 'copy', '-movflags', '+faststart', out], check=True); print('video mudo pronto:', quadros(out), 'quadros =', round(quadros(out) / FPS, 3), 's; esperado', V.TOTAL, '|', round(os.path.getsize(out) / 1e6), 'MB')
