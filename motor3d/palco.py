"""Palco: monta planos inteiros com poucas linhas. O gesto vem da biblioteca e as batidas da mao caem nas silabas fortes da fala, sozinhas."""
import sys, json, math, os, functools, unicodedata, re
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d as gf
import motor as m, elenco as E, elenco_ano as EA, cenas3d as S3, cenas_ano3d as S, direcao as D, anim as A, labial as L, costura as K, pintura as Pt, captura as Cp, camadas as Cm, graficos as G, filme_teste as F1
from anim import eixo, qmul, qinv, qrot, I
from direcao import Plano, sequencia, olhar, caminho, corta, mao, FPS
D.ANIME['liga'] = 1; Pt.ANIME = 1; suav = K.suav
if not hasattr(m, 'IMG'):  # guarda as pinturas originais para fazer versoes em marmore
    m.IMG = {}; _tx0 = m.textura
    m.GUARDA = False
    def _tx(img):
        i = _tx0(img)
        if m.GUARDA: m.IMG[i] = img
        return i
    m.textura = _tx
AQ = os.path.dirname(os.path.abspath(__file__))
class Fala:
    """tempos e vozes de um video"""
    def __init__(s, voz, tempos, partes, roteiro): s.voz, s.pas, s.bl = voz, partes, json.load(open(tempos))['blocos']; s.mem = {}; s.texto = [c.get('fala_voz') or c['fala'] for c in json.load(open(roteiro))['cenas']]
    def curva(s, b):
        if b not in s.mem: x = s.bl[b]; q = L.le(s.voz, x['t0'], x['t1'] - x['t0']); s.mem[b] = L.boca(q, L.sons_do_bloco(s.pas, b, q))
        return s.mem[b]
    def pedacos(s, quem, T0, T1, blocos=None):
        """[(t0 no plano, curvas)] do que a voz `quem` diz entre T0 e T1"""
        o = []
        for b, x in enumerate(s.bl):
            if x['voz'] != quem or x['t1'] <= T0 or x['t0'] >= T1 or (blocos and b not in blocos): continue
            c = s.curva(b); a = max(0., T0 - x['t0']); e = min(x['t1'], T1) - x['t0']; i, j = int(round(a * FPS)), int(round(e * FPS)); o.append((x['t0'] + a - T0, dict(V=c['V'][i:j], abre=c['abre'][i:j], enfase=[(q - a, k) for q, k in c['enfase'] if a <= q < e])))
        return o
    def palavras(s, b):
        """[(palavra falada, inicio, fim)] em segundos do video, medidos no som"""
        if ('w', b) not in s.mem:
            x = s.bl[b]; fo = L.sons_do_bloco(s.pas, b, L.le(s.voz, x['t0'], x['t1'] - x['t0'])); tx = re.sub(r'\[[^\]]*\]', ' ', s.texto[b]); W = [w for w in re.split(r"[\s\-'’]+", tx) if _norm(w)]; ids = sorted({f[3] for f in fo if f[3] is not None and f[3] >= 0}); s.mem[('w', b)] = [(W[k] if k < len(W) else '?', x['t0'] + min(f[1] for f in fo if f[3] == i), x['t0'] + max(f[2] for f in fo if f[3] == i)) for k, i in enumerate(ids)]; s.mem[('nw', b)] = (len(W), len(ids))
        return s.mem[('w', b)]
    def p(s, b, palavra, n=1, fim=False):
        """hora (no video) em que comeca a n-esima palavra falada que inicia por `palavra` no bloco b"""
        al = _norm(palavra); k = 0
        for w, i, f in s.palavras(b):
            if _norm(w).startswith(al):
                k += 1
                if k == n: return float(f if fim else i)
        raise KeyError((b, palavra, n, [w for w, *_ in s.palavras(b)]))
def _norm(t): t = unicodedata.normalize('NFD', str(t).lower()); return re.sub(r'[^a-z0-9]', '', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))
# ---------------------------------------------------------------- gente e lugares (guardados na memoria do processo)
_gente, _lug = {}, {}
def gente(nome, copia=0, **k):
    ch = (nome, copia, json.dumps(k, sort_keys=True))
    if ch not in _gente: _gente[ch] = (getattr(EA, nome) if hasattr(EA, nome) else getattr(E, nome))(**k)
    return _gente[ch]
def lugar(nome, **k):
    ch = (nome, json.dumps(k, sort_keys=True))
    if ch not in _lug: _lug[ch] = (getattr(S, nome) if hasattr(S, nome) else getattr(S3, nome))(**k)
    return _lug[ch]
# ---------------------------------------------------------------- batidas do gesto
JEITO = dict(neutro=['m_gestic_talk_neutral_05', 'm_moderate_01', 'm_gestic_talk_excited_01', 'm_gestic_talk_neutral_03'], animado=['m_gestic_talk_excited_01', 'm_gestic_talk_excited_02', 'm_gestic_talk_neutral_05', 'm_gestic_talk_angry_02'], firme=['m_gestic_talk_self_assured_02', 'm_gestic_talk_angry_02', 'm_gestic_talk_neutral_05'], calmo=['m_moderate_01', 'm_gestic_talk_relaxed_02', 'm_gestic_talk_neutral_05', 'm_gestic_talk_self_assured_02'], nervoso=['m_gestic_talk_nervous_01', 'm_gestic_talk_excited_02'], bravo=['m_gestic_talk_angry_01', 'm_gestic_talk_angry_02'], ela=['f_gestic_talk_excited_01', 'f_gestic_talk_excited_02', 'f_gestic_talk_neutral_02'], triste=['m_gestic_talk_sad_01', 'm_gestic_talk_relaxed_02'])
ESCUTA = dict(neutro=['m_gestic_listen_neutral_02', 'm_gestic_listen_relaxed_01', 'm_gestic_listen_neutral_01'], animado=['m_gestic_listen_excited_01'], bravo=['m_gestic_listen_angry_01'], nervoso=['m_gestic_listen_nervous_01'], ela=['f_gestic_listen_excited_01', 'f_idle_neutral_02'], triste=['m_gestic_listen_sad_01'])
_bat = {}
def batidas(nome):
    """instantes em que a mao chega no fim de cada gesto (batida), forca de cada uma e quanto a mao esta levantada ao longo do clipe"""
    if nome in _bat: return _bat[nome]
    arq = f'{AQ}/base/atores/_bat_{nome}.npz'
    if os.path.exists(arq): z = np.load(arq); _bat[nome] = (z['b'], z['w'], z['alto'], float(z['n'])); return _bat[nome]
    B = gente('apresentador'); c = D._trecho('rb:' + nome, B, 0, None, {}); g, P = B.esq.fk(c.q, c.raiz); r = qinv(g[:, 3]); n = len(c); v = np.zeros(n); alto = np.zeros(n); LB = np.linalg.norm(B.esq.off[I['leftLowerArm']]) + np.linalg.norm(B.esq.off[I['leftHand']])
    for sd in ('left', 'right'): h = qrot(r, P[:, I[sd + 'Hand']] - P[:, 3]); h = gf(h, 2.0, axis=0); v = np.maximum(v, np.r_[0, np.linalg.norm(np.diff(h, axis=0), axis=1)] * FPS); y = P[:, I[sd + 'Hand'], 1] - P[:, 0, 1]; alto = np.maximum(alto, np.clip((y + .02) / (.30 * LB), 0, 1))
    v = gf(v, 2.5); b, w = [], []; lim = max(.22, np.percentile(v, 75) * .55)
    for i in range(3, n - 12):
        if v[i] >= lim and v[i] == v[max(0, i - 9):i + 10].max():
            j = i
            while j < n - 2 and v[j] > .42 * v[i] and j - i < 26: j += 1
            b.append(j / FPS); w.append(min(1., v[i] / 1.0) * (.35 + .65 * alto[j]))
    r = (np.array(b), np.array(w), gf(alto, 6), n / FPS); np.savez(arq, b=r[0], w=r[1], alto=r[2], n=r[3]); _bat[nome] = r; return r
