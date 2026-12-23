"""Alinhador proprio de fala em portugues: descobre em que instante comeca e termina cada SOM da narracao (passo de 5 ms).
O tempo das letras que vem do ElevenLabs anda de 80 em 80 ms; aqui o som de verdade corrige isso (modelo treinado nas nossas narracoes)."""
import numpy as np, json, os, subprocess, unicodedata, ctypes as C, functools, re
AQ = os.path.dirname(os.path.abspath(__file__)); SR = 16000; HOP = 80; FPSA = SR // HOP
MOD = os.path.join(AQ, 'base', 'fala.npz')
FON = ['sil', 'a', 'an', 'e', 'eh', 'en', 'i', 'in', 'o', 'oh', 'on', 'u', 'un', 'w', 'j', 'p', 'b', 't', 'd', 'k', 'g', 'f', 'v', 's', 'z', 'S', 'Z', 'm', 'n', 'J', 'l', 'L', 'r', 'R', 'tS', 'dZ']
IF = {f: i for i, f in enumerate(FON)}; VOGAIS = {'a', 'an', 'e', 'eh', 'en', 'i', 'in', 'o', 'oh', 'on', 'u', 'un', 'w', 'j'}
MINI = {**{f: 4 for f in FON}, 'sil': 3, 'r': 3, 'b': 4, 'd': 4, 'g': 4, 'p': 6, 't': 6, 'k': 6, 'tS': 9, 'dZ': 8, 's': 8, 'S': 8, 'z': 6, 'f': 7, 'v': 5, 'a': 6, 'w': 4, 'j': 4}

