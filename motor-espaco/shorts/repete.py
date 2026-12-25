"""procura pedaco de voz repetido (audio que volta): compara cada 0,18 s com os 2,5 s seguintes"""
import sys, soundfile as sf, numpy as np
S = '/home/claude/work/starship/shorts/'
for n in sys.argv[1:]:
    x, sr = sf.read(S + n + '/voz.wav', dtype='float64'); x = x[::4]; sr //= 4; w = int(.18 * sr); hop = int(.045 * sr); R = int(2.5 * sr); rep = []; top = 0
    for i in range(0, len(x) - w - R, hop):
        a = x[i:i + w]; e = (a ** 2).sum()
        if e / w < 2e-5: continue
        seg = x[i + int(.09 * sr):i + w + R]; N = 1 << int(np.ceil(np.log2(len(seg) + w))); c = np.fft.irfft(np.fft.rfft(seg, N) * np.conj(np.fft.rfft(a, N)), N)[:len(seg) - w]; cs = np.cumsum(np.r_[0., seg ** 2]); en = cs[w:w + len(c)] - cs[:len(c)]; q = np.where(en > .2 * e, c / np.sqrt(e * np.maximum(en, 1e-9)), 0); k = int(q.argmax()); top = max(top, q[k])
        if q[k] > .93: rep.append((round(i / sr, 2), round((i + k) / sr + .09, 2), round(float(q[k]), 3)))
    print(n, 'maior semelhanca', round(float(top), 3), '| repetidos:', rep[:8] or 'nenhum')
