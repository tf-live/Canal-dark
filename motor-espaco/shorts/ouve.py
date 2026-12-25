import json, sys, wave, subprocess, numpy as np, sherpa_onnx, re, unicodedata, difflib
SH='/home/claude/work/starship/shorts/'; M='/home/claude/baixados/asr/sherpa-onnx-whisper-small/'
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+'small-encoder.int8.onnx',decoder=M+'small-decoder.int8.onnx',tokens=M+'small-tokens.txt',language='pt',task='transcribe',num_threads=2)
src=open('/home/claude/work/starship/conf/compara.py').read().split('tot = ok')[0]; exec(src)
def le(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ac','1','-ar','16000','-c:a','pcm_s16le','/tmp/_o.wav'],check=True); w=wave.open('/tmp/_o.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
for n in sys.argv[2].split(','):
    a=le(SH+n+'/'+sys.argv[1]); L=json.load(open(SH+n+'/linha.json'))['blocos']; tot=ok=0
    for b in L:
        s=rec.create_stream(); s.accept_waveform(16000,a[int(max(0,b['t0']-.12)*16000):int((b['t1']+.15)*16000)]); rec.decode_stream(s); t=s.result.text.strip(); x,y=norm(b['fala']),norm(t); sm=difflib.SequenceMatcher(None,x,y,autojunk=False); tot+=len(x); ok+=sum(m.size for m in sm.get_matching_blocks())
        df=[f"{' '.join(x[i1:i2]) or '0'}->{' '.join(y[j1:j2]) or '0'}" for op,i1,i2,j1,j2 in sm.get_opcodes() if op!='equal']; print(n,b['voz'][:5],b['bloco'],'OK' if not df else ' | '.join(df))
    print(n,f'{100*ok/tot:.1f}% de {tot} palavras')