# ---------------------------------------------------------------- letra -> som (portugues do Brasil)
ACC = {'á': ('a', 1), 'à': ('a', 1), 'â': ('a', 1), 'ã': ('an', 1), 'é': ('eh', 1), 'ê': ('e', 1), 'í': ('i', 1), 'ó': ('oh', 1), 'ô': ('o', 1), 'õ': ('on', 1), 'ú': ('u', 1), 'ü': ('u', 0)}
V_ = 'aeiouáàâãéêíóôõúüy'; EI = 'eiéêíy'
ATONAS = {'o': ['u'], 'os': ['u', 's'], 'e': ['i'], 'de': ['dZ', 'i'], 'do': ['d', 'u'], 'dos': ['d', 'u', 's'], 'no': ['n', 'u'], 'nos': ['n', 'u', 's'], 'que': ['k', 'i'], 'se': ['s', 'i'], 'me': ['m', 'i'], 'te': ['tS', 'i'], 'ao': ['a', 'w'], 'aos': ['a', 'w', 's'], 'por': ['p', 'u', 'r'], 'lhe': ['L', 'i']}
def palavra(p):
    """'carnaval' -> [(som, i, j)] com o intervalo de letras de cada som"""
    n = len(p); o = [];
    if p in ATONAS and p not in ('por',):  # palavrinhas atonas
        f = ATONAS[p]; k = n / len(f); return [(x, min(n - 1, int(i * k)), max(int(i * k) + 1, int((i + 1) * k))) for i, x in enumerate(f)]
    g = lambda i: p[i] if 0 <= i < n else ''; vog = lambda c: c != '' and c in V_; i = 0
    while i < n:
        c = p[i]; d = g(i + 1); fim = i == n - 1 or (i == n - 2 and d == 's')
        if c in V_:
            if c in ACC: f, ac = ACC[c]; base = f
            else: f = {'a': 'a', 'e': 'e', 'i': 'i', 'o': 'o', 'u': 'u', 'y': 'i'}[c]; ac = 0
            nas = d in ('m', 'n') and not vog(g(i + 2)) and g(i + 2) != 'h' and d != ''
            if f in ('an', 'on'):  # ão, ãe, õe, ã
                if d in ('o', 'e', 'i'): o += [(f, i, i + 1), ('w' if d == 'o' else 'j', i + 1, i + 2)]; i += 2; continue
                o.append((f, i, i + 1)); i += 1 + (1 if nas else 0); continue
            if nas:
                b = {'a': 'an', 'e': 'en', 'eh': 'en', 'i': 'in', 'o': 'on', 'oh': 'on', 'u': 'un'}[f]; o.append((b, i, i + 2)); u = i + 2 >= n or (i + 2 == n - 1 and g(i + 2) == 's')
                if u and d == 'm' and f == 'a': o[-1] = (b, i, i + 1); o.append(('w', i + 1, i + 2))
                elif u and f in ('e', 'eh'): o[-1] = (b, i, i + 1); o.append(('j', i + 1, i + 2))
                i += 2; continue
            ant = g(i - 1)
            if not ac:
                tonicas = sum(1 for z in p if z in V_)
                if c == 'o' and fim and tonicas > 1: f = 'w' if vog(ant) and ant not in 'uo' else 'u'
                elif c == 'e' and fim and tonicas > 1: f = 'j' if vog(ant) and ant not in 'ie' else 'i'
                elif c == 'i' and vog(ant) and ant not in 'iu' and not (d == 'n' and g(i + 2) == 'h') and not (d in 'mnrlz' and d != '' and not vog(g(i + 2))): f = 'j'
                elif c == 'u' and vog(ant) and ant not in 'ui': f = 'w'
            o.append((f, i, i + 1)); i += 1; continue
        if c == 'h': i += 1; continue
        if c == 'c' and d == 'h': o.append(('S', i, i + 2)); i += 2; continue
        if c == 'l' and d == 'h': o.append(('L', i, i + 2)); i += 2; continue
        if c == 'n' and d == 'h': o.append(('J', i, i + 2)); i += 2; continue
        if c == 'r':
            if d == 'r': o.append(('R', i, i + 2)); i += 2; continue
            o.append(('R' if i == 0 or g(i - 1) in 'nls' and g(i - 1) else 'r', i, i + 1)); i += 1; continue
        if c == 's':
            if d == 's' or d == 'ç' or (d == 'c' and g(i + 2) in EI and g(i + 2)): o.append(('s', i, i + 2)); i += 2; continue
            o.append(('z' if (vog(g(i - 1)) and vog(d)) or (d and d in 'bdgmnlrvz') else 's', i, i + 1)); i += 1; continue
        if c == 'x':
            if d == 'c' and g(i + 2) in EI and g(i + 2): o.append(('s', i, i + 2)); i += 2; continue
            f = 'S' if i == 0 else ('z' if g(i - 1) in 'eê' and i == 1 and vog(d) else 'S' if vog(d) else 's'); o.append((f, i, i + 1)); i += 1; continue
        if c == 'ç': o.append(('s', i, i + 1)); i += 1; continue
        if c == 'c':
            if d and d in EI: o.append(('s', i, i + 1)); i += 1; continue
            o.append(('k', i, i + (2 if d == 'c' else 1))); i += 2 if d == 'c' else 1; continue
        if c == 'q':
            if d == 'u':
                if g(i + 2) and g(i + 2) in EI and not p.startswith(('cinqu', 'tranqu', 'frequ', 'equest', 'sequê', 'consequ', 'delinqu')): o.append(('k', i, i + 2)); i += 2; continue
                o += [('k', i, i + 1), ('w', i + 1, i + 2)]; i += 2; continue
            o.append(('k', i, i + 1)); i += 1; continue
        if c == 'g':
            if d == 'u' and g(i + 2) and g(i + 2) in EI: o.append(('g', i, i + 2)); i += 2; continue
            if d == 'u' and vog(g(i + 2)): o += [('g', i, i + 1), ('w', i + 1, i + 2)]; i += 2; continue
            o.append(('Z' if d and d in EI else 'g', i, i + 1)); i += 1; continue
        if c in 'td':
            prox = d; ie = (d and d in 'iíy') or (d == 'e' and (i + 2 == n or (i + 3 == n and g(i + 2) == 's')) and sum(1 for z in p if z in V_) > 1); o.append(({'t': 'tS', 'd': 'dZ'}[c] if ie else c, i, i + 1)); i += 1; continue
        if c == 'l':
            o.append(('l' if vog(d) else 'w', i, i + 1)); i += 1; continue
        if c == 'z': o.append(('s' if i == n - 1 else 'z', i, i + 1)); i += 1; continue
        if c == 'w': o.append(('w', i, i + 1)); i += 1; continue
        f = {'j': 'Z', 'b': 'b', 'p': 'p', 'f': 'f', 'v': 'v', 'm': 'm', 'n': 'n', 'k': 'k'}.get(c)
        if f: o.append((f, i, i + 1))
        i += 1
    return o
