"""folhas de conferencia: folhas_m.py prefixo primeiro ultimo [por_folha] [n] [w] -> /home/claude/work/meridian/prova/<prefixo>_NN.jpg"""
import sys, subprocess, fb, importlib
c = importlib.import_module(fb._V.CENAS); nomes = [x[0] for x in fb.PL]
pre, a, z = sys.argv[1:4]; por = int(sys.argv[4]) if len(sys.argv) > 4 else 9; n = sys.argv[5] if len(sys.argv) > 5 else '3'; w = sys.argv[6] if len(sys.argv) > 6 else '480'
L = nomes[nomes.index(a):nomes.index(z) + 1]
for k in range(0, len(L), por):
    g = L[k:k + por]; s = f'/home/claude/work/meridian/prova/{pre}_{k // por:02d}.jpg'
    r = subprocess.run([sys.executable, 'filme.py', 'folha', ','.join(g), s, n, w], capture_output=True, text=True)
    print(s, g[0], '..', g[-1]); [print('   ', l) for l in (r.stdout + r.stderr).splitlines() if not l.endswith(' s')]
