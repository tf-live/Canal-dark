"""Som do filme de teste: vozes já gravadas, passos na hora em que o calcanhar bate, varredura do raio-x e uma base leve, tudo sintetizado aqui (sem direitos de terceiros).
Uso: python3 som_teste.py [saida.mp4]   -> junta os planos de SAI (sem recodificar a imagem) e põe o som
     python3 som_teste.py som           -> só o som, para conferir antes de os planos ficarem prontos"""
import os, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import filme_teste as F, movimento as Mv
from anim import I, qrot
SR = 48000; R = np.random.RandomState(7); SAI = F.SAI
def bp(x, a, b, o=2): return sosfilt(butter(o, [a / (SR / 2), min(b, SR * .49) / (SR / 2)], 'band', output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def env(n, a, d): t = np.arange(n) / SR; return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.maximum(t - a, 0) / d)
def poe(tr, x, t, g=1., pan=0.):
    i = int(round(t * SR)); x = x[max(0, -i):]; i = max(i, 0); n = min(len(x), len(tr) - i)
    if n > 0: a = (pan + 1) * np.pi / 4; tr[i:i + n, 0] += x[:n] * g * np.cos(a) * 1.414; tr[i:i + n, 1] += x[:n] * g * np.sin(a) * 1.414
# ---------------------------------------------------------------- efeitos
def passo(k=0): n = int(.22 * SR); t = np.arange(n) / SR; b = np.sin(2 * np.pi * np.cumsum(70 + 70 * np.exp(-t * 60)) / SR) * env(n, .002, .035); s = bp(R.randn(n), 900, 3800) * env(n, .001, .016); a = bp(R.randn(n), 2200, 6500) * env(n, .03, .035) * .35; return b * .8 + s * .55 + a * .5
def pano(d=.45): n = int(d * SR); t = np.linspace(0, 1, n); m = Mv.gf(np.abs(R.randn(n)), 260); return bp(R.randn(n), 1800, 7000) * np.sin(np.pi * t) ** 1.2 * (m / m.max()) ** 1.6
def varre(d, f0, f1): n = int(d * SR); t = np.linspace(0, 1, n); f = f0 * (f1 / f0) ** t; e = np.sin(np.pi * np.clip(t * .96 + .02, 0, 1)) ** .7; ph = 2 * np.pi * np.cumsum(f) / SR; s = (np.sin(ph) + .5 * np.sin(2.01 * ph) + .25 * np.sin(3.98 * ph)) * .22; z = bp(R.randn(n), 700, 5200) * .5; return (s + z * .5) * e
def zumbe(d): n = int(d * SR); t = np.arange(n) / SR; e = np.clip(np.minimum(t, d - t) / .35, 0, 1); return (np.sin(2 * np.pi * 98 * t) + .6 * np.sin(2 * np.pi * 147.3 * t + .4 * np.sin(2 * np.pi * .7 * t)) + .3 * np.sin(2 * np.pi * 294 * t)) * e * .25
def tique(f): n = int(.09 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t)) * env(n, .0008, .014)
def brilho():
    o = np.zeros(int(1.3 * SR))
    for i, f in enumerate((1568, 2093, 2637)): n = int(1.1 * SR); t = np.arange(n) / SR; x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)) * env(n, .002, .28); k = int(i * .055 * SR); o[k:k + n] += x[:len(o) - k]
    return o * .3
