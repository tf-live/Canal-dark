"""Personagens do VanGogh no mirante da usina: a paisagem 3D e filmada pela mesma camera do personagem."""
import os, sys, math, json, functools, time, subprocess
AQ = os.path.dirname(os.path.abspath(__file__)); VG = '/home/claude/canal-dark/vangogh'; sys.path[:0] = [AQ, VG]
import numpy as np, cv2
import espaco as E, usina as U, canion as Ca
from espaco import T, R, S
import motor as m, movimento as Mv, direcao as D, fala as Fa, personagens as Pe, confere as Cf
from anim import I
SD = '/home/claude/work/itaipu'; NAR = '/home/claude/canal-dark/narracoes/itaipu-cheia'; OUT = SD + '/toon'; FPS = 60; W, H = 1920, 1080
BL = json.load(open(SD + '/audio/tempos.json'))['blocos']; PAL = json.load(open(SD + '/audio/palavras.json')); J = Mv.janela; suav = Mv.suav
_n = lambda t: ''.join(c for c in __import__('unicodedata').normalize('NFD', str(t).lower()) if c.isalnum())
def p(b, w, n=1, fim=False):
    k = 0
    for q, a, z in PAL[b]:
        if _n(q).startswith(_n(w)):
            k += 1
            if k == n: return z if fim else a
    raise KeyError((b, w))
t0 = lambda b: BL[b]['t0']; t1 = lambda b: BL[b]['t1']; qd = lambda t: round(t * FPS) / FPS
INFO = {i: q for q in json.load(open(NAR + '/info.json'))['partes'] for i in q['cenas']}
@functools.lru_cache(None)
def _ini(b):
    """hora da primeira letra do bloco dentro do arquivo dele"""
    sys.path.insert(0, '/home/claude/factory'); import montar_audio_ano as MA; tj = json.load(open(f"{NAR}/{INFO[b]['arquivo'][:-4]}.json")); c = json.load(open(SD + '/itaipu-cheia.json'))['cenas'][b]; tv = c.get('fala_voz') or c['fala']; a = tj['texto'].index(tv); w = MA.palavras_com_offset(tv); al = tj['alignment']; return al['character_start_times_seconds'][a + w[0][1]], al['character_end_times_seconds'][a + w[-1][2] - 1]
def fala(b, T0): a, z = _ini(b); i = max(0., a - .06); o = t0(b) - (a - i) - T0; f = Fa.boca(f"{NAR}/{INFO[b]['arquivo']}", i, z + .10, BL[b]['voz']); return (o, f) if o >= 0 else (0., {**f, 'V': f['V'][int(round(-o * FPS)):], 'enfase': [(q + o, k) for q, k in f['enfase'] if q + o > 0]})
# ---------------------------------------------------------------- o mirante, no mundo da usina
ESC = 1.55; LUG = dict(vert=((330., 0., 1130.), (-880., 0., 330.)), barr=((250., 0., 900.), (-60., 0., 40.)))
def deck():
    gs = [U.caixa((0, -.14, .55), (15, .28, 5.6), U.CONCC), U.caixa((0, .05, -2.05), (15, .10, .16), U.CONCC)]
    for y in (.52, .76, 1.02): gs.append(U.tubo((-7.4, y, -2.05), (7.4, y, -2.05), .026 if y < 1 else .036, U.TELHADO, 8))
    for x in np.arange(-7.2, 7.3, 1.8): gs.append(U.tubo((x, 0, -2.05), (x, 1.02, -2.05), .034, U.TELHADO, 8))
    return U.une(gs)
