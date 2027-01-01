"""Legenda palavra por palavra (tempo medido no som), nome de quem fala e cartao de capitulo, no mesmo desenho dos videos do canal."""
import sys, os, re, json, math, difflib, functools
import numpy as np, cv2
sys.path.insert(0, '/home/claude/factory')
import render_ano as RA, cenas_ano as CA, anime as AN, abertura_infinito as AB
from palco import _norm
NOMES = dict(povo=('CIDADÃO ROMANO', '#d9702f'), pontifice=('PONTÍFICE', '#7b4fc0'), sosigenes=('SOSÍGENES', '#1f8f8a'), cesar=('JÚLIO CÉSAR', '#b3192f'), cicero=('CÍCERO', '#7a6a55'), papa=('PAPA GREGÓRIO XIII', '#b8322f'), dorminhoca=('MORADORA DE 1582', '#8a5fc0'), ingles=('INGLÊS DE 1752', '#a8343c'), sueca=('SUECA DE 1712', '#2f5aa8'))
rgb = lambda s: s[..., [2, 1, 0, 3]]
LIGA = set('a o as os um uma uns umas de do da dos das e em no na nos nas ao aos pelo pela por pra pro para com sem que se nem mais so seu sua cada ia vai foi tem ter era ele ela eles dia mes ano mil quando esse essa esses nesse nosso nossos'.split())
def quebra(ws, maxi=46, maxp=12):
    """divide as palavras de uma fala em pedacos bons de ler: respeita a pontuacao e nao larga 'de', 'um', 'os' no fim da linha"""
    n = len(ws); T = [w['w'] for w in ws]; best = [0.] + [1e9] * n; ant = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - maxp), j):
            tx = ' '.join(T[i:j]); L = len(tx)
            if L > maxi and j - i > 1: continue
            c = 6. + ((L - 32) / 14.) ** 2; f = T[j - 1]; meio = [k for k in range(i, j - 1) if re.search(r'[.!?…]["”]?$', T[k])]; c += 7. * len(meio)
            if j < n:
                if re.search(r'[.!?…]["”]?$', f): c -= 5.
                elif re.search(r'[,;:]$', f): c -= 3.5
                else: c += 3.
                if _norm(f) in LIGA: c += 9.
                if re.match(r'^[0-9]', f) and re.match(r'^[a-z]', T[j]): c += 6.
            if j < n and re.match(r'^[0-9]', T[j]) and re.match(r'(?i)^(s[ée]culos?|dias?|anos?|n[úu]mero|em|uns|umas|s[óo])$', f): c += 9.   # 'seculo 20' anda junto
            if j - i == 1 and L < 14: c += 6.
            if best[i] + c < best[j]: best[j] = best[i] + c; ant[j] = i
    o = []; j = n
    while j: o.append((ant[j], j)); j = ant[j]
    return o[::-1]
FORCA = {}   # bloco -> palavras antes das quais a legenda quebra sempre: a linha da virada so aparece quando a voz chega nela (vazio = nada muda)
def monta_legendas(blocos):
    o = []
    for b in blocos:
        ws = b['palavras']; ct = [0]
        for alvo in FORCA.get(b['i'], ()):
            k = next((i for i, x in enumerate(ws) if i > ct[-1] and _norm(x['w']) == _norm(alvo)), None)
            if k: ct.append(k)
        ct.append(len(ws))
        for a0, a1 in zip(ct, ct[1:]):
            for i, j in quebra(ws[a0:a1]): q = ws[a0 + i:a0 + j]; o.append(dict(voz=b['voz'], palavras=[x['w'] for x in q], tempos=[x['ini'] for x in q], ini=q[0]['ini'] - .05, fim=q[-1]['fim'] + .35, bloco=b['i']))
    for a, b in zip(o, o[1:]): a['fim'] = min(a['fim'], b['ini'] - .02) if b['ini'] - a['fim'] < .25 or a['fim'] > b['ini'] else a['fim']
    return o
