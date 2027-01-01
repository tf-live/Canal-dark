"""confere o remendo do nome SpaceX: vogal nova medida, o que o transcritor escreve antes e depois, e estalo nas emendas"""
import json, sys, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
sys.path.insert(0, '/home/claude/factory/meridian'); import remendo_spacex as RS
R = RS.R; mod = '/home/claude/modelos/turbo/sherpa-onnx-whisper-turbo'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=mod + '/turbo-encoder.int8.onnx', decoder=mod + '/turbo-decoder.int8.onnx', tokens=mod + '/turbo-tokens.txt', language='pt', task='transcribe', num_threads=2)
def ouve(x, sr, a, z):
    s = x[max(0, int(a * sr)): int(z * sr)]; s = resample_poly(s, 16000, sr).astype(np.float32)
    st = rec.create_stream(); st.accept_waveform(16000, s); rec.decode_stream(st); return st.result.text.strip()
ok = True
for o, (pasta, _) in RS.ORIG.items():
    rel = json.load(open(f'{R}/{pasta}/remendo/relatorio.json'))
    for r in rel:
        x, sr = RS.wav_de(r['parte']); y, sr2 = sf.read(f"{R}/{pasta}/remendo/{r['parte'].split('/')[-1][:-4]}.flac", dtype='float32'); assert sr == sr2 and len(x) == len(y)
        a, b = r['de'], r['ate']; ia, ib = int(round(a * sr)), int(round(b * sr))
        fm = np.ones(len(x), bool)
        for q in rel:
            if q['parte'] == r['parte']: fm[int(round(q['de'] * sr)): int(round(q['ate'] * sr))] = False
        fora = float(np.max(np.abs(x[fm] - y[fm]))) < 2e-5       # fora de todos os remendos da parte; o FLAC guarda em 16 bits: igual a menos do arredondamento
        # a vogal nova, medida no arquivo remendado
        try:
            m = RS.marcos(y, sr, a + .02, b - .05); fo = RS.formantes(y, sr, *m['v1']); f1 = fo['F1'] if fo else None
        except Exception as e: m = None; f1 = None
        fo_x = RS.formantes(x, sr, *r['marcos_x']['v1'])
        # estalo: o maior salto entre amostras vizinhas no trecho mexido, comparado com o maior salto do mesmo trecho no original
        dy = float(np.max(np.abs(np.diff(y[ia - 200: ib + 200])))); dx = float(np.max(np.abs(np.diff(x[ia - 200: ib + 200]))))
        ta, tz = max(0, a - (4.6 if r['cena'] == 157 else 2.6)), min(len(x) / sr, b + 2.2)
        t_ant, t_dep = ouve(x, sr, ta, tz), ouve(y, sr, ta, tz)
        bom = fora and f1 is not None and f1[0] <= 480 and f1[1] <= 480 and 'spacex' in t_dep.lower().replace(' ', '') and dy <= max(dx * 1.6, .05)
        ok &= bom
        print(f"{'OK ' if bom else 'VER'} {o} cena {r['cena']:3d} ({r['tomada']}, {r['modo']}, vazio {r['vazio_ms']} ms) | fora do remendo igual: {fora} | F1 da vogal: {fo_x['F1'] if fo_x else '-'} -> {f1} | maior salto {dx:.3f} -> {dy:.3f}")
        print('      antes :', t_ant); print('      depois:', t_dep)
print('TUDO CERTO' if ok else 'TEM ITEM PARA VER')
