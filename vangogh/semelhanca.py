"""Semelhança: compara o boneco com a imagem que o Tiago mandou do personagem, na mesma câmera dela (1 ponto do boneco = 1 ponto da imagem).
python3 semelhanca.py lado saida.jpg tico [x0 y0 lado]       a imagem dele ao lado do boneco (recorte em pontos da imagem; sem recorte = a cabeça)
python3 semelhanca.py contorno saida.jpg tico [x0 y0 lado]   o contorno do boneco riscado por cima da imagem dele: cabelo, pele, óculos, ouro, sobrancelha, olho
python3 semelhanca.py cor tico 350,400 350,700               a cor nos mesmos pontos, imagem x boneco
As imagens ficam em referencia/tico.png e referencia/polly.png (ou na pasta da variável VANGOGH_REF). Se não estiverem lá, peça ao Tiago.
Rosto, cabelo e cor só se aprovam assim. Olhar só o boneco engana. Peça que o Tiago mandou trocar (os óculos do TiCo) não se compara com a imagem."""
import sys, os, ctypes as C, numpy as np, cv2
import motor as m, direcao as D, personagens as Pe, prova
from anim import I, qinv, qrot
from cabelo import IMAGEM  # de cada imagem: (meio dos olhos, pontos por metro, altura do olho, centro, distância da câmera)
AQUI = os.path.dirname(os.path.abspath(__file__)); PASTA = os.environ.get('VANGOGH_REF', os.path.join(AQUI, 'referencia'))
LUZ = dict(polly=dict(kd=(.40, .64, .95), fd=(-.66, -.10, .80)))  # na imagem da Polly a luz vem do outro lado
GRUPO = dict(cabelo=1, pelo=1, pele=2, rosto=2, armacao=3, ouro=4, sobrancelha=5, cilio=6, olho_e=7, olho_d=7, barba=8); TINTA = {1: (255, 255, 0), 2: (0, 255, 0), 3: (0, 0, 255), 4: (255, 0, 255), 5: (0, 165, 255), 7: (255, 128, 0)}; CABECA = dict(tico=(0, 0, 699), polly=(0, 0, 745))
_c = {}
def dele(n):
    f = os.path.join(PASTA, n + '.png'); a = cv2.imread(f)
    if a is None: raise SystemExit(f'falta a imagem de referência {f}: peça ao Tiago a imagem do personagem')
    return a
def meu(n, pose='cruzados', rosto='sorriso', fundo=True):
    """(imagem, grupos, alfa) do boneco no tamanho exato da imagem de referência"""
    if (n, pose, rosto, fundo) in _c: return _c[n, pose, rosto, fundo]
    (mx, my), pm = IMAGEM[n][:2]; B = Pe.ELENCO[n](); k = B.escala; H, W = dele(n).shape[:2]; c = prova.pose(B, pose); G, P = B.esq.fk(c.q, c.raiz, getattr(c, 'estica', None)); c.q[:, I['head']] = qinv(G[:, I['neck']])  # cabeça reta, para comparar
    a = D.Ator(B, c, None, [(0, rosto)]); a.ol[:] = 0; f = 15; z = .165; d = 3.7; olho = a.P[f, I['head']] + qrot(a.G[f, I['head']], np.array([0, B.cab.r['olho'][1] - B.esq.cab0[1], z])); al = np.array([olho[0] + (W / 2 - mx) / pm, olho[1] + (my - H / 2) / pm, 0]) * k; meia = H / 2 / pm * k; cam = (al + [0, 0, d], al, 2 * np.degrees(np.arctan(meia / (d - z * k)))); o0 = a.lote
    def lote(f):
        l = dict(o0(f)); ms = []
        for i, x in enumerate(l['mats']): y = m.Mat(); C.memmove(C.byref(y), C.byref(x), C.sizeof(x)); y.grupo = GRUPO.get(B.nm[i], 9); ms.append(y)
        l['mats'] = ms; return l
    a.lote = lote; pl = D.Plano(D.Estudio(-1.6) if fundo else None, [a], lambda t: cam, .4, dof=(9, 9, 0), treme=0., luz=LUZ.get(n)); te = m.Tela(H, H); im = pl.quadro(te, .25)[..., ::-1].copy(); x0 = (H - W) // 2; _c[n, pose, rosto, fundo] = (im[:, x0:x0 + W], te.grp[:, x0:x0 + W].copy(), te.cor[:, x0:x0 + W, 3].copy()); return _c[n, pose, rosto, fundo]
def _corta(a, x0, y0, L, T, inter=cv2.INTER_CUBIC):
    """recorte quadrado (pode sair da imagem: completa com preto), no tamanho T"""
    H, W = a.shape[:2]; q = np.zeros((L, L) + a.shape[2:], a.dtype); xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + L, W), min(y0 + L, H); q[ya - y0:yb - y0, xa - x0:xb - x0] = a[ya:yb, xa:xb]; return cv2.resize(q, (T, T), interpolation=inter)
def lado(n, x0, y0, L, T=1000): return cv2.hconcat([_corta(dele(n), x0, y0, L, T), _corta(meu(n)[0], x0, y0, L, T)])
def contorno(n, x0, y0, L, T=1000):
    im, g, al = meu(n, fundo=False); q = _corta(dele(n), x0, y0, L, T)
    for k, tinta in list(TINTA.items()) + [(0, (255, 255, 255))]:
        mk = _corta(((al > .5) if k == 0 else (g == k)).astype(np.uint8) * 255, x0, y0, L, T, cv2.INTER_LINEAR); cs, _ = cv2.findContours((mk > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(q, [c for c in cs if cv2.contourArea(c) > 30], -1, tinta, 1, cv2.LINE_AA)
    return cv2.hconcat([q, _corta(im, x0, y0, L, T)])
def cor(n, pontos):
    im = meu(n)[0].astype(float); d = dele(n).astype(float); o = []
    for x, y in pontos: f = lambda a: a[y - 4:y + 5, x - 4:x + 5].reshape(-1, 3).mean(0)[::-1].round().astype(int); o.append(((x, y), f(d), f(im)))
    return o
if __name__ == '__main__':
    q = sys.argv[1]
    if q == 'cor':
        for p, a, b in cor(sys.argv[2], [tuple(map(int, s.split(','))) for s in sys.argv[3:]]): print(p, 'imagem', a, 'boneco', b, 'diferença', b - a)
    else: n = sys.argv[3]; x0, y0, L = map(int, sys.argv[4:7]) if len(sys.argv) > 6 else CABECA[n]; cv2.imwrite(sys.argv[2], (lado if q == 'lado' else contorno)(n, x0, y0, L), [1, 92]); print(sys.argv[2])
