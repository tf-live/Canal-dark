"""Divide os quadros do pedido.json em filas parecidas, uma por maquina. pedido: {"fps":60,"maquinas":18,"pedaco":150,"cenas":[{"cena":"voo","dur":13.2}, ...]}"""
import json, math
p = json.load(open('pedido.json')); fps = p.get('fps', 60); M = p.get('maquinas', 18); T = []
for c in p['cenas']:
    n = int(round(c['dur'] * c.get('fps', fps))); q = max(1, math.ceil(n / p.get('pedaco', 150))); lim = [round(i * n / q) for i in range(q + 1)]
    for a, b in zip(lim, lim[1:]): T.append(((b - a) * c.get('peso', 1.) + 12, f"{c['cena']}:{a}:{b}:{c.get('fps', fps)}:{c['dur']}"))
F = [[0., []] for _ in range(min(M, len(T)))]
for w, t in sorted(T, key=lambda x: -x[0]): f = min(F, key=lambda x: x[0]); f[0] += w; f[1].append(t)
print(json.dumps([{'n': i, 'tarefas': ' '.join(sorted(f[1]))} for i, f in enumerate(F)]))