class Mirante:
    """plano: atores do VanGogh + paisagem com a mesma camera. lug = para onde olha; cena(t, tela) monta a paisagem"""
    def __init__(s, nome, dur, cam, atores, lug='vert', hora='tarde', barro=.8, borra=5.5, vaz=(0, 1, 1), nivel=20., t_=0., gira=0., extra=None, luz=None, calma=False):
        s.nome, s.dur, s.cam, s.at, s.hora, s.barro, s.borra, s.vaz, s.nivel, s.t_, s.extra, s.luz = nome, dur, cam, atores, hora, barro, borra, vaz, nivel, t_, extra, luz; a, b = [np.array(q) for q in LUG[lug]]; y = 131.; s.pos = np.array([a[0], y, a[2]]); d = b - a; s.gi = math.degrees(math.atan2(-d[0], -d[2])) + gira; s.k = None; s.pl = D.Plano(None, atores, cam, dur, treme=.0025, luz={**dict(nome='dia', exp=.63), **(dict(kc=(2.35, 1.72, 1.16), fc=(.42, .34, .34), r1c=(.95, .62, .42), r2c=(.55, .42, .50), ceu=(.70, .55, .52), chao=(.40, .27, .20), exp=.60) if hora == 'ocaso' else {}), **(luz or {})}, vin=.0, sat=1.06, brilho=.10)
        s.nt = lambda k, t: math.sin(t * 1.3 + k) * .6 + math.sin(t * 2.7 + k * 2.1) * .4
    def paisagem(s, tl, t):
        tl.zera(); U.dia(tl, s.hora); o, al, fv = s.cam(t); o = np.array(o, float) + .0025 * np.array([s.nt(0, t), s.nt(2, t), 0]); G = T(*s.pos) @ R('y', s.gi) @ S(ESC); q = lambda v: (G @ np.r_[np.asarray(v, float), 1.])[:3]; tl.camera(q(o), q(al), fv); U.poe_usina(tl, t + s.t_, nivel=s.nivel, vaz=s.vaz, barro=s.barro, sombra=tuple(s.pos + [0, 0, 0]) if False else (-330, 40, 420)); tl.poe(U.g('deck', deck), T(*s.pos) @ R('y', s.gi)); s.extra and s.extra(tl, t); return tl.desenha(ks=.3, grao=.0, vin=.10)
    def quadro(s, Tv, tl, t):
        k = int(t * 30 + 1e-6)
        if k != s.k: im = s.paisagem(tl, k / 30); e = tl.h / 1080; im = cv2.GaussianBlur(im, (0, 0), max(.4, s.borra * e)); s.bg = cv2.resize(im, (Tv.w, Tv.h), interpolation=cv2.INTER_LINEAR); s.k = k
        im = s.pl.desenha(Tv, t); al = np.clip(Tv.cor[..., 3] * 255, 0, 255).astype(np.uint8); k_ = 255 - al; return cv2.add(cv2.multiply(s.bg, cv2.merge([k_, k_, k_]), scale=1 / 255.), im)
    def filma(s, arq=None):
        os.makedirs(OUT, exist_ok=True); arq = arq or f'{OUT}/{s.nome}.mp4'
        if os.path.exists(arq): return
        n = int(round(s.dur * FPS)) + 2; past = f'{OUT}/{s.nome}.partes'; os.makedirs(past, exist_ok=True); Tv = m.Tela(W, H, 2048); tl = E.Tela(960, 540); h0 = time.time(); ps = []
        for a in range(0, n, 60):
            q = f'{past}/{a:05d}.mp4'; ps.append(q)
            if os.path.exists(q): continue
            tmp = q.replace('.mp4', '.fazendo.mp4'); f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE)
            for i in range(a, min(a + 60, n)): f.stdin.write(np.ascontiguousarray(s.quadro(Tv, tl, min(i / FPS, s.dur))).tobytes())
            f.stdin.close(); assert f.wait() == 0; os.rename(tmp, q); print(s.nome, min(a + 60, n), 'de', n, round(time.time() - h0), 's', flush=True)
        open(past + '/l.txt', 'w').write(''.join(f"file '{x}'\n" for x in ps)); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', past + '/l.txt', '-c', 'copy', arq + '.t.mp4']); os.rename(arq + '.t.mp4', arq)