# ---------------------------------------------------------------- base musical
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def piano(m, d, v=1.): n = int((d + .9) * SR); t = np.arange(n) / SR; f = hz(m); e = env(n, .004, .75) * np.clip((d + .9 - t) / .5, 0, 1); x = np.sin(2 * np.pi * f * t + 1.15 * v * np.exp(-t * 3.2) * np.sin(2 * np.pi * f * t) + .16 * np.exp(-t * 14) * np.sin(2 * np.pi * f * 14 * t)); return x * e * v * (1 + .10 * np.sin(2 * np.pi * 4.6 * t))
def baixo(m, d): n = int((d + .15) * SR); t = np.arange(n) / SR; f = hz(m); return lp((np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .10 * np.sin(6 * np.pi * f * t)) * env(n, .006, .42) * np.clip((d + .15 - t) / .06, 0, 1), 700)
def bumbo(): n = int(.32 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(46 + 85 * np.exp(-t * 38)) / SR) * env(n, .002, .10)
def estalo(): n = int(.16 * SR); x = bp(R.randn(n), 1300, 3600) * env(n, .001, .018); k = int(.011 * SR); y = x.copy(); y[k:] += x[:-k] * .6; return y
def prato(): n = int(.07 * SR); return hp(R.randn(n), 7000) * env(n, .001, .014)
def sala(x, d=1.1, mix=.2):
    n = int(d * SR); o = x.copy()
    for c in (0, 1): ir = R.randn(n) * np.exp(-np.arange(n) / SR * 5.2); ir = lp(ir, 5200); ir /= np.sqrt((ir ** 2).sum()); o[:, c] = x[:, c] * (1 - mix * .4) + fftconvolve(x[:, c], ir)[:len(x)] * mix
    return o
def base(dur, bpm=90.):
    tr = np.zeros((int((dur + 2) * SR), 2)); b = 60 / bpm; AC = ((57, 60, 64, 67), (53, 57, 60, 64), (50, 57, 60, 65), (52, 56, 62, 64)); BX = (45, 41, 38, 40); c = 0; t = 0.
    while t < dur - .2:
        k = c % 4; ac, bx = AC[k], BX[k]
        for q, g in ((0, .9), (1.5, .55), (2.5, .7)):
            for i, m_ in enumerate(ac): poe(tr, piano(m_, b * 1.2, .55 + .1 * R.rand()), t + q * b + i * .012 + R.normal(0, .004), .085 * g, -.35 + .23 * i)
        for q, m_, g in ((0, bx, 1.), (1.5, bx, .6), (2, bx + 7, .7), (3.5, bx + (12 if k % 2 else 10), .6)): poe(tr, baixo(m_, b * .8), t + q * b, .24 * g)
        if c >= 1:
            for q in (0, 2.5): poe(tr, bumbo(), t + q * b, .34)
            for q in (1, 3): poe(tr, estalo(), t + q * b + .006, .42, .12)
            for q in np.arange(0, 4, .5): poe(tr, prato(), t + q * b + (.055 * b if q % 1 else 0), .085 * (1 if q % 1 else .6), -.25)
        if c >= 2:  # melodia curtinha, uma frase a cada dois acordes
            for q, m_ in (((.5, 76), (1, 79), (1.75, 76)), ((.5, 72), (1.5, 74), (2.25, 76)), ((1, 77), (1.75, 76), (2.5, 72)), ((.5, 74), (1.5, 71), (2.5, 68)))[k]: poe(tr, piano(m_, b * .7, .5), t + q * b, .075, .3)
        c += 1; t += 4 * b
    return tr
def voz(n): a, i, f, v = F.LINHAS[n]; c = ['ffmpeg', '-v', 'error', '-ss', str(i), '-t', str(f - i), '-i', f'{F.NAR}/{a}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']; x = np.frombuffer(subprocess.check_output(c), np.float32).astype(float); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-9) * .16
def batidas(pl):
    """(tempo, força) de cada toque do calcanhar no chão"""
    a = pl.at[0]; e = a.B.esq; n = a.n; o = []
    for sd in ('left', 'right'): j = I[sd + 'Foot']; y = np.min([(a.P[:, j] + qrot(a.G[:, j], np.broadcast_to(z, (n, 3))))[:, 1] for z in e.sola], 0); on = y < .0035; k = np.flatnonzero(on[1:] & ~on[:-1]) + 1; o += [(i / 60, float(np.clip(np.abs(y[max(i - 5, 0)] - y[i]) / .012, .35, 1))) for i in k if i > 3]
    return sorted(o)
