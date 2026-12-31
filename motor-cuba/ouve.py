"""Segundo ouvido da narracao: transcreve bloco a bloco com outro modelo (whisper turbo, via sherpa-onnx) e compara com a legenda.
uso: python3 -I ouve.py <pasta do modelo> <voz.wav> <tempos.json> <roteiro.json> <saida.json> [blocos: 12,47 ou tudo] [ruido 0|1]"""
import sys, json, re, unicodedata, difflib
import numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
mod, voz, tempos, rot, sai = sys.argv[1:6]; quais = sys.argv[6] if len(sys.argv) > 6 else 'tudo'; ruido = len(sys.argv) > 7 and sys.argv[7] == '1'
def norm(w): w = unicodedata.normalize('NFD', w.lower()); return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if unicodedata.category(c) != 'Mn'))
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=mod + '/turbo-encoder.int8.onnx', decoder=mod + '/turbo-decoder.int8.onnx', tokens=mod + '/turbo-tokens.txt', language='pt', task='transcribe', num_threads=2)
x, sr = sf.read(voz, dtype='float32'); x = x.mean(1) if x.ndim > 1 else x
bl = json.load(open(tempos))['blocos']; ce = json.load(open(rot))['cenas']; o = []
ids = range(len(bl)) if quais == 'tudo' else [int(k) for k in quais.split(',')]
r = np.random.default_rng(3)
for i in ids:
    a, z = bl[i]['t0'] - .18, bl[i]['t1'] + .30; s = x[max(0, int(a * sr)):int(z * sr)]; s = resample_poly(s, 16000, sr).astype(np.float32)
    if ruido: s = (s * .6 + r.normal(0, .004, len(s))).astype(np.float32)
    st = rec.create_stream(); st.accept_waveform(16000, s); rec.decode_stream(st); tx = st.result.text.strip()
    A = [w for w in ce[i]['fala'].split() if norm(w)]; B = [w for w in tx.split() if norm(w)]
    sm = difflib.SequenceMatcher(None, [norm(w) for w in A], [norm(w) for w in B], autojunk=False)
    d = [(' '.join(A[i1:i2]), ' '.join(B[j1:j2])) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
    o.append(dict(i=i, voz=ce[i]['voz'], fala=ce[i]['fala'], ouviu=tx, dif=d)); print(i, ce[i]['voz'][:2], '|', tx, '||', d if d else '', flush=True)
json.dump(o, open(sai, 'w'), ensure_ascii=False, indent=1)