def casa(nome, acentos, dur, seed=0, pula=(0., None)):
    """escolhe o melhor trecho do clipe e o ritmo: [(tempo no clipe, tempo no plano)]. Batidas caem nas silabas fortes; a velocidade muda pouco."""
    b, w, alto, n = batidas(nome); r = np.random.RandomState(seed); ac = [];
    for a, k in sorted(acentos):
        if a < .12 or a > dur - .05: continue
        if ac and a - ac[-1][0] < .42:
            if k > ac[-1][1]: ac[-1] = (a, k)
            continue
        ac.append((a, k))
    if not len(ac) or not len(b) or n < dur + .5: a0 = r.uniform(.6, max(.7, min(n - dur - .3, 6.))) if n > dur + 1.2 else .3; return [(a0, 0.), (min(n - .05, a0 + dur + .1), dur + .1)], 0.
    e = np.array([x[0] for x in ac]) - .03; s = np.array([x[1] for x in ac]); w = w * (1 + .18 * r.randn(len(w))).clip(.5, 1.5); J, Kk = len(b), len(e); best = np.full((J, Kk), -9e9); ant = {}; cum = np.r_[0, np.cumsum(alto)] / FPS; ergue = lambda a, c: (cum[int(min(len(alto), max(0, c) * FPS))] - cum[int(min(len(alto), max(0, a) * FPS))]) / max(c - a, .1)
    for j in range(J):
        for k in range(Kk):
            v = w[j] * s[k] * 1.6
            if b[j] - e[k] >= pula[0] + .15: best[j, k] = v + .55 * ergue(b[j] - e[k], b[j]) - .25 * k; ant[(j, k)] = None
            for j2 in range(max(0, j - 7), j):
                for k2 in range(max(0, k - 5), k):
                    if best[j2, k2] < -1e8: continue
                    q = (b[j] - b[j2]) / (e[k] - e[k2])
                    if not .66 < q < 1.42: continue
                    x = best[j2, k2] + v - 1.0 * abs(math.log(q)) + .55 * (e[k] - e[k2]) * ergue(b[j2], b[j]) - .12 * (k - k2 - 1)
                    if x > best[j, k]: best[j, k] = x; ant[(j, k)] = (j2, k2)
    fim = best + np.where(b[:, None] + (dur - e[None]) > n - .1, -9e9, 0) - .30 * (Kk - 1 - np.arange(Kk))[None]; j, k = np.unravel_index(int(np.argmax(fim)), fim.shape); nota = fim[j, k]
    if nota < -1e8: return [(.4, 0.), (min(n - .05, .4 + dur + .1), dur + .1)], -5.
    an = []; u = (int(j), int(k))
    while u: an.append((float(b[u[0]]), float(e[u[1]]))); u = ant[u]
    an = an[::-1]; a0 = max(.05, an[0][0] - an[0][1]); return [(a0, 0.)] + an + [(min(n - .02, an[-1][0] + dur + .1 - an[-1][1]), dur + .1)], float(nota)
def gesto(falas, dur, jeito='neutro', seed=0, so=None):
    """parte pronta para a sequencia: melhor clipe do jeito pedido, com o ritmo casado"""
    ac = [(t0 + a, k) for t0, c in falas for a, k in c['enfase'] if k > .30]; o = []
    for i, n in enumerate(JEITO[jeito] if so is None else so): rt, nota = casa(n, ac, dur, seed * 7 + i); o.append((nota / max(1, len(ac)) - .10 * i * (seed % 2 == 0), n, rt))
    o.sort(key=lambda x: -x[0]); n, rt = o[min(len(o) - 1, (seed // 2) % 2)][1:]; a = max(0., rt[0][0] - .02); t0 = rt[0][1]; return ('rb:' + n, a, rt[-1][0] + .3, dict(ritmo=[(x - a, y) for x, y in rt], rumo=1., no_lugar=1.))
def anda(B, de, para, ate, clipe='m_walk_neutral_01', v0=1.):
    """caminhada em linha reta, do ponto `de` ao ponto `para`, chegando em `ate` segundos"""
    from filme2 import ciclo_ator
    de, para = np.asarray(de, float), np.asarray(para, float); d = para - de; Lg = np.linalg.norm(d); vira = math.degrees(math.atan2(d[0], d[1])); cic = ciclo_ator(B, 'rb:' + clipe, vira); T = len(cic[0]) / FPS; v1 = np.linalg.norm(cic[1][[0, 2]]) / T; v = np.clip(Lg / ate / v1, .75, 1.6); c = D.repete(cic, ate + .5, v, tuple(de), Lg / ate / v1 / v); i = min(len(c) - 1, int(ate * FPS)); r = gf(c.raiz[:, [0, 2]], .5 * FPS, axis=0, mode='nearest'); er = para - r[i] + (r[0] - de) * 0; k = np.minimum(np.arange(len(c)) / max(1, i), 1.)[:, None]; c.raiz[:, [0, 2]] += er * k; c.dedos = np.repeat(Cp.pose_mao('relaxado')[None], len(c), 0); return c, vira
# ---------------------------------------------------------------- acoes por cima do gesto (bracos): f(B, c, tt, ded) -> c, ded
def curva_w(tt, a, b, ent=.24, sai=.24): return suav((tt - a) / ent) * suav((b - tt) / sai)
def arco(B, g, lado, w, k=.16, f=.05):
    """a mao vai por fora do corpo, nao por dentro: empurrao para o lado no meio do caminho"""
    sg = 1 if lado == 'left' else -1; u = 4 * w * (1 - w) / np.maximum(w, .35); return qrot(g[:, 3], np.stack([sg * k * u, 0 * u, f * u], 1))
def aponta_cam(a, b, lado='right'):
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b); g, P = B.esq.fk(c.q, c.raiz); sg = 1 if lado == 'left' else -1; n = len(c); al = P[:, I[lado + 'UpperArm']] + qrot(g[:, 3], np.stack([np.full(n, -sg * .035), -.055 - .02 * np.exp(-((tt - a - .32) / .08) ** 2), np.full(n, .335)], 1)); return mao(B, c, lado, al, w * .9, orient=D.orienta((-sg * .16, .16, 1.), (.25, -1., .1), lado)), Cp.mistura(ded, lado, 'apontar', w)
    return f
def aponta(a, b, lado, alvo, alc=.34, dedo='apontar'):
    """aponta para um ponto do cenario"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b); g, P = B.esq.fk(c.q, c.raiz); o = P[:, I[lado + 'UpperArm']]; d = np.asarray(alvo, float) - o; d /= np.linalg.norm(d, axis=1, keepdims=True); q = o + d * (alc + .012 * np.sin((tt - a) * 7)[:, None]) + np.array([0, -.03, .05]) + arco(B, g, lado, w, .10, .07); return mao(B, c, lado, q, w * .92, orient=D.orienta(d, np.array([0, -1., .15]), lado)), Cp.mistura(ded, lado, dedo, w)
    return f
def dedo(a, b, lado='right', qual='apontar', bate=()):
    """mao erguida mostrando um, dois ou tres dedos"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; sg = 1 if lado == 'left' else -1; n = len(c); q = sum([.022 * np.exp(-((tt - x) / .07) ** 2) for x in bate], np.zeros(n)); al = P[:, 3] + qrot(r, np.stack([np.full(n, sg * .272), .070 - q + .006 * np.sin(tt * 8), np.full(n, .175)], 1)); return mao(B, c, lado, al, w * .92, orient=D.orienta((sg * .10, 1., .10), (-sg * .10, .0, 1.), lado, r)), Cp.mistura(ded, lado, qual, w)
    return f
def ombros(a, b):
    """palmas para cima, de quem nao sabe"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .22, .30); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; n = len(c)
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, 3] + qrot(r, np.stack([np.full(n, sg * .305), -.135 + .020 * np.sin((tt - a) * 4) , np.full(n, .150)], 1)); c = mao(B, c, sd, al, w * .92, orient=D.orienta((sg * .85, .10, .55), (0, 1., .25), sd, r)); ded = Cp.mistura(ded, sd, 'aberto', w)
        q = c.q.copy()
        for sd, sg in (('left', 1), ('right', -1)): i = I[sd + 'Shoulder']; q[:, i] = qmul(eixo(np.broadcast_to([0, 0, 1.], (n, 3)), np.radians(sg * 11 * w)), q[:, i])
        r = A.Clip(A.continuo(q), c.raiz, FPS); return r, ded
    return f
def festa(a, b, k=.85, lados=('left', 'right'), pula=True, fase=0.):
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .30, .35); c = D.v_alto(B, c, k * w, balanco=np.sin((tt - a) * 12.5 + fase), lados=lados); return c, ded
    return f
def acena(a, b, lado='right', fase=0.):
    def f(B, c, tt, ded): w = curva_w(tt, a, b, .30, .30); return D.tchau(B, c, .95 * w, lado, fase), Cp.mistura(ded, lado, 'aberto', .85 * w)
    return f
def reza(a, b, y=-.030, z=.215):
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .30, .30); n = len(c); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; ce = P[:, 3] + qrot(r, np.stack([0 * tt, y + .006 * np.sin(tt * 2.2), np.full(n, z)], 1))
        for sd, sg in (('left', 1), ('right', -1)): c = mao(B, c, sd, ce + qrot(r, np.broadcast_to([sg * .026, 0, 0], (n, 3))), w * .98, orient=D.orienta((sg * -.10, 1., .30), (-sg, 0, 0), sd, r)); ded = Cp.mistura(ded, sd, 'espalmado', w)
        return c, ded
    return f
def cabeca(a, b):
    """maos na cabeca, de susto"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .20, .30); g, P = B.esq.fk(c.q, c.raiz); q = g[:, I['head']]; W0 = B.M.rosto['W0']; n = len(c)
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, I['head']] + qrot(q, np.stack([np.full(n, sg * W0 * 1.30), np.full(n, W0 * .10) + .006 * np.sin(tt * 19 + sg), np.full(n, W0 * .34)], 1)); c = mao(B, c, sd, al, w * .95, orient=D.orienta((-sg * .20, .95, .05), (-sg, -.10, .05), sd, q)); ded = Cp.mistura(ded, sd, 'aberto', w)
        return c, ded
    return f
def queixo(a, b, lado='right'):
    def f(B, c, tt, ded):
        from filme2 import no_rosto
        w = curva_w(tt, a, b, .25, .25); return no_rosto(B, c, lado, w, (-.045 if lado == 'right' else .045, -.078, .030), (.35 if lado == 'right' else -.35, .80, -.45), (.25 if lado == 'right' else -.25, .35, -.95)), Cp.mistura(ded, lado, 'concha', .75 * w)
    return f
def coca(a, b, lado='right'):
    def f(B, c, tt, ded):
        from filme2 import no_lado
        w = curva_w(tt, a, b, .38, .32); c = no_lado(B, c, lado, w, tt); g, P = B.esq.fk(c.q, c.raiz); c = mao(B, c, lado, P[:, I[lado + 'Hand']] + arco(B, g, lado, w, .10, .09), 1.); return c, Cp.mistura(ded, lado, 'concha', .6 * w)
    return f
def le_papel(a, b, y=-.085, z=.225, larg=.135):
    """segura um papel aberto na frente do peito"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .30, .30); n = len(c); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, 3] + qrot(r, np.stack([np.full(n, sg * larg), y + .008 * np.sin(tt * 1.9), np.full(n, z)], 1)); c = mao(B, c, sd, al, w * .97, orient=D.orienta((-sg * .30, .72, .62), (-sg * .80, .10, -.45), sd, r)); ded = Cp.mistura(ded, sd, 'pinca', w)
        return c, ded
    return f
def quadris(a, b):
    """maos na cintura"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .30, .30); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 0]; n = len(c)
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, 0] + qrot(r, np.broadcast_to([sg * .190, .075, .055], (n, 3))); c = mao(B, c, sd, al, w * .95, cot=(sg * 1., -.1, -.35), orient=D.orienta((-sg * .75, -.35, .60), (-sg * .4, -.2, -.9), sd, r)); ded = Cp.mistura(ded, sd, 'punho', .7 * w)
        return c, ded
    return f
