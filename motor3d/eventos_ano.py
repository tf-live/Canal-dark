"""Tira do proprio filme a hora exata de cada coisa que aparece na tela (sem montar o 3D), para os efeitos sonoros baterem com a imagem."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme_ano as V, palco as P, graficos as G, camadas as Cm
class Tag(np.ndarray):
    def __new__(c, a, tipo, txt): o = np.asarray(a).view(c); o.tipo, o.txt = tipo, txt; return o
    def __array_finalize__(s, o): s.tipo = getattr(o, 'tipo', None); s.txt = getattr(o, 'txt', None)
class Nada:
    """finge ser qualquer coisa do 3D"""
    def __init__(s, *a, **k): s.a, s.k = a, k
    def __getattr__(s, n):
        if n.startswith('__'): raise AttributeError(n)
        return Nada()
    def __call__(s, *a, **k): return Nada()
    def __getitem__(s, i): return Nada()
    def __iter__(s): return iter([])
    def __len__(s): return 0
    def __setitem__(s, i, v): pass
    def _n(s, *a): return Nada()
    __add__ = __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = __truediv__ = __neg__ = __matmul__ = _n
    def __float__(s): return 0.
ATOR = []; EX = []; _fogos = P.fogos
class Lugar(Nada):
    def __init__(s, n, **k): s.nome, s.k = n, k
def tag(f, nome): return lambda *a, **k: Tag(f(*a, **k), nome, ' '.join(str(x) for x in a[:3] if not str(x).startswith('#')))
def falso_ator(quem, pos, dur, vira=0., faz='escuta', falas=(), jeito='neutro', **k): ATOR.append(dict(quem=quem if isinstance(quem, str) else 'estatua', pos=tuple(np.round(np.asarray(pos, float), 2).tolist()), fala=bool(len(falas)), jeito=jeito, anda=[list(map(float, k['anda_'][0])), list(map(float, k['anda_'][1])), float(k['anda_'][2])] if k.get('anda_') else None, pula=[list(map(float, x[:2])) for x in k.get('pula', ())], acoes=[(getattr(f, '__qualname__', '').split('.')[0], *[c.cell_contents for c in (f.__closure__ or ()) if isinstance(c.cell_contents, (int, float))]) for f in k.get('acoes', ())])); return Nada()
FA, ET, MA = G.folha, G.etiqueta, G.marca
def prepara():
    V.ator = P.ator = falso_ator; V.lugar = Lugar; V.gente = P.gente = lambda *a, **k: Nada(); P.estatua = lambda *a, **k: 'estatua'; V.no_peito = P.no_peito = lambda *a, **k: None; V.na_mao = P.na_mao = lambda *a, **k: None
    for n in ('sobe', 'papel', 'caixa', 'nevando', 'fogos', 'varios', 'ceu_ligado', 'raios', 'terra', 'sol', 'orbita', 'cobertor', 'chama', 'pintura_no_cavalete', 'espreguicadeira', 'coroa', 'deitado', 'flutua', 'placas'): setattr(P, n, (lambda nn: lambda *a, **k: (EX.append([nn, []]), Nada())[1])(n))
    def fg(*a, **k): T = [c.cell_contents for c in _fogos(*a, **k).__closure__ if isinstance(c.cell_contents, list) and c.cell_contents and isinstance(c.cell_contents[0], tuple)][0]; EX.append(['fogos', [[float(x[0]) + .55, float(x[1]), float(x[3])] for x in T]]); return Nada()
    P.fogos = fg
    class Pl_(Nada):
        def __init__(s, cen, at, cam, dur, **k): s.cen, s.cam, s.dur, s.k = cen, cam, dur, k
    V.Plano = P.Plano = Pl_; V.FO = G.folha = tag(FA, 'folha'); V.ET = G.etiqueta = tag(ET, 'etiqueta'); G.marca = tag(MA, 'marca'); Cm.simbolo = tag(Cm.simbolo, 'simbolo'); Cm.gota = tag(Cm.gota, 'gota'); Cm.rotulo = tag(Cm.rotulo, 'rotulo'); Cm.projeta = lambda *a, **k: None; V._sem_rosto = lambda *a, **k: None
def anda_na_arvore(o, out):
    if o is None: return
    if isinstance(o, (list, tuple)): [anda_na_arvore(x, out) for x in o]; return
    n = type(o).__name__
    if n == 'Junto': [anda_na_arvore(x, out) for x in o.f]
    elif n == 'Camadas': [out.append((getattr(i[0], 'tipo', None) or 'imagem', float(i[3]), float(i[4]), getattr(i[0], 'txt', ''), float(i[1]))) for i in o.i]
    elif n == 'Preso': out.append((getattr(o.a[0], 'tipo', None) or 'preso', float(o.a[2]), float(o.a[3]), getattr(o.a[0], 'txt', ''), 960.))
    elif n == 'Contador': x, y, t0, d, v0, v1, t1 = o.p[:7]; out.append((n, float(t0), float(t0 + d), f'{v0}->{v1}', float(x)))
    elif n == 'Carimbo': out.append((n, float(o.p[2]), float(o.p[3]), 'carimbo', float(o.p[0])))
    elif n == 'BarraAno': out.append((n, float(o.p[0]), float(o.p[6]), [float(e[2]) for e in o.p[1]], 960.))
    elif n == 'LinhaTempo': out.append((n, float(o.p[1]), float(o.p[5]), [float(x) for e in o.p[0] for x in e if isinstance(x, (int, float)) and not isinstance(x, bool)], 960.))
    elif n in ('Clarao', 'Tremor'): [out.append((n, float(t), float(t), getattr(o, 'a')[1], 960.)) for t in o.a[0]]
    elif n == 'Foco': out.append((n, float(o.a[0]), float(o.a[1]), '', 960.))
    elif n == 'Velocidade': out.append((n, float(o.t[0]), float(o.t[1]), '', 960.))
    elif n == 'Vira': out.append((n, float(o.p[2]), float(o.p[4]), float(o.p[3]), float(o.p[0])))
    elif n == 'Portal': out.append((n, float(o.a[0]), float(o.a[1]), '', 960.))
    elif n == 'Voando': out.append((n, float(o.a[1]), float(o.a[1] + o.a[2]), '', 960.))
    elif n == 'Risco': out.append((n, float(o.a[4]), float(o.a[5]), '', float(o.a[0])))
    elif n == 'Sobe': out.append((n, float(o.a[3]), float(o.a[4]), '', float(o.a[1])))
    elif n == 'Folhas': out.append((n, float(o.p[2]), float(o.p[3]), [float(a) for a, _ in o.l], float(o.p[0])))
    elif n == 'Progresso': out.append((n, float(o.p[4]), float(o.p[5]), float(o.p[3]), 960.))
    elif n == 'AnoCurto': out.append((n, float(o.p[2]), float(o.p[3]), '', 960.))
    elif n == 'Relogio': out.append((n, float(o.p[2]), float(o.p[4]), float(o.p[3]), float(o.p[0])))
    elif n == 'Botao': out.append((n, float(o.p[2]), float(o.p[3]), '', float(o.p[0])))
    elif n == 'Escurece': out.append((n, float(o.a[0]), float(o.a[1]), '', 960.))
    else: out.append((n, 0., 0., getattr(o, '__qualname__', ''), 960.))
if __name__ == '__main__':
    prepara(); L = []
    for i, (n, a, z, f) in enumerate(V.PL):
        ATOR.clear(); EX.clear(); q = V.Q(a, z); r = f(q); pl, cm = r if isinstance(r, tuple) else (r, None); out = []; anda_na_arvore(cm, out); L.append(dict(i=i, nome=n, a=a, z=z, lugar=[pl.cen.nome, pl.cen.k] if isinstance(pl.cen, Lugar) else None, ev=[[t, round(b, 3), round(c, 3), x, y] for t, b, c, x, y in out], at=list(ATOR), ex=list(EX)))
    json.dump(L, open(V.SD + '/eventos.json', 'w'), ensure_ascii=False, indent=0, default=str)
    from collections import Counter
    print(Counter(e[0] for p in L for e in p['ev'])); print([(p['nome'], e) for p in L for e in p['ev'] if e[0] in ('function', 'preso', 'imagem')]); print({p['nome']: p['lugar'] for p in L})
