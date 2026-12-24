"""Tira do proprio filme a hora de cada coisa que aparece na tela, para o som bater com a imagem."""
import sys, json, os
sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme_star as V, fs_graf as g1, fs_graf2 as g2, fs_toon as tn, fs_3d as f3, graficos as G, palco as Pk
LOG = []
def num(x):
    try: return round(float(x), 3)
    except Exception: return str(x)[:60] if isinstance(x, (str, int, float)) else None
def espiao(nome, f):
    def h(*a, **k): LOG.append([nome, [num(x) for x in a], {q: num(v) for q, v in k.items()}]); return f(*a, **k)
    h.__name__ = nome; return h
NOMES = ['ET', 'grande', 'faixa', 'selo', 'Crono', 'Relogio', 'Aponta', 'Mira', 'MarcaV', 'Fileira', 'DoisTempos', 'Contagem', 'FundoDoMar', 'Forca', 'Tanque', 'Sombra', 'PontoG', 'SPRio', 'MapaVolta', 'Miojos', 'Clique', 'Visor', 'Interrogacao', 'Janela', 'Voa', 'Medida', 'Motores', 'Pernas', 'Jogo', 'OndaAudio', 'Quatro', 'Dividida', 'Pop', 'Escurece', 'Preto', 'BrilhoNE', 'MapaNE', 'Corta', 'balao', 'cartao_msg', 'Video', 'Foto']
MODS = [V, g1, g2, tn, f3]
for n in NOMES:
    orig = next((getattr(m, n) for m in MODS if hasattr(m, n)), None)
    if orig is None: print('nao achei', n); continue
    e = espiao(n, orig)
    for m in MODS:
        if getattr(m, n, None) is orig: setattr(m, n, e)
for n in ('Carimbo', 'Botao', 'Tremor', 'Clarao'):
    if hasattr(G, n): setattr(G, n, espiao(n, getattr(G, n)))
# marca as acoes dos personagens tambem
for n in ('ombros', 'dedo', 'aponta_cam', 'ergue', 'comemora', 'palmas', 'salto'):
    if hasattr(Pk, n): setattr(Pk, n, espiao('acao_' + n, getattr(Pk, n)))
S = []
for i, (n, a, z, f, fps) in enumerate(V.PL):
    LOG.clear()
    try: V.monta(i)
    except Exception as e: print('ERRO', n, type(e).__name__, str(e)[:100])
    S.append(dict(i=i, nome=n, a=a, z=z, ev=[x for x in LOG])); print(n, len(LOG), flush=True)
    json.dump(S, open(V.SD + '/som/eventos.json', 'w'), ensure_ascii=False)