# ---------------------------------------------------------------- ator pronto
def ator(quem, pos, dur, vira=0., faz='escuta', falas=(), jeito='neutro', olha=None, peso=.86, expr=((0, dict(MTH_Sorriso=.6, BRW_Fun=.5)),), seed=1, acoes=(), anda_=None, no_lugar=1., pula=(), fade=.32, copia=0, saia=None, ac=1., livre=True, pes=True, vento=None, olho_aberto=(), maxy=52, clipe_passo='m_walk_neutral_01', arrasto=.30, congela=None, **args):
    """quem = nome do elenco. faz = 'escuta', 'fala' ou lista de partes da biblioteca. anda_ = (de, para, chega): entra andando. acoes = lista de funcoes de braco."""
    B = gente(quem, copia, **args) if isinstance(quem, str) else quem; partes = []; ini = 0.
    if congela is not None: c = corta(sequencia(B, [('rb:' + congela[0], congela[1], congela[1] + .6, dict(no_lugar=1., rumo=1.))], pos=pos, vira=vira), .3); q0 = c.q[8:9]; c = A.Clip(np.repeat(q0, int(dur * FPS) + 3, 0), np.repeat(c.raiz[8:9], int(dur * FPS) + 3, 0), FPS); c.dedos = np.repeat(Cp.pose_mao('relaxado')[None], len(c), 0); ded = c.dedos; tt = np.arange(len(c)) / FPS
    if congela is not None:
        for f in acoes: c, ded = f(B, c, tt, ded)
        al = np.array([pos[0] + 3 * math.sin(math.radians(vira)), 1.0, pos[1] + 3 * math.cos(math.radians(vira))]) if olha is None else olha; c, _ = olhar(B, c, al, 1., suave=.02); c = D.acaba(B, c, livre=False, pes=False); return D.Ator(B, c, ded, (np.zeros(len(c)), np.zeros(len(c))), [], list(expr), seed=seed, pisca=False, vida=dict(), vento=None)
    if anda_: de, para, ch = anda_; w, vw = anda(B, de, para, ch, clipe_passo); partes.append((w, 0, None, dict(vira=vw, no_lugar=0.))); ini = ch; pos = de
    if anda_ and ini >= dur - .05: pass
    elif faz == 'fala': partes.append(gesto([(t0 - max(0, ini - .1), c) for t0, c in falas], dur - ini + .5, jeito, seed))
    elif faz == 'escuta': l = ESCUTA[jeito if jeito in ESCUTA else 'neutro']; a = 1.2 + (seed * 2.7) % 9; partes.append(('rb:' + l[seed % len(l)], a, a + dur - ini + 1.0, dict(no_lugar=1., rumo=1.)))
    else: partes += [(p[0], p[1], p[2], dict(dict(no_lugar=no_lugar, rumo=1.), **(p[3] if len(p) > 3 else {}))) for p in faz]
    if anda_ and len(partes) > 1: x = partes[1]; partes[1] = (x[0], x[1], x[2], dict(x[3], vira=vira, fade=.45))
    c = corta(sequencia(B, partes, pos=pos, vira=vira, fade=fade), dur); ded = c.dedos; n = len(c); tt = np.arange(n) / FPS
    if saia is None: saia = quem if isinstance(quem, str) else ''
    if saia in LONGA: c = D.passo_curto(B, c, .72 if anda_ else .48)
    for f in acoes: c, ded = f(B, c, tt, ded)
    ol = None
    if olha is not None: c, ol = olhar(B, c, olha, peso, suave=.13, maxy=maxy)
    if falas: c = D.acentos(c, falas, ac)
    c = D.freia(D.acaba(B, c, livre=livre, pes=pes)); d_ = c.dedos if hasattr(c, 'dedos') else None; c = D.alisa_bracos(B.limpar(c), 1.8)
    for p in pula: t0, h = p[:2]; d = 2 * math.sqrt(2 * h / 7.2); y = (tt - t0) / d; c.raiz[:, 1] += np.where((y > 0) & (y < 1), 4 * h * y * (1 - y), 0) - .030 * np.exp(-((tt - t0 + .08) / .07) ** 2) - .024 * np.exp(-((tt - t0 - d - .05) / .06) ** 2)
    est = None
    if anda_: d = (gf(c.raiz, .45 * FPS, axis=0, mode='nearest') - c.raiz[:1]) * [1, 0, 1]; est = (d - d[:1]) * (1 - arrasto)
    return D.Ator(B, c, ded, ol, falas, list(expr), seed=seed, vento=vento, olho_aberto=olho_aberto, esteira=est)
LONGA = {'romano', 'cesar', 'pontifice', 'cicero', 'augusto', 'sosigenes', 'papa', 'cidada', 'dorminhoca', 'astronomo', 'teresa', 'sueca', 'br2', 'bispo', 'panqueca'}
# ---------------------------------------------------------------- camera
def cam(tipo='medio', x=0., z=0., dur=5., lado=0., dx=0., push=.10, y=0., fov=None, gira=0.):
    """tipo: geral, corpo, medio, busto, close. dx = desloca o quadro (positivo deixa espaco a direita). lado = camera de lado (m). push = quanto a camera chega perto"""
    d, yo, ya, fv = dict(geral=(4.7, 1.06, .84, 28), corpo=(3.45, 1.02, .74, 26), medio=(2.45, 1.08, .92, 25.5), busto=(1.95, 1.10, .98, 25), close=(1.45, 1.10, 1.02, 24))[tipo]; fv = fov or fv; k = lambda q: ((x + lado * d * .30 + dx * d * .30 + gira * (q - .5) * d, yo + y + (0 if tipo != 'geral' else .05 * q), z + d * (1 - push * q)), (x + dx * d * .30, ya + y, z), fv); return caminho([(0, *k(0.)), (dur * .5, *k(.5)), (dur + .1, *k(1.))])
