"""Mistura final: voz na frente, musica e efeitos abaixando quando alguem fala. Sai em -14 LUFS.
uso: mix_star.py saida.wav   (depois: junta com o video)"""
import sys, os, json, subprocess, re
import numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from inst_star import SR, bp, lp, hp
SD = '/home/claude/work/starship'; S = SD + '/som'; ALVO = -14.; G_MUS, G_SFX = 1.0, 1.0; BAIXA_M, BAIXA_S = .36, .50
def lufs(arq):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', arq, '-af', 'ebur128=framelog=quiet:peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'LRA:\s+(-?[\d.]+) LU', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
def voz():
    w = S + '/voz48.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SD + '/audio/voz.wav', '-af', 'aresample=48000,highpass=f=75,equalizer=f=3200:t=q:w=1.1:g=1.5,acompressor=threshold=-24dB:ratio=2.6:attack=6:release=140:makeup=2', '-ac', '1', '-c:a', 'pcm_f32le', w], check=True); return sf.read(w, dtype='float32')[0]
def abaixa(v, n):
    """curva de 0 (ninguem fala) a 1 (falando), que chega um pouco antes da fala e solta devagar"""
    j = int(.02 * SR); k = len(v) // j; r = 20 * np.log10(np.sqrt((v[:k * j].reshape(k, j) ** 2).mean(1)) + 1e-9); at = (r > -40).astype(float); q = np.convolve(at, np.ones(9), 'same') > 0; e = np.zeros(k); c = 0.; adi = int(.16 / .02)
    for i in range(k): al = 1. if q[min(k - 1, i + adi)] else 0.; c += (al - c) * (.22 if al > c else .045); e[i] = c
    return np.interp(np.arange(n), np.arange(k) * j + j / 2, e).astype(np.float32)
def mistura():
    """a voz abre espaco so na faixa da fala: o grave e o brilho da musica continuam fortes"""
    v = voz(); m = sf.read(S + '/musica.wav', dtype='float32')[0]; n = len(m); x = sf.read(S + '/sfx.wav', dtype='float32')[0][:n]; n = min(n, len(x)); v = np.pad(v, (0, max(0, n - len(v))))[:n]; e = abaixa(v, n); resto = np.zeros((n, 2), np.float32); meio = np.zeros((n, 2), np.float32)
    for f, gt, (b0, b1, b2) in ((m[:n], G_MUS, (.62, .40, .58)), (x[:n], G_SFX, (.58, .50, .55))):
        g_ = lambda q: (gt * (1 - (1 - q) * e))[:, None].astype(np.float32)
        lo = lp(f, 240); resto += lo * g_(b0); f = f - lo; del lo; hi = hp(f, 5200); resto += hi * g_(b2); f -= hi; del hi; meio += f * g_(b1); del f
    return v, meio, resto, e
ALVOS = {38: 10., 41: 9.5, 54: 10., 55: 10., 56: 9.5, 57: 8.5}; FOLGA = 11.5
def folga(v, bed, e, B):
    """mede a voz contra o resto em cada fala e abaixa so onde a voz ficaria escondida"""
    fv, fb = bp(v, 300, 4000), bp(bed.mean(1), 300, 4000); n = len(v); g = np.ones(n // 480 + 2, np.float32); L_ = []
    for i, b in enumerate(B):
        a, z = int(b['t0'] * SR), int(b['t1'] * SR); at = np.abs(v[a:z]) > .01; rv = np.sqrt((fv[a:z][at] ** 2).mean()); rb = np.sqrt((fb[a:z] ** 2).mean()) + 1e-9; d = 20 * np.log10(rv / rb); al = ALVOS.get(i, FOLGA); k = 10 ** ((d - al) / 20) if d < al else 1.; g[max(0, (a - int((.02 if i == 57 else .12) * SR)) // 480):(z + int(.10 * SR)) // 480] = k; L_.append((round(float(d), 1), i, round(20 * np.log10(k), 1)))
    j = 25; g = np.convolve(np.pad(g, j, 'edge'), np.hanning(2 * j + 1) / np.hanning(2 * j + 1).sum(), 'valid')[:len(g)]; return np.interp(np.arange(n), np.arange(len(g)) * 480, g).astype(np.float32), L_
def silaba(v, bed, alvo=6., teto=8.):
    """protege silaba por silaba: se uma batida da musica cai em cima de uma palavra, o meio dela cede por um instante"""
    from scipy.ndimage import maximum_filter1d
    fv, fb = bp(v, 300, 4000), bp(bed.mean(1), 300, 4000); h = SR // 100; k = len(v) // h; w3 = np.ones(3) / 3
    pv, pb = (np.convolve((f[:k * h].reshape(k, h).astype(np.float64) ** 2).mean(1), w3, 'same') + 1e-12 for f in (fv, fb)); dv, db_ = 10 * np.log10(pv), 10 * np.log10(pb)
    q = np.where(dv > -32, np.clip(alvo - (dv - db_), 0, teto), 0.); q = maximum_filter1d(q, 9); j = np.hanning(11); q = np.convolve(q, j / j.sum(), 'same')
    print(f'silaba: cedeu mais de 3 dB em {100 * (q > 3).mean():.1f}% do tempo, mais de 6 dB em {100 * (q > 6).mean():.1f}%')
    return np.interp(np.arange(len(v)), np.arange(k) * h + h / 2, 10 ** (-q / 20)).astype(np.float32)
if __name__ == '__main__':
    v, y, resto, e = mistura(); n = len(v); B = json.load(open(SD + '/audio/tempos.json'))['blocos']; g, L_ = folga(v, y, e, B); print('abaixou o fundo nestas falas (folga antes, bloco, dB):', [q for q in sorted(L_) if q[2] < 0]); y *= g[:, None]; y *= silaba(v, y)[:, None]; _, L_ = folga(v, y, e, B); print('folga final: menores', sorted(L_)[:6], 'media', round(np.mean([q[0] for q in L_]), 1)); y += resto; del resto; y += v[:, None]; sf.write(S + '/premix.wav', y, SR, subtype='FLOAT'); L, lra, pk = lufs(S + '/premix.wav'); g = ALVO - L
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S + '/premix.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.80:level=0:attack=4:release=80:latency=1', '-c:a', 'pcm_s24le', sys.argv[1]], check=True); L2, lra2, pk2 = lufs(sys.argv[1])
    if abs(L2 - ALVO) > .25: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S + '/premix.wav', '-af', f'volume={g + ALVO - L2:.2f}dB,alimiter=limit=0.80:level=0:attack=4:release=80:latency=1', '-c:a', 'pcm_s24le', sys.argv[1]], check=True); L2, lra2, pk2 = lufs(sys.argv[1])
    print(f'premix {L:.1f} LUFS -> final {L2:.1f} LUFS, faixa {lra2:.1f} LU, pico {pk2:.1f} dBFS')
