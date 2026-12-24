"""Filme da Starship (voo 16): todos os planos, na ordem do roteiro. Cada plano devolve (fonte, sobreposicao)."""
from fs_3d import *
from fs_toon import *
from fs_graf2 import *
import fs_3d as F3, fs_toon as FT
from camadas import pop
IN = lambda b, d=.0: t0(b) - d
FI = lambda b, d=.25: t1(b) + d
CC = {'toal': 'Voo 5 · Anne Toal · CC BY 3.0', 'nasa': 'NASA', 'mata': 'Voo 1 · Luis Martinez · CC BY 3.0', 'jack': 'Voo 3 · jackyuan08 · CC BY 3.0', 'jurv': 'Steve Jurvetson · CC BY 2.0', 'cira': 'CSU/CIRA e NOAA', 'pilha': 'o foguete do voo 16 · Shujianyang · CC BY 4.0'}
class Borra:
    """cena desfocada e escurecida, para ficar atras de um cartao"""
    def __init__(s, f, sig=5., br=.55): s.f, s.s, s.b = f, sig, br
    def __call__(s, t): im = cv2.resize(s.f(t), (W // 4, H // 4), interpolation=cv2.INTER_AREA); im = cv2.GaussianBlur(im, (0, 0), s.s); return cv2.convertScaleAbs(cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR), alpha=s.b)
class Janela:
    """janelinha com video real por cima da cena, com moldura e rotulo"""
    def __init__(s, vid, cx, cy, w, t0_, t1_, rot, gira=0): s.v, s.cx, s.cy, s.w, s.h, s.a, s.z, s.et = vid, cx, cy, w, w * 9 // 16, t0_, t1_, ET(rot, cx, cy + w * 9 / 32 + 36, t0_ + .15, t1_ - .10, '#ffffff', '#1b2350', 30)
    def __call__(s, im, t):
        if not s.a <= t < s.z: return im
        k = max(.02, pop(t, s.a, s.z, .26)); f = s.v(t - s.a); w, h = max(4, int(s.w * k)), max(4, int(s.h * k)); f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA); x0, y0 = int(s.cx - w / 2), int(s.cy - h / 2); b = 7
        cv2.rectangle(im, (x0 - b, y0 - b), (x0 + w + b - 1, y0 + h + b - 1), (255, 255, 255), -1); im[y0:y0 + h, x0:x0 + w] = f
        return s.et(im, t)
# ================================================================ GANCHO
@plano(0, p(0, 'nos') - .10)
def noite(q): return t_noite(q), faixa('NORDESTE DO BRASIL', '21 de dezembro de 2026, começo da noite', .35, q.dur - .15)
@plano(p(0, 'nos') - .10, p(0, 'tem') - .08)
def nove(q): return MapaNE(.10, .10, (1.0, 1.08), q.dur), None
@plano(p(0, 'tem') - .08, p(0, 'uma') - .10)
def filmando(q): return t_filmando(q), None
@plano(p(0, 'uma') - .10, t0(1) - .22)
def visor(q):
    c = cl((0, (0, .8, 6), (0, 3.9, -4), 40), (q.dur + .1, (0, .8, 6), (.4, 3.9, -4), 36)); return ToonCeu(Plano(lugar('terreiro'), [], c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-9 + 1.4 * t, 30, 44, -18 - t, 1.4))), J(Visor(), G.Tremor(.0) if False else None)
@plano(t0(1) - .22, t0(2) - .20)
def moca(q): return t_moca(q), None
@plano(t0(2) - .20, t0(3) - .20)
def vizinho(q): return t_vizinho(q), None
@plano(t0(3) - .20, t0(4) - .18)
def tia(q): return t_tia(q), None
@plano(t0(4) - .18, p(4, 'so') - .12)
def internet(q): return t_internet(q)
@plano(p(4, 'so') - .12, t0(5) - .25)
def leque(q):
    tf = q.t(4, 'foguete'); return c_leque(q), J(REC(), grande('ERA UM FOGUETE', 960, 850, tf - .05, tf + 1.9, 110), ET('MISSÃO INÉDITA', 960, 850, q.t(4, 'ninguem') - .05, 99, AM, '#1b2350', 72, giro=-1.5))
@plano(t0(5) - .25, p(5, 'despencar') - .08, 60)
def volta_fogo(q): return c_plasma(q), J(REC(), ET('22 HORAS DEPOIS', 470, 170, .25, 99, AM, '#1b2350', 66, giro=-1.5))
@plano(p(5, 'despencar') - .08, p(5, 'e', 2) - .06, 60)
def despenca(q): return c_barriga(q, -41.), REC()
@plano(p(5, 'e', 2) - .06, p(5, 'um') - .10, 60)
def agarrada(q): return c_bracos(q, -5.4, .85), REC()
@plano(p(5, 'um') - .10, p(5, 'pego') - .08)
def predio17(q):
    X0, Zz = GRAMA; pj = proj3(None); return c_predio(q), J(REC(), Medida(pj, (X0 + 24.5, 0, Zz), (X0 + 24.5, 52.1, Zz), '17 ANDARES', .35, lado=1, tam=64))
@plano(p(5, 'pego') - .08, t1(5) + .45, 60)
def quase(q): return c_bracos(q, -1.35, 1., Cam((0, (30, 90, 22), (-3, 101, 0), 56), (q.dur + .1, (27, 92, 19), (-3, 101, 0), 54), treme=.25), fim=-.02), J(REC(), Preto(q.dur - .22, q.dur - .04))
@plano(t1(5) + .45, ABRE[0])
def um_segundo(q): return t_um_segundo(q)
# ================================================================ 1. O MAIOR FOGUETE DO MUNDO
@plano(ABRE[1], p(7, 'maior') - .22)
def apresenta(q):
    ts = q.t(7, 'starship'); return c_base_manha(q), J(REC(), grande('STARSHIP', 1400, 330, ts - .02, 99, 170))
@plano(p(7, 'maior') - .22, p(7, 'cento') - .12)
def pilha_real(q): return Foto('f16_pilha', q.dur, (.5, .62, 1.0), (.5, .30, 1.10)), FOTO(CC['pilha'])
@plano(p(7, 'cento') - .12, FI(7))
def campo(q):
    tc = q.t(7, 'coloca'); tp = q.t(7, 'pe'); ts = q.t(7, 'sobra'); s = c_campo(q, tc - .55, tp + .25, ts); pj = proj3(None); k = s.pts; f1 = np.array(k['f1']); return s, J(REC(), Medida(pj, k['f0'], k['f1'], '124 m', .10, lado=-1, tam=84), Medida(pj, k['c0'], k['c1'], '105 m', tp + .35, lado=1, tam=84, co=NE_), Aponta(lambda t: pj(f1 - (0, 8, 0), t), 'SOBROU FOGUETE', 150, -58, ts - .05, co=AM, tam=46))
@plano(FI(7), p(8, 'trinta') - .12)
def duas(q):
    ts = q.t(8, 'duas'); te = q.t(8, 'embaixo'); X, Zz = GRAMA; pj = proj3(None); return c_duas(q, ts - .2), J(REC(), Aponta(lambda t: pj((X, 260 + 20, Zz), t), 'SUPER HEAVY · 72 m', 260, 60, te, co=AM, tam=56), Aponta(lambda t: pj((X, 260 + 72.3 + 13 + 26, Zz), t), 'NAVE · 52 m', -230, -20, ts + .5, co=NE_, tam=56))
@plano(p(8, 'trinta') - .12, p(8, 'cima') - .28, 60)
def motores33(q):
    te = q.t(8, 'empurrar'); a = .10; return c_motores(q, [(a + .25, 3), (a + .65, 13), (a + 1.15, 33)], te - .05), J(REC(), G.Contador(1560, 420, a, 1.15, 0, 33, tam=300), Pop(G.titulo('MOTORES', 92), 1560, 620, a + .4), grande('EMPURRAR!', 1500, 800, te - .02, 99, 110, '#ffffff'))
@plano(p(8, 'cima') - .28, FI(8))
def nome(q):
    tt = q.t(8, 'tambem'); tc = q.t(8, 'criatividade'); b = c_nave_sozinha(q, Cam((0, (52, 356, 66), (-16, 356, 0), 43), (q.dur + .1, (48, 352, 62), (-15, 355.5, 0), 43))); a, _ = (t_ombros(q, b, tc + .7, 'neutro', .68, 31, vira=-12, ini=tc - .35), 0); return a, J(REC(), ET('O FOGUETE INTEIRO: STARSHIP', 560, 150, .45, 99, AM, '#1b2350', 50), ET('SÓ A NAVE: STARSHIP', 560, 260, tt + .1, 99, NE_, '#0f1738', 50))
@plano(FI(8), p(9, 'proporcionalmente') - .12)
def parede(q):
    ti = q.t(9, 'aco'); tq = q.t(9, 'quatro'); return c_parede(q, ti - .1), J(REC(), ET('AÇO INOX', 480, 180, ti - .02, tq + .6, '#ffffff', '#1b2350', 70, giro=-2), grande('4 mm', 960, 300, tq + .35, 99, 230))