# ---------------------------------------------------------------- atores
def ator(nome, dur, partes, x, z=0., vira=0., cam=None, olha=None, abre=42., caras=((0, 'sorriso'),), falas=(), seed=1, cruza=None, livre=True, pisca=()):
    """olha(t) -> ponto do mundo (ou None = camera)"""
    B = Pe.ELENCO[nome](); c = Mv.sequencia(B, partes, pos=(x / B.escala, z / B.escala), vira=vira, fade=.42, no_lugar=.8); c = Mv.acaba(B, Mv.corta(c, dur + .1), seed=seed, livre=livre)
    if cruza is not None: t = np.arange(len(c)) / 60; c = Mv.cruza_bracos(B, c, suav((t - cruza) / .8) if cruza > 0 else np.ones(len(c)))
    alvo = lambda t: np.asarray(cam(t)[0] if olha is None or olha(t) is None else olha(t), float) / B.escala; c, ol = Mv.olhar(B, c, alvo, camera=lambda t: np.asarray(cam(t)[0]) / B.escala, abre=abre); return D.Ator(B, c, ol, list(caras), list(falas), seed=seed + 20, pisca_em=pisca)
OL = dict(tico=.905, polly=.87, nino=.89, nara=.89, teo=.92)
cab = lambda nome, x, z=0.: np.array([x, OL[nome] * Pe.ELENCO[nome]().escala, z + .10])
troca = lambda *k: (lambda t: [q for a, q in k if t >= a - 1e-6][-1])          # (tempo, ponto ou None)
PL = {}
def plano(f): PL[f.__name__] = f; return f
@plano
def m01():
    T0 = qd(t0(4) - .147); T1 = qd(p(5, 'Quer') - .10); d = T1 - T0; cam = D.caminho([(0, (.10, .93, 3.35), (-.02, .80, 0), 23), (d, (.02, .92, 3.02), (.02, .815, 0), 23)]); f5 = t0(5) - T0
    a = ator('teo', d, [('rb:m_gestic_talk_neutral_05', .3, 6.)], -.36, vira=24, cam=cam, olha=troca((0, None), (.45, cab('nino', .36)), ), caras=[(0, 'atento'), (f5 + .3, 'sorriso', .3)], falas=[fala(4, T0)], seed=3)
    b = ator('nino', d, [('rb:m_gestic_listen_neutral_02', .8, 3.0), ('rb:m_gestic_talk_relaxed_02', .4, 6.)], .36, vira=-22, cam=cam, olha=troca((0, cab('teo', -.36))), caras=[(0, dict(sorriso=.6)), (f5 - .1, 'alegre', .25)], falas=[fala(5, T0)], seed=8); return Mirante('m01', d, cam, [a, b], t_=1.)
@plano
def m02():
    T0 = qd(p(5, 'Quer') - .10); T1 = qd(t0(6) - .35); d = T1 - T0; cam = D.caminho([(0, (.52, .92, 2.05), (.35, .855, 0), 22), (d, (.47, .915, 1.88), (.35, .865, 0), 22)])
    b = ator('nino', d, [('rb:m_gestic_talk_relaxed_02', 2.6, 7.)], .36, vira=-6, cam=cam, caras=[(0, 'alegre'), (.8, dict(base='surpresa', sorriso=.8, abre=.1), .25), (2.0, 'alegre', .3)], falas=[fala(5, T0)], seed=8); return Mirante('m02', d, cam, [b], t_=6., gira=-7)
