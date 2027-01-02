"""Linha do tempo da voz dos Shorts de EUA vs Cuba (kit do El Nino e do MERS): narracao nova (um pouco mais rapida, pausas enxutas) + falas dos personagens que ja existiam.
So corta dentro de silencio, com emenda suave: nenhuma palavra e cortada nem volta. Saida: shorts/<nome>/voz.wav e linha.json"""
import os, sys, json, subprocess, re
import numpy as np, soundfile as sf
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/..', AQ + '/../../m3d', AQ + '/../..']
SD = '/home/claude/work/ira'; SH = SD + '/shorts'; NR = '/home/claude/canal-dark/narracoes'; RT = '/home/claude/canal-dark/roteiros'; SR = 48000; VEL = 1.0
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def le(p): return sf.read(p, dtype='float32')[0]
def env(x, h=240): k = len(x) // h; return 20 * np.log10(np.sqrt((x[:k * h].reshape(k, h) ** 2).mean(1)) + 1e-9)
def silencios(x, mini=.12, db=-34):
    h = 240; e = env(x, h); at = e > np.percentile(e, 95) + db; o = []; i = 0; k = len(at)
    while i < k:
        if not at[i]:
            z = i
            while z < k and not at[z]: z += 1
            if (z - i) * h / SR >= mini: o.append((i * h / SR, z * h / SR))
            i = z
        else: i += 1
    return o
def lufs(x):
    sf.write('/tmp/_l.wav', x, SR); e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', '/tmp/_l.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
CAD = 'highpass=f=75,equalizer=f=3200:t=q:w=1.1:g=1.5,acompressor=threshold=-24dB:ratio=2.6:attack=6:release=140:makeup=2'
def narracao(nome):
    """-> som ja acelerado a 48 kHz e as palavras medidas no som, com tempos do som acelerado"""
    d = f'{SH}/{nome}'; os.makedirs(d, exist_ok=True); mp3 = f'{NR}/short-ira-{nome}/parte_01.mp3'; ff('-i', mp3, '-ac', '1', '-ar', '48000', '-c:a', 'pcm_f32le', d + '/orig.wav'); x = le(d + '/orig.wav')
    al = json.load(open(f'{NR}/short-ira-{nome}/parte_01.json')); A = al['alignment']; tx = ''.join(A['characters']); st, en = A['character_start_times_seconds'], A['character_end_times_seconds']; ce = json.load(open(f'{RT}/short-ira-{nome}.json'))['cenas']; bl = []; i = 0
    for k, c in enumerate(ce): f = c['fala_voz']; q = tx.find(f, i); assert q >= 0, f; i = q + len(f); bl.append(dict(i=k, voz='narrador', secao=None, ref=None, t0=round(max(0., st[q] - .02), 3), t1=round(min(len(x) / SR, en[i - 1] + .06), 3), palavras=[]))
    json.dump(dict(dur=len(x) / SR, blocos=bl), open(d + '/tempos_orig.json', 'w')); import palco as P; F = P.Fala(d + '/orig.wav', d + '/tempos_orig.json', f'{NR}/short-ira-{nome}', f'{RT}/short-ira-{nome}.json'); W = [[(w, float(a), float(b)) for w, a, b in F.palavras(b) if _limpa(w)] for b in range(len(bl))]
    ff('-i', d + '/orig.wav', *([] if abs(VEL - 1) < 1e-3 else ['-af', f'rubberband=tempo={VEL}:transients=crisp:detector=compound:phase=laminar:window=standard:formant=preserved:pitchq=quality']), '-ar', '48000', '-c:a', 'pcm_f32le', d + '/vel.wav'); y = le(d + '/vel.wav')
    # confere o atraso do acelerador: compara as curvas de volume
    ex, ey = env(x), env(y); tx_ = np.arange(len(ex)) * 240 / SR / VEL; a = np.interp(np.arange(len(ey)) * 240 / SR, tx_, ex); a = np.maximum(a, -60); b = np.maximum(ey, -60); a -= a.mean(); b -= b.mean(); c = [(float((a[max(0, -s):len(a) - max(0, s)] * b[max(0, s):len(b) - max(0, -s)]).sum()), s) for s in range(-40, 41)]; at = max(c)[1] * 240 / SR; print(nome, 'original', round(len(x) / SR, 2), 'acelerado', round(len(y) / SR, 2), 'atraso', at)
    return y, [[(w, p0 / VEL + at, p1 / VEL + at) for w, p0, p1 in B] for B in W], ce