@plano(p(9, 'proporcionalmente') - .12, p(9, 'uma', 2) - .10)
def latinha(q):
    s = c_lata(q); X0, Z0 = PATIO; pj = proj3(None); tl = q.t(9, 'latinha'); return s, J(REC(), Aponta(lambda t: pj((X0 + 5, 3.2, Z0 + 8.4), t), 'STARSHIP: 4 mm', 30, -190, .5, co=AM, tam=54), Aponta(lambda t: pj((X0 - 14, 12, Z0 + 2.4), t), 'LATINHA DESSE TAMANHO: ~14 mm', 110, -170, 1.9, co=NE_, tam=46))
@plano(p(9, 'uma', 2) - .10, FI(9))
def cinco_mil(q): return c_base_manha(q, Cam((0, (70, 14, 84), (-3, 46, 0), 54), (q.dur + .1, (62, 11, 74), (-3, 50, 0), 54)), TARDE, .5, (58, 58)), J(REC(), grande('5 MIL TONELADAS', 1230, 800, q.t(9, 'cinco') - .02, 99, 116))
@plano(FI(9), p(10, 'desde') - .10)
def problema(q): return c_descarta(q, 99, 99), REC()
@plano(p(10, 'desde') - .10, p(10, 'todo') - .10)
def sputnik(q): return Foto('sputnik', q.dur, (.5, .36, 1.0), (.5, .36, 1.07)), J(FOTO('réplica do Sputnik 1 · NASA'), grande('1957', 520, 760, .15, 99, 230))
@plano(p(10, 'todo') - .10, p(10, 'ate') - .10)
def joga_fora(q):
    tj = q.t(10, 'jogou'); tt = q.t(10, 'todos'); return c_descarta(q, tj - .1, tj), J(REC(), G.Carimbo('TODOS', 1400, 640, tt - .02, tam=190))
@plano(p(10, 'ate') - .10, FI(10))
def tanque(q):
    tl = q.t(10, 'aquele'); return Corta((0, Foto('tanque_a', tl, (.5, .5, 1.13), (.5, .5, 1.24))), (tl - .1, Foto('tanque_b', q.dur - tl + .1, (.5, .5, 1.24), (.5, .5, 1.13)))), J(FOTO('ônibus espacial, 1997 · NASA'), G.Carimbo('LIXO', 1450, 700, q.t(10, 'lixo') - .02, tam=190))
@plano(FI(10), p(11, 'quanto') + .12)
def empurra(q): return t_aviao1(q)
@plano(p(11, 'quanto') + .12, FI(11))
def preco(q): return t_preco(q)
@plano(FI(11), p(12, 'mas') - .12)
def falcon(q):
    m_ = q.t(12, 'devolve'); return Corta((0, Foto('f9_pouso_a', m_, (.5, .5, 1.0), (.5, .5, 1.1))), (m_ - .3, Foto('f9_pouso_b', q.dur - m_ + .3, (.5, .55, 1.12), (.5, .5, 1.0)))), J(FOTO('Falcon 9, 21/12/2015 · SpaceX · CC0'), MarcaV(True, 1650, 800, q.t(12, 'baixo') - .02))
@plano(p(12, 'mas') - .12, p(12, 'faltava') - .12)
def queima(q): return c_queima(q), J(REC(), MarcaV(False, 1650, 800, q.t(12, 'perde') - .02))
@plano(p(12, 'faltava') - .12, FI(12))
def tudo(q):
    ta = q.t(12, 'tudo'); tb = q.t(12, 'tudo', 2); X, Zz = GRAMA; pj = proj3(None); return c_duas(q, -2), J(REC(), MarcaV(True, 700, 700, ta - .02, h=150), MarcaV(True, 700, 300, ta + .22, h=150), grande('TUDO!', 1460, 540, tb - .02, 99, 230))
# ================================================================ 2. A TORRE
@plano(FI(12), p(13, 'entao') - .12)
def sem_perna(q):
    s = c_sem_perna(q); return s, J(REC(), Pernas((-430, s.y0, -330), q.t(13, 'perna') - .55, q.t(13, 'perna', 2) + 2.2), ET('PERNA = PESO', 1450, 300, q.t(13, 'pesa') - .05, 99, VM, '#ffffff', 66, '#ffffff', 2), ET('MENOS CARGA', 1450, 430, q.t(13, 'menos') - .05, 99, '#ffffff', '#1b2350', 60, giro=-1))
@plano(p(13, 'entao') - .12, FI(13), 60)
def torre_pega(q):
    tp = q.t(13, 'pega'); return c_torre_pega(q, tp + .05), J(REC(), grande('A TORRE PEGA', 960, 850, tp - .02, 99, 130))
@plano(FI(13), p(14, 'depois') - .12)
def recado(q):
    tk = q.t(14, 'contou'); cd = cartao_msg(('Elon Musk', '30 de dezembro de 2020'), ('“Vamos tentar pegar o Super Heavy', 'com o braço da torre de lançamento...”'), 'Resposta a um fã no Twitter · tradução livre'); te = q.t(14, 'pegar'); return Borra(c_torre_pega(q, te + 1.1), 3.2, .62), J(Pop(cd, 960, 430, .12, 99, -1.2, esc=1.28), ET('PEGAR O FOGUETE NO AR', 960, 830, te - .05, 99, AM, '#1b2350', 70, giro=-1.5))
@plano(p(14, 'depois') - .12, FI(14))
def hashi(q): return t_hashi(q)
@plano(FI(14), p(15, 'e os') - .10 if False else p(15, 'bracos') - .40)
def mechazilla(q): return Foto('f05_mechazilla', q.dur, (.5, .55, 1.0), (.5, .42, 1.22)), J(FOTO('voo 5 · ' + CC['jurv']), grande('MECHAZILLA', 960, 840, q.t(15, 'mec') - .02, 99, 150))
@plano(p(15, 'bracos') - .40, p(15, 'guindaste') - .28)
def guindaste(q): return c_guindaste(q, q.dur - .2), REC()
@plano(p(15, 'guindaste') - .28, FI(15))
def goleiro(q):
    tg = q.t(15, 'goleiro'); a = c_pendurada(q, 'nave', 40., Cam((0, (70, 84, 84), (-6, 84, 0), 44), (q.dur + .1, (66, 86, 80), (-6, 84, 0), 43))); b = c_captura_nave(q, -2.2, Cam((0, (58, 92, 56), (-3, 96, 0), 46), (q.dur + .1, (54, 94, 52), (-3, 96, 0), 45))); return Dividida(a, b, dxa=-330, dxb=330, t0=tg - .35), J(REC(), ET('GUINDASTE', 470, 860, .1, 99, AM, '#1b2350', 72, giro=-2), ET('GOLEIRO', 1450, 860, tg - .02, 99, VD, '#ffffff', 72, '#ffffff', 2))
@plano(FI(15), FI(16))
def starbase(q):
    tn = q.t(16, 'nome') - .35; ts = q.t(16, 'starbase'); return Corta((0, Foto('starbase_b', tn, (.50, .5, 1.0), (.56, .52, 1.12))), (tn, Foto('starbase_a', q.dur - tn, (.5, .62, 1.0), (.60, .82, 1.45)))), J(FOTO('Starbase, 2021 · Alexander Hatley · CC BY 2.0'), ET('CIDADE DESDE MAIO DE 2025', 960, 170, q.t(16, 'virou') - .02, tn - .05, '#ffffff', '#1b2350', 60), grande('STARBASE, TEXAS', 960, 330, ts - .05, 99, 130))
# ================================================================ 3. ERRANDO COM ESTILO
@plano(FI(16), FI(17))
def loucura(q): return Video('v01_matamoros', 1.4, q.dur), REAL(CC['mata'])
@plano(FI(17), p(18, 'abriu') - .15)
def voo1(q): return Video('v01_matamoros', 23.2, q.dur, recorte=lambda t: (.30, .40 - .012 * t, 1.75)), J(REAL(CC['mata']), faixa('VOO 1', '20 de abril de 2023', .1))
@plano(p(18, 'abriu') - .15, p(18, 'subiu') - .10)
def cratera(q): return c_cratera(q), J(REC(), faixa('VOO 1', '20 de abril de 2023', 0.), ET('CRATERA', 1500, 300, q.t(18, 'cratera') - .02, 99, VM, '#ffffff', 84, '#ffffff', 2))
@plano(p(18, 'subiu') - .10, FI(18))
def explodiu1(q):
    a, b = q.t(18, 'rodopiou') - .08, q.t(18, 'explodiu') - .10; z = (.5, .56, 1.14)
    return Corta((0, Video('v01_wb57_0', 97., a, 1.4, z)), (a, Video('v01_wb57_0', 270.6, b - a + .1, 6.5, z)), (b, Video('v01_wb57_0', 295.9, q.dur - b, 1.6, z))), REAL('Voo 1, filmado de um avião · NASA')
