"""Remendo de pronuncia do nome SpaceX no Projeto Meridian (01/01/2027).

A narracao original leu a grafia "Speice Ex" com a vogal de "mais": soava "Spaice X" (medido: o primeiro formante da vogal batia com
o de "mais" e "vai", nao com o de "seis"; dois transcritores escreviam "Spice X"). A fabrica regravou as 14 frases com a grafia
"SpaceX" (roteiros/remendo-spacex-a.json, frases soltas, e -d.json, cada frase com a vizinha de antes e a de depois) e este programa
troca SO a palavra em cada frase: corta no chiado do S dos dois lados, poe a palavra nova e acerta o tamanho no chiado e na pausa,
para o resto da narracao ficar no mesmo lugar, amostra por amostra. Voz nenhuma e esticada nem tem o tom mexido.

uso: python3 remendo_spacex.py mede | aplica
saida: narracoes/<video>/remendo/parte_NN.flac (a parte inteira, do mesmo tamanho) e remendo/relatorio.json
"""
import json, re, subprocess, os, sys, numpy as np, parselmouth, soundfile as sf
R = '/home/claude/canal-dark'
ORIG = {'longo': ('narracoes/projeto-meridian', 'roteiros/projeto-meridian.json'), 'oito': ('narracoes/short-meridian-oito', 'roteiros/short-meridian-oito.json')}
G_VELHA, G_NOVA = 'Spêice Éx', 'SpaceX'
DEC = '/home/claude/work/meridian/remendo/dec'
def wav_de(mp3, _c={}):
    if mp3 in _c: return _c[mp3]
    os.makedirs(DEC, exist_ok=True); out = DEC + '/' + mp3.replace('/', '_').replace('.mp3', '.wav')
    if not os.path.exists(out): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/{mp3}', '-ac', '1', '-c:a', 'pcm_f32le', out], check=True)
    _c[mp3] = sf.read(out, dtype='float32'); return _c[mp3]
def alinh(mp3):
    al = json.load(open(f'{R}/{mp3[:-4]}.json'))['alignment']
    return ''.join(al['characters']), al['character_start_times_seconds'], al['character_end_times_seconds']
def quadros(x, sr, t0, t1, hop=.005, jan=.020):
    a = max(0, int((t0 - .05) * sr)); b = min(len(x), int((t1 + .05) * sr))
    pit = parselmouth.Sound(x[a:b].astype(np.float64), sr, a / sr).to_pitch_ac(time_step=hop, pitch_floor=70, pitch_ceiling=400, voicing_threshold=.45)
    n = int(jan * sr); w = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / sr); alto = fr >= 3500
    T, DB, HF, VZ = [], [], [], []; t = max(t0, n / sr)
    while t <= t1:
        c = int(t * sr); s = x[c - n // 2: c - n // 2 + n]
        if len(s) < n: break
        s = s.astype(np.float64); sp = np.abs(np.fft.rfft(s * w)) ** 2; f0 = pit.get_value_at_time(t)
        T.append(t); DB.append(20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)); HF.append(float(sp[alto].sum() / (sp.sum() + 1e-12))); VZ.append(0. if f0 != f0 else f0); t += hop
    return np.array(T), np.array(DB), np.array(HF), np.array(VZ)
def corridas(T, DB, HF, VZ):
    """V vogal (tem F0), F chiado (energia no alto), Q quieto (fechamento ou pausa), O resto; corrida de menos de 15 ms se junta a anterior"""
    piso = np.percentile(DB, 95) - 30
    c = ''.join('Q' if db < piso else 'V' if (f0 > 0 and hf < .45) else 'F' if hf >= .45 else 'O' for db, hf, f0 in zip(DB, HF, VZ))
    rs = []; i = 0
    while i < len(c):
        j = i
        while j < len(c) and c[j] == c[i]: j += 1
        r = [c[i], float(T[i]), float(T[j - 1]) + .005]
        if rs and (r[2] - r[1] < .015 or rs[-1][0] == r[0]): rs[-1][2] = r[2]
        else: rs.append(r)
        i = j
    return rs
