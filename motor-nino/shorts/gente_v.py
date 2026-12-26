"""TiCo e Dra. Nara em pe (1080x1920) nos Shorts do El Nino. As falas sao as do filme grande (blocos 9 e 50), o plano e novo.
Uso: gente_v.py folha <saida.jpg> | laudo | filma [nome]"""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/..', AQ + '/../../m3d', AQ + '/../..', AQ + '/../../espaco']
import fb as B; B.W, B.H = 1080, 1920; B.RES[:] = [1080, 1920]
import cena as Ce
from cena import *
Ce.OUT = OUT = SD + '/shorts/toon'; ANTES, DEPOIS = .60, .90            # folga antes e depois da fala: o corte e escolhido na montagem
VL = {}
def plano(f): VL[f.__name__] = f; return f
def longo(b, dp=DEPOIS): a = qd(t0(b) - ANTES); return a, qd(t1(b) + dp) - a    # hora no filme grande, duracao
@plano
def v_tico():
    T0, d = longo(9, .45); g = p(9, 'Um') - T0; cam = D.caminho([(0, (.14, .97, 2.62), (.0, .745, 0), 30), (d, (.05, .955, 2.20), (.0, .775, 0), 30)])
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_05', 1.72, 4.40), ('rb:m_gestic_listen_neutral_02', 1., 8.)], 0, 0, 7, cam, caras=[(0, dict(base='surpresa', sorriso=-.8)), (g - .1, dict(base='confuso', sorriso=-1.15, triste=.45, sobe=.25), .22)], falas=[fala(9, T0)], seed=91); return Cena('v_tico', d, cam, [a], 'c_rachada', (.5, .30, 1.12), borra=13., luz='ocaso', clara=.40)
@plano
def v_nara():
    T0, d = longo(50); g = p(50, 'O') - T0; cam = D.caminho([(0, (-.12, .95, 2.62), (.0, .735, 0), 30), (d, (-.03, .94, 2.16), (.0, .765, 0), 30)])
    a = ator('nara', d, [('rb:f_gestic_talk_excited_01', .3, 7.4)], 0, 0, -5, cam, caras=[(0, 'surpresa'), (g, 'alegre', .2)], falas=[fala(50, T0)], seed=97); return Cena('v_nara', d, cam, [a], 'm_mar', (.5, .52, 1.10), borra=9., luz='dia')
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'folha':
        Tv = m.Tela(270, 480); ls = []
        for n, f in VL.items():
            P_ = f(); o = []
            for i in range(7): t = (i + .5) / 7 * P_.dur; im = P_.quadro(Tv, t)[..., ::-1].copy(); cv2.putText(im, f'{n} {t:.2f}/{P_.dur:.2f}', (5, 14), 0, .4, (0, 255, 255), 1, cv2.LINE_AA); o.append(im)
            ls.append(cv2.hconcat(o)); print(n, round(P_.dur, 2), flush=True)
        cv2.imwrite(sys.argv[2], cv2.vconcat(ls), [1, 88])
    if q == 'foto':
        Tv = m.Tela(W, H, 2048); P_ = VL[sys.argv[2]](); [cv2.imwrite(f'{sys.argv[4]}/{sys.argv[2]}_{t}.jpg', P_.quadro(Tv, float(t))[..., ::-1], [1, 92]) for t in sys.argv[3].split(',')]
    if q == 'laudo':
        for n, f in VL.items():
            if len(sys.argv) > 2 and n not in sys.argv[2].split(','): continue
            P_ = f(); [Cf.laudo(a.B, a.c, n + ' ' + a.B.nome, ator=a) for a in P_.at]; Cf.quadro(P_.pl)
    if q == 'filma':
        for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else VL): VL[n]().filma()
