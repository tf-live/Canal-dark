"""Elenco do video da Starship: a moca que filma, o vizinho do ovni, a tia do Papai Noel e o engenheiro da reuniao vazada. Todos originais."""
import numpy as np, cv2, math
import figura as F, costura as K, pintura as Pt, motor as m, elenco as E, elenco_ano as EA
from pintura import Tela2D
from elenco import PELE, MAO, R, bigode_, mat_fios, cabelo_lados, oculos, corpo_barriga, rugas, batina, frente_z
from elenco_ano import _homem, _mulher, CURTO, coque, sapato, pernas, lin
def _pele_hex(p): c = np.clip(np.array([250, 214, 186.]) * np.array(p) ** (1 / 2.2), 0, 255); return '#%02x%02x%02x' % tuple(int(x) for x in c)
def camiseta(f, tela, pele, corte=.150, barriga=0., seed=6):
    """camiseta de manga curta: da metade da manga para baixo vira braco (pele) e afina"""
    ay = float(f.p('leftLowerArm')[1]) - .004; az = .014; pe = _pele_hex(pele); al = float(np.abs(f.p('leftLowerArm')[0])); bar = corpo_barriga(barriga) if barriga else None
    for x0 in (.0, .70): tela.ret(x0, corte, .30, .47 - corte, pe); tela.ret(x0, corte - .012, .30, .012, '#000000', .16)
    def mexe(p):
        ax = np.abs(p[:, 0]); k = 1 - .46 * K.suav((ax - (al - .055)) / .035); br = ax > .165; p[br, 1] = ay + (p[br, 1] - ay) * k[br]; p[br, 2] = az + (p[br, 2] - az) * k[br]
        return bar(p) if bar else p
    f.moletom(Pt.tecido(tela.img(), F.dobra_de(f, 'Tops_01', .8), .03, seed), capuz=False, cordao=False, mexe=mexe, sombra=(.62, .52, .60))
def bermuda(f, cor, pele, ate=.20):
    """calca vira bermuda: pano em cima, perna de fora embaixo"""
    b = Pt.tinge(f.img('Bottoms'), cor, .7); f.calca(b); q = f.partes['Calca']; y = q.pos[q.tri].mean(1)[:, 1]; mp = f.mat(None, cor=lin(_pele_hex(pele)), sombra=(.80, .58, .58), rim=.35, dupla=1); q.mat = np.where(y < ate, mp, q.mat).astype(np.int32)
    p = q.pos.astype(float); k = K.suav((ate - p[:, 1]) / .03)
    for sd in ('left', 'right'):
        a, c = f.p(sd + 'LowerLeg'), f.p(sd + 'Foot'); g = np.sign(p[:, 0]) == np.sign(a[0]); u = np.clip((a[1] - p[:, 1]) / (a[1] - c[1]), 0, 1); ex = a[None] + (c - a)[None] * u[:, None]
        for e in (0, 2): p[g, e] = (ex[:, e] + (p[:, e] - ex[:, e]) * (1 - .30 * k))[g]
    q.pos = p.astype(np.float32)
def moca16(cor='#ff7a59', cab='#2a1a18', ponta='#6a4030', jeans='#3f6fb0', pe='morena', listra='#fff1d6'):
    f = _mulher(pe, '#5a3a1e', cab, ponta, blush=.24); t = Tela2D(2048, cor=cor)
    for i in range(5): t.ret(.23, .56 + .045 * i, .54, .016, listra)   # listras no peito
    camiseta(f, t, PELE[pe]); f.calca(Pt.tinge(f.img('Bottoms'), jeans, .75)); sapato(f, '#f4f4f8'); return f.pronto('moca16')
def vizinho16():
    pe = 'negra'; f = _homem('velho', pe, '#4a2f1c', '#4a4442', '#8a8480', sobr='#3a3230', idade=.35, olho=(1.14, 1.26), blush=.14, bochecha=.06, cabelo=False); cabelo_lados(f, '#4a4442', '#8a8480', y0=1.045, comp=.150, n=24, contraste=.5); t = Tela2D(2048, cor='#2f9a5a')
    cx, cy = .5, .64; t.circ(cx, cy + .010, .078, '#fff3b0'); t.poli([(cx - .030, cy + .012), (cx + .030, cy + .012), (cx + .055, cy + .072), (cx - .055, cy + .072)], '#ffe36a', .9); c = t.c; c.save(); c.translate(cx, cy); c.scale(.068, .021); c.arc(0, 0, 1, 0, 6.2832); c.restore(); t.enche('#5a6b8c'); c.save(); c.translate(cx, cy - .014); c.scale(.031, .026); c.arc(0, 0, 1, 3.1416, 6.2832); c.restore(); t.enche('#8fe3ff'); [t.circ(cx + d, cy + .002, .0052, '#ffd23c') for d in (-.042, -.014, .014, .042)]   # disco voador na camiseta
    camiseta(f, t, PELE[pe], barriga=.24); bermuda(f, '#c9a66b', PELE[pe]); sapato(f, '#2f5fa8'); f.poe('Bigode', bigode_(f, mat_fios(f, '#3a3432', '#6a6462'), f.no('head'), R(5), .090, .026, .030, .034)); return f.pronto('vizinho16')