@plano
def m03():
    T0 = qd(t0(15) - .20); T1 = qd(t0(16) - .08); d = T1 - T0; cam = D.caminho([(0, (.02, .94, 3.75), (0, .79, 0), 24), (d, (-.10, .93, 3.30), (-.10, .81, 0), 24)])
    a = ator('tico', d, [('rb:m_gestic_shrug_02', .1, 4.)], -.10, .10, 4, cam, troca((0, None), (1.2, cab('nara', .56))), caras=[(0, 'confuso'), (1.3, 'desconfiado', .3)], falas=[fala(15, T0)], seed=5)
    b = ator('nara', d, [('rb:f_idle_neutral_02', .5, 6.)], .58, -.02, -18, cam, troca((0, cab('tico', -.1))), caras=[(0, 'sorriso'), (1.8, 'alegre', .3)], seed=9)
    c = ator('polly', d, [('rb:f_idle_move_01', 1., 6.)], -.74, -.02, 20, cam, troca((0, cab('tico', -.1))), caras=[(0, 'sorriso')], seed=14, cruza=0.); return Mirante('m03', d, cam, [a, b, c], t_=2.)
@plano
def m04():
    T0 = qd(t0(17) - .08); T1 = qd(t0(18) - .10); d = T1 - T0; cam = D.caminho([(0, (-.02, .93, 1.75), (-.10, .875, .1), 21), (d, (-.03, .93, 1.66), (-.10, .88, .1), 21)])
    a = ator('tico', d, [('rb:m_gestic_listen_neutral_02', 1., 4.)], -.10, .10, 6, cam, troca((0, cab('nara', .56))), caras=[(0, 'confuso'), (.5, 'surpresa', .2)], falas=[fala(17, T0)], seed=5); return Mirante('m04', d, cam, [a], t_=6., gira=5)
@plano
def m05():
    T0 = qd(t0(19) - .10); T1 = qd(t0(20) - .20); d = T1 - T0; cam = D.caminho([(0, (-.42, .90, 2.35), (-.46, .82, 0), 22), (d, (-.46, .90, 2.15), (-.46, .83, 0), 22)])
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, 6.)], -.74, 0, 12, cam, troca((0, cab('tico', -.1, .1)), (1.7, None)), caras=[(0, 'confiante'), (1.7, 'desconfiado', .3), (d - .75, 'piscadela', .14)], falas=[fala(19, T0)], seed=14)
    b = ator('tico', d, [('rb:m_gestic_listen_neutral_02', 1., 7.)], -.08, .06, -20, cam, troca((0, cab('polly', -.74)), (2.2, None)), caras=[(0, 'surpresa'), (2.2, 'tedio', .3)], seed=5, cruza=1.6); return Mirante('m05', d, cam, [a, b], t_=8.)
@plano
def m06():
    T0 = qd(t0(21) - .35); T1 = qd(t0(22) - .15); d = T1 - T0; cam = D.caminho([(0, (-.12, .95, 2.75), (0, .82, 0), 23), (d, (-.06, .94, 2.45), (0, .83, 0), 23)]); g = p(21, 'Muro') - T0
    a = ator('teo', d, [('rb:m_gestic_talk_excited_01', .5, 7.)], 0, 0, 6, cam, caras=[(0, 'surpresa'), (.6, 'confiante', .25), (g, 'confuso', .2)], falas=[fala(21, T0)], seed=6); return Mirante('m06', d, cam, [a], lug='barr', t_=3.)
@plano
def m07():
    T0 = qd(t0(24) - .20); T1 = qd(t0(25) - .10); d = T1 - T0; cam = D.caminho([(0, (.14, .95, 2.15), (0, .86, 0), 22), (d, (.10, .95, 2.0), (0, .865, 0), 22)])
    a = ator('teo', d, [('rb:m_gestic_shrug_02', .1, 4.)], 0, 0, -4, cam, caras=[(0, 'confiante'), (.9, 'desconfiado', .3)], falas=[fala(24, T0)], seed=6); return Mirante('m07', d, cam, [a], lug='barr', t_=9., gira=6)
@plano
def m08():
    T0 = qd(t0(26) - .20); T1 = qd(p(26, 'lago') - .35); d = T1 - T0; cam = D.caminho([(0, (.10, .93, 2.6), (0, .815, 0), 22.5), (d, (.04, .92, 2.35), (0, .825, 0), 22.5)])
    a = ator('nara', d, [('rb:f_gestic_talk_excited_02', .3, 7.)], 0, 0, 4, cam, caras=[(0, 'atento'), (1.2, dict(base='surpresa', abre=.1, sorriso=.4), .25)], falas=[fala(26, T0)], seed=9); return Mirante('m08', d, cam, [a], lug='barr', t_=2., gira=-6)
