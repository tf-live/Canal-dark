"""Personagens do VanGogh em cima de foto de verdade fora de foco, com a luz do lugar. Um arquivo por plano (60 quadros), em pedacos de 1 segundo."""
import os, sys, math, json, functools, time, subprocess
os.environ.setdefault('VIDEO', 'bichos')

from fb import SD, MID, NAR, ROT, REPO, VQ, BL, acha_midia, H, W, FPS, _norm
from fb import p, t0, t1
import numpy as np, cv2
sys.path.insert(0, REPO + '/vangogh')
for k in ('motor', 'anim', 'direcao', 'rosto', 'boneco', 'confere', 'elenco', 'pintura', 'costura', 'captura'):   # o motor3d antigo tem modulos com o mesmo nome
    if k in sys.modules and '/vangogh/' not in (getattr(sys.modules[k], '__file__', '') or ''): del sys.modules[k]
import motor as m, movimento as Mv, direcao as D, fala as Fa, personagens as Pe, convidados as Cv, confere as Cf, malha as M
assert '/vangogh/' in m.__file__ and '/vangogh/' in D.__file__
OUT = SD + '/toon'; suav = Mv.suav; qd = lambda t: round(t * FPS) / FPS
INFO = {i: q for q in json.load(open(NAR + '/info.json'))['partes'] for i in q['cenas']}
@functools.lru_cache(None)
def _ini(b):
    sys.path.insert(0, '/home/claude/factory'); import montar_audio_ano as MA; tj = json.load(open(f"{NAR}/{INFO[b]['arquivo'][:-4]}.json")); c = json.load(open(ROT))['cenas'][b]; tv = c.get('fala_voz') or c['fala']; a = tj['texto'].index(tv); w = MA.palavras_com_offset(tv); al = tj['alignment']; return al['character_start_times_seconds'][a + w[0][1]], al['character_end_times_seconds'][a + w[-1][2] - 1]
def fala(b, T0):
    """a boca do bloco b, no tempo do plano que comeca em T0 (a primeira palavra medida no som manda)"""
    a, z = _ini(b); i = max(0., a - .06); o = t0(b) - (a - i) - T0; f = Fa.boca(f"{NAR}/{INFO[b]['arquivo']}", i, z + .10, BL[b]['voz']); return (o, f) if o >= 0 else (0., {**f, 'V': f['V'][int(round(-o * FPS)):], 'enfase': [(q + o, k) for q, k in f['enfase'] if q + o > 0]})
