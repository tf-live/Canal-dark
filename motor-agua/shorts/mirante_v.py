"""Personagens do VanGogh em pe (1080x1920), um por plano, para os Shorts da Itaipu. Tempos saem de linha.json."""
import os, sys, json
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..']
import mirante as Mi
from mirante import *
SH = SD + '/shorts'; Mi.W, Mi.H = W, H = 1080, 1920; Mi.OUT = OUT = SH + '/toon'
LN = {n: json.load(open(f'{SH}/{n}/linha.json')) for n in ('porta', 'cachoeira')}
def bl(nome, b): return next(x for x in LN[nome]['blocos'] if x['tipo'] == 'p' and x['bloco'] == b)
qd = lambda t: round(t * FPS) / FPS
CORTES = dict(v_tico1=('porta', 28, qd(bl('porta', 28)['t0'] - .14), qd(bl('porta', 29)['t0'] - .20)), v_polly=('porta', 29, qd(bl('porta', 29)['t0'] - .20), qd(LN['porta']['blocos'][7]['t0'] - .12)),
              v_tico2=('cachoeira', 54, qd(bl('cachoeira', 54)['t0'] - .16), qd(bl('cachoeira', 55)['t0'] - .20)), v_nino=('cachoeira', 55, qd(bl('cachoeira', 55)['t0'] - .20), qd(LN['cachoeira']['blocos'][5]['t0'] - .14)))
def longo(n): nome, b, a, z = CORTES[n]; x = bl(nome, b); return a + x['filme'] - x['t0'], z - a       # hora no filme grande, duracao
def filma(P_):
    os.makedirs(OUT, exist_ok=True); arq = f'{OUT}/{P_.nome}.mp4'
    if os.path.exists(arq): return
    n = int(round(P_.dur * FPS)) + 2; Tv = m.Tela(W, H, 2048); tl = E.Tela(540, 960); h0 = time.time(); tmp = arq.replace('.mp4', '.tmp.mp4')
    f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        f.stdin.write(np.ascontiguousarray(P_.quadro(Tv, tl, min(i / FPS, P_.dur))).tobytes())
        if i % 60 == 59: print(P_.nome, i + 1, 'de', n, round(time.time() - h0), 's', flush=True)
    f.stdin.close(); assert f.wait() == 0; os.rename(tmp, arq); print(P_.nome, 'pronto', flush=True)
VL = {}
def plano(f): VL[f.__name__] = f; return f
@plano
def v_tico1():
    T0, d = longo('v_tico1'); cam = D.caminho([(0, (.10, .95, 2.75), (.0, .735, 0), 30), (d, (.02, .94, 2.42), (.0, .755, 0), 30)]); g = p(28, 'porta') - T0
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_03', .4, 8.)], 0, 0, 6, cam, troca((0, None), (1.6, cab('polly', .75, .15)), (3.0, None)), caras=[(0, 'confuso'), (g, 'surpresa', .25), (d - .8, 'confuso', .25)], falas=[fala(28, T0)], seed=5); return Mirante('v_tico1', d, cam, [a], lug='barr', t_=5.)
@plano
def v_polly():
    T0, d = longo('v_polly'); cam = D.caminho([(0, (-.06, .92, 2.25), (0, .735, 0), 30), (d, (-.03, .92, 2.12), (0, .745, 0), 30)])
    a = ator('polly', d, [('rb:f_idle_move_01', 1., 8.)], 0, 0, -5, cam, troca((0, None)), caras=[(0, 'tedio')], falas=[fala(29, T0)], seed=14, cruza=0.); return Mirante('v_polly', d, cam, [a], lug='barr', t_=9., gira=5)
@plano
def v_tico2():
    T0, d = longo('v_tico2'); cam = D.caminho([(0, (-.10, .94, 2.35), (0, .755, 0), 30), (d, (-.08, .94, 2.25), (0, .76, 0), 30)])
    a = ator('tico', d, [('rb:m_gestic_listen_neutral_02', 1., 6.)], 0, 0, 8, cam, troca((0, cab('nino', .8, .3))), caras=[(0, 'atento'), (.8, dict(base='triste', sorriso=-.1), .4)], falas=[fala(54, T0)], seed=5); return Mirante('v_tico2', d, cam, [a], lug='barr', hora='ocaso', t_=7.)
@plano
def v_nino():
    T0, d = longo('v_nino'); cam = D.caminho([(0, (.10, .92, 2.35), (0, .745, 0), 30), (d, (.04, .915, 2.05), (0, .765, 0), 30)])
    a = ator('nino', d, [('rb:m_gestic_talk_sad_01', .5, 7.)], 0, 0, -4, cam, troca((0, cab('tico', -.7, .3)), (1.0, np.array([-.5, .35, 1.4])), (2.3, None)), caras=[(0, dict(base='triste', sorriso=-.2))], falas=[fala(55, T0)], seed=8); return Mirante('v_nino', d, cam, [a], lug='barr', hora='ocaso', t_=11.)
if __name__ == '__main__':
    al = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'tudo' else list(VL)
    if sys.argv[1] == 'folha':
        Tv = m.Tela(270, 480); tl = E.Tela(270, 480); ls = []
        for n in al:
            P_ = VL[n](); o = []
            for i in range(4): t = (i + .5) / 4 * P_.dur; im = P_.quadro(Tv, tl, t)[..., ::-1].copy(); cv2.putText(im, f'{n} {t:.2f}/{P_.dur:.2f}', (5, 14), 0, .4, (0, 255, 255), 1, cv2.LINE_AA); o.append(im)
            ls.append(cv2.hconcat(o)); print(n, round(P_.dur, 2), flush=True)
        while len(ls) % 2: ls.append(ls[0] * 0)
        cv2.imwrite(sys.argv[3], cv2.vconcat([cv2.hconcat(ls[i:i + 2]) for i in range(0, len(ls), 2)]), [1, 88])
    if sys.argv[1] == 'laudo':
        for n in al: P_ = VL[n](); [Cf.laudo(a.B, a.c, n + ' ' + a.B.nome, ator=a) for a in P_.at]
    if sys.argv[1] == 'filma': [filma(VL[n]()) for n in al]
