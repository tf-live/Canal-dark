"""Monta, confere e desenha o filme da vez (video.py diz qual). Uso: filme.py tempos | folha a..b saida [n] [w] [leg] | foto nome t1,t2 pasta | render"""
import sys, os, time
import fb
import importlib; _c = importlib.import_module(fb._V.CENAS)
globals().update({k: v for k, v in vars(_c).items() if not k.startswith('__')})
def monta(i): n, a, z, f, fps = PL[i]; q = Q(a, z); s, ov = f(q); return s, ov, q
_tx = []
NOMES = dict(tico=('TICO', '#d9702f'), polly=('POLLY', '#b5438a'), nara=('DRA. NARA', '#1f7f7a'), nino=('VÔ NINO', '#7a6a38'), teo=('TÉO', '#39405a'))
LONGAS = []   # (plano, ate que segundo do plano a legenda do plano anterior ainda aparecia)
def _corta_leg(T):
    """a linha que ja foi dita sai junto com o plano: nada de legenda velha em cima da cena nova"""
    fins = sorted(z for _, a, z, *_r in PL)
    for l in T.leg:
        z = next((z for z in fins if l['tempos'][-1] + .05 < z < l['fim'] - 1e-4), None)
        if z is not None: LONGAS.append((z, l['fim'] - z)); l['fim'] = z
def texto_():
    if not _tx: import legenda_ano as LA; LA.NOMES = NOMES; LA.CA.CAPITULOS = {}; LA.FORCA = getattr(fb._V, 'FORCA', {}); _tx.append(LA.Texto(fala(), ROT, ABRE)); _corta_leg(_tx[0])
    return _tx[0]
def quadro(s, ov, a, t, leg=True): im = s(t); im = ov(im, t) if ov else im; return texto_()(im, a + t) if leg else im
def confere_tempos():
    L_ = sorted([(a, z, n) for n, a, z, *_ in PL] + [(ABRE[0], ABRE[1], 'ABERTURA')]); e = [(x, y) for x, y in zip(L_[:-1], L_[1:]) if abs(x[1] - y[0]) > .5 / FPS]; assert not e, e; assert L_[0][0] == 0 and abs(L_[-1][1] - TOTAL) < .05, L_[-1]; return L_
def acha(x): return [i for i, q in enumerate(PL) if q[0] == x][0] if not str(x).isdigit() else int(x)
def memoria(): return int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6
def folha(lista, saida, n=4, w=480, leg=False):
    o = []
    for x in lista:
        i = acha(x); tt = time.time()
        try: s, ov, q = monta(i)
        except FileNotFoundError as e: print('SEM MIDIA', PL[i][0], e); continue
        except Exception as e: print('ERRO', PL[i][0], repr(e)[:300], flush=True); continue
        fs = []
        for t in np.linspace(.06, q.dur - .06, n):
            try: im = quadro(s, ov, q.a, float(t), leg)
            except Exception as e: import traceback; print('ERRO', PL[i][0], round(float(t), 2), repr(e)[:300], traceback.format_exc()[-500:], flush=True); im = np.zeros((H, W, 3), np.uint8)
            im = cv2.resize(im, (w, w * 9 // 16), interpolation=cv2.INTER_AREA); k = f'{PL[i][0]} {t:.1f}/{q.dur:.1f}'; cv2.putText(im, k, (6, 14), 0, .42, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, k, (6, 14), 0, .42, (255, 255, 0), 1, cv2.LINE_AA); fs.append(im)
        print(PL[i][0], round(time.time() - tt, 1), 's', flush=True); o.append(np.hstack(fs))
    cv2.imwrite(saida, np.vstack(o)[..., ::-1], [1, 86])
def filma(i, pasta, crf=17):
    n, a, z, f, fps = PL[i]; arq = f'{pasta}/{i:03d}_{n}.mp4'; tmp = arq.replace('.mp4', '.tmp.mp4'); s, ov, q = monta(i); N = qd(z) - qd(a)
    for x in _e3(s): x.fps = fps
    p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE); t0_ = time.time()
    for k in range(N): p_.stdin.write(np.ascontiguousarray(quadro(s, ov, a, k / FPS)).tobytes())
    p_.stdin.close(); assert p_.wait() == 0; os.replace(tmp, arq); print(f'{n}: {N} quadros, {(time.time() - t0_) / N:.3f} s/quadro, {time.strftime("%H:%M:%S")}, {memoria():.0f} MB', flush=True)
def _e3(s, v=None):
    """acha todas as cenas 3D dentro de uma fonte composta"""
    v = v if v is not None else []; 
    if isinstance(s, E3): v.append(s)
    else:
        for x in (vars(s).values() if hasattr(s, '__dict__') else []):
            if isinstance(x, (E3, Sobre, Corta, Emenda, Cortina, Paineis, Grade)): _e3(x, v)
            elif isinstance(x, (list, tuple)): [_e3(y, v) for w in x for y in (w if isinstance(w, (list, tuple)) else (w,)) if isinstance(y, (E3, Sobre, Corta, Emenda, Cortina, Paineis, Grade))]
    return v
if __name__ == '__main__':
    qual = sys.argv[1]
    if qual == 'tempos': [print(f'{a:7.2f} {z:7.2f} {z - a:5.2f} {n}') for a, z, n in confere_tempos()]
    if qual == 'folha':  # folha nome,nome.. saida [n] [w] [leg]
        RES[:] = [960, 540]; nomes = [x[0] for x in PL]; l = sys.argv[2]; l = nomes[nomes.index(l.split('..')[0]):nomes.index(l.split('..')[1]) + 1] if '..' in l else l.split(','); folha(l, sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4, int(sys.argv[5]) if len(sys.argv) > 5 else 480, len(sys.argv) > 6)
    if qual == 'foto':   # foto nome t1,t2 pasta
        i = acha(sys.argv[2]); s, ov, q = monta(i); [cv2.imwrite(f'{sys.argv[4]}/{PL[i][0]}_{t}.jpg', quadro(s, ov, q.a, float(t))[..., ::-1], [1, 93]) for t in sys.argv[3].split(',')]
    if qual == 'render':   # varios processos podem rodar juntos: cada um pega o proximo plano livre
        os.makedirs(VID, exist_ok=True); confere_tempos(); so = [acha(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(PL)); L.omp_set_num_threads(1) if False else None
        for i in so:
            arq = f'{VID}/{i:03d}_{PL[i][0]}.mp4'; tr = arq.replace('.mp4', '.fazendo')
            if os.path.exists(arq) and len(sys.argv) <= 2: continue
            try: f_ = os.open(tr, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f_, str(os.getpid()).encode()); os.close(f_)
            except FileExistsError:
                dono = open(tr).read().strip()
                if not dono.isdigit() or os.path.exists(f'/proc/{dono}') and dono != str(os.getpid()): continue   # outro processo esta nele
                open(tr, 'w').write(str(os.getpid()))
            try: filma(i, VID)
            except FileNotFoundError as e: print('SEM MIDIA', PL[i][0], e, flush=True)
            os.path.exists(tr) and os.remove(tr)
            for pid in [x for x in os.listdir('/proc') if x.isdigit()]:   # fecha os leitores de video que ficaram abertos
                try:
                    if open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()[1] == str(os.getpid()): os.kill(int(pid), 9)
                except (OSError, IndexError): pass
            if len(sys.argv) <= 2 and memoria() > 1500: os.execv(sys.executable, [sys.executable] + sys.argv)