def cam_livre(*ks): return caminho(list(ks))
def nas_cam(c): return lambda t: np.array(c(t)[0]) + [0, -.04, 0]
NOITE = dict(luz=dict(dire=(-.45, .70, .75), cor=(.80, .86, 1.10), ceu=(.78, .84, 1.16), chao=(.50, .52, .74)), tinta=(.98, 1., 1.06))
INTERNO = dict(luz=dict(dire=(-.55, .75, .80), cor=(1.12, 1.04, .92), ceu=(1.0, .98, 1.08), chao=(.84, .76, .70)))
FESTA = dict(luz=dict(dire=(-.40, .62, .88), cor=(1.02, .96, 1.02), ceu=(.88, .86, 1.14), chao=(.66, .60, .78)), tinta=(1.02, 1., 1.03))
NEVE = dict(luz=dict(dire=(-.50, .72, .80), cor=(1.02, 1.03, 1.04), ceu=(.98, 1.02, 1.12), chao=(.92, .95, 1.05)))
VELA = dict(luz=dict(dire=(-.70, .45, .75), cor=(1.10, .82, .58), ceu=(.66, .64, .90), chao=(.50, .42, .50)), tinta=(1.05, .98, .92))
# ---------------------------------------------------------------- particulas
def _placas(P, nn, tm, mats): n = len(P); i = np.arange(n) * 4; tr = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)]); return dict(p=P.reshape(-1, 3).astype(np.float32), n=np.repeat(nn, 4, 0).astype(np.float32), uv=np.zeros((n * 4, 2), np.float32), ao=np.ones(n * 4, np.float32), tri=tr.astype(np.int32), tm=np.tile(tm, 2).astype(np.int32), mats=mats)
def nevando(seed=1, n=300, area=(-5, 5, -7, .95), topo=4.2):
    """flocos redondinhos, sem passar colados na camera"""
    r = np.random.RandomState(seed); mats = [m.material(-1, (1, 1, 1, 1), semluz=1, dupla=1, cont=0, projeta=0)]; p0 = np.stack([r.uniform(area[0], area[1], n), r.uniform(0, topo, n), r.uniform(area[2], area[3], n)], 1); vy = r.uniform(.35, .75, n); fa = r.uniform(0, 6.28, (n, 2)); e = r.uniform(.009, .019, n); k = 7; a = np.linspace(0, 2 * np.pi, k, endpoint=False); q = np.concatenate([[[0, 0]], np.stack([np.cos(a), np.sin(a)], 1)]); T = np.array([[0, 1 + i, 1 + (i + 1) % k] for i in range(k)]); tri = (T[None] + np.arange(n)[:, None, None] * (k + 1)).reshape(-1, 3).astype(np.int32); no = np.tile(np.float32([0, 0, 1]), (n * (k + 1), 1)); uv = np.zeros((n * (k + 1), 2), np.float32); ao = np.ones(n * (k + 1), np.float32); tm = np.zeros(len(tri), np.int32)
    def f(t, at): y = (p0[:, 1] - vy * t) % topo; x = p0[:, 0] + .22 * np.sin(t * .9 + fa[:, 0]); z = p0[:, 2] + .12 * np.cos(t * .8 + fa[:, 1]); P = np.stack([x, y, z], 1)[:, None] + np.concatenate([q[None] * e[:, None, None], np.zeros((n, k + 1, 1))], -1); return [dict(p=P.reshape(-1, 3).astype(np.float32), n=no, uv=uv, ao=ao, tri=tri, tm=tm, mats=mats)]
    return f
def fogos(seed=3, taxa=1.35, z=-19., ini=-3., fim=99., xs=(-7, 7), ys=(4.2, 7.4)):
    """fogos de artificio: sobe, abre em bola e cai"""
    r = np.random.RandomState(seed); cs = ['#ffd24a', '#ff5a8a', '#6fe0ff', '#9dff7a', '#c98aff', '#ff9a4a', '#ffffff']; mats = [m.material(-1, (*m.lin(c), 1), semluz=1, emi=.9, dupla=1, cont=0, projeta=0) for c in cs]; T = []; t = ini
    while t < min(fim, 40): T.append((t, r.uniform(*xs), r.uniform(*ys), r.uniform(.8, 1.35), r.randint(len(cs)), r.randint(len(cs)), r.randint(1 << 30))); t += r.exponential(1 / taxa) * .8 + .12
    q = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1.]])
    def f(t, at):
        P, tm = [], []
        for t0, x, y, R_, c1, c2, sd in T:
            u = t - t0
            if not 0 < u < 2.5: continue
            if u < .55: s = u / .55; yy = y * (1 - (1 - s) ** 2); L = [(np.array([x + .05 * math.sin(s * 20), yy - .16 * k, z]), .050 - .008 * k) for k in range(5)]; [(P.append(c[None] + np.pad(q * e, ((0, 0), (0, 1)))), tm.append(0)) for c, e in L]; continue
            v = u - .55; rr = np.random.RandomState(sd); n = 58; d = rr.randn(n, 3); d /= np.linalg.norm(d, axis=1, keepdims=True); d *= rr.uniform(.82, 1.05, (n, 1)); raio = R_ * 1.55 * (1 - math.exp(-v * 3.2)); some = max(0., 1 - v / 1.85); k = some ** .5
            for h, (dl, es) in enumerate(((0, 1.), (.07, .72), (.15, .45))):
                ra = R_ * 1.55 * (1 - math.exp(-max(0, v - dl) * 3.2)); C_ = np.array([x, y, z]) + d * ra - np.array([0, .30 * max(0, v - dl) ** 2, 0]); e = .062 * es * k * (1 + .35 * np.sin(v * 30 + np.arange(n)) * (v > .7)); P += list(C_[:, None] + np.pad(q, ((0, 0), (0, 1)))[None] * e[:, None, None]); tm += list(np.where(np.arange(n) % 3 == 0, c2, c1))
        if not P: return []
        return [_placas(np.array(P), np.tile([0, 0, 1.], (len(P), 1)), np.array(tm), mats)]
    return f
def varios(*fs): return lambda t, at: [l for f in fs if f for l in f(t, at)]
def ceu_ligado(pontos, liga, t0, dt=.28, az=0., el=16., esc=1., raio=40., co='#ffe27a'):
    """constelacao: estrelas grandes que acendem e se ligam por risquinhos"""
    mt = [m.material(-1, (*m.lin(co), 1), semluz=1, emi=1.0, dupla=1, cont=0, projeta=0), m.material(-1, (*m.lin('#bfe0ff'), 1), semluz=1, emi=.4, dupla=1, cont=0, projeta=0)]
    def ponto(x, y): a, e = math.radians(az + x * esc), math.radians(el + y * esc); return np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]) * raio
    Q = [ponto(*p) for p in pontos]
    def f(t, at):
        P, N, T, TM = [], [], [], []
        for k, c in enumerate(Q):
            u = suav((t - t0 - k * dt) / .25)
            if u <= 0: continue
            d = c / np.linalg.norm(c); r = np.cross(d, [0, 1, 0]); r /= np.linalg.norm(r); v = np.cross(r, d); w = np.linspace(0, 2 * np.pi, 16, endpoint=False); q = np.where(np.arange(16) % 4 == 0, 1.0, np.where(np.arange(16) % 2 == 0, .36, .26)) * .85 * u * (1 + .10 * math.sin(t * 5 + k)); b = len(P); P += [c] + list(c + np.cos(w)[:, None] * r * q[:, None] + np.sin(w)[:, None] * v * q[:, None]); N += [[0, 0, 1.]] * 17; T += [[b, b + 1 + i, b + 1 + (i + 1) % 16] for i in range(16)]; TM += [0] * 16
        for a, b_ in liga:
            u = suav((t - t0 - max(a, b_) * dt) / .3)
            if u <= 0: continue
            p, q_ = Q[a], Q[a] + (Q[b_] - Q[a]) * u; d = q_ - p; n = np.cross(d, p); n = n / np.linalg.norm(n) * .075; b = len(P); P += [p + n, p - n, q_ - n, q_ + n]; N += [[0, 0, 1.]] * 4; T += [[b, b + 1, b + 2], [b, b + 2, b + 3]]; TM += [1, 1]
        if not P: return []
        P = np.array(P, np.float32); return [dict(p=P, n=np.array(N, np.float32), uv=np.zeros((len(P), 2), np.float32), ao=np.ones(len(P), np.float32), tri=np.array(T, np.int32), tm=np.array(TM, np.int32), mats=mt)]
    return f