@plano(FI(18), p(19, 'voo', 2) - .10)
def voo2(q): return Video('v02_aerostat', 15.2, q.dur, recorte=(.5, .5, 1.03)), J(REAL('Voo 2 · guarda de fronteira dos EUA (CBP)'), faixa('VOO 2', '18 de novembro de 2023', .1))
@plano(p(19, 'voo', 2) - .10, p(19, 'mas') - .10)
def voo3(q): return Video('v03_decola', 84.6, q.dur, con=1.38), J(REAL(CC['jack']), faixa('VOO 3', '14 de março de 2024', .1))
@plano(p(19, 'mas') - .10, p(19, 'voo', 3) - .10)
def desmancha(q): return c_desmancha(q, q.t(19, 'desmanchou') + .1), REC()
@plano(p(19, 'voo', 3) - .10, FI(19))
def treino(q):
    tm = q.t(19, 'mar'); return Dividida(c_amerissa(q, 'sh', -3.6), c_amerissa(q, 'nave', -3.6), dxa=-430, dxb=430, t0=0), J(REC(), faixa('VOO 4', '6 de junho de 2024', .1), G.Carimbo('TREINO', 960, 560, q.t(19, 'treino') - .02, tam=180, co='#1f9a5b'))
@plano(FI(19), FI(20, -.05))
def voo5(q): return Video('v05_toal', 3.4, q.dur), J(REAL(CC['toal']), faixa('VOO 5', '13 de outubro de 2024', .1), ET('1ª TENTATIVA', 1450, 830, q.t(20, 'primeira') - .02, 99, AM, '#1b2350', 66, giro=2))
@plano(FI(20, -.05), t0(21) - .15)
def pega5(q): a = 3.6; return Corta((0, Video('v05_toal', 35.4, a)), (a, Video('v05_aerostat', 78.9, q.dur - a, 1.55, (.56, .52, 1.10)))), J(REAL(CC['toal'], 0, a), REAL('Voo 5 · guarda de fronteira dos EUA (CBP) · acelerado', a))
@plano(t0(21) - .15, p(21, 'so') - .12)
def primeira(q): return Foto('f05_pousa', q.dur, (.5, .5, 1.05), (.5, .5, 1.2)), J(FOTO('voo 5 · ' + CC['jurv']), grande('DE PRIMEIRA!', 960, 830, .15, 99, 150))
@plano(p(21, 'so') - .12, p(21, 'elon') - .30)
def segredo(q):
    tv, tb = q.t(21, 'vazou'), q.t(21, 'besta'); c = cl((0, (.42, 1.04, 2.9), (.40, 1.02, 0), 29), (tb - .3, (.36, 1.05, 2.5), (.38, 1.05, 0), 29), (q.dur + .1, (.34, 1.06, 2.3), (.36, 1.06, 0), 29)); a = eu(q, (0, 0), 10, c, 'calmo', 71, [(0, ESPANTO), (tv + .2, IRONIA), (tb - .2, dict(BRW_Fun=.7, MTH_Sorriso=.9, EYE_Close_R=.0))], [P.cochicha(tv - .35, tb - .2, 'right'), P.ombros(tb - .1, tb + 1.3)]); return Toon(Plano(lugar('estudio'), [a], c, q.dur, **INTERNO)), J(ET('VAZOU UM SEGREDO', 1330, 300, q.t(21, 'segredo') - .05, 99, VM, '#ffffff', 74, '#ffffff', 2))
@plano(p(21, 'elon') - .30, FI(21, .15))
def jogo(q):
    tv = q.t(21, 'video'); ta = q.t(21, 'audio'); return Jogo(), J(selo('ILUSTRAÇÃO', 'dra'), ET('ELE JOGANDO', 480, 170, tv, 99, '#ffffff', '#1b2350', 64, giro=-2), ET('E A REUNIÃO NO FUNDO', 1290, 170, ta - .1, 99, VM, '#ffffff', 64, '#ffffff', 1.5), OndaAudio(ta - .15))
@plano(FI(21, .15), FI(22, .30))
def engenheiro(q): f, o = t_engenheiro(q); return f, J(o, Janela(Foto('f05_aproxima', q.dur, (.55, .30, 1.0), (.50, .42, 1.12)), 1480, 480, 720, q.t(22, 'um') - .2, 99, 'FOTO REAL: VOO 5 · STEVE JURVETSON'))
@plano(FI(22, .30), FI(23))
def guarda(q):
    c = cl((0, (.30, 1.02, 2.9), (.40, 1.03, 0), 29), (q.dur + .1, (.30, 1.04, 2.6), (.38, 1.05, 0), 29)); tg = q.t(23, 'guarda'); a = eu(q, (-.10, 0), 10, c, 'firme', 22, [(0, ESPANTO), (tg, IRONIA)], [P.dedo(.1, tg + 1.6, 'right', 'apontar', bate=[q.t(23, 'segundo')])]); return Sobre(Fundo((16, 10, 40), (60, 24, 70)), Plano(None, [a], c, q.dur, **INTERNO)), J(Crono(1330, 440, lambda t: 1., .05, 99, 250, 2, rot='SEGUNDO', borda=AM), ET('GUARDA ESSE NÚMERO', 1330, 760, tg - .02, 99, AM, '#1b2350', 56, giro=-2))
@plano(FI(23), p(24, 'uma') - .12)
def voo6(q): a = q.t(24, 'voo') + .9; return Corta((0, Video('sat_v06', .9, a, 1.25)), (a, Foto('f06_iss', q.dur - a, (.52, .30, 1.35), (.52, .55, 1.0)))), J(REAL('Voo 6 visto por satélite · CSU/CIRA e NOAA', 0, a), FOTO('voo 6 visto da estação espacial · NASA/Don Pettit', a), faixa('VOO 6', '19 de novembro de 2024', q.t(24, 'voo') - .05))
@plano(p(24, 'uma') - .12, p(24, 'de', 2) - .10)
def banana(q): return t_banana(q)
@plano(p(24, 'de', 2) - .10, FI(24))
def banana_real(q): return Foto('f06_banana', q.dur, (.42, .5, 1.05), (.40, .52, 1.16)), FOTO('lembranças do voo 6 · Steve Jurvetson · CC BY 2.0')
@plano(FI(24), FI(25))
def quatro(q):
    a, b = q.t(25, 'tres'), q.t(25, 'quarta'); return Quatro([(c_desmancha(q, .9), 'VOO 7', '16/01/2025 · recriação em 3D', a - .1, (.5, .5, 1.)), (Foto('f08_iss', 9., (.5, .5, 1.0), (.5, .5, 1.2)), 'VOO 8', '06/03/2025 · foto real, NASA/Don Pettit', a + .45, (.5, .5, 1.)), (c_desmancha(q, 2.1, Cam((0, (-74, 30, -58), (-6, 0, 0), 46), (q.dur + .1, (-88, 34, -50), (-20, 0, 0), 47), treme=.4), 21, (-.62, .30, -.60)), 'VOO 9', '27/05/2025 · recriação em 3D', a + 1.0, (.5, .5, 1.)), (c_no_chao(q, 1.2), 'NAVE 36, AINDA NO CHÃO', '18/06/2025 · recriação em 3D', b - .1, (.5, .5, 1.))]), grande('2025', 960, 520, .10, a - .12, 330)
@plano(FI(25), FI(26))
def desliga(q):
    td = q.t(26, 'desligaram'); tp = q.t(26, 'proposito'); to = q.t(26, 'outro'); tg = q.t(26, 'guarda'); g = np.zeros(33); g[:13] = 1
    def e(t):
        v = g.copy()
        if t > td + .5: v[0] = 3
        return v
    c = cl((0, (0, 1.02, 3.4), (0, 1.0, 0), 30), (q.dur + .1, (0, 1.03, 3.2), (0, 1.0, 0), 30)); a = eu(q, (-.72, 0), 14, c, 'neutro', 32, [(0, SOR), (td, DUVIDA), (tp, IRONIA), (tg, PISCA), (tg + .5, IRONIA)], [P.aponta(td + .2, tp + .6, 'left', (1.2, 1.1, .6), .33), P.dedo(tg - .1, 99, 'right', 'apontar')]); b = c_amerissa(q, 'sh', -10.2); return Sobre(b, Plano(None, [a], c, q.dur, **INTERNO)), J(REC(), faixa('VOO 10', '26 de agosto de 2025', .1), Motores(e, 1430, 470, 250, .3, titulo='SUPER HEAVY FREANDO', pulsa=(0,)), ET('DESLIGADO DE PROPÓSITO', 1430, 850, tp - .05, 99, AM, '#1b2350', 50, giro=-1.5))