@plano
def m09():
    T0 = qd(t0(28) - .20); T1 = qd(t0(30) - .22); d = T1 - T0; cam = D.caminho([(0, (.05, .94, 3.0), (0, .81, 0), 23), (d, (.0, .93, 2.7), (0, .82, 0), 23)]); g = t0(29) - T0
    a = ator('tico', d, [('rb:m_gestic_talk_neutral_03', .4, 8.)], -.33, 0, 14, cam, troca((0, None), (1.0, cab('polly', .34)), (g + .3, None)), caras=[(0, 'confuso'), (g + .35, 'surpresa', .2)], falas=[fala(28, T0)], seed=5)
    b = ator('polly', d, [('rb:f_idle_move_01', 1., 8.)], .34, 0, -14, cam, troca((0, cab('tico', -.33)), (g - .1, None)), caras=[(0, 'atento'), (g - .1, 'tedio', .25)], falas=[fala(29, T0)], seed=14, cruza=.4); return Mirante('m09', d, cam, [a, b], lug='barr', t_=5.)
@plano
def m10():
    T0 = qd(t0(35) - .55); T1 = qd(t0(37) - .12); d = T1 - T0; g = t0(36) - T0; cam = D.caminho([(0, (.05, .94, 3.15), (0, .81, 0), 23), (g, (.03, .94, 2.95), (0, .815, 0), 23), (d, (.10, .93, 2.65), (.08, .82, 0), 23)])
    a = ator('tico', d, [('rb:m_gestic_talk_excited_02', .4, 3.2), ('rb:m_gestic_listen_neutral_02', 1., 7.)], -.35, 0, 16, cam, troca((0, None), (1.3, cab('nara', .36))), caras=[(0, 'alegre'), (g + .4, 'surpresa', .25), (g + 1.8, 'triste', .4)], falas=[fala(35, T0)], seed=5)
    b = ator('nara', d, [('rb:f_idle_neutral_02', .5, 2.6), ('rb:m_gestic_listen_deny_05', .1, 5.)], .36, 0, -14, cam, troca((0, cab('tico', -.35)), (g + 1.4, None)), caras=[(0, 'sorriso'), (g, dict(base='triste', sorriso=.2), .2), (g + 1.2, 'atento', .3)], falas=[fala(36, T0)], seed=9); return Mirante('m10', d, cam, [a, b], t_=4.)
@plano
def m11():
    T0 = qd(t0(43) - .20); T1 = qd(t0(45) - .12); d = T1 - T0; g = t0(44) - T0; cam = D.caminho([(0, (-.10, .94, 2.95), (-.04, .81, 0), 23), (g, (-.06, .94, 2.75), (-.02, .82, 0), 23), (d, (.12, .93, 2.65), (.06, .82, 0), 23)])
    a = ator('tico', d, [('rb:m_gestic_talk_excited_01', .3, 3.4), ('rb:m_gestic_listen_neutral_02', 1., 6.)], -.35, 0, 14, cam, troca((0, None), (1.4, cab('nara', .36))), caras=[(0, 'confuso'), (1.1, 'surpresa', .2), (g + .8, 'alegre', .3)], falas=[fala(43, T0)], seed=5)
    b = ator('nara', d, [('rb:f_idle_neutral_02', .5, 2.8), ('rb:f_gestic_talk_excited_01', .3, 6.)], .36, 0, -14, cam, troca((0, cab('tico', -.35)), (g + .9, None)), caras=[(0, 'sorriso'), (g - .05, 'alegre', .2)], falas=[fala(44, T0)], seed=9); return Mirante('m11', d, cam, [a, b], t_=7.)
