"""divide os blocos de um video em 2 grupos de duracao parecida (para render em 2 processos)"""
import sys, json
sys.path.insert(0, "/home/claude/factory")
import render_longo as R
rot = json.load(open(sys.argv[1], encoding="utf-8"))
tp = json.load(open(sys.argv[2], encoding="utf-8"))
planos, _, _ = R.planejar(rot, tp, {})
grupos, soma = [[], []], [0.0, 0.0]
for p in sorted(planos, key=lambda p: -(p["t1"] - p["t0"])):
    k = 0 if soma[0] <= soma[1] else 1
    grupos[k].append(p["i"]); soma[k] += p["t1"] - p["t0"]
print(",".join(map(str, sorted(grupos[0]))))
print(",".join(map(str, sorted(grupos[1]))))
