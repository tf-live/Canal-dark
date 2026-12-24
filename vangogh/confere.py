"""Conferência do movimento: números que mostram se o boneco se mexe como gente. Roda antes de filmar."""
import numpy as np
import esqueleto as E, movimento as Mv
from anim import I, qrot, qinv, qmul
FPS = 60
def _tipo(v, a, b): return 'ok' if v <= a else 'ajuste' if v <= b else 'trava'
def _vel(q):
    """velocidade angular de cada junta (graus/s)"""
    d = np.abs((q[1:] * q[:-1]).sum(-1)); return np.degrees(2 * np.arccos(np.clip(d, -1, 1))) * FPS
def movimento(B, c, parado=None):
    """devolve [(item, medida, valor, limite, situação, onde)]. parado = (início, fim) em segundos em que o corpo deve estar em equilíbrio"""
    e = B.esq; k = B.escala; G, P = e.fk(c.q, c.raiz); F = len(c); T = np.arange(F) / FPS; o = []; add = lambda n, u, v, a, b, i=0: o.append((n, u, round(float(v), 2), a, _tipo(v, a, b), round(float(i) / FPS, 2)))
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
def laudo(B, c, nome='', ator=None, **k):
    r = movimento(B, c, **k)
    if ator is not None and B.cadeias: x, q = fios(ator); r.append((f'fio solto ({q})', 'vezes o balanço da cabeça', round(x, 2), 3, _tipo(x, 3, 5), 0.))
    t = [x for x in r if x[4] == 'trava']; print(f"{B.nome} {nome}: {'VOLTA' if t else 'LIBERADO'} | " + ' | '.join(f'{n}: {v} {u} [{s}]' + (f' em {w}s' if s != 'ok' else '') for n, u, v, l, s, w in r), flush=True); return not t