def lote(g, mat):
    """malha solta -> lote para prender na mao ou mover"""
    p, n, uv, t = g[:4]; return dict(p=np.asarray(p, np.float32), n=np.asarray(n, np.float32), uv=np.asarray(uv, np.float32), ao=np.ones(len(p), np.float32), tri=np.ascontiguousarray(np.asarray(t, np.int32)), tm=np.zeros(len(t), np.int32), mats=[mat])
def papel(larg=.27, alt=.34, cor='#f6e8c4', texto=True, enrolado=True):
    """folha de decreto com risquinhos de texto, para segurar com le_papel"""
    t = Pt.Tela2D(256, 320, cor=cor); t.c.identity_matrix(); t.c.scale(256, 256); r = np.random.RandomState(3)
    if texto:
        for k in range(8): y = .16 + k * .115; x = .12; 
        for k in range(8):
            y, x = .17 + k * .115, .12
            while x < .82: w = r.uniform(.05, .15); t.ret(x, y, min(w, .88 - x), .022, '#6b4a2f', .85); x += w + .03
    t.circ(.80, 1.13, .055, '#c0262f'); mt = m.material(m.textura(t.img()), (1, 1, 1, 1), dupla=1, sombra=(.70, .60, .58), rim=.3, cont=.0012, contcor=(.30, .2, .16)); u = np.linspace(-.5, .5, 9); v = np.linspace(0, 1, 9); P = np.array([[[a * larg, (0.5 - b) * alt, .018 * math.cos(a * math.pi) + (.020 * math.sin(max(0, b - .82) / .18 * 3.1) if enrolado else 0)] for a in u] for b in v]); g = K.grade(P, uv=np.array([[[a + .5, b] for a in u] for b in v])); return lote(g, mt)
def no_peito(at, lt, pos=(0, -.050, .245), incl=-28., janela=None):
    """papel preso ao peito (acompanha o corpo)"""
    R_ = np.array([[1, 0, 0], [0, math.cos(math.radians(incl)), -math.sin(math.radians(incl))], [0, math.sin(math.radians(incl)), math.cos(math.radians(incl))]]); no = at.B.M.humano['upperChest']; at.prende(lt, no, pos, R_, janela); return at
def na_mao(at, lt, lado='right', pos=(0, 0, 0), rot=None): at.prende(lt, at.B.M.humano[lado + 'Hand'], pos, rot); return at
# ---------------------------------------------------------------- mais acoes de braco
def cochicha(a, b, lado='right'):
    """mao aberta ao lado da boca, contando um segredo"""
    def f(B, c, tt, ded):
        from filme2 import no_rosto
        w = curva_w(tt, a, b, .26, .26); sg = 1 if lado == 'left' else -1; return no_rosto(B, c, lado, w, (sg * .150, .010, .035), (sg * .10, 1., .10), (-sg * .85, .05, .45)), Cp.mistura(ded, lado, 'espalmado', w)
    return f
def nuca(a, b):
    """as duas maos atras da cabeca, relaxado"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .45, .35); g, P = B.esq.fk(c.q, c.raiz); q = g[:, I['head']]; W0 = B.M.rosto['W0']; n = len(c)
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, I['head']] + qrot(q, np.broadcast_to([sg * W0 * .92, W0 * .10, -W0 * .55], (n, 3))) + arco(B, g, sd, w, .22, .06); c = mao(B, c, sd, al, w * .97, cot=(sg * 1., .15, -.05), orient=D.orienta((-sg * .9, .35, -.2), (0, .1, 1.), sd, q)); ded = Cp.mistura(ded, sd, 'aberto', w)
        return c, ded
    return f
def tesoura(a, b, lado='right', hz=3.2):
    """dois dedos abrindo e fechando: corta!"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; sg = 1 if lado == 'left' else -1; n = len(c); al = P[:, 3] + qrot(r, np.stack([sg * .10 - sg * .06 * np.sin((tt - a) * 2.2), .010 + .012 * np.sin(tt * hz * 6.28), np.full(n, .300)], 1)); c = mao(B, c, lado, al, w * .94, orient=D.orienta((-sg * .75, .05, .70), (0, -.95, .3), lado, r)); k = .5 + .5 * np.sin(tt * hz * 6.2832); d1 = Cp.mistura(ded, lado, 'dois', w); d2 = Cp.mistura(ded, lado, 'apontar', w); return c, d1 * k[:, None, None] + d2 * (1 - k)[:, None, None]
    return f
def aponta_se(a, b, lado='right'):
    """polegar/indicador no proprio peito: eu!"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .22, .25); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; sg = 1 if lado == 'left' else -1; n = len(c); bt = .018 * np.maximum(0, np.sin((tt - a) * 9)); al = P[:, 3] + qrot(r, np.stack([np.full(n, sg * .085), np.full(n, -.030), .150 + bt], 1)); return mao(B, c, lado, al, w * .95, orient=D.orienta((-sg * .85, .15, -.35), (0, -.1, -1.), lado, r)), Cp.mistura(ded, lado, 'aberto', w)
    return f
def cruza(a, b):
    """bracos cruzados na frente do peito: uma mao por cima do braco, a outra escondida embaixo"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .34, .34); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; n = len(c)
        for sd, sg, x, dy, dz, fr in (('right', -1, -.012, -.082, .130, -.75), ('left', 1, .004, -.040, .185, -.42)): al = P[:, 3] + qrot(r, np.stack([np.full(n, -sg * x), dy + .004 * np.sin(tt * 2), np.full(n, dz)], 1)); c = mao(B, c, sd, al, w * .97, cot=(sg * 1., -.50, .10), orient=D.orienta((-sg * 1., .10, fr), (0, -.35, -1.), sd, r)); ded = Cp.mistura(ded, sd, 'concha', w)
        return c, ded
    return f
def conta(tempos, fim, lado='right', y=.07):
    """vai contando nos dedos: um, dois, tres, quatro, nos tempos dados"""
    ps = ['apontar', 'dois', 'tres', 'quatro']
    def f(B, c, tt, ded):
        c, d = dedo(tempos[0] - .22, fim, lado, 'apontar', bate=tempos)(B, c, tt, ded)
        for k in range(1, len(tempos)): d = Cp.mistura(d, lado, ps[min(3, k)], suav((tt - tempos[k] + .10) / .12) * suav((fim - tt) / .24))
        return c, d
    return f
def aperta(a, b, abre=.17, fecha=.055, tf=None):
    """as duas maos espalmadas se juntam, como quem enfia uma coisa no meio de outra"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .26, .30); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; n = len(c); q = abre + (fecha - abre) * suav((tt - (tf if tf is not None else (a + b) / 2)) / .25)
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, 3] + qrot(r, np.stack([sg * q, np.full(n, -.030), np.full(n, .250)], 1)); c = mao(B, c, sd, al, w * .95, orient=D.orienta((-sg * .05, .55, .85), (-sg * 1., 0, 0), sd, r)); ded = Cp.mistura(ded, sd, 'espalmado', w)
        return c, ded
    return f
def ergue(a, b, x=.0, y=.26, z=.20, larg=.10):
    """segura uma folha no alto, na frente, com as duas maos"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .32, .32); n = len(c); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]
        for sd, sg in (('left', 1), ('right', -1)): al = P[:, 3] + qrot(r, np.stack([np.full(n, x + sg * larg), y + .006 * np.sin(tt * 3), np.full(n, z)], 1)); c = mao(B, c, sd, al, w * .97, orient=D.orienta((-sg * .35, .90, .25), (-sg * .85, .0, -.4), sd, r)); ded = Cp.mistura(ded, sd, 'pinca', w)
        return c, ded
    return f