def marcos(x, sr, ta, tb):
    """[s1] fechamento do p [v1 = ei] [s2] [v2 = e] fechamento do k [s3]: acha cada pedaco no som, de tras para a frente. depois = o que vem apos o s3"""
    T, DB, HF, VZ = quadros(x, sr, ta - .34, tb + .30); rs = corridas(T, DB, HF, VZ); cand = []
    for i3, r3 in enumerate(rs):
        if r3[0] != 'F' or r3[2] - r3[1] < .04: continue
        j = i3 - 1
        while j >= 0 and rs[j][0] == 'O': j -= 1
        if j < 0 or rs[j][0] != 'Q': continue
        kq = j; j -= 1
        while j >= 0 and rs[j][0] in 'VO': j -= 1
        if j < 0 or rs[j][0] != 'F' or rs[kq][1] - rs[j][2] < .06: continue
        i2 = j; j -= 1
        while j >= 0 and rs[j][0] in 'VO': j -= 1
        if j < 0 or rs[j][0] != 'Q' or rs[i2][1] - rs[j][2] < .07: continue
        pq = j; j -= 1
        while j >= 0 and rs[j][0] == 'O' and rs[j][2] - rs[j][1] <= .025: j -= 1
        if j < 0 or rs[j][0] != 'F': continue
        dep = rs[i3 + 1] if i3 + 1 < len(rs) else ['Q', r3[2], r3[2] + .3]
        quieto = sum(max(0., min(r[2], r3[2] + .08) - max(r[1], r3[2])) for r in rs[i3 + 1:] if r[0] == 'Q') / .08      # parte quieta dos 80 ms depois do s3
        m = dict(s1=(rs[j][1], rs[j][2]), pq=(rs[pq][1], rs[pq][2]), v1=(rs[pq][2], rs[i2][1]), s2=(rs[i2][1], rs[i2][2]), v2=(rs[i2][2], rs[kq][1]), kq=(rs[kq][1], rs[kq][2]), s3=(r3[1], r3[2]), depois=(dep[0], dep[2] - dep[1]), quieto=quieto)
        m['erro'] = abs(m['s1'][0] - ta) + abs(m['s3'][1] - tb); cand.append(m)
    if not cand: raise ValueError(('sem marcos', ta, tb, ' '.join(f"{c}{int(round((e - s) * 1000))}" for c, s, e in rs)))
    return min(cand, key=lambda m: m['erro'])
def nivel(x, sr, a, b): s = x[int(a * sr): int(b * sr)].astype(np.float64); return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)
def f0_med(x, sr, a, b):
    p = parselmouth.Sound(x[int((a - .05) * sr): int((b + .05) * sr)].astype(np.float64), sr, a - .05).to_pitch_ac(time_step=.005, pitch_floor=70, pitch_ceiling=400)
    v = [p.get_value_at_time(t) for t in np.arange(a, b, .005)]; v = [u for u in v if u == u]
    return float(np.median(v)) if len(v) >= 5 else 0.