def mede(w): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', w, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[-1]; v = lambda c: float(r.split(c)[1].split()[0]); return v('I:'), v('Peak:')
def trilha(dur, alvo=-14.5, teto=-1.2):
    """mixa vozes, efeitos e base para a lista de durações dos planos; grava som.wav e devolve o caminho"""
    P = list(F.PLANOS); t0 = np.r_[0, np.cumsum(dur)]; T = t0[-1]; ini = dict(zip(P, t0)); N = int(round(T * SR)); fx, vz = np.zeros((N, 2)), np.zeros((N, 2)); print('planos', {p: round(float(i), 2) for p, i in ini.items()}, 'total', round(float(T), 2))
    b = batidas(F.PLANOS['p1']()); print('passos', [(round(t, 2), round(g, 2)) for t, g in b])
    for t, g in b: poe(fx, passo(), t, .34 * g * (.55 + .45 * min(t / 2.5, 1)), .25 - .1 * t)
    poe(fx, pano(.5), 3.45, .10); a = ini['p2']; poe(fx, varre(1.30, 1500, 260), a + .43, .17); poe(fx, zumbe(4.6), a + 1.5, .10); poe(fx, varre(1.2, 260, 1500), a + 5.73, .15); poe(fx, pano(.45), a + 1.2, .07); poe(fx, pano(.4), a + 5.8, .05)
    for i in range(12): poe(fx, tique((720, 810, 900, 1010)[i % 4]), a + 2.12 + i * .155, .07, -.25)
    poe(fx, brilho(), ini['p7'] + 3.10, .15, -.1)
    for p, n, d in FALAS: poe(vz, voz(n), ini[p] + d, 1.)
    ms = sala(base(T), 1.2, .22)[:N]; e = np.sqrt(Mv.gf((vz ** 2).mean(1)[::480], 6)); e = np.interp(np.arange(N), np.arange(len(e)) * 480, np.clip(Mv.gf(np.maximum.reduce([np.roll(e, k) for k in range(-12, 13, 4)]), 6) / .05, 0, 1)); ms *= (1 - .62 * e)[:, None]  # a base abaixa quando alguém fala
    fade = np.clip(np.arange(N) / SR / .8, 0, 1) * np.clip((T - np.arange(N) / SR) / 1.8, 0, 1); mix = ms * fade[:, None] * .62 + sala(fx, .7, .16)[:N] + sala(vz, .5, .06)[:N]; mix = np.tanh(mix * 1.15) / 1.15; w = f'{SAI}/som.wav'; cru = f'{SAI}/som_cru.wav'
    grava = lambda x, arq: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', arq], input=x.astype(np.float32).tobytes(), check=True)
    grava(mix, cru); i, _ = mede(cru); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', cru, '-af', f'volume={alvo - i:.2f}dB,alimiter=limit={10 ** (teto / 20) * .97:.4f}:attack=3:release=60:level=false', '-ar', str(SR), '-c:a', 'pcm_s24le', w]); print('volume final (LUFS, pico dB):', mede(w)); return w, dict(vozes=vz, efeitos=fx, base=ms)
FALAS = (('p3', 'pergunta', .12), ('p4', 'duvida', .14), ('p5', 'especie', .14), ('p6', 'nada', .14))
if __name__ == '__main__':
    P = list(F.PLANOS); arq = [f'{SAI}/{p}.mp4' for p in P]
    if sys.argv[1:] == ['som']: trilha([330 / 60, 444 / 60, 261 / 60, 5., 3.6, 5., 4.7, 6.]); sys.exit()  # só o som, sem esperar os planos
    w, _ = trilha([float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a])) for a in arq]); open(f'{SAI}/lista.txt', 'w').write(''.join(f"file '{a}'\n" for a in arq)); s = sys.argv[1] if len(sys.argv) > 1 else f'{SAI}/teste-vangogh.mp4'
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{SAI}/lista.txt', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', s]); print(s)