# ================================================================ 4. MEIO MILAGRE
@plano(FI(26), p(27, 'nave') - .30)
def voo15(q): return c_decola(q, .8, Cam((0, (-250, 14, 330), (-4, 92, 0), 44), (3.2, (-262, 16, 340), (0, 150, 0), 46), (q.dur + .1, (-276, 18, 356), (8, 330, 0), 48), treme=0), .4, n=1100, segue=1.), J(REC(), faixa('VOO 15', '14 de novembro de 2026', q.t(27, 'novembro') - .05), ET('PLANO: PEGAR AS DUAS PARTES', 960, 850, q.t(27, 'pegar') - .05, 99, AM, '#1b2350', 60, giro=-1))
@plano(p(27, 'nave') - .30, p(27, 'voltou') - .20)
def orbita15(q): return c_nave_orbita(q, lat=8, lon=-60), J(REC(), ET('QUASE 1 DIA EM ÓRBITA', 960, 860, q.t(27, 'passou') - .05, 99, NE_, '#0f1738', 60, giro=1))
@plano(p(27, 'voltou') - .20, FI(27), 60)
def nave15(q):
    tp = q.t(27, 'pegou'); return c_captura_nave(q, -tp - .1, Cam((0, (-70, 60, 96), (-4, 112, 0), 52), (tp, (-58, 74, 82), (-5, 94, 0), 50), (q.dur + .1, (-52, 82, 78), (-5, 92, 0), 49)), luz=TARDE), J(REC(), grande('INÉDITO', 1450, 800, q.t(27, 'ninguem') - .02, 99, 150))
@plano(FI(27), p(28, 'quem', 2) - .12)
def casco42(q): return c_casco42(q), J(REC(), ET('“NÃO ENTRE EM PÂNICO”', 520, 820, q.t(28, 'nao') - .05, 99, '#ffffff', '#1b2350', 56, giro=-1.5))
@plano(p(28, 'quem', 2) - .12, FI(28))
def toalha(q): return t_toalha(q, c_casco42(Q(q.a - 5.9, q.a - 5.9 + 6)) if False else c_nave_sozinha(q, Cam((0, (60, 356, 70), (-14, 356, 0), 41), (q.dur + .1, (56, 354, 66), (-13, 355.5, 0), 41))))
@plano(FI(28), FI(29), 60)
def desvia(q):
    tc = q.t(29, 'curto'); td = q.t(29, 'desviou'); te = q.t(29, 'destruido'); nv = lambda t: float(rampa(t, (0, .42), (tc, .20), (te, .03))); return c_desvia(q, td, te + .25), J(REC(), Tanque(nv, 1600, 190, .3, te + .2), ET('DESVIO PARA O MAR', 640, 170, td - .02, te, AM, '#1b2350', 62, giro=-1.5))
@plano(FI(29), p(30, 'e', 1) - .10)
def meio(q): return c_pendurada(q, 'nave', 24., Cam((0, (84, 50, 96), (-4, 86, 0), 46), (q.dur + .1, (80, 52, 92), (-4, 86, 0), 45)), TARDE), J(REC(), grande('MEIO MILAGRE', 1290, 770, .12, 99, 124))
@plano(p(30, 'e', 1) - .10, p(30, 'quanto') - .12)
def conserto(q):
    tl = q.t(30, 'levar'); td = q.t(30, 'desligar'); return Fundo(), J(ET('O CONSERTO DO VOO 16', 960, 150, .12, 99, '#ffffff', '#1b2350', 60, giro=-1), Fileira(.35, tl + .55), ET('−2 SATÉLITES = MAIS LEVE', 960, 874, tl + 1.0, td - .1, '#ffffff', '#1b2350', 52), ET('MOTORES DESLIGAM MAIS CEDO', 960, 874, td, 99, AM, '#1b2350', 56, giro=-1))
@plano(p(30, 'quanto') - .12, FI(31, .45))
def dois_tempos(q): return Fundo((10, 12, 36), (40, 24, 74)), DoisTempos(.35, q.t(31, 'voo', 2) - .1, q.t(31, 'um') - .02, q.t(31, 'dezenove') + .25, q.t(31, 'dezoito') + .20)
# ================================================================ 5. EMOCAO GARANTIDA
@plano(FI(31, .45), FI(32))
def espera(q):
    tv = q.t(32, 'vazamento'); tp = q.t(32, 'para'); f = q.t(32, 'faltando'); return c_espera(q), J(REC(), faixa('TENTATIVA 1', '20 de dezembro de 2026', q.t(32, 'vinte') - .05, 99), Relogio(lambda t: -1254 - max(0., tp - t), [(0, 'CONTAGEM CORRENDO'), (tp, 'PARADA: VAZAMENTO NO CHÃO')], .3), ET('FICA PRA AMANHÃ', 1400, 800, q.t(32, 'fica') - .02, 99, VM, '#ffffff', 66, '#ffffff', 2))
@plano(FI(32), FI(33))
def onze(q):
    to = q.t(33, 'onze'); return Corta((0, c_base_manha(q, Cam((0, (120, 30, 150), (-6, 80, 0), 48), (q.dur, (100, 34, 128), (-6, 80, 0), 48)), TARDE, .5)), (to - .15, Foto('f9_pouso_c', q.dur - to + .2, (.5, .62, 1.0), (.5, .70, 1.12)))), J(REC(0, to - .2), FOTO('SpaceX · CC0', to), Pop(G.folha('DEZEMBRO', '21', '2026', w=330, h=370), 340, 330, .2, 99, -3), Pop(G.folha('DEZEMBRO', '21', '2015', w=330, h=370), 1560, 760, to + .1, 99, 3), ET('1º POUSO DE UM FALCON 9', 760, 860, q.t(33, 'pousou') - .02, 99, AM, '#1b2350', 54, giro=-1))
@plano(FI(33), FI(34, .10))
def garantida(q):
    te = q.t(34, 'emocao'); return Sobre(Fundo(), Plano(None, [], cl((0, (0, 1, 3), (0, 1, 0), 30), (9, (0, 1, 3), (0, 1, 0), 30)), 1.), ini=99), J(Contagem(te - .25), ET('EMOÇÃO GARANTIDA', 960, 868, te + .15, 99, VM, '#ffffff', 76, '#ffffff', -2))
TD = t1(34) + .10        # comeca a sequencia da decolagem
@plano(TD, TD + 3.0, 60)
def ignicao(q): return c_decola(q, -3.15, Cam((0, (100, 17, 122), (-4, 47, 0), 42), (q.dur + .1, (104, 15, 127), (-4, 44, 0), 42), treme=0), 1.2, n=1300), J(REC(), Relogio(lambda t: -3.15 + t, [(0, 'IGNIÇÃO')], .1))
@plano(TD + 6.5, t0(35) - .10, 60)
def passa(q): return c_decola(q, 3.35, Cam((0, (62, 60, 74), (-1, 78, 0), 52), (q.dur + .1, (68, 66, 82), (3, 112, 0), 55), treme=0), 1.0), J(REC(), Relogio(lambda t: 3.35 + t, [(0, 'DECOLAGEM')], 0.))
@plano(TD + 3.0, TD + 6.5, 60)
def decolagem(q): return c_decola(q, -.15, Cam((0, (186, 6, 210), (-4, 66, 0), 42), (q.dur + .1, (194, 6, 220), (-2, 88, 0), 43), treme=0), .8), J(REC(), Relogio(lambda t: -.15 + t, [(0, 'DECOLAGEM')], 0.))
@plano(t0(35) - .10, p(35, 'saturno') - .55)
def subida(q): return c_subida(q), J(REC(), grande('33 MOTORES', 1420, 780, q.t(35, 'trinta') - .02, q.t(35, 'mais') - .05, 130), Relogio(lambda t: 24 + t, [(0, 'SUBINDO')]))
@plano(p(35, 'saturno') - .55, p(35, 'dentro') - .32)
def saturno(q): return Foto('saturno', q.dur, (.5, .45, 1.0), (.5, .35, 1.12)), J(FOTO('Saturno 5, 1969 · NASA'), Forca(.15, .8))
@plano(p(35, 'dentro') - .32, FI(35, .35))
def titanic(q): return FundoDoMar(.1, q.t(35, 'metros' if False else 'meio') + .2, q.t(35, 'quase') + .1), J(ET('PRESSÃO DENTRO DO MOTOR', 780, 120, .3, 99, AM, '#1b2350', 52))
@plano(FI(35, .35), p(36, 'e', 2) - .10 if False else p(36, 'chama') - .12, 60)
def separa(q):
    tl = q.t(36, 'liga'); return c_separa(q, tl + .5), J(REC(), Relogio(lambda t: 140 + t - tl - .5, [(0, 'MOTORES DE BAIXO DESLIGAM'), (tl + .4, 'SEPARAÇÃO A QUENTE')], 0.))
