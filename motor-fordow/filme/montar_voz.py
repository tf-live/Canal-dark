"""Linha do tempo da voz de Fordow: a pausa depois de cada fala e a do roteiro, a vinheta entra depois do gancho (bloco 9)."""
import json, sys, inspect, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/factory')
import montar_audio_ano as M
VIN = 4.5; FIM = 7.5; GA = 9; ROT = '/home/claude/canal-dark/roteiros/usina-fordow.json'; S = '/home/claude/work/fordow/audio'
cenas = json.load(open(ROT))['cenas']; P = {i: float(c['pausa']) for i, c in enumerate(cenas)}; P[GA] = .75 + VIN + .15
for i, e in json.load(open('/home/claude/factory/fordow/pausas.json')).items(): P[int(i)] = P[int(i)] + e if e >= 0 else -e
src = inspect.getsource(M.main); a = src.index('            if c.get("secao") and c.get("secao") != "abertura":'); z = src.index('            # o corte ja trouxe um pedaco'); src = src[:a] + '            gap = max(PAUSA[i - 1], .12)\n' + src[z:]
M.PAUSA = P; exec(compile(src, 'main', 'exec'), M.__dict__); sys.argv = ['x', ROT, '/home/claude/canal-dark/narracoes/usina-fordow', S]; M.main()
x, sr = sf.read(S + '/voz.wav', dtype='float32'); T = json.load(open(S + '/tempos.json')); x = np.concatenate([x, np.zeros(int((FIM - 3.6) * sr), np.float32)]); sf.write(S + '/voz.wav', x, sr, subtype='PCM_16'); T['dur'] = round(len(x) / sr, 3); T['vinheta'] = [round(T['blocos'][GA]['t1'] + .75, 3), round(T['blocos'][GA]['t1'] + .75 + VIN, 3)]; json.dump(T, open(S + '/tempos.json', 'w'), ensure_ascii=False, indent=1)
for b in T['blocos']: print(b['i'], b.get('secao') or '', b['voz'][:4], b['t0'], b['t1'], round(b['t1'] - b['t0'], 2), ' '.join(w['w'] for w in b['palavras'])[:46])
print('duracao', T['dur'], round(T['dur'] / 60, 2), 'min; vinheta', T['vinheta'])