def punhos(a, b, hz=2.1, fase=0., lados=('left', 'right')):
    """punhos fechados no alto, protestando"""
    def f(B, c, tt, ded):
        w = curva_w(tt, a, b, .28, .30); s = np.sin(2 * np.pi * hz * (tt - a) + fase); g, P = B.esq.fk(c.q, c.raiz); r = g[:, 3]; LB = np.linalg.norm(B.esq.off[I['leftLowerArm']]) + np.linalg.norm(B.esq.off[I['leftHand']]); n = len(c)
        for sd, sg in (('left', 1), ('right', -1)):
            if sd not in lados: continue
            al = P[:, I[sd + 'UpperArm']] + qrot(r, np.stack([np.full(n, sg * .50 * LB), (.72 + .20 * s) * LB, .28 * LB + .06 * LB * s], 1)); c = mao(B, c, sd, al, w * .96, orient=D.orienta((0, 1., .1), (-sg * .3, .0, 1.), sd, r)); ded = Cp.mistura(ded, sd, 'punho', w)
        return c, ded
    return f
def giro(c, B, lista):
    """vira o corpo inteiro: [(t0, t1, graus)] (os pes acompanham no trava_pes)"""
    tt = np.arange(len(c)) / FPS; a = sum((suav((tt - t0) / (t1 - t0)) * g for t0, t1, g in lista), np.zeros(len(c))); q = c.q.copy(); q[:, 0] = qmul(eixo([0, 1, 0], np.radians(a)), q[:, 0]); ce = c.raiz[:1] * [1, 0, 1]; r = A.Clip(A.continuo(q), qrot(eixo([0, 1, 0], np.radians(a)), c.raiz - ce) + ce, FPS); return r
def vira_corpo(*lista):
    """acao: gira o corpo inteiro no tempo"""
    def f(B, c, tt, ded): return giro(c, B, lista), ded
    return f
def inclina(a, b, graus=10., curva=.3):
    """dobra o tronco para a frente (curioso, mostrando algo)"""
    def f(B, c, tt, ded): w = curva_w(tt, a, b, curva, curva); e = eixo(np.broadcast_to([1., 0, 0], (len(c), 3)), np.radians(graus * .5 * w)); return D.soma(c, dict(spine=e, chest=e)), ded
    return f
def cabeca_gira(a, b, eixo_='nao', graus=14., hz=1.6):
    """faz que nao (ou que sim) com a cabeca"""
    def f(B, c, tt, ded): w = curva_w(tt, a, b, .15, .25); s = np.sin(2 * np.pi * hz * (tt - a)) * w * graus; ax = [0, 1., 0] if eixo_ == 'nao' else [1., 0, 0]; e = eixo(np.broadcast_to(ax, (len(c), 3)), np.radians(s * .7)); e2 = eixo(np.broadcast_to(ax, (len(c), 3)), np.radians(s * .3)); return D.soma(c, dict(head=e, neck=e2)), ded
    return f

def raios(c1='#fff2b0', n=16, vel=.35, z=-8.6, y=1.0, x=0., R=17., forca=1.):
    """leque de raios girando atras do personagem (fundo de impacto)"""
    mt = [m.material(-1, (*m.lin(c1), 1), semluz=1, dupla=1, cont=0, projeta=0, recebe=0)]
    def f(t, at):
        a0 = t * vel; w = math.pi / n; P_ = []; T = []
        for k in range(n): a = a0 + 2 * math.pi * k / n; b = len(P_); P_ += [[x, y, z], [x + math.cos(a - w / 2) * R, y + math.sin(a - w / 2) * R, z], [x + math.cos(a + w / 2) * R, y + math.sin(a + w / 2) * R, z]]; T.append([b, b + 1, b + 2])
        P_ = np.array(P_, np.float32); return [dict(p=P_, n=np.tile(np.float32([0, 0, 1]), (len(P_), 1)), uv=np.zeros((len(P_), 2), np.float32), ao=np.ones(len(P_), np.float32), tri=np.array(T, np.int32), tm=np.zeros(len(T), np.int32), mats=mt)]
    return f
IMPACTO = dict(amarelo=('#ffc93a', '#ff9a2e', '#ffe48a'), vermelho=('#e8443c', '#a81f3f', '#ff7a5a'), azul=('#2f6fe0', '#1b2f8f', '#4f9cff'), roxo=('#8a4fe0', '#4a1f9a', '#b07cff'), verde=('#35c07a', '#12805a', '#7fe6a8'))
LUZ_IMP = dict(luz=dict(dire=(-.45, .80, .90), cor=(1.10, 1.05, .98), ceu=(1.04, 1.02, 1.10), chao=(.92, .84, .80)))
def move_lote(l, R_, p): return dict(l, p=(l['p'] @ np.asarray(R_, float).T + np.asarray(p, float)).astype(np.float32), n=(l['n'] @ np.asarray(R_, float).T).astype(np.float32))
def giro_y(a): return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def giro_z(a): return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def giro_x(a): return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
_glob = {}
def terra(raio=.5):
    if 'terra' not in _glob: g = K.esfera((0, 0, 0), 1., 40); _glob['terra'] = lote(g, m.material(m.textura(S.terra_tex(1024)), (1, 1, 1, 1), sombra=(.34, .36, .58), rim=.9, cont=.002, contcor=(.05, .08, .22), rampa=(-.05, .25)))
    l = _glob['terra']; return dict(l, p=l['p'] * np.float32(raio))
def sol(raio=1.):
    if 'sol' not in _glob:
        n = 512; r = np.random.RandomState(4); im = np.zeros((n, n * 2, 3), np.float32); im[:] = (255, 196, 48); q = S.ruido(1024, 5, 7, 5)[::2, :][:n]; q = np.hstack([q, q])[:n, :n * 2] if q.shape[1] < n * 2 else q[:, :n * 2]; im += np.clip(q, -1, 1.5)[..., None] * np.array([6, 40, 30.]); g = K.esfera((0, 0, 0), 1., 40); mt = m.material(m.textura(np.clip(im, 0, 255).astype(np.uint8)), (1, 1, 1, 1), semluz=1, emi=.35, cont=0, projeta=0, recebe=0); _glob['sol'] = lote(g, mt); w = np.zeros((256, 256, 4), np.uint8); yy, xx = np.mgrid[0:256, 0:256]; d = np.hypot(xx - 127.5, yy - 127.5) / 127.5; w[..., :3] = (255, 190, 70); w[..., 3] = (np.clip(1 - d, 0, 1) ** 1.8 * 235).astype(np.uint8); P_ = np.array([[[-1, 1, 0], [1, 1, 0]], [[-1, -1, 0], [1, -1, 0]]], float); _glob['halo'] = lote(K.grade(P_, uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), m.material(m.textura(w), (1, 1, 1, 1), semluz=1, camada=1, projeta=0, dupla=1, cont=0, recebe=0))
    l = _glob['sol']; return dict(l, p=l['p'] * np.float32(raio)), dict(_glob['halo'], p=_glob['halo']['p'] * np.float32(raio * 2.3))
def orbita(ce, rx, rz, incl=.0, co='#8fb8ff', larg=.012, n=120, tracejado=True):
    """risco da orbita"""
    a = np.linspace(0, 2 * np.pi, n + 1); P_ = np.stack([ce[0] + np.cos(a) * rx, ce[1] + np.sin(a) * rx * incl, ce[2] + np.sin(a) * rz], 1); mt = m.material(-1, (*m.lin(co), 1), semluz=1, dupla=1, cont=0, projeta=0); V, T = [], []
    for k in range(n):
        if tracejado and k % 2: continue
        d = P_[k + 1] - P_[k]; u = np.array([0, larg, 0]); b = len(V); V += [P_[k] - u, P_[k + 1] - u, P_[k + 1] + u, P_[k] + u]; T += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
    V = np.array(V, np.float32); return dict(p=V, n=np.tile(np.float32([0, 0, 1]), (len(V), 1)), uv=np.zeros((len(V), 2), np.float32), ao=np.ones(len(V), np.float32), tri=np.array(T, np.int32), tm=np.zeros(len(T), np.int32), mats=[mt])
def _filhos(B, h):
    pai = B.M.pai if hasattr(B.M, 'pai') else B.M.pais; r = {h}; mudou = True
    while mudou:
        mudou = False
        for i, p in enumerate(pai):
            if p in r and i not in r: r.add(i); mudou = True
    return r
def deitado(at, pos, y=.0):
    """deita o ator de barriga para cima com a cabeca para a esquerda (cama). pos = onde fica o quadril"""
    R_ = np.array([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]]); K_ = at.K.reshape(at.K.shape[0], at.K.shape[1], 3, 4).astype(float); h = at.B.M.humano['hips']; c0 = np.array([M_[:, :3] @ at.B.J[h] + M_[:, 3] for M_ in K_[:, h]]); A_ = np.einsum('ij,fnjk->fnik', R_, K_[..., :3]); T_ = np.einsum('ij,fnj->fni', R_, K_[..., 3] - c0[:, None]) + np.asarray(pos, float); cab = _filhos(at.B, h=at.B.M.humano['neck']); fora = [i for i in range(A_.shape[1]) if i not in cab]; ch_ = pos[1] - .085; A_[:, fora, 1, :] *= .55; T_[:, fora, 1] = ch_ + (T_[:, fora, 1] - ch_) * .55; at.K = np.concatenate([A_, T_[..., None]], -1).reshape(at.K.shape).astype(np.float32); return at