@plano(p(36, 'chama') - .12, FI(36, .45), 60)
def sopra(q):
    ts = q.t(36, 'sopra'); ta = q.t(36, 'amizade'); return c_separa(q, ts + .1, Cam((0, (34, -8, 40), (2, 2, 0), 50), (ts + .1, (30, -6, 36), (2, 2, 0), 50), (ts + 1.8, (40, 2, 50), (0, -4, 0), 50), (q.dur + .1, (62, 12, 84), (-14, -24, 0), 50), treme=.5)), J(REC(), ET('SEPARAÇÃO A QUENTE', 960, 160, .15, ts + .6, AM, '#1b2350', 66), ET('AMIZADE É ISSO', 960, 860, ta - .02, 99, '#ffffff', '#1b2350', 66, giro=-2), Janela(Video('v02_nasa', 167.9, 4., 1., lambda x: (.505 - .004 * x, .52, 2.7)), 420, 560, 640, .55, ta - .15, 'DE VERDADE: VOO 2 · NASA'))
@plano(FI(36, .45), FI(37, 1.10), 60)
def cambalhota(q):
    tr = q.t(37, 'religa'); pj = proj3(None); return c_cambalhota(q, tr), J(REC(), Aponta(lambda t: pj((150 + 46 * t - 6, 96 + 30 * t, -150 - 60 * t), t), 'NAVE', -200, 40, .5, 3.4, NE_, 48), ET('CAMBALHOTA', 520, 850, q.t(37, 'cambalhota') - .05, tr - .1, AM, '#1b2350', 66, giro=-3), Relogio(lambda t: 145 + t, [(0, 'NAVE SEGUE PRO ESPAÇO'), (tr, 'VOLTA PARA CASA')], q.dur - 3. if False else 99))
@plano(FI(37, 1.10), FI(38, .45), 60)
def queda(q):
    pj = proj3(None); tt = q.t(38, 'torre'); return c_queda_sh(q, -25.2 - q.dur), J(REC(), Mira(lambda t: pj((0, 40, 0), t), 'TORRE', tt - 1.2, r=46), ET('24 ANDARES', 480, 830, q.t(38, 'vinte') - .02, tt - .2, AM, '#1b2350', 70, giro=-2))
def _m16(falha=0):
    def e(t): g = np.zeros(33); g[:13] = 1; g[0] = 2 if falha is not None and t >= falha else 1; return g
    return e
TC = t0(41) - .55          # instante da captura do Super Heavy
@plano(FI(38, .45), p(39, 'e nao') if False else p(39, 'era') - .30, 60)
def freia(q):
    tz = q.t(39, 'doze'); return c_captura_sh(q, q.a - TC, tele_sh((330, 9, 420)), fogo=.55), J(REC(), Relogio(lambda t: 389 + (q.a + t - TC), [(0, 'MOTORES PARA FREAR')], 0.), Motores(_m16(tz - .5), 1590, 400, 200, q.t(39, 'motores') - .3, titulo='SUPER HEAVY', pulsa=(0,)), ET('12 DE 13', 1590, 720, tz - .02, 99, VM, '#ffffff', 66, '#ffffff'))
@plano(p(39, 'era') - .30, FI(39, .30))
def do_meio(q):
    return Fundo((10, 12, 36), (52, 22, 60)), J(Motores(_m16(0), 560, 455, 330, 0., titulo='', pulsa=(0, 1, 2)), ET('FALHOU UM DO MEIO', 1390, 330, q.t(39, 'meio') - .05, 99, VM, '#ffffff', 72, '#ffffff', -1.5), Aponta(lambda t: (560 + VM33[0][0] * 330, 455 + VM33[0][1] * 330), 'SEGURAM O FOGUETE NO FINAL', 400, 130, q.t(39, 'seguram') - .05, co=AM, tam=48))
@plano(FI(39, .30), p(40, 'outro') - .12)
def lembra(q):
    g = np.zeros(33); g[:13] = 1; h = g.copy(); g[0] = 3; h[0] = 2; ts = q.t(40, 'era'); return Fundo(), J(Motores(lambda t: g, 560, 450, 270, .05, titulo='VOO 10: DE PROPÓSITO', pulsa=(0,)), Motores(lambda t: h, 1360, 450, 270, ts - .1, titulo='VOO 16: PANE DE VERDADE', pulsa=(0,)), ET('JÁ TINHA ENSAIADO', 960, 856, q.t(40, 'ensaiado') - .05, 99, VD, '#ffffff', 70, '#ffffff', -1.5))
@plano(p(40, 'outro') - .12, TC - 2.6, 60)
def assumiu(q): return c_captura_sh(q, q.a - TC, Cam((0, (96, 44, 118), (8, 132, 0), 56), (q.dur + .1, (88, 50, 108), (0, 112, 0), 55))), J(REC(), Relogio(lambda t: 389 + (q.a + t - TC), [(0, 'OUTRO MOTOR ASSUMIU')], 0.))
@plano(TC - 2.6, t0(41) + .95, 60)
def pega16(q): return c_captura_sh(q, -2.6, Cam((0, (46, 92, 40), (-3, 98, 0), 58), (2.6, (40, 96, 34), (-4, 98, 0), 57), (q.dur + .1, (44, 98, 38), (-4, 96, 0), 57)), treme=.5), J(REC(), grande('PEGARAM!', 960, 830, q.t(41, 'pegaram') - .02, 99, 190))
@plano(t0(41) + .95, p(41, 'e o') if False else p(41, 'tempo') - .45)
def pendurado(q): return c_captura_sh(q, 1.6, Cam((0, (110, 40, 150), (-4, 84, 0), 46), (q.dur + .1, (128, 62, 168), (-4, 84, 0), 45))), J(REC(), Relogio(lambda t: 389, [(0, 'SUPER HEAVY NA TORRE')], .1), ET('6 min 29 s', 1450, 780, q.t(41, 'seis') - .02, 99, AM, '#1b2350', 90, giro=2))
@plano(p(41, 'tempo') - .45, FI(41, .40))
def miojos(q):
    b = c_captura_sh(q, 7.2, Cam((0, (128, 62, 168), (-4, 84, 0), 45), (q.dur + .1, (136, 74, 176), (-4, 84, 0), 44))); return t_ombros(q, b, q.t(41, 'dois') + .4, 'animado', -.75, 33), J(REC(), Miojos(q.t(41, 'dois') - .1, 1180, 760))
@plano(FI(41, .40), FI(42, .20))
def facil(q): return c_captura_sh(q, 14., Cam((0, (70, 60, 110), (-4, 100, 0), 48), (q.dur * .45, (66, 60, 104), (2, 128, -10), 50), (q.dur + .1, (60, 62, 96), (30, 260, -90), 52))), J(REC(), ET('E ESSA ERA A METADE FÁCIL', 960, 850, .35, 99, AM, '#1b2350', 66, giro=-1.5))
# ================================================================ 6. A LUZ NO CEU DO NORDESTE
@plano(FI(42, .20), FI(43, .30))
def rota(q):
    tv = q.t(43, 'vinte'); tp = q.t(43, 'passou'); g = Globo(cg((0, 16, -82, 9800, 60, -.24, 0.), (tv, 11, -72, 7600, 58, -.12, 0.), (tp, -1, -50, 5000, 56, -.03, 0.), (q.dur, -4, -45, 4100, 54, .0, .03)), noite=3.6, quando=lambda x: T0 + dt.timedelta(minutes=8 + 12.6 * suav(x / q.dur))); s_ = lambda t: float(rampa(t, (0, 20), (tv, 500), (tp + 1.0, 1236), (q.dur, 1250))); return g, J(selo('TRAJETO APROXIMADO', 'rec'), Trilha(g, s_), PontoG(g, 25.997, -97.155, 'TEXAS', -170, -90, .5, 99, NE_, 46), Relogio(s_, [(0, 'NAVE SUBINDO PARA A ÓRBITA')], .3), BrilhoNE(g, tp - .1), PontoG(g, -8.6, -38.9, 'NORDESTE', 230, 70, tp + .6, 99, AM, 58))
@plano(FI(43, .30), p(44, 'no') - .12)
def nordeste(q): return t_filmando(q), ET('O NORDESTE!', 960, 160, .15, 99, AM, '#1b2350', 84, giro=-1.5)
@plano(p(44, 'no') - .12, p(44, 'a', 2) - .12)
def sombra(q): return Sombra(q.t(44, 'chao') - .1, q.t(44, 'alto') - .1, q.t(44, 'batia') - .1, q.t(44, 'sol')), None
@plano(p(44, 'a', 2) - .12, FI(44, .30))
def brilhou(q): return c_leque(q, Cam((0, (-190, 52, -120), (-34, 2, 52), 47), (q.dur + .1, (-640, 170, -420), (-170, 14, 270), 52)), 21.9 * 60), J(REC(), ET('GÁS ILUMINADO PELO SOL', 960, 860, q.t(44, 'acendeu') - .02, 99, NE_, '#0f1738', 62, giro=-1))
@plano(FI(44, .30), p(45, 'ai') - .15, 60)
def ultimo(q): 
    tl = q.t(45, 'ligou'); return c_nave_orbita(q, motor=(tl, q.t(45, 'pronto') - .1), sol=(-.42, .30, .82), lat=-22, lon=-8, rumo=110), J(REC(), Relogio(lambda t: 1556 + max(0., min(20., (t - tl) * 8)), [(0, 'UM MOTOR, 20 SEGUNDOS')], 0.), ET('EM ÓRBITA!', 1400, 800, q.t(45, 'orbita') - .02, 99, VD, '#ffffff', 84, '#ffffff', 2))
