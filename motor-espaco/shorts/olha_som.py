"""espectrograma do som final com as falas marcadas, e procura por toque agudo de moeda (dois sinos agudos seguidos)"""
import sys, json, numpy as np, soundfile as sf, cv2
from scipy.signal import stft, find_peaks
SH = '/home/claude/work/starship/shorts/'
for n in sys.argv[2:]:
    x, sr = sf.read(f'{SH}{n}/final.wav', dtype='float32'); m = x.mean(1); f, t, Z = stft(m, sr, nperseg=4096, noverlap=4096 - 960); S = 20 * np.log10(np.abs(Z) + 1e-7); fr = np.geomspace(40, 16000, 420); I = np.array([np.interp(fr, f, S[:, k]) for k in range(S.shape[1])]).T; I = np.clip((I + 90) / 75, 0, 1); im = cv2.applyColorMap((I[::-1] * 255).astype(np.uint8), cv2.COLORMAP_INFERNO); im = cv2.resize(im, (2400, 420), interpolation=cv2.INTER_AREA); T = len(m) / sr; L = json.load(open(f'{SH}{n}/linha.json'))
    r = np.sqrt(np.convolve(m ** 2, np.ones(2400) / 2400, 'same'))[::sr // 50]; e = np.zeros((110, 2400, 3), np.uint8); y = np.interp(np.linspace(0, len(r) - 1, 2400), np.arange(len(r)), 20 * np.log10(r + 1e-6))
    for i in range(2400): h = int(np.clip((y[i] + 50) / 45, 0, 1) * 105); e[110 - h:, i] = (90, 200, 120)
    for b in L['blocos']: a, z = int(b['t0'] / T * 2400), int(b['t1'] / T * 2400); cv2.rectangle(e, (a, 0), (z, 7), (60, 200, 255), -1)
    for s in range(0, int(T) + 1, 5): cv2.putText(im, str(s), (int(s / T * 2400) + 2, 12), 0, .45, (255, 255, 255), 1); cv2.line(im, (int(s / T * 2400), 0), (int(s / T * 2400), 420), (90, 90, 90), 1)
    cv2.imwrite(f'{sys.argv[1]}_{n}.png', np.vstack([im, e]))
    # sinos: picos estreitos acima de 900 Hz, fora da fala, que nascem de repente e somem devagar
    g = (f > 1000) & (f < 6000); A = np.abs(Z)[g]; fl = np.median(A, 0) + 1e-6; pk = A.max(0) / fl; fala = np.zeros(len(t), bool)
    for b in L['blocos']: fala |= (t > b['t0'] - .05) & (t < b['t1'] + .15)
    q = [(round(float(t[k]), 2), int(f[g][A[:, k].argmax()]), round(float(20 * np.log10(A[:, k].max() + 1e-9)), 1), round(float(pk[k]), 1)) for k in range(len(t)) if not fala[k] and pk[k] > 14 and 20 * np.log10(A[:, k].max() + 1e-9) > -52]
    print(n, 'toques agudos fora da fala:', q[:20] or 'nenhum'); d = np.abs(np.diff(m)); print('   maior salto entre amostras:', round(float(d.max()), 3), 'em', round(float(d.argmax() / sr), 2), 's; silencios > 0,25 s:', [(round(i / 50, 2)) for i in range(len(r) - 12) if (20 * np.log10(r[i:i + 12] + 1e-6) < -48).all()][:6] or 'nenhum')