_limpa = lambda w: re.sub(r'[^0-9A-Za-zÀ-ÿ]', '', w)          # o medidor marca com ? um respiro solto depois da frase: nao e palavra
def monta(nome, plano, fim=1.0):
    """plano = lista de ('n', bloco, gap_antes[, {palavra_k: pausa}]) para o narrador, ou ('p', bloco do filme, gap_antes, voz) para personagem.
    gap = silencio antes da fala; dentro da fala, silencio comprido vira .19 s (ou o que for pedido depois da palavra k)"""
    y, W, ce = narracao(nome); sil = silencios(y); fv = le(SD + '/audio/voz.wav'); FT = json.load(open(SD + '/audio/tempos.json'))['blocos']; FP = json.load(open(SD + '/audio/palavras.json')); RF = json.load(open(RT + '/projeto-meridian.json'))['cenas']; alvo = lufs(y); o = [np.zeros(0, np.float32)]; T = 0.; L = []; usado = []
    ey = env(y); pico = np.percentile(ey, 95); borda = [0.]
    for p_, q_ in zip(W, W[1:]): i0, i1 = int((p_[-1][2] - .06) * SR / 240), int((q_[0][1] + .06) * SR / 240); k = i0 + int(np.argmin(np.convolve(ey[i0:i1 + 1], np.ones(5) / 5, 'same')[2:-2])) + 2 if i1 - i0 > 6 else (i0 + i1) // 2; borda.append(k * 240 / SR)
    borda.append(len(y) / SR)
    def poe(seg, gap): nonlocal T; n = int(round(gap * SR)); f = int(.006 * SR); s = seg.copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); o.append(np.zeros(n, np.float32)); o.append(s); a = T + n / SR; T = a + len(s) / SR; return a
    for it in plano:
        if it[0] == 'p':
            _, b, gap, voz = it; x = FT[b]; a, z = x['t0'] - .03, x['t1'] + .05; s = fv[int(a * SR):int(z * SR)]; g = 10 ** ((alvo - lufs(np.pad(s, (0, max(0, SR // 2 - len(s)))))) / 20); s = s * min(g, 2.2) * (.90 ); t = poe(s, gap); L.append(dict(tipo='p', bloco=b, voz=voz, fala=RF[b]['fala'], t0=t, t1=T, filme=a, palavras=[(w, p0 - a + t, p1 - a + t) for w, p0, p1 in FP[b]])); continue
        _, b, gap, *r = it; pa = r[0] if r else {}; w = W[b]; a, z = borda[b], borda[b + 1]; e = env(y[int(a * SR):int(z * SR)]); at_ = np.flatnonzero(e > pico - 38); z = min(z, a + (at_[-1] + 1) * 240 / SR + .06); a = max(a, a + at_[0] * 240 / SR - .035)
        dentro = [q for q in sil if q[0] > a + .05 and q[1] < z - .05]; pt = [a]; seg = []; at = a; t_ini = None; mapa = []
        for q0, q1 in dentro:
            k = max([i for i, x in enumerate(w) if x[1] < (q0 + q1) / 2] or [0]); des = pa.get(k, min(q1 - q0, .19)); 
            if abs(des - (q1 - q0)) < .02: continue
            m0, m1 = (q0 + min(.05, (q1 - q0) / 3), q1 - min(.05, (q1 - q0) / 3)); seg.append((at, m0, max(0., des - (m0 - q0) - (q1 - m1)))); at = m1
        seg.append((at, z, 0.)); g = gap
        usado += [(s_, e_, b) for s_, e_, _d in seg]
        for s_, e_, dp in seg: t = poe(y[int(s_ * SR):int(e_ * SR)], g); mapa.append((s_, e_, t)); t_ini = t if t_ini is None else t_ini; g = dp
        f = lambda t: next((tt + (t - s_) for s_, e_, tt in mapa if t <= e_ + 1e-6 and t >= s_ - .09), mapa[-1][2] + (t - mapa[-1][0])); L.append(dict(tipo='n', bloco=b, voz='narrador', fala=ce[b]['fala'], t0=t_ini, t1=T, palavras=[(x, f(p0), f(p1)) for x, p0, p1 in w]))
    usado.sort(); assert all(q[1] <= r_[0] + 1e-3 for q, r_ in zip(usado, usado[1:])), 'trecho repetido'; fora = [(round(p_[1], 2), round(q_[0], 2), round(float(ey[int(p_[1] * 200):int(q_[0] * 200) + 1].max() - pico), 1)) for p_, q_ in zip(usado, usado[1:]) if q_[0] - p_[1] > .01]; print('  cortes (so silencio):', max([f_[2] for f_ in fora] or [-99]), 'dB no mais alto, de', len(fora))
    o.append(np.zeros(int(fim * SR), np.float32)); v = np.concatenate(o); d = f'{SH}/{nome}'; afina(v, L); sf.write(d + '/voz.wav', v, SR, subtype='FLOAT'); json.dump(dict(dur=len(v) / SR, blocos=L), open(d + '/linha.json', 'w'), ensure_ascii=False, indent=0); print(nome, 'duracao', round(len(v) / SR, 2)); [print('  ', q['voz'][:5], q['bloco'], round(q['t0'], 2), round(q['t1'], 2), '|', q['fala'][:110]) for q in L]; return L
def afina(v, L, db=-34):
    """acerta a tabela de palavras pelo som: inicio marcado dentro de silencio vai para onde a voz comeca; fim marcado depois de a voz acabar volta para o fim da voz.
    Sem isso a legenda de uma palavra pode acender antes da hora e quem confere pela tabela ve a voz 'acabar' depois de ja ter acabado"""
    h = SR // 200; e = env(v, h); lim = np.percentile(e, 95) + db; n = len(e); ia = iz = 0
    for b in L:
        P = [list(q) for q in b['palavras']]
        for i, (w, a, z) in enumerate(P):
            j = min(n - 1, int(a * SR / h)); k = j
            while k < n and e[k] < lim and (k - j) * h / SR < .5: k += 1
            if .03 <= (k - j) * h / SR < .5 and k * h / SR < z - .04: P[i][1] = round(k * h / SR, 3); ia += 1
            j = min(n - 1, int(z * SR / h)); k = j
            while k > 0 and e[k] < lim and (j - k) * h / SR < .5: k -= 1
            if (j - k) * h / SR >= .03 and (k + 1) * h / SR > P[i][1] + .05: P[i][2] = round((k + 1) * h / SR, 3); iz += 1
        b['palavras'] = [tuple(q) for q in P]
    print('  tabela afinada pelo som:', ia, 'inicios e', iz, 'fins')
# gap = silencio ANTES da fala. Maior antes da virada e antes do soco final.
PL = dict(
    bomba=[('n', 0, .10), ('n', 1, .42), ('n', 2, .42), ('n', 3, .46), ('n', 4, .34), ('n', 5, .46), ('n', 6, .40), ('n', 7, .50)],
    datas=[('n', 0, .10), ('n', 1, .44), ('n', 2, .46), ('n', 3, .34), ('n', 4, .44), ('n', 5, .46), ('n', 6, .42), ('n', 7, .50)],
    bolso=[('n', 0, .10), ('n', 1, .42), ('n', 2, .42), ('n', 3, .34), ('n', 4, .46), ('n', 5, .42), ('n', 6, .46), ('n', 7, .46)])
FIM = dict(bomba=1.2, datas=1.2, bolso=1.2)
if __name__ == '__main__':
    for n in (sys.argv[1].split(',') if len(sys.argv) > 1 else PL): monta(n, PL[n], FIM[n])