@plano(p(45, 'ai') - .15, p(45, 'e tres') if False else p(45, 'tres') - .30)
def solta(q):
    ts = q.t(45, 'soltando'); return c_satelites(q, ts - .5, .62), J(REC(), G.Contador(1560, 300, ts, 3.2, 0, 24, tam=220), Pop(G.titulo('SATÉLITES', 74), 1560, 440, ts + .2))
@plano(p(45, 'tres') - .30, FI(45, .30))
def camera_sat(q):
    tf = q.t(45, 'fotografar'); return c_satelites(q, -14., .62, Cam((0, (26, -46, 34), (4, -4, 0), 40), (q.dur + .1, (34, -58, 44), (2, -2, 0), 38)), 24, sol=(.10, .45, .88)), J(REC(), Visor(.1, 99, 'CÂMERA DO SATÉLITE', True), Clique(tf, tf + 1.1, tf + 2.2, tf + 3.3), ET('PROCURANDO PEÇA FALTANDO', 960, 850, q.t(45, 'procurando') - .05, 99, '#ffffff', '#1b2350', 56))
@plano(FI(45, .30), p(46, 'nessa') - .15)
def voltas(q):
    s_ = lambda t: 1600 + (21.4 * 3600 - 1600) * suav(t / (q.dur - .3)); g = Globo(cg((0, 6, -28, 9500, 60), (q.dur, 12, -62, 9500, 60)), noite=3.2, quando=lambda x: T0 + dt.timedelta(seconds=s_(x))); return g, J(selo('TRAJETO APROXIMADO', 'rec'), Trilha(g, s_, 500., 60., larg=4), Relogio(s_, [(0, 'QUASE 22 HORAS GIRANDO')], .1), ET('26.000 km/h', 1530, 830, q.t(46, 'vinte', 2) - .05, 99, AM, '#1b2350', 80, giro=2))
@plano(p(46, 'nessa') - .15, FI(46, .30))
def sp_rio(q): return SPRio(q.t(46, 'sao') + .1, q.t(46, 'cinquenta') + .5), None
@plano(FI(46, .30), p(47, 'entao') - .15)
def ocupada(q): return c_pendurada(q, 'sh', 60., Cam((0, (120, 40, 140), (-4, 78, 0), 46), (q.dur + .1, (106, 46, 124), (-4, 80, 0), 45)), AMANHECE), J(REC(), ET('A ÚNICA TORRE QUE PEGA A NAVE', 960, 160, q.t(47, 'torre') - .05, 99, '#ffffff', '#1b2350', 54), G.Carimbo('OCUPADA', 1420, 700, q.t(47, 'ocupada') - .02, tam=150))
@plano(p(47, 'entao') - .15, p(47, 'igual') - .15)
def tira(q): d = q.dur; return c_manha_tira(q, .1, d * .34, d * .80, d * .86), J(REC(), ET('BRAÇOS LIVRES', 1420, 790, q.t(47, 'livres') - .05, 99, VD, '#ffffff', 70, '#ffffff', 2))
@plano(p(47, 'igual') - .15, FI(47, .35))
def restaurante(q): return t_restaurante(q)
# ================================================================ 7. DEZOITO SEGUNDOS
@plano(FI(47, .35), p(48, 'vira') - .15)
def do_outro_lado(q):
    ti = q.t(48, 'indico'); g = Globo(cg((0, 0, -40, 9000, 58), (q.t(48, 'outro') + .8, -14, 70, 7600, 56), (q.dur, -26, 72, 4200, 54)), noite=6.5, quando=T0 + dt.timedelta(hours=21, minutes=35)); s_ = lambda t: 21.59 * 3600 - 5400 + 5400 * suav((t + .3) / (q.dur - .3)); return g, J(selo('TRAJETO APROXIMADO', 'rec'), Trilha(g, s_, 21.59 * 3600 - 5400), faixa('22 DE DEZEMBRO', '15h50 em Brasília', q.t(48, 'vinte') - .05, 99), PontoG(g, -30, 71, 'OCEANO ÍNDICO', 150, -130, ti - .3, 99, NE_, 52))
@plano(p(48, 'vira') - .15, FI(48, .30), 60)
def desorbita(q):
    tl = q.t(48, 'liga'); return c_desorbita(q, tl + .1, q.t(48, 'separa') if False else q.dur - .6), J(REC(), Crono(1500, 290, lambda t: min(10., 10.01 * max(0., t - tl - .1) / (q.dur - .7 - tl - .1)), tl, 99, 170, 0, rot='SEGUNDOS', borda=AM), ET('EM ÓRBITA', 560, 850, q.t(48, 'orbita') - .05, q.t(48, 'caindo') - .1, VD, '#ffffff', 66, '#ffffff'), ET('CAINDO', 560, 850, q.t(48, 'caindo') - .02, 99, VM, '#ffffff', 80, '#ffffff', -3))
@plano(FI(48, .30), FI(49, .20))
def vira(q): return c_vira(q, q.dur - 1.6), J(REC(), ET('SÓ TEM VOLTA', 960, 850, q.t(49, 'so') - .02, 99, AM, '#1b2350', 76, giro=-2))
@plano(FI(49, .20), p(50, 'e') - .12, 60)
def fogo_a(q): return c_plasma(q, cams=Cam((0, (150, -40, 150), (-30, 4, 0), 50), (3.0, (96, -18, 104), (-14, 3, 0), 47), (q.dur + .1, (80, -14, 86), (-10, 2, 0), 46), treme=.4)), J(REC(), ET('MEIA HORA DEPOIS', 480, 170, q.t(50, 'meia') - .05, 99, AM, '#1b2350', 62, giro=-1.5))
@plano(p(50, 'e') - .12, FI(50, .30), 60)
def fogo_b(q): return c_plasma(q, cams=Cam((0, (-20, 34, 96), (-14, 0, 0), 46), (q.dur + .1, (24, 20, 84), (-10, 0, 0), 44), treme=.5), lat=22, lon=-148, forca=1.15, cal=1.05), J(REC(), ET('AR ESMAGADO VIRA FOGO', 960, 860, q.t(50, 'esmagado') - .05, 99, '#ff8a3a', '#1b0a10', 66, '#1b0a10', -1.5))
@plano(FI(50, .30), p(51, 'entre') - .15, 60)
def telhas(q): return c_telhas(q), J(REC(), grande('1.425 °C', 1450, 760, q.t(51, 'mil') - .02, 99, 180, '#ffb02e'))
@plano(p(51, 'entre') - .15, FI(51, .30), 60)
def telhas2(q): return c_telhas(q, (.62, .70)), J(REC(), G.Contador(1400, 700, q.t(51, 'dezenove') - .1, .9, 0, 19, tam=230, suf=' MIL'), Pop(G.titulo('PLACAS DE CERÂMICA', 66), 1400, 860, q.t(51, 'plaquinhas') - .05))
@plano(FI(51, .30), p(52, 'dessa') - .15, 60)
def aba24(q): return c_aba_2024(q), J(REC(), faixa('VOO 4', 'junho de 2024: a aba quase derreteu', q.t(52, 'dois') - .1, 99))
@plano(p(52, 'dessa') - .15, FI(52, .30))
def faltavam(q):
    s = c_duas_telhas(q); pj = proj3(None); d = q.dur; return s, J(REC(), Mira(lambda t: pj(s.alvo[0], t), '1', d * .30, d * .64, 90), Mira(lambda t: pj(s.alvo[1], t), '2', d * .84, 99, 90), grande('FALTAVAM 2', 1370, 830, q.t(52, 'duas') - .02, 99, 120))