class Texto:
    def __init__(s, F, roteiro, corta=(37.72, 42.22)):
        s.F = F; s.corta = corta; ce = json.load(open(roteiro))['cenas']; bl = []
        for b, x in enumerate(F.bl):
            tx = re.sub(r'\[[^\]]*\]', ' ', ce[b]['fala']); D_ = tx.split(); fa = F.palavras(b); A = [_norm(w) for w in D_]; sp = []; mapa = []  # palavras escritas x faladas
            for i, w in enumerate(D_):
                for q in re.split(r"[\-'’]+", w):
                    if _norm(q): sp.append(_norm(q)); mapa.append(i)
            fs = [_norm(w) for w, *_ in fa]; t = [None] * len(D_); e = [None] * len(D_); sm = difflib.SequenceMatcher(None, sp, fs, autojunk=False)
            for op, a0, a1, b0, b1 in sm.get_opcodes():
                n = a1 - a0
                for k in range(n):
                    if op == 'equal': q0, q1 = b0 + k, b0 + k
                    elif b1 > b0: q0 = b0 + (b1 - b0) * k // n; q1 = max(q0, b0 + (b1 - b0) * (k + 1) // n - 1)
                    else: continue
                    i = mapa[a0 + k]; t[i] = fa[q0][1] if t[i] is None else min(t[i], fa[q0][1]); e[i] = fa[q1][2] if e[i] is None else max(e[i], fa[q1][2])
            for i in range(len(D_)):
                if t[i] is None: t[i] = e[i - 1] if i else x['t0']; e[i] = t[i] + .1
            pal = []
            for i, w in enumerate(D_):  # travessoes e reticencias soltas colam na palavra anterior
                if not _norm(w) and pal: pal[-1]['w'] += ' ' + w; continue
                pal.append(dict(w=w, ini=t[i], fim=e[i]))
            bl.append(dict(i=b, voz=x['voz'], palavras=pal, t0=x['t0'], t1=x['t1']))
        s.leg = monta_legendas(bl); s.ini = [l['ini'] for l in s.leg]; s.cap = []
        for n, (sec, ti) in enumerate(CA.CAPITULOS.items(), 1): b = next(x for x in F.bl if x.get('secao') == sec); s.cap.append(dict(n=n, titulo=ti, t=max(F.bl[b['i'] - 1]['t1'] + .35, corta[1] + .1 if n == 1 else 0)))
    @functools.lru_cache(400)
    def _leg(s, li, wi): return rgb(RA.sprite_legenda(tuple(s.leg[li]['palavras']), wi, 52))
    @functools.lru_cache(40)
    def _tag(s, voz): n, c = NOMES[voz]; return rgb(RA.sprite_pilula(n, RA.fonte(RA.F_LEG, 30, 800), RA.hex_rgba(c, 245), (255, 255, 255, 255), pad=(20, 8)))
    @functools.lru_cache(20)
    def _cap(s, n):
        c = s.cap[n - 1]; t = c['titulo'].upper(); f = RA.sprite_faixa(RA.CORES_CAP[(n - 1) % len(RA.CORES_CAP)]); a = RA.sprite_texto([f'CAPÍTULO {n}'], RA.fonte(RA.F_LEG, 40, 900), cor=(255, 255, 255, 255), borda=3, cor_borda=(20, 10, 30, 255), sombra=4, espac=8); b = RA.sprite_texto([t], RA.fonte(RA.F_LEG, RA.tam_cabe(t, 92, 1640), 900), cor=(255, 255, 255, 255), borda=6, cor_borda=(20, 10, 30, 255), sombra=10); return rgb(f), rgb(a), rgb(b)
    def __call__(s, im, t):
        """im = quadro RGB 1920x1080; t = tempo do video"""
        W = 1920; im = np.ascontiguousarray(im); im = im if im.flags.writeable else im.copy(); col = RA.base.colar
        for c in s.cap:
            d = t - c['t']
            if 0 <= d < RA.CARD: ent = AN.ease_back(min(1., d / .32), 1.4); sai = AN.suave((d - (RA.CARD - .35)) / .35) if d > RA.CARD - .35 else 0.; a = min(1., d / .15) * (1 - sai); im[:] = cv2.convertScaleAbs(im, alpha=1 - .35 * a); f, s1, s2 = s._cap(c['n']); dx = (1 - ent) * -W * .9 + sai * W * .9; col(im, f, W / 2 + dx * 1.1, 540, a); col(im, s1, W / 2 + dx * .8, 455, a); col(im, s2, W / 2 + dx * .6, 560, a)
        if s.corta[0] - .2 <= t < s.corta[1]: return im
        k = np.searchsorted(s.ini, t, 'right') - 1
        if k >= 0 and t < s.leg[k]['fim']:
            l = s.leg[k]; wi = max(0, int(np.searchsorted(l['tempos'], t, 'right')) - 1); sp = s._leg(k, wi); yc = 1040 - sp.shape[0] / 2 + 8; col(im, sp, W / 2, yc)
            if l['voz'] != 'narrador': col(im, s._tag(l['voz']), W / 2, yc - sp.shape[0] / 2 + 2)
        return im
