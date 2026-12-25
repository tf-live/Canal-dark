"""Conferência do movimento: números que mostram se o boneco se mexe como gente. Roda antes de filmar."""
import numpy as np
import esqueleto as E, movimento as Mv, toque as Tq
from anim import I, qrot, qinv, qmul
FPS = 60
def _tipo(v, a, b): return 'ok' if v <= a else 'ajuste' if v <= b else 'trava'
def _vel(q):
    """velocidade angular de cada junta (graus/s)"""
    d = np.abs((q[1:] * q[:-1]).sum(-1)); return np.degrees(2 * np.arccos(np.clip(d, -1, 1))) * FPS
def movimento(B, c, parado=None):
    """devolve [(item, medida, valor, limite, situação, onde)]. parado = (início, fim) em segundos em que o corpo deve estar em equilíbrio"""
    e = B.esq; k = B.escala; G, P = e.fk(c.q, c.raiz, getattr(c, 'estica', None)); F = len(c); T = np.arange(F) / FPS; o = []; add = lambda n, u, v, a, b, i=0: o.append((n, u, round(float(v), 2), a, _tipo(v, a, b), round(float(i) / FPS, 2)))
    f = E.fora_da_faixa(e, c.q); x = max([max(l[0] - v, v - l[1]) for _, v, l, _, _ in f], default=0); i = max(f, key=lambda r: max(r[2][0] - r[1], r[1] - r[2][1]), default=None); add('articulação além do limite humano' + (f' ({i[0]})' if i else ''), 'graus', x, 3, 10, i[4] * FPS if i else 0)
    esc, fur, voa = 0, 0, 0; ie = iu = 0; ap = np.zeros((F, 2), bool)
    for s, sd in enumerate(('left', 'right')):
        j = I[sd + 'Foot']; pt = np.stack([P[:, j] + qrot(G[:, j], np.broadcast_to(z, (F, 3))) for z in e.sola], 1); y = pt[..., 1]; w = y.argmin(1); lo = y.min(1); ap[:, s] = lo < .010
        for q in (0, 1):
            on = np.convolve(y[:, q] < .003, np.ones(7), "same") > 6.5; v = np.linalg.norm(np.diff(pt[:, q][:, [0, 2]], axis=0), axis=1) * FPS * k * 100; m = on[1:] & on[:-1]
            if m.any() and (v * m).max() > esc: esc = (v * m).max(); ie = (v * m).argmax()
        if -lo.min() > fur: fur = -lo.min(); iu = lo.argmin()
    add('pé escorrega no chão', 'cm/s', esc, 6, 14, ie); add('pé entra no chão', 'mm', fur * k * 1000, 4, 9, iu)
    # equilíbrio: o centro de massa cai dentro da base quando o boneco está parado em pé
    if parado is None: r = np.linalg.norm(np.gradient(Mv.gf(c.raiz[:, [0, 2]], 6, axis=0), axis=0), axis=1) * FPS; bom = (r < .06) & ap.all(1)
    else: bom = (T >= parado[0]) & (T <= parado[1])
    if bom.any():
        cm = E.centro_massa(e, P)[:, [0, 2]]; a, b = (P[:, I[s + 'Foot']] + qrot(G[:, I[s + 'Foot']], np.array([0, 0, .022])) for s in ('left', 'right')); a, b = a[:, [0, 2]], b[:, [0, 2]]; ab = b - a; t = np.clip(((cm - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1); d = np.linalg.norm(cm - a - t[:, None] * ab, axis=1) * bom; add('centro de massa fora da base (parado)', 'cm', max(d.max() - .062, 0) * k * 100, 1, 3, d.argmax())
    # tranco: aceleração angular fora do normal em um quadro só (na perna a batida do calcanhar é brusca de verdade: conta por 2,2)
    v = _vel(c.q); a = np.abs(np.diff(v, axis=0)); j = a.max(0).argmax(); pr = np.array(['Leg' in n or 'Foot' in n or 'Toes' in n for n in I]); z = a / np.where(pr, 2.2, 1.); j = z.max(0).argmax(); add(f'tranco ({list(I)[j]})', 'graus/s por quadro', z.max(), 110, 220, z[:, j].argmax()); j = v.max(0).argmax(); add(f'velocidade da junta ({list(I)[j]})', 'graus/s', v.max(), 900, 1500, v[:, j].argmax())
    # mão dentro do corpo ou do rosto
    pior, ip = 0, 0; rx, rz = B.tronco; q0 = G[:, I['chest']]
    for sd, sg in E.LADOS:
        h = P[:, I[sd + 'Hand']] + qrot(G[:, I[sd + 'Hand']], np.broadcast_to([sg * .035, 0, 0], (F, 3))); l = qrot(qinv(q0), h - P[:, 0]); alt = (l[:, 1] > -.03) & (l[:, 1] < P[0, I['neck'], 1] - P[0, 0, 1]); d = (1 - np.hypot(l[:, 0] / rx, l[:, 2] / rz)) * min(rx, rz) * alt
        if d.max() > pior: pior, ip = d.max(), d.argmax()
    add('mão dentro do corpo', 'cm', pior * k * 100, 1.2, 3, ip)
    # nada pode ficar congelado: menor movimento em meio segundo
    p = P[:, [I['head'], I['upperChest'], I['leftHand'], I['rightHand']]]; n = FPS // 2
    if F > n + 2: d = np.array([np.ptp(p[i:i + n], axis=0).max() for i in range(0, F - n, 6)]); o.append(('menor movimento em 0,5 s', 'mm', round(float(d.min() * k * 1000), 2), '>= 0,8', 'ok' if d.min() * k * 1000 >= .8 else 'ajuste', round(float(d.argmin() * 6 / FPS), 2)))
    return o
def fios(a):
    """cabelo, cordão e brinco soltos: quanto a ponta se mexe a mais do que o lugar onde está presa. Acima de 3 vezes é chicote"""
    B = a.B; e = B.esq; nt = len(e.todos); o = []; K = np.asarray(a.K).reshape(a.n, -1, 3, 4); lug = lambda no: np.einsum('fab,b->fa', K[:, no, :, :3], B.J[no]) + K[:, no, :, 3]
    for ids, cam, nome, _ in B.cadeias:
        pai = e.extra_p[ids[0] - nt]; q = K[:, pai, :, :3]; solta = lambda p: np.einsum('fba,fb->fa', q, p - K[:, pai, :, 3]); v = lambda p: np.sqrt(np.mean(np.sum((np.diff(p, axis=0) * FPS * 100 * B.escala) ** 2, 1))); o.append((v(solta(lug(ids[-1]))) / (v(lug(ids[0])) + 4.), nome))
    return max(o, default=(0., ''))
def roupa(a, passo=6):
    """a roupa que aparece no vídeo, medida na malha vestida de `passo` em `passo` quadros: mão que afunda no pano ou na cabeça, boca da manga dentro do casaco, gola engolida pelo braço ou solta dele, fio ou brinco atravessando o braço"""
    B, c = a.B, a.c; e = getattr(c, 'encaixe', None); r = dict(mao=(0., 0), cab=(0., 0), boca=(0., 0), engole=(0., 0), solta=(0., 0), fio=(0., 0)); poe = lambda k, v, f: r.__setitem__(k, (v, f)) if v > r[k][0] else None
    for f in range(0, a.n, passo):
        p, n = Tq.veste(B, a.K[f]); m = Tq.maos(B, p, n); en, so = Tq.por_cima(B, p, n); poe('engole', en, f); poe('solta', so, f); poe('fio', Tq.fios(B, p, n), f)
        cb, bm = Tq.mao_cabeca(B, p, n), Tq.boca_manga(B, p, n)
        for sd in m:
            poe('cab', cb[sd][0], f)
            if e is None or e[sd][f] < .35: poe('mao', m[sd][0], f); poe('boca', bm[sd][0], f)
    k = B.escala * 100; L = (('mão afundada na roupa', 'mao', 'cm', .8, 2.), ('mão dentro do rosto, da orelha ou do cabelo', 'cab', 'cm', .4, 1.), ('boca da manga dentro do casaco', 'boca', 'cm', .6, 1.2), ('gola engolida pelo braço', 'engole', 'cm', 1.5, 4.5), ('gola solta do braço', 'solta', 'cm', 1.4, 2.5), ('fio atravessa o braço', 'fio', 'cm', .6, 1.5)); return [(n, u, round(r[q][0] * k, 2), x, _tipo(r[q][0] * k, x, y), round(r[q][1] / FPS, 2)) for n, q, u, x, y in L]
def entre(plano, passo=8):
    """um personagem dentro do outro: braço, mão, cabeça ou cabelo que atravessa o vizinho, medido na malha vestida. Devolve (cm, quadro, 'quem em quem')"""
    pior = (0., 0, '')
    for f in range(0, max((a.n for a in plano.at), default=0), passo):
        if f / FPS > plano.dur: break
        V = {}; J = [a.P[min(f, a.n - 1)] * a.B.escala for a in plano.at]
        def malha(i):
            if i not in V: a = plano.at[i]; p, n = Tq.veste(a.B, a.K[min(f, a.n - 1)]); V[i] = (p * a.B.escala, n)
            return V[i]
        for i, A_ in enumerate(plano.at):
            for k, C_ in enumerate(plano.at):
                if i == k or (J[i].min(0) - J[k].max(0) > .28).any() or (J[k].min(0) - J[i].max(0) > .28).any(): continue
                (p, n), (q, m_) = malha(i), malha(k); S, U = Tq.partes(A_.B), Tq.partes(C_.B); Tq.fios(A_.B, *malha(i)); Tq.fios(C_.B, *malha(k)); quem = np.concatenate([S['left'][::2], S['right'][::2], S['mao_left'][::3], S['mao_right'][::3], Tq.cabeca(A_.B)[::2], S['fio'][::2]]); onde = np.concatenate([U['tronco'], U['left'], U['right'], U['mao_left'], U['mao_right'], Tq.cabeca(C_.B), U['fio']]); lo, hi = q[onde].min(0) - .01, q[onde].max(0) + .01; quem = quem[((p[quem] > lo) & (p[quem] < hi)).all(1)]
                if len(quem) < 6: continue
                d, _ = Tq.distancia(np.concatenate([p, q]), np.concatenate([n, m_]), quem, onde + len(p)); v = -float(np.sort(d)[5]) * 100
                if v > pior[0]: pior = (v, f, f'{A_.B.nome} em {C_.B.nome}')
    return pior
def quadro(plano, passo=6, nome=''):
    """enquadramento e encontro: rosto inteiro no quadro ou inteiro fora dele, ninguém na frente do rosto de ninguém, ninguém dentro de ninguém, e quem está na cena (plano.ausentes) não some do quadro. Quem está de costas não conta como rosto"""
    import motor as m
    T = m.Tela(384, 216); r = dict(corte=(0., 0, ''), tampa=(0., 0, ''), falta=(0., 0, ''))
    def cabeca(a, f): g = min(f, a.n - 1); e = a.B.esq; ce, rr = a.B.volume_cabeca; c = a.P[g, I['head']] + qrot(a.G[g, I['head']], np.array([0, a.B.cab.r['olho'][1] - e.cab0[1], 0])); q = T.projeta(np.stack([c, c + [0, .10, 0]]) * a.B.escala); s = np.linalg.norm(q[1, :2] - q[0, :2]) / .10; v = np.asarray(plano.cam(f / FPS)[0], float) - c * a.B.escala; return (q[0, 0], q[0, 1], s * (rr[0] / 1.08) * .86, s * .19, q[0, 2], a.B.nome, s * a.B.raio_cabelo * .96, float(qrot(a.G[g, I['head']], np.array([0, 0, 1.])) @ (v / np.linalg.norm(v))) > -.1)
    for f in range(0, max(a.n for a in plano.at), passo):
        if f / FPS > plano.dur: break
        o, al, fv = plano.cam(f / FPS); T.camera(np.asarray(o, float), np.asarray(al, float), fv); h = [cabeca(a, f) for a in plano.at]
        for a in plano.ausentes:  # quem ficou na marca e devia aparecer
            x, y, rx, ry, z, n = cabeca(a, f)[:6]; v = min(max(min(x + rx, T.w) - max(x - rx, 0), 0) / (2 * rx), 1.) if z > 0 and -ry < y < T.h + ry else 0.
            if v > r['falta'][0]: r['falta'] = (v, f, n)
        for x, y, rx, ry, z, n, _c, frente in h:  # quanto do rosto passa da borda, em fração da largura
            v = max(rx - x, x + rx - T.w, 0) / (2 * rx); v = max(v, max(ry - y, y + ry - T.h, 0) / (2 * ry) * .8)
            if frente and .06 < v < .97 and v > r['corte'][0]: r['corte'] = (v, f, n)
        for i, A_ in enumerate(h):
            for C_ in h[i + 1:]:
                tras, fr = (A_, C_) if A_[4] > C_[4] else (C_, A_); d = min((fr[6] + tras[2] - abs(A_[0] - C_[0])) / (2 * tras[2]), 1 - abs(A_[1] - C_[1]) / (A_[3] + C_[3]))  # quem está na frente conta com o cabelo
                if tras[7] and d > r['tampa'][0]: r['tampa'] = (d, f, tras[5])
    qm = lambda x: f' ({x[2]})' if x[2] else ''; o = [('rosto cortado pela borda' + qm(r['corte']), '% do rosto', round(r['corte'][0] * 100, 1), 0, _tipo(r['corte'][0] * 100, 5, 15), round(r['corte'][1] / FPS, 2)), ('rosto tampado por outro' + qm(r['tampa']), '% do rosto', round(r['tampa'][0] * 100, 1), 0, _tipo(r['tampa'][0] * 100, 4, 18), round(r['tampa'][1] / FPS, 2))]
    if len(plano.ausentes): o.append(('some do quadro quem está na cena' + qm(r['falta']), '% da cabeça', round(r['falta'][0] * 100, 1), 0, _tipo(r['falta'][0] * 100, 5, 15), round(r['falta'][1] / FPS, 2)))
    if len(plano.at) > 1: e = entre(plano); o.append(('um dentro do outro' + qm(e), 'cm', round(e[0], 2), 0, _tipo(e[0], .5, 1.5), round(e[1] / FPS, 2)))
    t = any(x[4] == 'trava' for x in o); print(f"quadro {nome}: {'VOLTA' if t else 'LIBERADO'} | " + ' | '.join(f'{n}: {v} {u} [{s}]' + (f' em {w}s' if s != 'ok' else '') for n, u, v, l, s, w in o), flush=True); return not t
def laudo(B, c, nome='', ator=None, **k):
    r = movimento(B, c, **k)
    if ator is not None and B.cadeias: x, q = fios(ator); r.append((f'fio solto ({q})', 'vezes o balanço da cabeça', round(x, 2), 3, _tipo(x, 3, 5), 0.))
    if ator is not None: r += roupa(ator)
    t = [x for x in r if x[4] == 'trava']; print(f"{B.nome} {nome}: {'VOLTA' if t else 'LIBERADO'} | " + ' | '.join(f'{n}: {v} {u} [{s}]' + (f' em {w}s' if s != 'ok' else '') for n, u, v, l, s, w in r), flush=True); return not t