def sobe(at, y):
    """poe o ator em cima de alguma coisa (degrau, caixote)"""
    at.K[:, :, 7] += np.float32(y); return at
def caixa(c, tam, cor='#efe6d2', borda='#d9b45a'):
    """bloco de pedra com filete: (centro x, z) e (largura, altura, profundidade)"""
    from cenario import Cenario
    s = Cenario(); s.caixa(s.cor(cor), (c[0], tam[1] / 2, c[1]), tam); s.caixa(s.cor(borda), (c[0], tam[1] - .05, c[1]), (tam[0] + .05, .06, tam[2] + .05)); s.caixa(s.cor(borda), (c[0], .03, c[1]), (tam[0] + .05, .06, tam[2] + .05)); l = s.pronto(ao=.4).lote; return lambda t, at: [l]

def _marmore(img, tom=(238, 232, 220), forte=1.0):
    a = np.asarray(img)[..., :3].astype(np.float32); l = (a @ np.float32([.30, .59, .11])) / 255; k = np.percentile(l, 85); l = np.clip(l / max(k, .12), 0, 1.08) ** forte; o = np.clip(l[..., None] * np.float32(tom), 0, 255).astype(np.uint8); return np.dstack([o, np.asarray(img)[..., 3] if np.asarray(img).shape[2] == 4 else np.full(o.shape[:2], 255, np.uint8)])
_est = set()
def estatua(quem, tom=(206, 210, 226), copia=9, **k):
    """o mesmo personagem esculpido em marmore"""
    m.GUARDA = True; B = gente(quem, copia, **k); m.GUARDA = False; ch = (quem, copia, json.dumps(k, sort_keys=True))
    if ch not in _est:
        feito = {}
        for x in B.mats:
            if x.tex >= 0 and x.tex in m.IMG:
                if x.tex not in feito: feito[x.tex] = m.textura(_marmore(m.IMG[x.tex], tom))
                x.tex = feito[x.tex]; x.cor[0], x.cor[1], x.cor[2] = 1, 1, 1
            elif x.tex < 0: c = m.lin(tom); x.cor[0], x.cor[1], x.cor[2] = [float(v) for v in c]
            x.sombra[:] = (.62, .60, .74); x.rim = .3; x.spec = .15; x.contcor[:] = (.36, .33, .40)
        _est.add(ch); m.IMG.clear()
    return B
def grito(t0, t1, seed=1, base=None):
    """boca de quem esta gritando no meio da multidao (sem fala propria)"""
    r = np.random.RandomState(seed); o = []; t = t0; b = base or dict(BRW_Angry=.9)
    while t < t1: k = r.randint(4); o.append((t, dict(b, **[dict(MTH_A=.95), dict(MTH_O=.8), dict(MTH_E=.7), dict(MTH_Sorriso=.1)][k]))); t += r.uniform(.12, .26)
    return o

def coroa(pos, r=.115, cor='#efbb3a', incl=14.):
    """coroa de louros solta (em cima do trono vazio)"""
    ps = []; mt = m.material(-1, (*m.lin(cor), 1), sombra=(.55, .38, .25), rim=.6, spec=1.3, specpow=34, dupla=1, cont=.0012, contcor=(.35, .22, .10)); a = np.linspace(.35, 2 * np.pi - .35, 40); g = K.tubo(np.stack([np.sin(a) * r, 0 * a, -np.cos(a) * r], 1), .0065, 7, 60); ps.append(g[:4])
    for k, x in enumerate(np.linspace(.42, 2 * np.pi - .42, 26)):
        for s_ in (-1, 1):
            d = np.array([math.cos(x), 0, math.sin(x)]) * (1 if x < np.pi else -1); o = np.array([math.sin(x), 0, -math.cos(x)]); c = o * r; L = .052; t = d * .8 + o * .55 * s_ + np.array([0, .34, 0]); t /= np.linalg.norm(t); g = K.mecha([c, c + t * L * .5, c + t * L], .024, .006, 6, perfil=lambda u: np.sin(np.pi * np.clip(u * .92 + .08, 0, 1)) ** .8, normal=(0, 1, 0)); ps.append(g[:4])
    n = 0; Q = [[], [], [], []]
    for g in ps: Q[0].append(np.asarray(g[0], float)); Q[1].append(np.asarray(g[1], float)); Q[2].append(np.asarray(g[2], float)); Q[3].append(np.asarray(g[3]) + n); n += len(g[0])
    l = lote([np.concatenate(x) for x in Q], mt); return move_lote(l, giro_x(math.radians(incl)), pos)

def cobertor(x0=-1.42, x1=.18, zc=-1.35, larg=1.10, y=.475, cor='#2f5a8c', barra='#e9c46a', seed=2):
    """colcha por cima de quem dorme, subindo e descendo com a respiracao"""
    t = Pt.Tela2D(512, 512, cor=cor); t.c.identity_matrix(); t.c.scale(512, 512); [t.ret(0, b, 1, .030, barra) for b in (.03, .94)]; [t.ret(b, 0, .035, 1, barra) for b in (.02, .945)]
    for a in np.arange(.14, .95, .18):
        for b in np.arange(.14, .95, .18): t.c.save(); t.c.translate(a, b); t.c.rotate(.785); t.ret(-.028, -.028, .056, .056, barra if int(round((a + b) / .18)) % 2 else '#fbf3df'); t.c.restore()
    mt = m.material(m.textura(Pt.tecido(t.img(), None, .06, 3)), (1, 1, 1, 1), sombra=(.62, .56, .72), rim=.3, dupla=1, cont=.0014, contcor=(.12, .12, .24)); U, V = np.meshgrid(np.linspace(0, 1, 34), np.linspace(-1, 1, 25)); X = x0 + (x1 - x0) * U; r = np.random.RandomState(seed); ru = gf(gf(r.randn(25, 34), 2.0, axis=0), 2.6, axis=1); ru /= np.abs(ru).max(); corpo = .225 * np.exp(-(V / .46) ** 2) * (1 - .34 * U) * suav(np.clip((1.02 - U) / .10, 0, 1)); pes = .11 * np.exp(-((U - .86) / .06) ** 2) * (np.exp(-((V - .17) / .13) ** 2) + np.exp(-((V + .17) / .13) ** 2)); cai = np.clip((np.abs(V) - .86) / .14, 0, 1) ** 1.6 * .20
    def f(t, at): Y = y + corpo * (1 + .075 * math.sin(t * 1.9) * (1 - U)) + pes + .010 * ru - cai; Z = zc + V * larg / 2; return [lote(K.grade(np.stack([X, Y, Z], -1), uv=np.stack([U, V / 2 + .5], -1)), mt)]
    return f
_cha = {}
def chama(pos, apaga=99., esc=1.):
    """fogo da vela com tremida, luz em volta e fumacinha quando apaga"""
    if 'f' not in _cha:
        _cha['f'] = lote(K.torno([(.001, .125), (.012, .085), (.026, .045), (.022, .018), (.004, 0)], 14), m.material(-1, (*m.lin('#ffd24a'), 1), semluz=1, emi=1.0, cont=0, projeta=0, recebe=0)); w = np.zeros((128, 128, 4), np.uint8); yy, xx = np.mgrid[0:128, 0:128]; d = np.hypot(xx - 63.5, yy - 63.5) / 63.5; w[..., :3] = (255, 180, 80); w[..., 3] = (np.clip(1 - d, 0, 1) ** 2 * 170).astype(np.uint8); P_ = np.array([[[-1, 1, 0], [1, 1, 0]], [[-1, -1, 0], [1, -1, 0]]], float); _cha['h'] = lote(K.grade(P_, uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)), m.material(m.textura(w), (1, 1, 1, 1), semluz=1, camada=1, projeta=0, dupla=1, cont=0, recebe=0)); _cha['s'] = m.material(-1, (*m.lin('#e6e2ee'), 1), semluz=1, dupla=1, cont=0, projeta=0)
    def f(t, at):
        if t > apaga + 1.6: return []
        k = 1 + .10 * math.sin(t * 23) + .07 * math.sin(t * 37 + 1); v = max(0., 1 - max(0, t - apaga) / .12); L_ = []
        if v > 0: L_ += [move_lote(_cha['f'], np.diag([esc * v, esc * v * k, esc * v]), pos), move_lote(_cha['h'], np.eye(3) * (.42 + .02 * k) * esc * v, (pos[0], pos[1] + .05, pos[2] + .02))]
        if t > apaga: u = t - apaga; s_ = np.linspace(0, 1, 10); P_ = np.stack([pos[0] + .03 * np.sin(s_ * 6 + u * 5) * s_, pos[1] + .02 + s_ * min(.42, u * .5), np.full(10, pos[2])], 1); g = K.tubo(P_, lambda q: .010 * (1 - u / 1.7) * (1 - .5 * q), 6, 18); L_.append(lote(g, _cha['s']))
        return L_
    return f
