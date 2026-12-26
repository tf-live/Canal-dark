"""Junta os planos prontos de um Short (sem recomprimir), passa na mesa de som e no laudo. Uso: junta_v.py menino|vinte"""
import sys, os, subprocess, importlib
n = sys.argv[1]; sys.argv = ['x', 'nada']; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); V = importlib.import_module(n); S = V.S; S.confere(); FPS = V.FPS; RP = '/home/claude/canal-dark'; D = f'{V.SH}/{n}'
def quadros(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
L, falta, t = [], [], 0
for i, (nome, a, z, f, fps) in enumerate(S.pl):
    arq = f'{D}/planos/{i:02d}_{nome}.mp4'
    if not os.path.exists(arq): falta.append(nome); continue
    q = quadros(arq); esp = V.qd(z) - V.qd(a); assert q == esp, (nome, q, esp); L.append(arq); t += q
if falta: print('FALTAM', falta); sys.exit(1)
open(D + '/lista.txt', 'w').write(''.join(f"file '{x}'\n" for x in L)); mudo = D + '/mudo.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', D + '/lista.txt', '-c', 'copy', '-video_track_timescale', '15360', mudo], check=True); print(n, quadros(mudo), 'quadros', round(quadros(mudo) / FPS, 3), 's; voz', S.L.dur)
nome = f'short-nino-{n}'; subprocess.run([sys.executable, AQ + '/som_v.py', n], check=True, cwd='/home/claude/factory/nino'); subprocess.run([sys.executable, 'vanhalen/mesa.py', f'som/{nome}.json', f'saida/{nome}', mudo], check=True, cwd=RP); subprocess.run([sys.executable, 'vanhalen/laudo.py', f'saida/{nome}', f'saida/{nome}/pronto.mp4'], cwd=RP)