def tia16():
    f = _mulher('clara', '#4a6a4a', '#a39ca6', '#d9d4da', sobr='#8a8288', cilio='#3a2a2a', blush=.34, olho=(1.18, 1.30)); r = R(3); CO = ['#e8307a', '#ffc72e', '#ffffff', '#7a3fb0']
    def flores(t):
        for i in range(190):
            x, y = r.uniform(0, 1), r.uniform(.05, .96); c = CO[r.randint(4)]
            for k in range(5): a = k * 1.2566 + i; t.circ(x + math.cos(a) * .0095, y + math.sin(a) * .0095, .0065, c)
            t.circ(x, y, .0052, '#ffe27a' if c != '#ffc72e' else '#b0471f')
    batina(f, '#2f8f9a', barra=False, manga=1.05, abre=(.200, .185), pinta=flores); s = f.partes['Saia']; tx = f.mats[int(s.mat[0])].tex; m.troca(tx, E.pano_liso('#2f8f9a', barra=flores)); coque(f, '#b9b2bb', y=.235, z=-.215, r=.078); oculos(f, '#7a2f4a', .064); sapato(f, '#8a5a34'); return f.pronto('tia16')
def fone(f, cor='#22262f', luz='#35c4ff'):
    """fone com microfone"""
    hd = f.no('head'); h = f.p('head'); C = np.concatenate([q.pos for k, q in f.partes.items() if k in ('Cabelo', 'Face')]).astype(float); rx = float(np.abs(C[np.abs(C[:, 1] - (h[1] + .10)) < .03][:, 0]).max()); tp = float(C[:, 1].max()); mt = f.mat(None, cor=lin(cor), sombra=(.5, .5, .6), rim=.8, spec=.8, specpow=40); lz = f.mat(None, cor=lin(luz), semluz=1, emi=.5, cont=0); a = np.linspace(-1.62, 1.62, 25); pts = np.stack([np.sin(a) * (rx + .018), h[1] + .100 + np.cos(a) * (tp - h[1] - .085), np.full(25, -.012)], 1); ms = [K.faz(K.tubo(pts, .0135, 10, 60), mt, hd)]
    for sg in (-1, 1): ms += [K.faz(K.esfera((sg * (rx + .012), h[1] + .085, -.008), .062, 18, (.48, 1.05, 1.0)), mt, hd), K.faz(K.esfera((sg * (rx + .036), h[1] + .085, -.008), .024, 12, (.35, 1, 1)), lz, hd)]
    q = float(f.M.rosto['queixo']); z = frente_z(f, 0, q + .085)[0]; ms += [K.faz(K.tubo(np.array([(rx + .020, h[1] + .055, .020), (rx - .010, q + .060, .100), (.085, q + .070, z + .040)]), .0055, 7, 24), mt, hd), K.faz(K.esfera((.076, q + .070, z + .044), .017, 12), mt, hd)]; f.poe('Fone', K.emenda(ms))
def engenheiro16():
    f = _homem('heroi', 'clara', '#4a6a8a', '#5a3d28', '#8a6040', olho=(1.18, 1.36), blush=.18, leve=10., **CURTO); t = Tela2D(2048, cor='#23304a'); t.poli([(.430, .455), (.570, .455), (.500, .600)], '#f2f5fa'); t.poli([(.415, .455), (.470, .455), (.497, .560), (.450, .520)], '#31415f', borda='#151d2e', w=.003); t.poli([(.585, .455), (.530, .455), (.503, .560), (.550, .520)], '#31415f', borda='#151d2e', w=.003); t.ret(.585, .60, .055, .030, '#7f8da6')
    camiseta(f, t, PELE['clara']); f.calca(Pt.tinge(f.img('Bottoms'), '#4a5674', .8)); sapato(f, '#2a2a30'); oculos(f, '#23232b', .064); fone(f); return f.pronto('engenheiro16')
for _n in ('moca16', 'vizinho16', 'tia16', 'engenheiro16'): setattr(EA, _n, globals()[_n])

def rapaz16(cor='#3f7fd0', cab='#1c1618', ponta='#3a2c2a', pe='negra', jeans='#2f3a52'):
    f = _homem('heroi', pe, '#6a4020', cab, ponta, olho=(1.24, 1.46), blush=.16, leve=12., **CURTO); t = Tela2D(2048, cor=cor); t.ret(.23, .60, .54, .10, '#ffffff'); t.ret(.23, .62, .54, .06, '#ffc72e'); camiseta(f, t, PELE[pe]); f.calca(Pt.tinge(f.img('Bottoms'), jeans, .8)); sapato(f, '#f4f4f8'); return f.pronto('rapaz16')
EA.rapaz16 = rapaz16