@plano(FI(52, .30), FI(53, .35))
def malandragem(q): return MapaVolta(q.t(53, 'praia') + .1, q.t(53, 'cima') + .3, q.t(53, 'alguma') - .1, q.dur + 1.2), None
TB = t0(56) + .10 + 18.0       # captura da nave: 18 segundos depois de os motores acenderem
@plano(FI(53, .35), p(54, 'de', 1) - .12, 60)
def barriga_a(q): return c_barriga(q, -50.), REC()
@plano(p(54, 'de', 1) - .12, p(54, 'dezessete') - .15, 60)
def barriga_c(q): return c_barriga(q, -43., 1., lambda u, alvo=0: np.array([-58 + 8 * u, 30 - 4 * u, -40 + 10 * u]) if not alvo else np.array([6, -10, 4]), MEIODIA), J(REC(), ET('SEM MOTOR', 480, 850, q.t(54, 'sem') - .02, 99, VM, '#ffffff', 70, '#ffffff', -2))
@plano(p(54, 'dezessete') - .15, FI(54, .45), 60)
def barriga_b(q): return c_barriga(q, -34., 1., lambda u, alvo=0: np.array([-8 + 6 * u, 62, 44 - 8 * u]) if not alvo else np.array([0, -16, 0]), MEIODIA, (3, (700, 0))), J(REC(), ET('17 ANDARES DEITADOS NO AR', 960, 860, q.t(54, 'dezessete') + .1, 99, AM, '#1b2350', 60, giro=-1))
@plano(FI(54, .45), t0(56) - .05, 60)
def faltam(q): return c_barriga(q, q.a - TB, 1., lambda u, alvo=0: np.array([30, -26 + 4 * u, 66]) if not alvo else np.array([9, 6, 0]), MEIODIA), J(REC(), Crono(1620, 250, lambda t: 18., q.t(55, 'dezoito') - .1, 99, 150, 0, rot='SEGUNDOS', borda=AM))
CLK = lambda q, t0_=-1.: Crono(1620, 250, lambda t: min(18., max(0., TB - (q.a + t))), t0_, 99, 130, 1, rot='TEMPO REAL', borda=AM)
@plano(t0(56) - .05, t0(56) + 4.9, 60)
def acendem(q): return c_captura_nave(q, q.a - TB, Cam((0, (265, 1120 - 40, 210), (196, 1230, 24), 46), (1.6, (240, 900, 190), (170, 1010, 22), 46), (q.dur + .1, (190, 560, 170), (100, 640, 12), 46)) if False else _segue_nave((96, -34, 118), (74, -20, 104)), treme=.3), J(REC(), CLK(q))
def _segue_nave(a, b, fov=47):
    """camera que acompanha a nave caindo; a -> b e o afastamento"""
    def f(t, x, tr=0.):
        M = nave_cai(t.tempo - 60)[0]; c = (M @ np.array([0, 24, 0, 1.]))[:3]; u = min(1., x / 5.); o = c + mix(a, b, u); w = tr * np.array([sn(x * 23), sn(x * 31 + 1), 0]); o[1] = max(o[1], 3.); t.camera(o, c + w + (0, -3, 0), fov)
    return f
@plano(t0(56) + 4.9, t0(56) + 10.4, 60)
def endireita(q): return c_captura_nave(q, q.a - TB, Cam((0, (150, 8, 190), (66, 250, 12), 56), (2.6, (146, 9, 184), (22, 176, 6), 54), (q.dur + .1, (138, 12, 176), (4, 128, 0), 52)), treme=.35), J(REC(), CLK(q))
@plano(t0(56) + 10.4, TB - 3.4, 60)
def aproxima(q): return c_captura_nave(q, q.a - TB, Cam((0, (-58, 150, 66), (0, 118, 0), 56), (q.dur + .1, (-52, 138, 60), (-1, 104, 0), 54)), treme=.4), J(REC(), CLK(q))
@plano(TB - 3.4, t0(57) + 1.55, 60)
def pega_nave(q): return c_captura_nave(q, -3.4, Cam((0, (60, 78, 58), (-3, 102, 0), 56), (3.4, (50, 88, 46), (-4, 98, 0), 54), (q.dur + .1, (56, 92, 52), (-4, 96, 0), 53)), treme=.6), J(REC(), CLK(q), Clique(3.42), grande('AS DUAS!', 960, 830, q.t(57, 'as') - .02, 99, 200))
@plano(t0(57) + 1.55, FI(57, .60), 60)
def historia(q): return c_captura_nave(q, 1.9, Cam((0, (150, 40, 190), (-4, 84, 0), 44), (q.dur + .1, (172, 74, 214), (-4, 86, 0), 43))), J(REC(), grande('PELA PRIMEIRA VEZ\nNA HISTÓRIA', 1330, 690, q.t(57, 'pela') - .02, 99, 96))
@plano(FI(57, .60), p(58, 'aquela') - .15)
def quatro46(q): return c_pendurada(q, 'nave', 12., Cam((0, (96, 70, 104), (-4, 86, 0), 44), (q.dur + .1, (88, 76, 96), (-4, 88, 0), 43))), J(REC(), faixa('16h46 EM BRASÍLIA', '22 de dezembro de 2026', .2))
@plano(p(58, 'aquela') - .15, FI(58, .45))
def aquela_luz(q):
    tp = q.t(58, 'estava'); qa = Q(q.a, q.a + tp + .3); return Dividida(t_ceu_de_novo2(q), c_pendurada(q, 'nave', 18., Cam((0, (66, 84, 74), (-4, 90, 0), 44), (q.dur + .1, (56, 96, 64), (-4, 92, 0), 42))), dxa=-200, dxb=300, t0=tp - .25), J(REC(tp), G.Carimbo('INTEIRINHA', 1420, 760, q.t(58, 'inteirinha') - .02, tam=120, co='#1f9a5b'))
def t_ceu_de_novo2(q):
    c = cl((0, (0, .8, 6), (0, 3.7, -4), 44), (q.dur + .1, (0, .8, 6), (0, 3.8, -4), 42)); return ToonCeu(Plano(lugar('terreiro'), [], c, q.dur, **NOITE_R), LuzNoCeu(lambda t: (-12 + 1.2 * t, 29, 42, -20, 1.35)))
@plano(FI(58, .45), FI(59, .60))
def duas_plaquinhas(q):
    s = c_duas_telhas(q); pj = proj3(None); d = q.dur; return s, J(REC(), Mira(lambda t: pj(s.alvo[0], t), 'FALTOU UMA', d * .28, d * .64, 90), Mira(lambda t: pj(s.alvo[1], t), 'E OUTRA', d * .82, 99, 90))
# ================================================================ 8. E AGORA?
@plano(FI(59, .60), p(60, 'porque') + .10)
def importa(q): return t_importa(q)
@plano(p(60, 'porque') + .10, FI(60, .30))
def aviao2(q): return t_aviao2(q)
@plano(FI(60, .30), p(61, 'a nave') if False else p(61, 'nave') - .25)
def reusar(q): return c_pendurada(q, 'sh', 60., Cam((0, (110, 60, 130), (-4, 80, 0), 46), (q.dur + .1, (98, 66, 116), (-4, 82, 0), 45))), J(REC(), ET('PEGAR ≠ REUSAR', 960, 160, q.t(61, 'pegar') - .05, 99, '#ffffff', '#1b2350', 72), ET('SUPER HEAVY: JÁ REUSADO', 1330, 720, q.t(61, 'voou') - .1, 99, VD, '#ffffff', 56, '#ffffff'), MarcaV(True, 1330, 860, q.t(61, 'vez') - .1, h=130))
@plano(p(61, 'nave') - .25, FI(61, .30))
def ainda_nao(q): return c_pendurada(q, 'nave', 60., Cam((0, (104, 66, 118), (-4, 84, 0), 45), (q.dur + .1, (94, 72, 106), (-4, 86, 0), 44))), J(REC(), ET('NAVE: AINDA NÃO', 1330, 720, q.t(61, 'ainda') - .1, 99, VM, '#ffffff', 60, '#ffffff'), ET('PRÓXIMO TESTE', 1330, 860, q.t(61, 'proximo') - .05, 99, AM, '#1b2350', 60, giro=-2))
@plano(FI(61, .30), p(62, 'abastecer') - .15)
def novidade(q): return Foto('b24_vab_d', q.dur, (.50, .55, 1.0), (.54, .50, 1.14)), FOTO('Super Heavy na sede da NASA na Flórida, 17/12/2026 · NASA/John Kraus')
@plano(p(62, 'abastecer') - .15, FI(62, .35))
def abastece(q): return c_abastece(q), J(selo('ILUSTRAÇÃO DO PLANO', 'rec'), ET('ABASTECER NO ESPAÇO', 960, 860, q.t(62, 'abastecer') - .05, q.t(62, 'sem') - .1, AM, '#1b2350', 66, giro=-1), Aponta(lambda t: proj3(None)((260, 150, -520), t), 'LUA: META 2028', 260, 90, q.t(62, 'lua') - .1, co=NE_, tam=54))
@plano(FI(62, .35), p(63, 'e no') if False else p(63, 'fim') - .45)
def recapitula(q):   # de video em video, no ritmo da frase
    tc, te, tb, tr = q.t(63, 'cratera'), q.t(63, 'explosao'), q.t(63, 'banana'), q.t(63, 'reuniao'); return Corta((0, Video('v02_aerostat', 28.5, tc)), (tc - .1, c_cratera(Q(0, te - tc + .3))), (te - .1, Video('v01_wb57_0', 295.9, tb - te + .1, 1.6, (.5, .56, 1.14))), (tb - .1, t_banana_curta(tr - tb + .1)), (tr - .1, Jogo())), J(REAL('Voo 2 · CBP', -1, tc - .1), REC(tc - .1, te - .1), REAL('Voo 1 · NASA', te - .1, tb - .1), selo('ILUSTRAÇÃO', 'dra', tb - .1), ET('16 VOOS', 960, 160, .1, tc - .15, AM, '#1b2350', 90), OndaAudio(tr))
