"""Junta os planos prontos + a abertura + o som num video so (a imagem nao e recomprimida)."""
import sys, os, json, subprocess, numpy as np
ARG = sys.argv[1:]; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../m3d', AQ + '/..']
import filme_star as V
SD, VD, FPS = V.SD, V.VID, V.FPS; ab = VD + '/abertura.mp4'
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
def quadros(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
if not os.path.exists(ab):
    import abertura_infinito as AB
    na = V.qd(V.ABRE[1]) - V.qd(V.ABRE[0]); tmp = ab.replace('.mp4', '.tmp.mp4'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-'] + ENC + [tmp], stdin=subprocess.PIPE)
    for i in range(na): p.stdin.write(np.ascontiguousarray(AB.quadro(min(i / FPS, AB.DUR - 1e-3))[..., ::-1]).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, ab)
L = []; t = 0; falta = []
for i, (n, a, z, f, fps) in enumerate(V.PL):
    if abs(a - V.ABRE[1]) < .05: L.append(ab); t += quadros(ab)
    arq = f'{VD}/{i:03d}_{n}.mp4'
    if not os.path.exists(arq): falta.append(n); continue
    q = quadros(arq); esp = V.qd(z) - V.qd(a)
    if q != esp: print('ATENCAO', n, 'tem', q, 'esperado', esp)
    if t != V.qd(a) and not falta: print('desvio antes de', n, t - V.qd(a), 'quadros')
    L.append(arq); t += q
if falta: print('FALTAM', len(falta), falta); sys.exit(1)
open(VD + '/lista.txt', 'w').write(''.join(f"file '{x}'\n" for x in L)); mudo = SD + '/mudo.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', VD + '/lista.txt', '-c', 'copy', mudo], check=True); print('mudo:', quadros(mudo), 'quadros =', round(quadros(mudo) / FPS, 3), 's; esperado', V.TOTAL)
if ARG: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mudo, '-i', SD + '/som/final.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', ARG[0]], check=True); print('pronto:', ARG[0], round(os.path.getsize(ARG[0]) / 1e6), 'MB')
