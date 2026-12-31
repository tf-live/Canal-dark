"""Mede a legenda contra os cortes e contra a voz (pedido do exame de 31/12/2026: furos 7 e 49 viram medida de quem fez).
Uso: mede_legenda.py cheque|charutos [bloco:palavra ...]   - as palavras dadas sao as viradas: a legenda nao pode mostra-las mais de 0,2 s antes da voz
  1. em cada corte: a voz ja tinha acabado? (medido no som)  2. algum pedaco de legenda ja dito atravessa o corte?
  3. cada pedaco acende quanto antes da primeira palavra dele?  4. cada virada aparece na legenda quanto antes de ser falada?"""
import sys, importlib, numpy as np
n = sys.argv[1]; vir = [a.split(':') for a in sys.argv[2:]]; sys.argv = ['x', 'nada']; V = importlib.import_module(n); S = V.S; L = S.L; S.confere(); e = L._som(); h = L._h; lim = L._lim; FPS = V.FPS; ruim = 0
print(f'== {n}: {len(S.pl)} planos, {len(S.leg.it)} pedacos de legenda, {L.dur:.2f} s')
for (nm, a, z, *_), (n2, *_r) in zip(S.pl, S.pl[1:]):
    i = int(z / h); j = i
    while j > 0 and e[j] < lim: j -= 1
    k = i
    while k < len(e) - 1 and e[k] < lim: k += 1
    som = e[i] >= lim; d = [it for it in S.leg.it if it[0] < z - 3 / FPS and it[1] > z + 3 / FPS and it[3][-1] + .05 < z]; ruim += som + len(d)
    print(f'  corte {z:6.2f} {nm:>9} > {n2:<9} voz acabou {(i - j) * h:4.2f} s antes, volta {(k - i) * h:4.2f} s depois' + ('  << CORTE EM CIMA DA VOZ' if som else '') + ''.join(f'  << LEGENDA ATRAVESSA: {" ".join(it[2])}' for it in d))
ad = [it[3][0] - it[0] for it in S.leg.it]; print(f'  pedaco acende antes da 1a palavra: de {min(ad):.2f} a {max(ad):.2f} s')
bur = [(a[1], b[0]) for a, b in zip(S.leg.it, S.leg.it[1:]) if a[4] == b[4] and 0.002 < b[0] - a[1] < .12 and not any(abs(p[2] - a[1]) < .01 for p in S.pl)]; print('  buracos curtos de legenda dentro da mesma fala:', [(round(x, 2), round(y, 2)) for x, y in bur] or 'nenhum')
for k, w in vir:
    k = int(k)
    try: t = L.p(k, w)
    except KeyError: print(f'  virada "{w}" (fala {k}): nao achei essa palavra na voz'); ruim += 1; continue
    it = next(it for it in S.leg.it if it[4] == id(L.bl[k]) and it[0] - .001 <= t - .0 <= it[1] + .3 and any(abs(x - t) < 1e-6 for x in it[3])); ad_ = t - it[0]; ruim += ad_ > .2
    print(f'  virada "{w}" (fala {k}): voz em {t:.2f}, legenda "{" ".join(it[2])}" acende em {it[0]:.2f} = {ad_:.2f} s antes' + ('  << MAIS DE 0,2 s' if ad_ > .2 else ''))
print('  RESULTADO:', 'nada a consertar' if not ruim else f'{ruim} ponto(s) a consertar')