def t_banana_curta(d):
    bn = CS.banana(); c = cl((0, (.10, 1.10, 2.0), (0, 1.20, 0), 30), (d + .5, (0, 1.12, 1.8), (0, 1.20, 0), 29)); ex = lambda t, at: [CS.mexe(bn, (0, 1.12 + .04 * math.sin(t * 2), .10), ry=16 * math.sin(t * 1.4), rz=8 * math.sin(t * 1.6), esc=1.35)]; return Toon(Plano(lugar('compartimento'), [], c, d + .5, extras=ex, **INTERNO))
@plano(p(63, 'fim') - .45, FI(63, .45))
def diferenca(q):
    td = q.t(63, 'diferenca'); tm = q.t(63, 'mar'); th = q.t(63, 'historia'); tu = q.t(63, 'um'); a = c_desvia(Q(0, q.dur), -3., 2.2); b = c_pendurada(q, 'nave', 26., Cam((0, (84, 60, 96), (-4, 88, 0), 44), (q.dur + .1, (76, 66, 88), (-4, 90, 0), 43))); return Dividida(a, b, dxa=-260, dxb=260, t0=th - .4), J(REC(), ET('FUNDO DO MAR', 460, 860, tm - .3, tu - .15, '#ffffff', '#1b2350', 60), ET('HISTÓRIA', 1450, 860, th - .1, tu - .15, AM, '#1b2350', 66), Escurece(.35, tu - .1, 99), grande('1 SEGUNDO', 960, 540, tu - .02, 99, 250))
@plano(FI(63, .45), FI(64, .40))
def ceu_de_novo(q): return t_ceu_de_novo(q), None
@plano(FI(64, .40), FI(65, .25))
def estudio(q): return t_estudio(q)
@plano(FI(65, .25), TOTAL)
def fim(q): return t_fim(q)
# ================================================================ ferramentas
PL.sort(key=lambda x: x[1])
CAPS = {'gigante': 'O maior foguete do mundo', 'torre': 'Pegar mosca com pauzinho', 'estilo': 'Errando com estilo', 'milagre': 'Meio milagre', 'emocao': 'Emoção garantida', 'nordeste': 'A luz no céu do Nordeste', 'dezoito': 'Dezoito segundos', 'agora': 'E agora?'}
NOMES = dict(moca=('MOÇA', '#d9563a'), vizinho=('VIZINHO', '#1f7f4a'), tia=('TIA', '#1f7f8a'), engenheiro=('ENGENHEIRO', '#3a5f9a'))
def monta(i): n, a, z, f, fps = PL[i]; q = Q(a, z); r = f(q); s, ov = r if isinstance(r, tuple) else (r, None); return s, ov, q
_tx = []
def texto_():
    if not _tx:
        import legenda_ano as LA; LA.NOMES = NOMES; LA.CA.CAPITULOS = CAPS; _tx.append(LA.Texto(fala(), SD + '/starship-16.json', ABRE))
    return _tx[0]
def quadro(s, ov, a, t, leg=True): im = s(t); im = ov(im, t) if ov else im; return texto_()(im, a + t) if leg else im
def confere_tempos():
    L_ = sorted([(a, z, n) for n, a, z, *_ in PL] + [(ABRE[0], ABRE[1], 'ABERTURA')]); e = [(x, y) for x, y in zip(L_[:-1], L_[1:]) if abs(x[1] - y[0]) > .5 / FPS]; assert not e, e; assert L_[0][0] == 0 and abs(L_[-1][1] - TOTAL) < .05, L_[-1]; return L_
def acha(x): return [i for i, q in enumerate(PL) if q[0] == x][0] if not str(x).isdigit() else int(x)
def memoria(): return int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6
def folha(lista, saida, n=4, w=480, leg=False):
    o = []
    for x in lista:
        i = acha(x); tt = time.time()
        try: s, ov, q = monta(i)
        except FileNotFoundError as e: print('SEM MIDIA', PL[i][0], e); continue
        fs = []
        for t in np.linspace(.06, q.dur - .06, n): im = quadro(s, ov, q.a, float(t), leg); im = cv2.resize(im, (w, w * 9 // 16), interpolation=cv2.INTER_AREA); k = f'{PL[i][0]} {t:.1f}/{q.dur:.1f}'; cv2.putText(im, k, (6, 14), 0, .42, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, k, (6, 14), 0, .42, (255, 255, 0), 1, cv2.LINE_AA); fs.append(im)
        print(PL[i][0], round(time.time() - tt, 1), 's', flush=True); o.append(np.hstack(fs))
    cv2.imwrite(saida, np.vstack(o)[..., ::-1], [1, 86])
def filma(i, pasta, crf=17):
    n, a, z, f, fps = PL[i]; arq = f'{pasta}/{i:03d}_{n}.mp4'; tmp = arq.replace('.mp4', '.tmp.mp4'); s, ov, q = monta(i); N = qd(z) - qd(a)
    for x in _e3(s): x.fps = fps
    p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-g', '120', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', tmp], stdin=subprocess.PIPE); t0_ = time.time()
    for k in range(N): p_.stdin.write(np.ascontiguousarray(quadro(s, ov, a, k / FPS)).tobytes())
    p_.stdin.close(); assert p_.wait() == 0; os.replace(tmp, arq); print(f'{n}: {N} quadros, {(time.time() - t0_) / N:.3f} s/quadro, {time.strftime("%H:%M:%S")}, {memoria():.0f} MB', flush=True)
def _e3(s, v=None):
    """acha todas as cenas 3D dentro de uma fonte composta"""
    v = v if v is not None else []; 
    if isinstance(s, E3): v.append(s)
    elif isinstance(s, Globo): v.append(s.src)
    else:
        for x in (vars(s).values() if hasattr(s, '__dict__') else []):
            if isinstance(x, (E3, Globo, Sobre, Corta, Dividida, Quatro)): _e3(x, v)
            elif isinstance(x, (list, tuple)): [_e3(y, v) for w in x for y in (w if isinstance(w, (list, tuple)) else (w,)) if isinstance(y, (E3, Globo, Sobre, Corta, Dividida, Quatro))]
    return v
if __name__ == '__main__':
    qual = sys.argv[1]
    if qual == 'tempos': [print(f'{a:7.2f} {z:7.2f} {z - a:5.2f} {n}') for a, z, n in confere_tempos()]
    if qual == 'folha':  # folha nome,nome.. saida [n] [w] [leg]
        RES[:] = [960, 540]; nomes = [x[0] for x in PL]; l = sys.argv[2]; l = nomes[nomes.index(l.split('..')[0]):nomes.index(l.split('..')[1]) + 1] if '..' in l else l.split(','); folha(l, sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4, int(sys.argv[5]) if len(sys.argv) > 5 else 480, len(sys.argv) > 6)
    if qual == 'foto':   # foto nome t1,t2 pasta
        i = acha(sys.argv[2]); s, ov, q = monta(i); [cv2.imwrite(f'{sys.argv[4]}/{PL[i][0]}_{t}.jpg', quadro(s, ov, q.a, float(t))[..., ::-1], [1, 93]) for t in sys.argv[3].split(',')]
    if qual == 'render':   # varios processos podem rodar juntos: cada um pega o proximo plano livre
        os.makedirs(VID, exist_ok=True); confere_tempos(); so = [acha(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(PL)); L.omp_set_num_threads(1) if False else None
        for i in so:
            arq = f'{VID}/{i:03d}_{PL[i][0]}.mp4'; tr = arq.replace('.mp4', '.fazendo')
            if os.path.exists(arq) and len(sys.argv) <= 2: continue
            try: f_ = os.open(tr, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f_, str(os.getpid()).encode()); os.close(f_)
            except FileExistsError:
                dono = open(tr).read().strip()
                if not dono.isdigit() or os.path.exists(f'/proc/{dono}') and dono != str(os.getpid()): continue   # outro processo esta nele
                open(tr, 'w').write(str(os.getpid()))
            try: filma(i, VID)
            except FileNotFoundError as e: print('SEM MIDIA', PL[i][0], e, flush=True)
            os.path.exists(tr) and os.remove(tr)
            for pid in [x for x in os.listdir('/proc') if x.isdigit()]:   # fecha os leitores de video que ficaram abertos
                try:
                    if open(f'/proc/{pid}/stat').read().rsplit(')', 1)[1].split()[1] == str(os.getpid()): os.kill(int(pid), 9)
                except (OSError, IndexError): pass
            if len(sys.argv) <= 2 and memoria() > 1500: os.execv(sys.executable, [sys.executable] + sys.argv)