def sons(lt):
    """[(letra, ini, fim)] -> [(som, ini, fim, palavra)] com 'sil' onde ha pontuacao ou espaco"""
    o = []; w = []; k = 0
    def fecha():
        nonlocal w, k
        if not w: return
        p = ''.join(c for c, _, _ in w).lower()
        for f, i, j in palavra(p): j = min(j, len(w)); i = min(i, len(w) - 1); o.append((f, w[i][1], w[max(i, j - 1)][2], k))
        k += 1; w = []
    for c, a, b in lt:
        if c.isalpha(): w.append((c, a, b)); continue
        fecha()
        if c in ' -—\n' or not c.isspace():
            if o and o[-1][0] == 'sil': o[-1] = ('sil', o[-1][1], b, -1 if c != ' ' or o[-1][3] == -1 else -2)
            else: o.append(('sil', a, b, -2 if c in ' -' else -1))   # -1 pausa provavel, -2 so um espaco
    fecha(); return o

# ---------------------------------------------------------------- som -> numeros
@functools.lru_cache(None)
def _banco(n=26, nf=512):
    mel = lambda f: 2595 * np.log10(1 + f / 700); inv = lambda m: 700 * (10 ** (m / 2595) - 1); p = inv(np.linspace(mel(80), mel(7600), n + 2)); b = np.floor((nf + 1) * p / SR).astype(int); F = np.zeros((n, nf // 2 + 1))
    for i in range(n): F[i, b[i]:b[i + 1]] = (np.arange(b[i], b[i + 1]) - b[i]) / max(1, b[i + 1] - b[i]); F[i, b[i + 1]:b[i + 2]] = (b[i + 2] - np.arange(b[i + 1], b[i + 2])) / max(1, b[i + 2] - b[i + 1])
    k = np.arange(n); D = np.array([np.cos(np.pi * q * (2 * k + 1) / (2 * n)) for q in range(13)]); return F, D
def mfcc(x):
    F, D = _banco(); x = np.append(x[0], x[1:] - .97 * x[:-1]); n = len(x) // HOP; q = np.pad(x, (160, 480)); ix = np.arange(320)[None] + np.arange(n)[:, None] * HOP; S = np.abs(np.fft.rfft(q[ix] * np.hamming(320), 512)) ** 2; E = np.log(S @ F.T + 1e-7); c = E @ D.T / 5.; d = lambda a: (np.roll(a, -2, 0) * 2 + np.roll(a, -1, 0) - np.roll(a, 1, 0) - np.roll(a, 2, 0) * 2) / 5.; d1 = d(c); return np.concatenate([c, d1 * 2.0, d(d1) * 2.0], 1).astype(np.float32)
def le(arq, ini=None, dur=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(ini)] if ini is not None else []) + (['-t', str(dur)] if dur else []) + ['-i', arq, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']; return np.frombuffer(subprocess.check_output(c), np.float32)

_C = r'''
#include <stdlib.h>
#include <string.h>
// caminho mais provavel: estados em ordem; cada estado = uma linha da matriz de notas (T x P); salto[s]=1 pode ser pulado
double viterbi(int T,int P,const float*L,int S,const int*fon,const int*lo,const int*hi,const int*salto,int*sai){
  double*a=malloc(S*8),*b=malloc(S*8); signed char*bt=malloc((size_t)T*S); const double NEG=-1e30; for(int s=0;s<S;s++)a[s]=NEG;
  for(int s=0;s<S;s++){ if(lo[s]<=0) a[s]=L[fon[s]]; if(!salto[s])break; }
  for(int t=1;t<T;t++){ const float*l=L+(size_t)t*P; signed char*B=bt+(size_t)t*S; for(int s=0;s<S;s++){ if(t<lo[s]||t>hi[s]){b[s]=NEG;B[s]=0;continue;} double m=a[s];int q=0; int k=1; while(s-k>=0){ if(a[s-k]>m){m=a[s-k];q=k;} if(!salto[s-k]||k>24)break; k++; } b[s]=m<=NEG?NEG:m+l[fon[s]]; B[s]=q; } double*z=a;a=b;b=z; }
  int s=S-1; while(s>0&&salto[s]&&a[s]<=NEG)s--; { int q=S-1; double m=a[q]; int f=q; while(q>0&&salto[q]){q--; if(a[q]>m){m=a[q];f=q;}} s=f; } double r=a[s]; for(int t=T-1;t>=0;t--){ sai[t]=s; if(t>0) s-=bt[(size_t)t*S+s]; } free(a);free(b);free(bt); return r; }
'''
@functools.lru_cache(None)
def _lib():
    so = os.path.join(AQ, 'libalinha.so'); src = '/tmp/alinha.c'
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(os.path.abspath(__file__)): open(src, 'w').write(_C); subprocess.check_call(['gcc', '-O3', '-shared', '-fPIC', '-o', so, src])
    l = C.CDLL(so); l.viterbi.restype = C.c_double; return l
def _notas(X, M):
    """log-probabilidade de cada som em cada quadro"""
    o = np.empty((len(X), len(FON)), np.float32)
    for i in range(len(FON)): mu, W, k = M['mu'][i], M['W'][i], M['k'][i]; d = (X - mu) @ W; o[:, i] = k - .5 * (d * d).sum(1)
    return o
def _ajusta(X, y, ant=None):
    """uma gaussiana cheia por som, puxada para a media geral quando ha pouco dado"""
    D = X.shape[1]; G = np.cov(X.T) + np.eye(D) * 1e-3; mu, W, k = np.zeros((len(FON), D)), np.zeros((len(FON), D, D)), np.zeros(len(FON)); gm = X.mean(0)
    for i in range(len(FON)):
        q = X[y == i]; n = len(q)
        if n < 60: m_, S = gm if n < 5 else q.mean(0), G
        else: m_ = q.mean(0); S = np.cov(q.T); a = 400 / (400 + n); S = S * (1 - a) + (np.diag(np.diag(S)) * .5 + G * .5) * a
        S = S + np.eye(D) * 2e-3; w, U = np.linalg.eigh(S); w = np.maximum(w, 1e-3); mu[i] = m_; W[i] = U / np.sqrt(w); k[i] = -.5 * np.log(w).sum()
    return dict(mu=mu.astype(np.float32), W=W.astype(np.float32), k=k.astype(np.float32))
def alinha(X, sn, M, folga=.16):
    """X = quadros; sn = [(som, ini, fim, palavra)] -> [(som, ini, fim, palavra)] corrigido"""
    T = len(X); L = np.ascontiguousarray(_notas(X, M), np.float32); fo, lo, hi, sa, dono = [], [], [], [], []
    for i, (f, a, b, w) in enumerate(sn):
        m = MINI[f]; g = folga + (.10 if f == 'sil' else 0)
        for j in range(m): fo.append(IF[f]); lo.append(max(0, int((a - g) * FPSA))); hi.append(int((b + g) * FPSA) + 1); sa.append(int(f == 'sil')); dono.append(i)
    lo[0] = 0; hi[-1] = T; ar = [np.ascontiguousarray(np.array(v, np.int32)) for v in (fo, lo, hi, sa)]
    for j in range(MINI[sn[-1][0]]): ar[2][-1 - j] = T
    s = np.empty(T, np.int32); p = lambda a: a.ctypes.data_as(C.c_void_p); r = _lib().viterbi(T, len(FON), p(L), len(fo), p(ar[0]), p(ar[1]), p(ar[2]), p(ar[3]), p(s))
    if r < -1e29: return None, None
    d = np.array(dono)[s]; o = []; y = np.array(fo)[s]
    for i, (f, a, b, w) in enumerate(sn):
        k = np.flatnonzero(d == i)
        if len(k): o.append((f, k[0] / FPSA, (k[-1] + 1) / FPSA, w))
    return o, y
def partes(raiz):
    """todas as falas com audio e letras: (arquivo, voz, [(letra, ini, fim)])"""
    for d in sorted(os.listdir(raiz)):
        f = f'{raiz}/{d}/info.json'
        if not os.path.exists(f): continue
        for p in json.load(open(f))['partes']:
            a = f"{raiz}/{d}/{p['arquivo']}"; j = a.replace('.mp3', '.json')
            if os.path.exists(a) and os.path.exists(j): yield a, p.get('voz') or 'narrador', letras(j)
def letras(j):
    al = json.load(open(j))['alignment']; ini = al.get('character_start_times_seconds') or al['starts']; fim = al.get('character_end_times_seconds') or al['ends']; o = []; dentro = False
    for c, u, v in zip(al['characters'], ini, fim):
        if c == '[': dentro = True
        if not dentro: o.append((c, u, v))
        if c == ']': dentro = False
    return o
def normaliza(X, st=None):
    st = st or (X.mean(0), X.std(0)); return (X - st[0]) / st[1], st
def treina(raiz, voltas=7):
    D = [];
    for a, voz, lt in partes(raiz): D.append([a, voz, sons(lt), mfcc(le(a))])
    vz = {}
    for x in D: vz.setdefault(x[1] if x[1] == 'narrador' else x[0], []).append(x)
    st = {}
    for v, l in vz.items(): X = np.concatenate([x[3] for x in l]); _, s = normaliza(X); st[v] = s; [x.__setitem__(3, normaliza(x[3], s)[0].astype(np.float32)) for x in l]
    M = None; print('falas', len(D), 'minutos', round(sum(len(x[3]) for x in D) / FPSA / 60, 1), flush=True)
    for it in range(voltas):
        Xs, ys, mv = [], [], []
        for x in D:
            if M is None: y = np.zeros(len(x[3]), int); [y.__setitem__(slice(int(a * FPSA), max(int(a * FPSA) + 1, int(b * FPSA))), IF[f]) for f, a, b, w in x[2]]
            else:
                o, y = alinha(x[3], x[2], M, .20 if it < 3 else .16)
                if o is None: print('  sem caminho', x[0]); continue
                mv.append(np.mean([abs(b[1] - a[1]) for a, b in zip([s for s in x[2] if s[0] != 'sil'], [s for s in o if s[0] != 'sil'])]))
            Xs.append(x[3]); ys.append(y)
        M = _ajusta(np.concatenate(Xs), np.concatenate(ys)); print('volta', it, 'ajuste medio em relacao ao ElevenLabs (ms)', round(float(np.mean(mv)) * 1000, 1) if mv else '-', flush=True)
    s = st['narrador']; np.savez_compressed(MOD, **M, media=s[0], desvio=s[1]); return M
@functools.lru_cache(None)
def modelo(): z = np.load(MOD); return {k: z[k] for k in z.files}
def fones(arq_mp3, voz='narrador'):
    """narracao pronta -> [(som, ini, fim, palavra)] no tempo do arquivo (com cache ao lado do modelo)"""
    M = modelo(); X = mfcc(le(arq_mp3)); st = (M['media'], M['desvio']) if voz == 'narrador' else None; X, _ = normaliza(X, st); o, _ = alinha(X.astype(np.float32), sons(letras(arq_mp3.replace('.mp3', '.json'))), M); return o
if __name__ == '__main__':
    import sys
    if sys.argv[1] == 'treina': treina(sys.argv[2])
    if sys.argv[1] == 'g2p':
        for p in sys.argv[2:]: print(p, ' '.join(f for f, _, _ in palavra(p.lower())))
