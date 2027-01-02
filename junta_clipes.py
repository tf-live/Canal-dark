"""Junta os pedacos de cada cena, em ordem, sem recomprimir; confere a conta de quadros."""
import sys, os, json, subprocess, collections
P, S = sys.argv[1:]; g = collections.defaultdict(list); ped = {c['cena']: c for c in json.load(open('pedido.json'))['cenas']}; fps = json.load(open('pedido.json')).get('fps', 60)
for f in sorted(os.listdir(P)):
    if f.endswith('.mp4') and '.parte' not in f: g[f.split('__')[0]].append(f)
for c, L in g.items():
    open('/tmp/l.txt', 'w').write(''.join(f"file '{P}/{x}'\n" for x in L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', '/tmp/l.txt', '-c', 'copy', f'{S}/{c}.mp4'], check=True)
    an = []
    for x in L: an += json.load(open(f'{P}/{x[:-4]}.json'))['an']
    json.dump({'fps': ped[c].get('fps', fps), 'an': an}, open(f'{S}/{c}.json', 'w')); n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f'{S}/{c}.mp4'], capture_output=True, text=True).stdout.strip().strip(',')); e = int(round(ped[c]['dur'] * ped[c].get('fps', fps))); print(c, n, 'quadros', '' if n == e == len(an) else f'ATENCAO esperado {e}, ancoras {len(an)}')
for c in ped:
    if c not in g: print('FALTOU', c)