LUZ = dict(dia=dict(nome='dia', exp=.66), mata=dict(nome='dia', exp=.64, kc=(2.1, 2.05, 1.55), fc=(.34, .44, .36), ceu=(.55, .72, .58), chao=(.30, .34, .22)), ocaso=dict(nome='dia', exp=.60, kc=(2.35, 1.72, 1.16), fc=(.42, .34, .34), r1c=(.95, .62, .42), r2c=(.55, .42, .50), ceu=(.70, .55, .52), chao=(.40, .27, .20)), dentro=dict(nome='dia', exp=.64, kc=(2.0, 1.72, 1.38), fc=(.46, .40, .36), ceu=(.55, .50, .45), chao=(.32, .26, .20)), noite=dict(nome='dia', exp=.62, kc=(1.75, 1.65, 1.75), fc=(.50, .32, .62), r1c=(1.3, .55, .95), r2c=(.45, .75, 1.35), ceu=(.42, .38, .62), chao=(.24, .18, .30)), lua=dict(nome='dia', exp=.60, kc=(1.5, 1.65, 2.05), fc=(.30, .34, .52), r1c=(.9, .95, 1.2), r2c=(.6, .7, 1.1), ceu=(.40, .46, .72), chao=(.16, .18, .30)))
class Cena:
    """atores + foto borrada que anda de leve com a camera. foto = nome da midia; rec = (cx, cy, zoom)"""
    def __init__(s, nome, dur, cam, atores, foto, rec=(.5, .5, 1.12), borra=9., luz='dia', clara=1., tinge=(1., 1., 1.), extra=None, sat=1.06, par=.05, confete=0): s.nome, s.dur, s.cam, s.at, s.par, s.conf = nome, dur, cam, atores, par, confete; s.pl = D.Plano(None, atores, cam, dur, treme=.0025, luz=LUZ[luz] if isinstance(luz, str) else luz, vin=.0, sat=sat, brilho=.10, extra=extra); s.f = (foto, rec, borra, clara, tinge); s.bg = None; s.nt = lambda k, t: math.sin(t * 1.3 + k) * .6 + math.sin(t * 2.7 + k * 2.1) * .4; s.cf = None
    def _fundo(s, w, h):
        foto, rec, bo, cl, ti = s.f; im = cv2.imread(foto if '/' in foto else acha_midia(foto))[..., ::-1]; k = max(w / im.shape[1], h / im.shape[0]) * rec[2]; q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); q = cv2.copyMakeBorder(q, 60, 60, 60, 60, cv2.BORDER_REFLECT); e = h / 1080
        a = cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); a = cv2.GaussianBlur(a, (0, 0), max(.4, bo * e / 2)); q = cv2.resize(a, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); q = cv2.merge([cv2.convertScaleAbs(q[..., i], alpha=cl * ti[i]) for i in range(3)]); s.bg = q; s.o0 = np.array(s.cam(0.)[0], float); s.a0 = np.array(s.cam(0.)[1], float); s.wh = (w, h)
    def paisagem(s, t, w, h):
        if s.bg is None or s.wh != (w, h): s._fundo(w, h)
        o, al, fv = s.cam(t); o = np.array(o, float) + .0025 * np.array([s.nt(0, t), s.nt(2, t), 0]); d = np.asarray(al, float) - o; d0 = s.a0 - s.o0; dz = np.linalg.norm(d0); az = (math.atan2(d[0], -d[2]) - math.atan2(d0[0], -d0[2])); el = math.atan2(d[1], math.hypot(d[0], d[2])) - math.atan2(d0[1], math.hypot(d0[0], d0[2])); f = h / 2 / math.tan(math.radians(fv) / 2); z = 1 + s.par * (dz - np.linalg.norm(d)) / dz; cx, cy = s.f[1][0] * s.bg.shape[1] + az * f * .45, s.f[1][1] * s.bg.shape[0] - el * f * .45; hw, hh = w / 2 / z, h / 2 / z; cx = np.clip(cx, hw + 1, s.bg.shape[1] - hw - 1); cy = np.clip(cy, hh + 1, s.bg.shape[0] - hh - 1); return cv2.warpAffine(s.bg, np.float32([[z, 0, w / 2 - cx * z], [0, z, h / 2 - cy * z]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    def quadro(s, Tv, t):
        b = s.paisagem(t, Tv.w, Tv.h)
        if s.conf: b = s._confete(b, t, 0)
        im = s.pl.desenha(Tv, t); al = np.clip(Tv.cor[..., 3] * 255, 0, 255).astype(np.uint8); k_ = 255 - al; im = cv2.add(cv2.multiply(b, cv2.merge([k_, k_, k_]), scale=1 / 255.), im); return s._confete(im, t, 1) if s.conf else im
    def _confete(s, im, t, fr):
        """papel picado caindo: camada de tras miuda e fora de foco, camada da frente rala"""
        if s.cf is None: r = np.random.default_rng(7); n = s.conf; s.cf = [(r.uniform(0, 1, n), r.uniform(0, 1.3, n), r.uniform(.10, .19, n), r.uniform(0, 6.28, n), r.uniform(3, 7, n), r.uniform(.6, 1.3, n), r.integers(0, 6, n)) for _ in range(2)]
        h, w = im.shape[:2]; x, y, v, f, g_, e, c = s.cf[fr]; q = slice(0, len(x) if not fr else max(1, len(x) // 7)); im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); CO = ((255, 79, 129), (255, 210, 62), (53, 199, 255), (126, 224, 74), (255, 138, 42), (246, 246, 250)); tam = (7.5 if not fr else 13.) * h / 1080
        for i in range(*q.indices(len(x))):
            yy = (y[i] + v[i] * t * (1 if not fr else 1.5)) % 1.25 - .12; xx = x[i] + .018 * math.sin(t * 1.7 + f[i]); a = t * g_[i] + f[i]; ca, sa = math.cos(a * .7), math.sin(a * .7); k = .25 + .75 * abs(math.cos(a)); L_ = tam * e[i]; p_ = np.array([(-L_, -L_ * .62 * k), (L_, -L_ * .62 * k), (L_, L_ * .62 * k), (-L_, L_ * .62 * k)]) @ np.array([[ca, sa], [-sa, ca]]) + [xx * w, yy * h]; s_ = .72 + .28 * abs(math.cos(a + .5)); cv2.fillConvexPoly(im, np.round(p_ * 8).astype(np.int32), tuple(int(z * s_) for z in CO[c[i]]), cv2.LINE_AA, 3)
        return im
    def filma(s, arq=None):
        os.makedirs(OUT, exist_ok=True); arq = arq or f'{OUT}/{s.nome}.mp4'
        if os.path.exists(arq): return
        n = int(round(s.dur * FPS)) + 2; past = f'{OUT}/{s.nome}.partes'; os.makedirs(past, exist_ok=True); Tv = m.Tela(W, H, 2048); h0 = time.time(); ps = []
        for a in range(0, n, 60):
            q = f'{past}/{a:05d}.mp4'; ps.append(q)
            if os.path.exists(q): continue
            tmp = q.replace('.mp4', '.fazendo.mp4'); f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE)
            for i in range(a, min(a + 60, n)): f.stdin.write(np.ascontiguousarray(s.quadro(Tv, min(i / FPS, s.dur))).tobytes())
            f.stdin.close(); assert f.wait() == 0; os.rename(tmp, q); print(s.nome, min(a + 60, n), 'de', n, round(time.time() - h0), 's', time.strftime('%H:%M:%S'), flush=True)
        open(past + '/l.txt', 'w').write(''.join(f"file '{x}'\n" for x in ps)); subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', past + '/l.txt', '-c', 'copy', arq + '.t.mp4']); os.rename(arq + '.t.mp4', arq)
def ator(nome, dur, partes, x, z=0., vira=0., cam=None, olha=None, abre=42., caras=((0, 'sorriso'),), falas=(), seed=1, cruza=None, livre=True, pisca=(), solta=None, acena=None):
    """olha(t) -> ponto do mundo (ou None = camera). cruza = hora em que cruza os bracos (0 = ja cruzados)"""
    B = Pe.ELENCO[nome](); c = Mv.sequencia(B, partes, pos=(x / B.escala, z / B.escala), vira=vira, fade=.42, no_lugar=.8); c = Mv.acaba(B, Mv.corta(c, dur + .1), seed=seed, livre=livre)
    if cruza is not None: t = np.arange(len(c)) / 60; c = Mv.cruza_bracos(B, c, (suav((t - cruza) / .8) if cruza > 0 else np.ones(len(c))) * (1 - suav((t - solta) / .7) if solta is not None else 1))
    if acena is not None: lado, a_, z_ = acena; t = np.arange(len(c)) / 60; c = Mv.acena(B, c, lado, Mv.janela(t, a_, z_, .42, .42), camera=lambda t: np.asarray(cam(t)[0]) / B.escala)
    alvo = lambda t: np.asarray(cam(t)[0] if olha is None or olha(t) is None else olha(t), float) / B.escala; c, ol = Mv.olhar(B, c, alvo, camera=lambda t: np.asarray(cam(t)[0]) / B.escala, abre=abre); return D.Ator(B, c, ol, list(caras), list(falas), seed=seed + 20, pisca_em=pisca)
ALT = dict(polly=.87, nino=.89, nara=.89, teo=.92, mel=.80)
cab = lambda nome, x, z=0.: np.array([x, ALT.get(nome.split('_')[0], .905) * Pe.ELENCO[nome]().escala, z + .10])
troca = lambda *k: (lambda t: [q for a, q in k if t >= a - 1e-6][-1])
PL = {}
def plano(f): PL[f.__name__] = f; return f
def main(PL_):
    q = sys.argv[1]; al = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != 'tudo' else list(PL_)
    if q == 'folha':
        Tv = m.Tela(640, 360); ls = []; n_ = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        for n in al:
            h = time.time(); P_ = PL_[n](); o = []
            for i in range(n_): t = (i + .5) / n_ * P_.dur; im = P_.quadro(Tv, t)[..., ::-1].copy(); cv2.putText(im, f'{n} {t:.2f}/{P_.dur:.2f}', (8, 20), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); o.append(im)
            ls.append(cv2.hconcat(o)); print(n, round(P_.dur, 2), round(time.time() - h, 1), flush=True)
        cv2.imwrite(sys.argv[3], cv2.vconcat(ls), [1, 86])
    if q == 'foto':
        Tv = m.Tela(W, H); P_ = PL_[al[0]](); [cv2.imwrite(f'{sys.argv[4]}/{al[0]}_{t}.jpg', P_.quadro(Tv, float(t))[..., ::-1], [1, 92]) for t in sys.argv[3].split(',')]
    if q == 'laudo':
        for n in al: P_ = PL_[n](); [Cf.laudo(a.B, a.c, n + ' ' + a.B.nome, ator=a) for a in P_.at]
    if q == 'filma':
        for n in al:
            if not os.path.exists(f'{OUT}/{n}.mp4'): PL_[n]().filma()