def formantes(x, sr, a, b):
    """F1 e F2 da vogal no comeco (primeiro quarto) e no meio (terco do meio)"""
    seg = parselmouth.Sound(x[int((a - .06) * sr): int((b + .06) * sr)].astype(np.float64), sr, a - .06)
    fo = seg.to_formant_burg(time_step=.005, max_number_of_formants=5, maximum_formant=5000); ts = np.arange(a + .005, b - .004, .005)
    F = [(fo.get_value_at_time(1, t), fo.get_value_at_time(2, t)) for t in ts]; F = [f for f in F if f[0] == f[0] and f[1] == f[1]]
    if len(F) < 6: return None
    n = len(F); m = lambda L, k: int(np.median([f[k] for f in L]))
    return dict(F1=(m(F[:max(2, n // 4)], 0), m(F[n // 3: 2 * n // 3 + 1], 0)), F2=(m(F[:max(2, n // 4)], 1), m(F[n // 3: 2 * n // 3 + 1], 1)))
def itens():
    out = []
    for o, (pasta, rot) in ORIG.items():
        cenas = json.load(open(f'{R}/{rot}'))['cenas']; inf = json.load(open(f'{R}/{pasta}/info.json'))
        for i, c in enumerate(cenas):
            if 'SpaceX' not in c['fala']: continue
            p = [q for q in inf['partes'] if i in q['cenas']][0]
            antes = sum(cenas[j]['fala_voz'].count(G_VELHA) for j in p['cenas'] if j < i)
            out.append((o, i, f"{pasta}/{p['arquivo']}", antes))
    return out
def tomadas(k, o, i):
    """as gravacoes novas desta frase: (nome, mp3, numero da ocorrencia do nome dentro do arquivo)"""
    T = [('a', 'narracoes/remendo-spacex-a/parte_01.mp3', k)]
    if os.path.exists(f'{R}/narracoes/remendo-spacex-d/info.json'):
        rot = json.load(open(f'{R}/roteiros/remendo-spacex-d.json'))['cenas']; inf = json.load(open(f'{R}/narracoes/remendo-spacex-d/info.json'))
        alvo = [j for j, c in enumerate(rot) if 'SpaceX' in c['fala']][k]
        p = [q for q in inf['partes'] if alvo in q['cenas']][0]
        T.append(('d', f"narracoes/remendo-spacex-d/{p['arquivo']}", sum(rot[j]['fala_voz'].count(G_NOVA) for j in p['cenas'] if j < alvo)))
    return T
def encaixe(x, sr, mx, y, my, pont=False):
    """onde cortar e para onde vai a folga. O nucleo novo (do fechamento do p ate o comeco do ultimo s) e sempre mais curto que o velho,
    que tinha uma silaba a mais. Com virgula ou ponto depois do nome, a palavra nova entra inteira, como foi dita, e a folga vira pausa.
    No meio da frase a folga vai primeiro para onde ja ha silencio (o fechamento do p e o do k), depois para os chiados, e so o resto vira pausa."""
    D1x, D3x, D1y, D3y = mx['s1'][1] - mx['s1'][0], mx['s3'][1] - mx['s3'][0], my['s1'][1] - my['s1'][0], my['s3'][1] - my['s3'][0]
    Cx = mx['s3'][0] - mx['s1'][1]; Cy = my['s3'][0] - my['s1'][1]; folga = Cx - Cy
    p_ = min(.040, D1y - .015)                                   # fim do chiado de y que entra junto com o nucleo
    cola = not pont and mx['quieto'] < .5                        # a voz emenda direto na vogal seguinte
    D3 = D3x if cola else min(D3y, D3x + (.02 if pont else .03))
    rem = folga + D3x - D3; ip = ik = e1 = e3 = 0.
    if rem < 0: D3 += rem; rem = 0.
    if not pont:
        ip = min(rem, max(0., min(.025, .105 - (my['pq'][1] - my['pq'][0])))); rem -= ip
        ik = min(rem, max(0., min(.020, .090 - (my['kq'][1] - my['kq'][0])))); rem -= ik
        e1 = min(rem, max(0., min(.025, .135 - D1x))); rem -= e1
        if cola: e3 = min(rem, .035); rem -= e3; D3 += e3
    p = p_ - e1
    if p < 0: p_ = min(D1y - .012, p_ - p); p = max(0., p_ - e1); rem += e1 - (p_ - p)
    p = min(p, D1x - .020)
    d = dict(modo='cola' if cola and rem < .012 else 'pausa', p=p, p_=p_, ip=ip, ik=ik, D1=D1x - p + p_, D3=D3, vazio=rem, folga=folga)
    if cola:
        # o comeco do ultimo chiado vem de y (q_) e o fim fica o de x (D3x - q), que leva para a vogal seguinte
        q_ = min(D3y - .012, max(.030, D3 / 2)); q = D3x - (D3 - q_)
        if q < 0: q_ += q; q = 0.
        d.update(q=q, q_=q_)
        if d['modo'] == 'pausa': d['D3'] = min(D3y, D3x + .03); d['vazio'] = folga - ip - ik - (p_ - p) + D3x - d['D3']        # nao coube: a palavra termina e vem um vazio curto
    return d
def avalia(k, o, i, mp3, antes):
    x, sr = wav_de(mp3); tx, ax, zx = alinh(mp3); px = [m.start() for m in re.finditer(re.escape(G_VELHA), tx)][antes]
    mx = marcos(x, sr, ax[px], zx[px + len(G_VELHA) - 1]); C = []; pont = tx[px + len(G_VELHA): px + len(G_VELHA) + 1] in tuple(',.;:!?')
    for nome, ymp3, n in tomadas(k, o, i):
        y, sry = wav_de(ymp3); assert sry == sr; ty, ay, zy = alinh(ymp3); py = [m.start() for m in re.finditer(re.escape(G_NOVA), ty)][n]
        try: my = marcos(y, sr, ay[py], zy[py + len(G_NOVA) - 1])
        except ValueError as e: print('  sem marcos na tomada', nome, k, str(e)[:160]); continue
        e = encaixe(x, sr, mx, y, my, pont); fo = formantes(y, sr, *my['v1'])
        gv = np.mean([nivel(x, sr, *mx[s]) for s in ('v1', 'v2')]) - np.mean([nivel(y, sr, *my[s]) for s in ('v1', 'v2')])
        gf = np.mean([nivel(x, sr, *mx[s]) for s in ('s1', 's3')]) - np.mean([nivel(y, sr, *my[s]) for s in ('s1', 's3')])
        f = [f0_med(x, sr, *mx['v1']), f0_med(y, sr, *my['v1']), f0_med(x, sr, *mx['v2']), f0_med(y, sr, *my['v2'])]
        st = lambda a, b: abs(12 * np.log2(b / a)) if a and b else 3.
        custo = st(f[0], f[1]) + .5 * min(st(f[2], f[3]), 6.) + abs(gv) * .5 + (99 if not fo or fo['F1'][0] > 480 or fo['F1'][1] > 480 else 0) + e['vazio'] * (1.5 if pont else 8)
        C.append(dict(tomada=nome, mp3=ymp3, my=my, e=e, fo=fo, gv=float(gv), gf=float(gf), f0=f, custo=float(custo)))
    return dict(k=k, origem=o, cena=i, mp3=mp3, mx=mx, fo_x=formantes(x, sr, *mx['v1']), cands=C)
def rampa(n, sobe): t = np.linspace(0, np.pi / 2, n, dtype=np.float64); return (np.sin(t) if sobe else np.cos(t)).astype(np.float32)
def _mais_silencio(seg, sr, onde, quanto):
    """alonga um fechamento de consoante: repete, no meio dele, o proprio trecho quieto (ou poe zeros se ele e curto demais)"""
    n = int(round(quanto * sr))
    if n <= 0: return seg
    h = n // 2; rep = seg[onde - h: onde - h + n].copy() if onde - h >= 0 and onde - h + n <= len(seg) else np.zeros(n, np.float32)
    k = min(int(.002 * sr), n // 2)
    if k: rep[:k] *= rampa(k, True); rep[-k:] *= rampa(k, False)
    return np.concatenate([seg[:onde], rep * .7, seg[onde:]])
def monta(x, sr, mx, y, my, e, gv):
    """devolve a parte x com a palavra trocada (mesmo tamanho) e os limites do trecho mexido, em amostras"""
    S = lambda t: int(round(t * sr)); g = float(10 ** (max(-3., min(3., gv)) / 20)); xf = S(.010)
    c1x = S(mx['s1'][1] - e['p']); c1y = S(my['s1'][1] - e['p_']); fim_x = S(mx['s3'][1]); ini = c1y - xf
    fim_y = S(my['s3'][0] + (e['q_'] if e['modo'] == 'cola' else e['D3'])) + (xf if e['modo'] == 'cola' else 0)
    novo = y[ini: fim_y].astype(np.float32) * g
    novo = _mais_silencio(novo, sr, S((my['kq'][0] + my['kq'][1]) / 2) - ini, e['ik'])            # primeiro o de tras, para nao mexer na posicao do da frente
    novo = _mais_silencio(novo, sr, S((my['pq'][0] + my['pq'][1]) / 2) - ini, e['ip'])
    out = x.copy(); a = c1x - xf; b = a + len(novo)
    out[a: a + xf] = x[a: a + xf] * rampa(xf, False) + novo[:xf] * rampa(xf, True)
    if e['modo'] == 'pausa':
        assert b <= fim_x + S(.004), ((b - fim_x) / sr, e)
        if b > fim_x: novo = novo[: len(novo) - (b - fim_x)]; b = fim_x
        n = S(.015 if e['D3'] < (my['s3'][1] - my['s3'][0]) - .004 else .006); novo[-n:] *= rampa(n, False)      # cortou o chiado antes do fim: sai em 15 ms
        out[a + xf: b] = novo[xf:]; out[b: fim_x] = 0.
        n = S(.006); out[fim_x: fim_x + n] = x[fim_x: fim_x + n] * rampa(n, True)
        return out, (a, fim_x + n)
    c2x = S(mx['s3'][0] + e['q']); desvio = (b - xf) - c2x          # a emenda cai em b - xf; dali em diante x tem de estar no lugar dele
    assert abs(desvio) <= S(.004), (desvio / sr, e)
    out[a + xf: b - xf] = novo[xf: -xf]
    out[b - xf: b] = novo[-xf:] * rampa(xf, False) + x[b - xf: b] * rampa(xf, True)
    return out, (a, b)
if __name__ == '__main__':
    its = itens(); assert len(its) == 14
    A = [avalia(k, *it) for k, it in enumerate(its)]
    if sys.argv[1] == 'mede':
        for r in A:
            mx = r['mx']; print(f"{r['k']:2d} {r['origem']:5s} {r['cena']:4d} velha: vogal F1 {r['fo_x']['F1'] if r['fo_x'] else '-'} | chiados {1000 * (mx['s1'][1] - mx['s1'][0]):.0f} e {1000 * (mx['s3'][1] - mx['s3'][0]):.0f} ms | depois vem {mx['depois'][0]}{1000 * mx['depois'][1]:.0f}, quieto {mx['quieto']:.2f}")
            for c in sorted(r['cands'], key=lambda c: c['custo']):
                e = c['e']; f = c['f0']; st = lambda a, b: f'{12 * np.log2(b / a):+.1f}' if a and b else '?'
                print(f"      {c['tomada']}: custo {c['custo']:5.1f} | F1 {c['fo']['F1'] if c['fo'] else '-'} | folga {1000 * e['folga']:+4.0f} ms, {e['modo']}: fechamentos +{1000 * e['ip']:.0f} e +{1000 * e['ik']:.0f}, chiado 1 fica {1000 * e['D1']:.0f}, chiado 3 fica {1000 * e['D3']:.0f}, vazio {1000 * e['vazio']:.0f} | ganho {c['gv']:+.1f} dB | tom v1 {st(f[0], f[1])} st, v2 {st(f[2], f[3])} st")
    if sys.argv[1] == 'aplica':
        partes = {}; rel = []
        for r in A:
            if r['fo_x'] and r['fo_x']['F1'][0] <= 480 and r['fo_x']['F1'][1] <= 480:
                print('nao precisa:', r['origem'], r['cena'], 'a vogal original ja mede certo, F1', r['fo_x']['F1']); continue
            c = min(r['cands'], key=lambda c: c['custo']); assert c['custo'] < 40, (r['k'], c['custo'])
            x = partes.get(r['mp3']); 
            if x is None: x = wav_de(r['mp3'])[0].copy()
            sr = wav_de(r['mp3'])[1]; y = wav_de(c['mp3'])[0]
            novo, (a, b) = monta(x, sr, r['mx'], y, c['my'], c['e'], c['gv'])
            assert len(novo) == len(x) and np.array_equal(novo[:a], x[:a]) and np.array_equal(novo[b:], x[b:])
            partes[r['mp3']] = novo
            rel.append(dict(origem=r['origem'], cena=r['cena'], parte=r['mp3'], tomada=c['tomada'], de=round(a / sr, 4), ate=round(b / sr, 4), modo=c['e']['modo'], vazio_ms=round(1000 * c['e']['vazio']), ganho_db=round(max(-3., min(3., c['gv'])), 1),
                            fechamentos_ms=[round(1000 * c['e']['ip']), round(1000 * c['e']['ik'])], chiados_ms=[round(1000 * c['e']['D1']), round(1000 * c['e']['D3'])], marcos_x={s: [round(v, 3) for v in r['mx'][s]] for s in ('s1', 'v1', 's2', 'v2', 's3')}))
        for o, (pasta, _) in ORIG.items():
            for f in __import__('glob').glob(f'{R}/{pasta}/remendo/*.flac'): os.remove(f)
        for mp3, x in partes.items():
            d = f"{R}/{os.path.dirname(mp3)}/remendo"; os.makedirs(d, exist_ok=True); out = f"{d}/{os.path.basename(mp3)[:-4]}.flac"
            sf.write(out, x, wav_de(mp3)[1], subtype='PCM_16'); print('gravado', out[len(R) + 1:], round(len(x) / wav_de(mp3)[1], 2), 's', os.path.getsize(out) // 1024, 'KB')
        for o, (pasta, _) in ORIG.items(): json.dump([r for r in rel if r['origem'] == o], open(f'{R}/{pasta}/remendo/relatorio.json', 'w'), ensure_ascii=False, indent=1)
        for r in rel: print(r['origem'], r['cena'], r['tomada'], r['modo'], f"{r['de']:.3f}-{r['ate']:.3f}", 'vazio', r['vazio_ms'], 'ms, ganho', r['ganho_db'])
