"""Som do teste em 3D: vozes do video do Carnaval (blocos inteiros, sem corte no meio), musica e efeitos nossos."""
import sys, json, os, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motor')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trilha_jan as J, mixar_ano as MX
from trilha_ano import valsa, _bp
from scipy.signal import resample_poly
SR = J.SR; SD = '/home/claude/work/novo3d/teste3'; T = json.load(open(SD + '/tempos.json')); BL = json.load(open('/home/claude/work/carnaval/audio/tempos.json'))['blocos']; P = {x['nome']: x for x in T}; dur = T[-1]['ini'] + T[-1]['n'] / 60; ini = lambda n: P[n]['ini']
def passo(vol=.05, sem=0):
    r = np.random.default_rng(sem); n = int(.075 * SR); t = np.arange(n) / SR; x = _bp(r.standard_normal(n), 180, 1700); return (vol * x / np.abs(x).max() * np.exp(-t * 55) * np.minimum(1, t / .003)).astype(np.float32)
# ------------------------------------------------ voz
v, sr = sf.read('/home/claude/work/carnaval/audio/voz.wav', dtype='float32'); voz = np.zeros(int(dur * SR), np.float32)
def poe(b, a, t, fim=None):
    x = BL[b]; i0 = int((x['t0'] + a) * sr); i1 = int((x['t1'] if fim is None else x['t0'] + fim) * sr); s = v[i0:i1].copy(); e = int(.012 * sr); s[:e] *= np.linspace(0, 1, e); s[-e:] *= np.linspace(1, 0, e); k = int(t * SR); s = s[:len(voz) - k]; voz[k:k + len(s)] += s; return t + len(s) / sr
fim = {}
for pl in T:
    if pl['nome'] in ('p3b', 'p3c'): continue   # a frase da panqueca toca inteira, sem emenda
    for b, a, d, t0 in pl['voz']: fim[b] = poe(int(b), a, pl['ini'] + t0)
sf.write(f'{SD}/voz.wav', voz, SR, subtype='FLOAT')
# ------------------------------------------------ musica
tr = J.Trilha(dur); a1, a2, a3, a3b, a3c, a4, a5, a6 = (ini(n) for n in ('p1', 'p2', 'p3a', 'p3b', 'p3c', 'p4', 'p5', 'p6'))
J.groove(tr, a1 + .05, a2, ['C', 'G', 'Am', 'F'], 120, bat='pop', vol=.80); J.groove(tr, a2, fim[1] - .1, ['C', 'G'], 120, bat='leve', vol=.75); J.silencio_comico(tr, fim[1] - .02)
valsa(tr, a3 + .1, a3b, ['F', 'C', 'C', 'F', 'Bb', 'F', 'C', 'F'], 150, vol=1.0); J.pads(tr, a3b, a3c, ['F'], 1.6, vol=.05, brilho=.4)
J.groove(tr, a3c, a4 - .1, ['F', 'C', 'Bb', 'C'], 152, bat='festa', vol=.85, sub=4); tr.por(a3c, J.crash(.07))
tj = a4 + .35 + 4.15; J.coral(tr, a4, tj, ['D', 'G', 'A'], 1.5, vol=1.1); tr.por(tj, J.stab([50, 62, 66, 69, 74, 78], .16, 1.0)); tr.por(tj, J.crash(.10)); J.coral(tr, tj, a5 + .2, ['D'], 1.4, vol=1.0)
J.pads(tr, a5, fim[34], ['Am', 'E', 'Am'], 1.6, vol=.045, brilho=.3); J.groove(tr, a5 + .1, fim[34] - .1, ['Am', 'E'], 104, bat='leve', vol=.55, pad_vol=0); J.silencio_comico(tr, fim[35] - .02)
af = dur - 1.35; tr.por(a6 + .02, J.stab([48, 60, 64, 67, 72], .15, .5)); J.groove(tr, a6 + .02, af, ['C', 'G', 'Am', 'F'], 128, bat='festa', vol=.95, sub=4); J.melodia(tr, a6 + .02, [(72, 1), (76, .5), (79, .5), (77, 1), (76, 1), (74, 1), (76, .5), (79, .5), (84, 2)], 128, vol=.9, t_max=af); tr.por(af, J.stab([48, 60, 64, 67, 72, 76, 79], .20, 1.4)); tr.por(af, J.crash(.13, 1.6))
x = tr.x[:int(dur * SR)].copy(); jan = int(.05 * SR); nj = len(voz) // jan; rms = np.sqrt((voz[:nj * jan].reshape(nj, jan) ** 2).mean(1) + 1e-12); alvo = np.where(20 * np.log10(rms) > -38, .34, 1.); g = np.empty(nj); c = 1.
for k in range(nj): c += (alvo[k] - c) * (.5 if alvo[k] < c else .09); g[k] = c
x *= np.interp(np.arange(len(x)), np.arange(nj) * jan + jan / 2, g).astype(np.float32); x = np.tanh(x * 1.3) / 1.3; n = int(.5 * SR); x[-n:] *= np.linspace(1, 0, n) ** 1.5; sf.write(f'{SD}/mus0.wav', x, SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{SD}/mus0.wav', '-af', 'aecho=0.8:0.7:60|120|190:0.25|0.16|0.1,highpass=f=35,lowpass=f=14000', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', f'{SD}/musica.wav'], check=True)
# ------------------------------------------------ efeitos
ef = J.Trilha(dur); t0 = .30
for q, s_ in ((t0 + .93, .95), (t0 + 5.10, 1.05)): ef.por(q, J.pop(s_, .16))
ef.por(t0 + 8.22, J.boing(.17)); ef.por(a2 - .05, J.whoosh(.40, .22, 1)); ef.por(a3 - .05, J.whoosh(.45, .22, 2)); ef.por(a3 + .35, J.whoosh(.2, .10, 3)); ef.por(a4 - .05, J.whoosh(.45, .22, 4)); ef.por(a5 - .05, J.whoosh(.40, .22, 5)); ef.por(a6 - .05, J.whoosh(.40, .24, 6))
for nome, k in (('p3a', 1.), ('p3c', .55)):
    for q, h, vv in P[nome]['pulos']:
        if vv: ef.por(ini(nome) + q - .03, J.whoosh(.20, .13 * k, 7))
        ef.por(ini(nome) + q + 2 * np.sqrt(2 * h / 7.2), J.thump(.10 * k))