def flutua(at, amp=.05, hz=.42, dy=.25, dx=0., fase=0.):
    """solto no espaco: sobe e desce devagar"""
    t = np.arange(at.K.shape[0]) / FPS; at.K[:, :, 7] += (dy + amp * np.sin(2 * np.pi * hz * t + fase))[:, None].astype(np.float32); at.K[:, :, 3] += (dx + amp * .5 * np.sin(2 * np.pi * hz * .6 * t + fase + 1))[:, None].astype(np.float32); return at

def placas(lista, hz=2.1):
    """cartazes de protesto no alto, balancando: [(texto, (x, y, z), inclinacao)]"""
    from camadas import _tela, texto as tx_; import cairocffi as C; L_ = []; pau = m.material(-1, (*m.lin('#9a6a3c'), 1), sombra=(.6, .5, .5), rim=.3, cont=.0012, contcor=(.25, .16, .12))
    for t, pos, g in lista:
        n = t.split(chr(10)); sf, c = _tela(640, 480); c.set_source_rgb(.99, .97, .91); c.paint(); c.set_source_rgb(.80, .18, .22); c.set_line_width(20); c.rectangle(14, 14, 612, 452); c.stroke(); tam = min(118, 372 / len(n))
        for i, l in enumerate(n):
            c.select_font_face('Montserrat', C.FONT_SLANT_NORMAL, C.FONT_WEIGHT_BOLD); c.set_font_size(tam); w = c.text_extents(l)[2]; tx_(c, l, 320, 240 + (i - (len(n) - 1) / 2) * tam * 1.12, tam * min(1, 560 / w), '#1b2350')
        sf.flush(); im = np.frombuffer(sf.get_data(), np.uint8).reshape(480, sf.get_stride() // 4, 4)[:, :640][..., [2, 1, 0, 3]].copy(); mt = m.material(m.textura(im), (1, 1, 1, 1), dupla=1, sombra=(.70, .66, .74), rim=.2, cont=.0016, contcor=(.2, .16, .2)); P_ = np.array([[[-.40, .30, 0], [.40, .30, 0]], [[-.40, -.30, 0], [.40, -.30, 0]]], float); g_ = K.grade(P_, uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)); L_.append((lote(g_, mt), lote(K.tubo([(0, -1.0, -.02), (0, .1, -.02)], .018, 8, 3), pau), np.asarray(pos, float), math.radians(g)))
    def f(t, at):
        o = []
        for i, (a, b, p, g) in enumerate(L_): R_ = giro_z(-g + .06 * math.sin(2 * math.pi * hz * .5 * t + i)); q = p + [0, 1.62 + .07 * math.sin(2 * math.pi * hz * t + i * 1.3), 0]; o += [move_lote(b, R_, q), move_lote(a, R_, q)]
        return o
    return f
def pintura_no_cavalete(pos, graus=-14, arq=os.environ.get('M3D_TRABALHO', '/home/claude/work') + '/ano3d/quadro.png', larg=1.12):
    """o quadro satirico (a cena do protesto pintada) num cavalete com moldura dourada"""
    from cenario import Cenario, tx_madeira
    im = cv2.imread(arq)[..., ::-1]; h, w = im.shape[:2]; alt = larg * h / w; mt = m.material(m.textura(im), (1, 1, 1, 1), sombra=(.80, .76, .80), rim=.1, cont=0, dupla=1); g = K.grade(np.array([[[-larg / 2, alt / 2, 0], [larg / 2, alt / 2, 0]], [[-larg / 2, -alt / 2, 0], [larg / 2, -alt / 2, 0]]], float), uv=np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float)); s = Cenario(); ou = s.cor('#e2b04a', sombra=(.55, .38, .28), spec=1.0, specpow=30); md = s.mat(tx_madeira('#8a5b36', 256, 3, 2)); b = .075
    for x, y, a, c_ in ((0, alt / 2 + b / 2, larg + 2 * b, b), (0, -alt / 2 - b / 2, larg + 2 * b, b), (-larg / 2 - b / 2, 0, b, alt), (larg / 2 + b / 2, 0, b, alt)): s.caixa(ou, (x, y + 1.22, 0), (a, c_, .07))
    s.caixa(md, (0, 1.22 - alt / 2 - b - .03, .03), (larg * .9, .05, .14)); [s.poe(K.tubo([(q * .46, 0, .02), (q * .10, 1.95, -.17)], .026, 8, 4), md) for q in (-1, 1)]; s.poe(K.tubo([(0, 0, -.60), (0, 1.80, -.17)], .024, 8, 4), md); l = s.pronto(ao=.4).lote; R_ = giro_y(math.radians(graus)); p = np.array([pos[0], 0, pos[1]]); A1 = move_lote(l, R_, p); A2 = move_lote(lote(g, mt), R_, p + R_ @ np.array([0, 1.22, .012])); return lambda t, at: [A1, A2]
def espreguicadeira(pos, graus=0.):
    """cadeira de praia listrada com guarda-sol"""
    from cenario import Cenario, tx_madeira
    s = Cenario(); md = s.mat(tx_madeira('#a8713f', 256, 3, 2)); t = Pt.Tela2D(256, cor='#fbf6e8'); [t.ret(i / 6, 0, 1 / 12, 1, '#2f7fd0') for i in range(6)]; pn = s.mat(t.img(), dupla=1); u = np.linspace(0, 1, 9); c = np.array([[0, .30, .34], [0, .245, .12], [0, .26, -.10], [0, .48, -.24], [0, .92, -.40]]); from scipy.interpolate import PchipInterpolator as PI; cv = PI(np.linspace(0, 1, 5), c)(np.linspace(0, 1, 16)); g = K.grade(np.array([[[x * .27, p[1], p[2]] for x in np.linspace(-1, 1, 5)] for p in cv]), uv=np.array([[[a, b] for a in np.linspace(0, 1, 5)] for b in np.linspace(0, 1, 16)])); s.poe(g, pn)
    for q in (-1, 1): s.poe(K.tubo([(q * .29, 0, -.30), (q * .29, .30, .36)], .020, 8, 3), md); s.poe(K.tubo([(q * .29, 0, .30), (q * .29, .94, -.41)], .020, 8, 4), md); s.caixa(md, (q * .33, .44, -.02), (.06, .03, .46))
    s.poe(K.tubo([(-.29, .30, .36), (.29, .30, .36)], .020, 8, 3), md); s.poe(K.tubo([(-.29, .94, -.41), (.29, .94, -.41)], .020, 8, 3), md); gs = Pt.Tela2D(512, cor='#fbf6e8'); [gs.poli([(.5, .5), (.5 + .8 * math.cos(a), .5 + .8 * math.sin(a)), (.5 + .8 * math.cos(a + .3927), .5 + .8 * math.sin(a + .3927))], '#e2453c') for a in np.arange(0, 6.28, .7854)]; X, Z = -.95, -.55; r = np.linspace(0, 1, 9); a = np.linspace(0, 2 * np.pi, 33); P_ = np.array([[[X + b * 1.05 * math.cos(q), 2.10 - .42 * b ** 1.8 - .02 * abs(math.sin(4 * q)) * b, Z + b * 1.05 * math.sin(q)] for q in a] for b in r]); g = K.grade(P_, uv=np.array([[[.5 + b * .5 * math.cos(q), .5 + b * .5 * math.sin(q)] for q in a] for b in r])); s.poe(g, s.mat(gs.img(), dupla=1)); s.poe(K.tubo([(X, 0, Z), (X, 2.2, Z)], .024, 8, 4), s.cor('#f4f1ea'))
    l = s.pronto(ao=.45).lote; l = move_lote(l, giro_y(math.radians(graus)), (pos[0], 0, pos[1])); return lambda t, at: [l]