@plano
def m12():
    T0 = qd(t0(51) - .25); T1 = qd(p(51, 'E', 2) - .10); d = T1 - T0; cam = D.caminho([(0, (.16, .93, 2.65), (0, .81, 0), 22.5), (d, (.04, .92, 2.30), (0, .825, 0), 22.5)])
    a = ator('nino', d, [('rb:m_gestic_talk_relaxed_02', .4, 8.)], 0, 0, 2, cam, caras=[(0, dict(sorriso=.5)), (1.4, 'pensativo', .4), (3.2, dict(base='desconfiado', sorriso=.1), .4)], falas=[fala(51, T0)], seed=8); return Mirante('m12', d, cam, [a], lug='barr', hora='ocaso', t_=2.)
@plano
def m13():
    T0 = qd(t0(54) - .25); T1 = qd(t0(55) - .30); d = T1 - T0; cam = D.caminho([(0, (-.12, .94, 2.2), (0, .85, 0), 22), (d, (-.10, .94, 2.08), (0, .855, 0), 22)])
    a = ator('tico', d, [('rb:m_gestic_listen_neutral_02', 1., 6.)], 0, 0, 8, cam, troca((0, cab('nino', .8, .3))), caras=[(0, 'atento'), (.9, dict(base='triste', sorriso=-.1), .4)], falas=[fala(54, T0)], seed=5); return Mirante('m13', d, cam, [a], lug='barr', hora='ocaso', t_=7.)
@plano
def m14():
    T0 = qd(t0(55) - .30); T1 = qd(t0(56) - .35); d = T1 - T0; cam = D.caminho([(0, (.10, .92, 2.15), (0, .845, 0), 22), (d, (.04, .915, 1.90), (0, .86, 0), 22)])
    a = ator('nino', d, [('rb:m_gestic_talk_sad_01', .5, 7.)], 0, 0, -4, cam, troca((0, cab('tico', -.7, .3)), (1.0, np.array([-.5, .35, 1.4])), (2.3, None)), caras=[(0, dict(base='triste', sorriso=-.2))], falas=[fala(55, T0)], seed=8); return Mirante('m14', d, cam, [a], lug='barr', hora='ocaso', t_=11.)
@plano
def m15():
    T0 = qd(t0(77) - .25); T1 = qd(t0(77) + 1.24 + .75); d = T1 - T0; cam = D.caminho([(0, (.10, .91, 2.3), (0, .83, 0), 22), (d, (.05, .905, 2.12), (0, .84, 0), 22)])
    a = ator('polly', d, [('rb:f_idle_neutral_02', .5, 6.)], 0, 0, 4, cam, caras=[(0, 'atento'), (1.3, dict(base='pensativo', bico=0), .4)], falas=[fala(77, T0)], seed=14); return Mirante('m15', d, cam, [a], lug='vert', hora='ocaso', t_=2., vaz=(0, 0, 0))
if __name__ == '__main__':
    q = sys.argv[1]; al = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'tudo' else list(PL)
    if q == 'folha':
        Tv = m.Tela(640, 360); tl = E.Tela(640, 360); ls = []
        for n in al:
            h = time.time(); P_ = PL[n](); o = []
            for i in range(4): t = (i + .5) / 4 * P_.dur; im = P_.quadro(Tv, tl, t)[..., ::-1].copy(); cv2.putText(im, f'{n} {t:.2f}/{P_.dur:.2f}', (8, 20), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); o.append(im)
            ls.append(cv2.hconcat(o)); print(n, round(P_.dur, 2), round(time.time() - h, 1), flush=True)
        cv2.imwrite(sys.argv[3], cv2.vconcat(ls), [1, 88])
    if q == 'laudo':
        for n in al: P_ = PL[n](); [Cf.laudo(a.B, a.c, n + ' ' + a.B.nome, ator=a) for a in P_.at]
    if q == 'filma':
        for n in al: PL[n]().filma()