ef.por(a3 + 4.42, J.impacto(.13, 1.3)); ef.por(a3 + 4.42, J.pop(1.2, .12))
for q, vol in ((a3 + 4.36, .10), (a3b + .10, .20), (a3b + .92, .20), (a3c + .30, .08)): ef.por(q, J.sino(J.hz(53), 2.6, vol))   # sino de igreja, grave
for k, q in enumerate(P['p3c']['passos']): ef.por(a3c + q, passo(.10, k))
ef.por(tj, J.torcida(1.35, .06)); ef.por(a6 + 1.65, J.whoosh(.30, .16, 8)); ef.por(a6 + 1.70, J.torcida(3.0, .085)); [ef.por(a6 + 1.77 + .46 + d, J.thump(.12)) for d in (0, .05, .10)]
# efeitos de anime: linhas de foco, interrogacoes, gota e corrida; passos da chegada e palmas do gesto
ef.por(a1 + 6.62, J.whoosh(.28, .20, 11)); ef.por(a1 + 6.78, J.impacto(.20, 1.0)); ef.por(a2 + 2.62, J.boing(.12)); ef.por(a2 + 3.0, J.pop(1.25, .10)); ef.por(a5 + .30 + 2.35, J.plip(.16)); ef.por(a3c - .02, J.whoosh(.55, .22, 12)); ef.por(tj - .05, J.whoosh(.25, .16, 13))
for k, q in enumerate((.42, .77, 1.13)): ef.por(a1 + q, passo(.075, 40 + k))
sf.write(f'{SD}/sfx.wav', ef.x[:int(dur * SR)], SR, subtype='FLOAT'); print('som ok', round(dur, 2), 's; falas terminam em', {k: round(v_, 2) for k, v_ in fim.items()})
if len(sys.argv) > 2: MX.ALVO = -14.; sys.argv = ['x', sys.argv[1], f'{SD}/voz.wav', f'{SD}/musica.wav', f'{SD}/sfx.wav', sys.argv[2]]; MX.main()
