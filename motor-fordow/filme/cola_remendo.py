"""Troca falas ja gravadas por falas novas sem mexer no desenho dos outros planos: tudo que vem depois anda um numero inteiro de quadros (60 por segundo).
Le audio_antes/ (voz.wav, tempos.json, palavras.json) + narracoes/ira-remendo; grava audio/ e o roteiro final (work/ira/eua-vs-ira-final.json)."""
import json, sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/factory'); sys.path.insert(0, '/home/claude/canal-dark/vanhalen')
import montar_audio_ano as MA, rascunho as R
W = '/home/claude/work/fordow'; RP = '/home/claude/canal-dark'; A = W + '/audio_antes'
OR = json.load(open(f'{RP}/motor-ira/remendo.json')); rot = json.load(open(f'{RP}/roteiros/eua-vs-ira.json'))
T = json.load(open(A + '/tempos.json')); PAL = json.load(open(A + '/palavras.json')); voz, sr = sf.read(A + '/voz.wav', dtype='float32'); BL = T['blocos']
ganho = 10 ** (T.get('ganhos', {}).get('narrador', 0) / 20)
novo = {}; texto = {}
for nome, ordem in (('ira-remendo', OR['ordem']), ('ira-remendo2', OR['ordem2'])):   # a segunda leva vale sobre a primeira
    rem = json.load(open(f'{RP}/roteiros/{nome}.json'))['cenas']; past = f'{RP}/narracoes/{nome}'; inf = json.load(open(past + '/info.json'))
    for pt in inf['partes']:
        tj = json.load(open(f"{past}/{pt['arquivo'][:-4]}.json")); al = tj['alignment']; x = MA.decodificar(f"{past}/{pt['arquivo']}"); pos = 0
        for c, a, z in R.cenas_da_parte(past, pt):
            tv = rem[c]['fala_voz']; i = tj['texto'].index(tv, pos); pos = i + len(tv); ws = MA.palavras_com_offset(tv); S, E = al['character_start_times_seconds'], al['character_end_times_seconds']
            novo[ordem[c]] = dict(som=x, a=a, z=z, pal=[(w, S[i + p0], E[i + p1 - 1]) for w, p0, p1 in ws], arq=f"narracoes/{nome}/{pt['arquivo']}"); texto[ordem[c]] = rem[c]
saida = []; des = 0.; ant = 0; mapa = []; nb = []; np_ = []; rel = {}
sh = lambda t: round(t + des, 3)
vin = [round(x, 3) for x in T['vinheta']]
for i, b in enumerate(BL):
    if i == [k for k, q in enumerate(BL) if q['t0'] > T['vinheta'][0]][0]: vin = [sh(x) for x in T['vinheta']]
    if i not in novo: nb.append({**b, 't0': sh(b['t0']), 't1': sh(b['t1']), 'palavras': [{**w, 'ini': sh(w['ini']), 'fim': sh(w['fim'])} for w in b['palavras']]}); np_.append([[w, sh(a), sh(z)] for w, a, z in PAL[i]]); continue
    n = novo[i]; t0 = b['t0']; prox = BL[i + 1]['t0']; fol = prox - b['t1']
    ca = t0 - min(.08, (t0 - BL[i - 1]['t1']) / 2); cz = prox - min(.08, fol / 2)                      # cortes no silencio dos dois lados
    q0, q1 = n['pal'][0][1], n['pal'][-1][2]; d = q1 - q0; old = b['t1'] - t0; k = round((d - old) * 60) / 60
    ia = max(n['a'], q0 - .06); iz = min(n['z'], q1 + min(.25, fol - .1)); seg = n['som'][int(ia * sr):int(iz * sr)].copy() * ganho
    m = int(.008 * sr); seg[:m] *= np.linspace(0, 1, m); seg[-m * 3:] *= np.linspace(1, 0, m * 3)
    saida.append(voz[ant:int(ca * sr)]); tam = int(round((cz - ca + k) * sr)); buf = np.zeros(tam, np.float32); p0 = int((t0 - ca - (q0 - ia)) * sr); assert p0 >= 0 and p0 + len(seg) <= tam, (i, p0, len(seg), tam); buf[p0:p0 + len(seg)] = seg; saida.append(buf); ant = int(cz * sr)
    base = sh(t0); pw = [[w, round(base + a - q0, 3), round(base + z - q0, 3)] for w, a, z in n['pal']]; np_.append(pw); tx = texto[i]; ws = tx['fala'].split()
    nb.append({**b, 't0': base, 't1': round(base + d, 3), 'palavras': [dict(w=w, ini=round(base + d * j / len(ws), 3), fim=round(base + d * (j + 1) / len(ws), 3)) for j, w in enumerate(ws)]})
    rot['cenas'][i].update(fala=tx['fala'], fala_voz=tx['fala_voz']); rel[i] = dict(arq=n['arq'], de=round(float(n['a']), 3), ate=round(float(n['z']), 3), q0=round(float(q0), 3)); des = round(des + k, 6); print(i, 'antes %.2f agora %.2f, anda %.3f, total %.3f' % (old, d, k, des))
saida.append(voz[ant:]); y = np.concatenate(saida); sf.write(W + '/audio/voz.wav', y, sr, subtype='PCM_16')
T.update(dur=round(T['dur'] + des, 3), blocos=nb, vinheta=vin); json.dump(T, open(W + '/audio/tempos.json', 'w'), ensure_ascii=False); json.dump(np_, open(W + '/audio/palavras.json', 'w'), ensure_ascii=False)
json.dump(rot, open(W + '/eua-vs-ira-final.json', 'w'), ensure_ascii=False, indent=1); json.dump(rel, open(W + '/remendo_mapa.json', 'w'), indent=1); print('som', len(y) / sr, 'tempos', T['dur'], 'vinheta', vin)
