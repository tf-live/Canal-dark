"""Filme do Carnaval refeito com fotos reais, pinturas, mapas, folhinhas e o elenco 3D."""
import os; os.environ['VIDEO'] = 'carnaval'
import gk as _m_
globals().update({k: v for k, v in vars(_m_).items() if not k.startswith('__')})
from tt_c import T as TT
P0 = lambda n: TT[n][0]; P1 = lambda n: TT[n][1]
AZE = '#0f1738'; VER = '#22b45e'; VEM = '#e5403c'; BR = '#ffffff'; ROSA = '#ff4f81'
def TOON(n):
    a, b = TT[n]; f = lambda q: (toon(n)(q), None); f.__name__ = n; plano(a, b)(f)
PER = lambda s=1: (lambda t: pergaminho(s).copy())
def BO(arq, q, e=.62, s=5., z=(1.05, 1.18), c=(.5, .5)): return Borra(FotoK(arq, (0, *c, z[0]), (q.dur, *c, z[1])), s, e)
def Carimbo_(t, x, y, t0_, tam=190, giro=-11, co='#e0252f'): return G.Carimbo(t, x, y, t0_, 99., tam, giro, co)
def folha_(mes, d, pe='', esc=1.25): return G.folha(mes, str(d), pe, MESC.get(mes, VEM))
class Pilha:
    """folhinhas que se trocam no mesmo lugar: [(t, mes, dia, pe)]"""
    def __init__(s, x, y, its, esc=1.25, t1=99.): s.L = [G.Vira(folha_(*a[1:]), folha_(*b[1:]), x, y, a[0], b[0], b[0] + .6, esc) for a, b in zip(its, its[1:])]; s.i = its; s.u = Pop(folha_(*its[-1][1:]), x, y, its[-1][0], t1, 0., esc); s.x, s.y, s.e = x, y, esc
    def __call__(s, im, t):
        k = max([i for i, a in enumerate(s.i) if t >= a[0]] or [-1])
        if k < 0: return im
        a = s.i[k][0]; u = (t - a) / .22
        if k and u < 1: return cola(np.ascontiguousarray(im), folha_(*s.i[k][1:]), s.x, s.y - 26 * (1 - u) ** 2 * math.sin(3 * u), s.e, 5 * (1 - u) * (-1) ** k)
        return cola(np.ascontiguousarray(im), folha_(*s.i[k][1:]), s.x, s.y + 3 * math.sin(t * 1.8), s.e * (pop(t, a, 99., .3) if not k else 1.))
def seta(c, x0, y0, x1, y1, co, w=12, u=1.):
    if u <= 0: return
    x1, y1 = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; a = math.atan2(y1 - y0, x1 - x0); r = w * 2.6; c.set_line_cap(C.LINE_CAP_ROUND)
    for co_, k in ((AZE, w + 9), (co, w)): c.set_source_rgba(*cor(co_)); c.set_line_width(k); c.move_to(x0, y0); c.line_to(x1 - r * .5 * math.cos(a), y1 - r * .5 * math.sin(a)); c.stroke()
    c.move_to(x1, y1); c.line_to(x1 - r * math.cos(a - .5), y1 - r * math.sin(a - .5)); c.line_to(x1 - r * math.cos(a + .5), y1 - r * math.sin(a + .5)); c.close_path(); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor(AZE)); c.set_line_width(4); c.stroke()
class Seta:
    def __init__(s, x0, y0, x1, y1, t0_, co=AM, w=14, d=.45): s.f = Anim(lambda c, t: seta(c, x0, y0, x1, y1, co, w, sv(t0_, t0_ + d, t)), t0_)
    def __call__(s, im, t): return s.f(im, t)
# ================================================================ 1. GANCHO
@plano(0, p(0, 'Dia') - .12)
def a_natal(q): return BO('blo_a', q), J(Pilha(960, 455, [(.10, 'DEZEMBRO', 25, 'Natal')]), ET('TODO ANO', 960, 850, q.t(0, 'todo') - .1, 99, AM, AZE, 76))
@plano(p(0, 'Dia') - .12, p(0, 'Agora') - .15)
def a_crianca(q): return BO('blo_a', q, z=(1.18, 1.3)), J(Pilha(960, 455, [(.08, 'OUTUBRO', 12, 'Dia das Crianças')]), ET('TODO ANO', 960, 850, q.t(0, 'Doze') + .3, 99, AM, AZE, 76))
@plano(p(0, 'Agora') - .15, P0('k00'))
def a_quando(q): return FotoK('galo_b', (0, .5, .40, 1.0), (q.dur, .56, .28, 1.35)), J(Pop(folha_('CARNAVAL', '?', '2027'), 420, 480, q.t(0, 'Carnaval') - .1, 99., 0., 1.25))
TOON('k00')
@plano(P1('k00'), p(2, 'cai') - .12)
def a_2027(q): return FotoK('esc_e', (0, .5, .55, 1.05), (q.dur, .5, .42, 1.3)), J(ET('TERÇA DE CARNAVAL, 2027', 960, 170, q.t(2, 'terca') - .1, 99, AM, AZE, 76))
@plano(p(2, 'cai') - .12, p(2, 'sabado') - .32)
def a_9(q): return BO('esc_e', q, c=(.5, .42)), J(Pilha(960, 480, [(q.t(2, 'nove') - .25, 'FEVEREIRO', 9, 'terça de Carnaval')], 1.45))
@plano(p(2, 'sabado') - .32, p(2, 'quem') - .15)
def a_brinde(q): return FotoK('ecl_b', (0, .5, .52, 1.05), (q.dur, .5, .51, 1.7)), J(ET('SÁBADO DE CARNAVAL', 960, 150, q.t(2, 'sabado') - .1, 99, BR, AZE, 72), ET('ECLIPSE!', 960, 305, q.t(2, 'eclipse') - .1, 99, AM, AZE, 110), Pop(G.etiqueta('DE BRINDE', VEM, '#ffffff', 62, borda='#ffffff'), 1480, 430, q.t(2, 'brinde') - .1, 99., -9.))
@plano(p(2, 'quem') - .15, p(2, 'E', 5) - .10 if False else p(2, 'Lua') - .42)
def a_quem(q):
    L_ = [('PREFEITO', 420, q.t(2, 'prefeito') - .1), ('ESCOLA DE SAMBA', 960, q.t(2, 'escola') - .1), ('TELEVISÃO', 1520, q.t(2, 'televisao') - .1)]; Y = (300, 480, 660)
    return BO('esc_b', q, .5, 6.), J(ET('QUEM DECIDE?', 960, 140, .3, 99, AM, AZE, 70), *[o for (n, x, a), y in zip(L_, Y) for o in (ET(n, 960, y + 20, a, 99, BR, AZE, 88), Pop(G.marca(False, 130), 960 + {'PREFEITO': 330, 'ESCOLA DE SAMBA': 520, 'TELEVISÃO': 350}[n], y + 20, a + .45))])
@plano(p(2, 'Lua') - .42, P0('k01'))
def a_lua(q): return FotoK('lua_c', (0, .5, .53, 2.6), (q.dur, .5, .50, 1.15)), None
TOON('k01')
# ================================================================ 2. PROMESSA
@plano(ABRE[1], p(4, 'Lua') - .35)
def b_conta(q): a = q.t(4, 'conta') - .1; return BO('comp_a', q, .42, 5., (1.0, 1.25)), J(ET('PÁSCOA', 520, 470, a, 99, BR, AZE, 96), Pop(_tit('−', 200, '#ffd02e'), 850, 460, a + .30), ET('? DIAS', 1130, 470, a + .55, 99, AM, AZE, 96), Pop(_tit('=', 160, '#ffd02e'), 1420, 460, a + .85), ET('CARNAVAL', 960, 700, q.t(4, 'Carnaval') - .1, 99, ROSA, '#ffffff', 110, '#ffffff'))
@plano(p(4, 'Lua') - .35, p(4, 'E', 2) - .10 if False else p(4, 'vai', 2) - .15)
def b_luapapa(q): b = q.t(4, 'papa') - .15; return Paineis2([(FotoK('lua_b', (0, .42, .58, 1.9), (q.dur, .42, .58, 2.2)), .02, 'A LUA'), (FotoK('greg_b', (0, .5, .30, 1.1), (q.dur, .5, .27, 1.3)), b, 'UM PAPA')]), None
class Paineis2:
    """duas imagens lado a lado, com nome embaixo"""
    def __init__(s, ps): s.ps = ps
    def __call__(s, t):
        o = fundo_azul((10, 15, 38), (24, 38, 84), False).copy(); w, h, y = 890, 800, 60
        for i, (f, a, n) in enumerate(s.ps):
            u = min(1, (t - a) / .4)
            if u <= 0: continue
            e = 1 - (1 - u) ** 3; x = 50 + i * (w + 40); im = f(t - a); lw = int(1080 * w / h); x0 = (W - lw) // 2; im = cv2.resize(im[:, x0:x0 + lw], (w, h), interpolation=cv2.INTER_AREA); yy = int(y + (1 - e) * 1000); b = min(H, yy + h)
            if b > yy: o[yy:b, x:x + w] = im[:b - yy]; cv2.rectangle(o, (x, yy), (x + w, yy + h), (255, 199, 46), 7, cv2.LINE_AA)
            if n: o = cola(np.ascontiguousarray(o), _tit(n, 92, '#ffffff'), x + w / 2, yy + h - 80, 1.)
        return o
@plano(p(4, 'vai', 2) - .15, p(4, 'final') - .55)
def b_qualquer(q): n = [('FEVEREIRO', 9, 2027), ('FEVEREIRO', 29, 2028), ('FEVEREIRO', 13, 2029), ('MARÇO', 5, 2030), ('FEVEREIRO', 25, 2031), ('FEVEREIRO', 10, 2032)]; d = (q.dur - .3) / len(n); return BO('blo_c', q, .5), J(Pilha(960, 470, [(.08 + d * i, m_, x, f'Carnaval de {a}') for i, (m_, x, a) in enumerate(n)], 1.4))
@plano(p(4, 'final') - .55, p(4, 'Um', 2) - .15)
def b_extremos(q): return BO('esc_c', q, .5), J(ET('O MAIS CEDO', 560, 170, q.t(4, 'cedo') - .3, 99, '#2f7fd0', '#ffffff', 66, '#ffffff'), Pop(folha_('CARNAVAL', '?', ''), 560, 520, q.t(4, 'cedo') - .1, 99., -3., 1.2), ET('O MAIS TARDE', 1360, 170, q.t(4, 'tarde') - .3, 99, VEM, '#ffffff', 66, '#ffffff'), Pop(folha_('CARNAVAL', '?', ''), 1360, 520, q.t(4, 'tarde') - .1, 99., 3., 1.2))
@plano(p(4, 'Um', 2) - .15, t0(5) - .20)
def b_250(q): return BO('esc_c', q, .56, 6., (1.18, 1.35)), J(Contador(960, 420, q.t(4, 'mais', 3) - .1, 1.5, 0, 250, 99, 420), ET('ANOS DE ESPERA', 960, 720, q.t(4, 'anos') - .1, 99, AM, AZE, 88))
# ================================================================ 3. O NOME
@plano(t0(5) - .20, p(5, 'expressao') - .15)
def c_nome(q): return FotoK('oli_a', (0, .5, .50, 1.10), (q.dur, .5, .46, 1.22)), J(Pop(_tit('CARNAVAL', 180, '#ffd02e'), 960, 800, q.t(5, 'Carnaval') - .1))
@plano(p(5, 'expressao') - .15, t0(6) - .20)
def c_latim(q): return PER(), J(Escreve('carnem levare', 960, 420, 250, q.t(5, 'carnem') - .15, 1.1), Escreve('tirar a carne', 960, 680, 120, q.t(5, 'tirar') - .1, .8, co='#8a2a20'), Escreve('em latim:', 960, 200, 70, .2, .5))
@plano(t0(6) - .20, p(6, 'quarenta') - .15)
def c_quaresma(q): return FotoK('proc', (0, .5, .72, 1.02), (q.dur, .5, .60, 1.2)), J(ET('CARNAVAL', 460, 330, q.t(6, 'Carnaval') - .1, 99, ROSA, '#ffffff', 76, '#ffffff'), Seta(460, 420, 460, 560, q.t(6, 'vem') - .1), ET('QUARESMA', 460, 640, q.t(6, 'Quaresma') - .1, 99, '#7b4fc0', '#ffffff', 76, '#ffffff'))
@plano(p(6, 'quarenta') - .15, p(6, 'eram') - .12)
def c_40(q): return FotoK('bru_q', (0, .5, .45, 1.05), (q.dur, .52, .38, 1.35)), J(Pop(_tit('40 DIAS', 230, '#ffd02e'), 960, 190, q.t(6, 'quarenta') - .1))
@plano(p(6, 'eram') - .12, t0(7) - .15)
def c_semcarne(q): b = q.t(6, 'ate') - .1; return Passa((0, FotoK('carne', (0, .5, .5, 1.05), (b, .5, .45, 1.25))), (b, FotoK('pas', (0, .5, .5, 1.05), (q.dur - b, .5, .5, 1.15)))), Ate(b, J(Pop(G.marca(False, 420), 960, 460, q.t(6, 'sem') - .02)))
class Ate:
    """sobreposicao que some em t1"""
    def __init__(s, t1, o): s.t, s.o = t1, o
    def __call__(s, im, t): return s.o(im, t) if t < s.t else im
@plano(t0(7) - .15, p(7, 'A', 2) - .12)
def c_festa(q): return FotoK('bru', (0, .28, .60, 1.7), (q.dur, .62, .62, 1.5)), J(ET('A ÚLTIMA FESTA ANTES DO REGIME', 960, 150, q.t(7, 'ultima') - .1, 99, AM, AZE, 72))
@plano(p(7, 'A', 2) - .12, P0('k02'))
def c_adeus(q): return FotoK('carne', (0, .5, .42, 1.6), (q.dur, .5, .5, 1.1)), J(ET('ADEUS, CARNE!', 960, 180, q.t(7, 'carne') - .1, 99, VEM, '#ffffff', 96, '#ffffff'))
TOON('k02')
# ================================================================ 4. NO MUNDO
@plano(P1('k02'), p(9, 'Em') - .15)
def d_mundo(q): m_ = Mapa(MUN, (0, -30, 8, 184), (q.dur, -36, 8, 174)); a = q.t(9, 'mundo') - .3; return m_, J(*[Ponto(m_, lo, la, n, dx, dy, a + .28 * i, tam=46, co=c) for i, (lo, la, n, dx, dy, c) in enumerate([(-43.2, -22.9, 'RIO', 110, -70, '#ffc72e'), (-90, 30, 'NOVA ORLEANS', 80, 130, '#ff4d9a'), (-.7, 52.1, 'OLNEY', -110, 60, '#35c4ff'), (12.3, 45.4, 'VENEZA', 130, 60, '#7ee04a')])])
@plano(p(9, 'Em') - .15, p(9, 'Na') - .15)
def d_mardi(q): b = q.t(9, 'terca') - .15; return Passa((0, FotoK('mar_b', (0, .35, .5, 1.05), (b, .5, .5, 1.25))), (b, FotoK('mar_a', (0, .4, .5, 1.05), (q.dur - b, .65, .5, 1.25))), fus=.25), J(Pop(_tit('Mardi Gras', 210, '#ffd02e'), 960, 200, q.t(9, 'Mardi') - .1), ET('TERÇA-FEIRA GORDA', 960, 390, q.t(9, 'terca') - .1, 99, BR, AZE, 76))
@plano(p(9, 'Na') - .15, t0(10) - .20)
def d_panqueca(q): b = q.t(9, 'o', 4) - .1 if False else q.t(9, 'jeito') - .15; c = q.t(9, 'antes') - .15; return Passa((0, FotoK('panq', (0, .5, .5, 1.02), (b, .5, .45, 1.2))), (b, FotoK('pan_d', (0, .5, .5, 1.0), (c - b, .5, .5, 1.15))), (c, FotoK('pan_c', (0, .5, .5, 1.02), (q.dur - c, .45, .45, 1.2))), fus=.2), Ate(b, J(ET('DIA DA PANQUECA', 960, 170, q.t(9, 'Panqueca') - .15, 99, AM, AZE, 88)))
@plano(t0(10) - .20, p(10, 'primeira') - .15)
def d_corrida(q): b = q.t(10, 'Segundo') - .15; return Passa((0, FotoK('pan_a', (0, .4, .45, 1.05), (b, .55, .45, 1.25))), (b, FotoK('pan_b', (0, .3, .5, 1.0), (q.dur - b, .6, .5, 1.1)))), J(ET('CORRIDA DE PANQUECA', 960, 150, q.t(10, 'corrida') - .1, 99, AM, AZE, 76))
@plano(p(10, 'primeira') - .15, p(10, 'quando') - .10)
def d_1445(q): return antiga(FotoK('pan_rua', (0, .6, .5, 1.05), (q.dur, .4, .5, 1.25))), J(Pop(_tit('1445', 330, '#ffd02e'), 960, 440, q.t(10, 'mil') - .1), ET('OLNEY, INGLATERRA', 960, 720, q.t(10, 'mil') + .45, 99, BR, AZE, 64))
class Balanca:
    """a foto balanca de leve, como o sino tocando"""
    def __init__(s, f, a, amp=2.2): s.f, s.a, s.m = f, a, amp
    def __call__(s, t): im = s.f(t); u = max(0, t - s.a); g = s.m * math.sin(u * 5.2) * math.exp(-u * .35) if t > s.a else 0.; M_ = cv2.getRotationMatrix2D((W * .55, -200), g, 1.10); return cv2.warpAffine(im, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
@plano(p(10, 'quando') - .10, t0(11) - .20)
def d_sino(q): b = q.t(10, 'saiu') - .15; return Passa((0, Balanca(FotoK('sino', (0, .5, .48, 1.05), (b, .5, .46, 1.25)), q.t(10, 'ouviu') - .2)), (b, FotoK('pan_c', (0, .62, .55, 1.4), (q.dur - b, .45, .45, 1.15)))), None
# ================================================================ 5. ENTRUDO
@plano(t0(11) - .20, p(11, 'do') - .15 if False else p(11, 'latim') - .30)
def e_entrudo(q): return FotoK('ent_a', (0, .5, .42, 1.02), (q.dur, .5, .55, 1.25)), J(Pop(_tit('ENTRUDO', 230, '#ffd02e'), 960, 190, q.t(11, 'entrudo') - .1))
@plano(p(11, 'latim') - .30, p(11, 'Era', 2) - .12)
def e_latim(q): return PER(2), J(Escreve('introitus', 960, 400, 280, q.t(11, 'introitus') - .1, .9), Escreve('a entrada... da Quaresma', 960, 660, 112, q.t(11, 'entrada') - .15, 1.2, co='#8a2a20'))
@plano(p(11, 'Era', 2) - .12, p(11, 'Tao') - .15)
def e_guerra(q): b = q.t(11, 'limoes') - .15; return Passa((0, FotoK('ent_a', (0, .45, .62, 1.5), (b, .60, .50, 1.75))), (b, FotoK('ent_b', (0, .35, .6, 1.15), (q.dur - b, .55, .5, 1.45)))), J(ET('ÁGUA', 290, 170, q.t(11, 'agua') - .1, 99, '#35c4ff', AZE, 72), ET('FARINHA', 710, 170, q.t(11, 'farinha') - .1, 99, BR, AZE, 72), ET('LIMÕES DE CHEIRO', 1370, 170, q.t(11, 'limoes') - .1, 99, '#7ee04a', AZE, 72))
@plano(p(11, 'Tao') - .15, P0('k03'))
def e_proibido(q): return FotoK('rio_a', (0, .5, .58, 1.05), (q.dur, .5, .55, 1.25)), J(Carimbo_('PROIBIDO', 960, 450, q.t(11, 'proibir') - .05, 220))
TOON('k03')
# ================================================================ 6. A CONTA
@plano(P1('k03'), t0(14) - .20)
def f_mat(q): return BO('astro', q, .55, 3., (1.0, 1.15)), J(ET('A DATA', 960, 300, q.t(13, 'data') - .1, 99, BR, AZE, 80), Pop(_tit('A MATEMÁTICA', 190, '#ffd02e'), 960, 520, q.t(13, 'matematica') - .15))
class Quadrados:
    """os 40 dias da Quaresma e os 6 domingos que nao entram na conta: 46"""
    def __init__(s, q): s.a, s.d, s.n, s.so = q.t(14, 'quarenta') - .3, q.t(14, 'domingos') - .1, q.t(14, 'nao') - .1, q.t(14, 'Somando') - .1; s.f = Tela2(Fundo(), s.des)
    def des(s, c, t):
        lado, g_, x0, y0 = 104, 12, 100, 56
        for i in range(46):
            k = (i + 3) % 7; l = (i + 3) // 7; dom = k == 0; n = i - sum(1 for j in range(i) if (j + 3) % 7 == 0); ta = s.a + .022 * n if not dom else s.d + .07 * l; u = min(1., max(0., (t - ta) / .25)); u = u * u * (3 - 2 * u)
            if u <= 0: continue
            x, y = x0 + k * (lado + g_) + lado / 2, y0 + l * (lado + g_) + lado / 2; h = lado * u / 2; pul = 1.; ap = dom and s.n < t < s.so; c.save(); c.translate(x, y); redondo(c, -h, -h, 2 * h, 2 * h, 20 * u); c.set_source_rgba(*cor(ROSA if dom else AM, .45 + .25 * math.sin(t * 9) if ap else 1.)); c.fill_preserve(); c.set_source_rgba(*cor(AZE)); c.set_line_width(4); c.stroke()
            if u > .6: texto(c, 'dom' if dom else str(n + 1), 0, 0, 36 if dom else 44, '#ffffff' if dom else AZE)
            c.restore()
    def __call__(s, t): return s.f(t)
@plano(t0(14) - .20, p(14, 'Quarta') - .20)
def f_quadros(q): so = q.t(14, 'Somando') - .1; se = q.t(14, 'seis') - .1; return Quadrados(q), J(Pop(_tit('40', 230, '#ffd02e'), 1240, 220, q.t(14, 'quarenta') - .1), ET('DIAS', 1590, 230, q.t(14, 'dias') - .1, 99, AM, AZE, 74), Pop(_tit('+ 6', 200, ROSA), 1210, 460, se), ET('DOMINGOS', 1640, 470, se + .3, 99, ROSA, '#ffffff', 62, '#ffffff'), Pop(_tit('= 46', 250, '#ffffff'), 1420, 720, q.t(14, 'domingos', 2) + .25))
class Linha:
    """linha do tempo: data de um lado, Pascoa do outro e os dias no meio"""
    def __init__(s, x0, x1, y, n, ta, tb, co=AM): s.p = (x0, x1, y, n, ta, tb, co)
    def __call__(s, im, t):
        x0, x1, y, n, ta, tb, co = s.p; u = sv(ta, tb, t)
        if t < ta: return im
        def f(c, t):
            c.set_line_cap(C.LINE_CAP_ROUND)
            for co_, w in ((AZE, 26), (co, 14)): c.set_source_rgba(*cor(co_)); c.set_line_width(w); c.move_to(x1, y); c.line_to(x1 + (x0 - x1) * u, y); c.stroke()
            for i in range(n + 1):
                if i / n <= u + 1e-6: c.set_source_rgba(*cor(AZE)); x = x1 + (x0 - x1) * i / n; c.set_line_width(5); c.move_to(x, y - 17); c.line_to(x, y + 17); c.stroke()
        im = Anim(f)(im, t); return cola(im, _tit(f'{int(round(n * u))} DIAS', 130, '#ffffff'), (x0 + x1) / 2, y - 120, 1.)
@plano(p(14, 'Quarta') - .20, t0(15) - .20)
def f_cinzas(q): a = q.t(14, 'quarenta', 2) - .3; return BO('proc', q, .56, 6., (1.05, 1.2), (.5, .4)), J(Linha(560, 1360, 520, 46, a, a + 1.3), Pop(folha_('CINZAS', 'QUA', ''), 330, 520, q.t(14, 'Quarta') - .1, 99., -3., .95), Pop(G.folha('PÁSCOA', 'DOM', '', '#7b4fc0'), 1590, 520, .1, 99., 3., .95))
@plano(t0(15) - .20, t0(16) - .20)
def f_47(q): a = q.t(15, 'quarenta') - .3; return BO('esc_c', q, .56, 6.), J(Linha(560, 1360, 520, 47, a, a + 1.3, ROSA), Pop(G.folha('CARNAVAL', 'TER', '', '#c2185b'), 330, 520, q.t(15, 'Carnaval') - .1, 99., -3., .95), Pop(G.folha('PÁSCOA', 'DOM', '', '#7b4fc0'), 1590, 520, .1, 99., 3., .95), Carimbo_('SEMPRE', 960, 790, q.t(15, 'Sempre') - .05, 130, -6))
class Reboque:
    """a Pascoa anda e puxa as outras folhinhas pela corda"""
    def __init__(s, itens, passos, y=500, esc=.95, vao=0): s.it, s.k, s.y, s.e = itens, passos, y, esc
    def x(s, t, atraso=0.):
        t = t - atraso; x = s.k[0][1]
        for a, dx, d in s.k[1:]:
            u = lp(a, a + d, t); x += dx * (1 - (1 - u) ** 3) if u > 0 else 0
        return x
    def __call__(s, im, t):
        P_ = [(s.x(t, .10 * i) - off, s.y + 5 * math.sin(t * 2 + i)) for i, (sp, off, ta) in enumerate(s.it)]
        def f(c, _):
            for (xa, ya), (xb, yb), (_, _, tb) in zip(P_[:-1], P_[1:], s.it[1:]):
                if t < tb: continue
                g_ = max(0., 60 - .06 * abs(xa - xb)) + 24 * abs(math.sin(t * 1.3)); u = sv(tb, tb + .4, t); xb2, yb2 = xa + (xb - xa) * u, ya + (yb - ya) * u
                for co_, w in (('#3a2a18', 20), ('#c99a5b', 12)): c.set_source_rgba(*cor(co_)); c.set_line_width(w); c.move_to(xa, ya + 40); c.curve_to(xa + (xb2 - xa) * .35, ya + 40 + g_, xa + (xb2 - xa) * .65, yb2 + 40 + g_, xb2, yb2 + 40); c.stroke()
        im = Anim(f)(im, t); im = np.ascontiguousarray(im)
        for (x, y), (sp, off, ta) in list(zip(P_, s.it))[::-1]: im = cola(im, sp, x, y, s.e * pop(t, ta, 99., .3), 2.5 * math.sin(t * 1.6 + off)) if t > ta else im
        return im
@plano(t0(16) - .20, P0('k04'))
def f_reboque(q): a = q.t(16, 'rebocado') - .2; b = q.t(16, 'anda') - .15; c_ = q.t(16, 'vai') - .1; return BO('blo_d', q, .56, 6.), J(Reboque([(G.folha('PÁSCOA', 'DOM', '', '#7b4fc0'), 0, q.t(16, 'Pascoa') - .1 if False else a), (G.folha('CARNAVAL', 'TER', '', '#c2185b'), 640, .1)], [(0, 1180), (b, 330, .9), (c_ + .55, -420, .8)]), ET('SEM DATA PRÓPRIA', 960, 830, q.t(16, 'data') - .1, a + .1, AM, AZE, 78))
TOON('k04')
# ================================================================ 7. A LUA
class Luaz:
    """a Lua cheia de verdade, grande, girando bem de leve"""
    def __init__(s, x=960, y=500, h=(760, 860), dur=4., ang=0.): im = cv2.imread(acha_midia('lua_a'))[..., ::-1]; s.im = im; s.p = (x, y, h, dur, ang); g = np.random.default_rng(3); b = np.zeros((H, W, 3), np.uint8); b[:] = (6, 9, 22); [cv2.circle(b, (int(g.uniform(0, W)), int(g.uniform(0, H))), int(g.integers(1, 3)), tuple(int(v) for v in np.array((190, 205, 240)) * g.uniform(.25, .9)), -1, cv2.LINE_AA) for _ in range(260)]; s.b = b
    def __call__(s, t):
        x, y, (h0, h1), d, a = s.p; h = h0 + (h1 - h0) * min(1, t / d); k = h / s.im.shape[0]; M_ = cv2.getRotationMatrix2D((s.im.shape[1] / 2, s.im.shape[0] / 2), a + t * .6, k); M_[:, 2] += [x - s.im.shape[1] / 2, y - s.im.shape[0] / 2]; q = cv2.warpAffine(s.im, M_, (W, H), flags=cv2.INTER_AREA); q = cv2.convertScaleAbs(q, alpha=1.12); return cv2.max(s.b, q)
@plano(P1('k04'), p(18, 'Segundo') - .15)
def g_segue(q): return Luaz(960, 510, (700, 880), q.dur), J(ET('A PÁSCOA SEGUE A LUA', 960, 150, q.t(18, 'segue') - .1, 99, AM, AZE, 84))
@plano(p(18, 'Segundo') - .15, p(18, 'na') - .10)
def g_jesus(q): b = q.t(18, 'ressuscitou') - .2; return Passa((0, FotoK('res_b', (0, .5, .5, 1.05), (b, .5, .45, 1.3))), (b, FotoK('res_a', (0, .5, .30, 1.0), (q.dur - b, .5, .22, 1.2))), fus=.3), None
@plano(p(18, 'na') - .10, p(18, 'cai') - .15)
def g_pessach(q): return FotoK('pess', (0, .5, .5, 1.05), (q.dur, .5, .55, 1.3)), J(Pop(_tit('PÊSSACH', 200, '#ffd02e'), 960, 180, q.t(18, 'Pessach') - .1), ET('a Páscoa judaica', 960, 340, q.t(18, 'Pessach') + .25, q.t(18, 'calendario') - .15, BR, AZE, 58), ET('CALENDÁRIO LUNAR', 960, 340, q.t(18, 'calendario') - .1, 99, AM, AZE, 66))
@plano(p(18, 'cai') - .15, t0(19) - .20)
def g_primavera(q): return FotoK('lua_b', (0, .42, .58, 1.1), (q.dur, .42, .58, 1.7)), J(ET('LUA CHEIA DA PRIMAVERA', 960, 160, q.t(18, 'primavera') - .3, 99, AM, AZE, 78), ET('no hemisfério norte', 960, 300, q.t(18, 'hemisferio') - .1, 99, BR, AZE, 54))
@plano(t0(19) - .20, p(19, 'Ate') - .15)
def g_cristaos(q): return FotoK('nic_a', (0, .3, .5, 1.1), (q.dur, .65, .5, 1.3)), J(Pop(_tit('?', 260, '#ffd02e'), 420, 330, q.t(19, 'qual') - .1), Pop(_tit('?', 200, '#ffffff'), 1500, 300, q.t(19, 'dia') - .1), Pop(_tit('?', 230, '#ffd02e'), 960, 250, q.t(19, 'certo') - .1))
@plano(p(19, 'Ate') - .15, p(19, 'os', 2) - .12)
def g_niceia(q): m_ = Mapa(EUR, (0, 22, 41, 42), (q.dur, 28, 40.5, 20)); return m_, J(Ponto(m_, 29.72, 40.43, 'NICEIA', 200, -130, q.t(19, 'Niceia') - .12, co='#ff5a4d', tam=70), Pop(_tit('325', 260, '#ffd02e'), 420, 280, q.t(19, 'trezentos') - .1))
@plano(p(19, 'os', 2) - .12, P0('k05'))
def g_bispos(q): b = q.t(19, 'mesmo') - .15; return Passa((0, FotoK('nic_b', (0, .5, .45, 1.05), (b, .5, .38, 1.3))), (b, FotoK('nic_c', (0, .5, .62, 1.05), (q.dur - b, .5, .50, 1.25)))), J(ET('TODO MUNDO NO MESMO DOMINGO', 960, 150, q.t(19, 'mesmo') - .1, 99, AM, AZE, 74))
TOON('k05')
class Regra:
    """21 de marco -> lua cheia -> domingo"""
    def __init__(s, q):
        lua = cv2.imread(acha_midia('lua_a'))[..., ::-1]; l = cv2.resize(lua[:, (lua.shape[1] - lua.shape[0]) // 2:][:lua.shape[0], :lua.shape[0]], (430, 430), interpolation=cv2.INTER_AREA); m_ = np.zeros((430, 430), np.uint8); cv2.circle(m_, (215 * 8, 215 * 8), int(198 * 8), 255, -1, cv2.LINE_AA, 3); l = cv2.convertScaleAbs(l, alpha=1.2); s.l = np.dstack([cv2.multiply(l, cv2.merge([m_] * 3), scale=1 / 255.), m_]); s.t = (q.t(21, 'vinte') - .15, q.t(21, 'lua') - .15, q.t(21, 'domingo') - .15); s.s = (Seta(610, 470, 730, 470, max(s.t[0], s.t[1]) + .35), Seta(1190, 470, 1310, 470, s.t[1] + .1))
    def __call__(s, im, t):
        a, b, c = s.t; im = np.ascontiguousarray(im); im = cola(im, folha_('MARÇO', 21, 'a partir de'), 370, 470, 1.02 * pop(t, a, 99., .3)) if t > a else im; im = cola(im, s.l, 960, 470, 1.04 * pop(t, b, 99., .3)) if t > b else im; im = cola(im, G.folha('PÁSCOA', 'DOM', '1º domingo depois', '#7b4fc0'), 1550, 470, 1.02 * pop(t, c, 99., .3)) if t > c else im
        im = cola(im, et('1ª LUA CHEIA', BR, AZE, 52), 960, 760, pop(t, b + .2, 99., .3)) if t > b + .2 else im
        for x in s.s: im = x(im, t)
        return im
@plano(P1('k05'), P0('k06'))
def g_regra(q): return BO('astro', q, .40, 5.), J(Regra(q), ET('A REGRA', 960, 130, q.t(21, 'regra') - .1, 99, AM, AZE, 76))
TOON('k06')
@plano(P1('k06'), p(23, 'Mas') - .15)
def g_historia(q): return FotoK('nic_c', (0, .5, .30, 1.4), (q.dur, .5, .5, 1.05)), J(ET('SAIU MESMO DE NICEIA?', 960, 160, q.t(23, 'quanto') - .1, 99, BR, AZE, 74))
@plano(p(23, 'Mas') - .15, t0(24) - .20)
def g_vale(q): return FotoK('vat_b', (0, .5, .55, 1.05), (q.dur, .5, .48, 1.25)), J(Carimbo_('VALE ATÉ HOJE', 960, 380, q.t(23, 'hoje') - .15, 150, -6, '#15803d'))
# ================================================================ 8. A LUA DE TABELA
@plano(t0(24) - .20, p(24, 'Usa', 2) - .15)
def h_detalhe(q): a = q.t(24, 'nao') - .1; return Luaz(960, 500, (620, 760), q.dur, 20.), J(ET('UM DETALHE...', 960, 130, q.t(24, 'detalhe') - .15, q.t(24, 'Igreja') - .2, BR, AZE, 70), ET('A LUA DO CÉU', 960, 130, q.t(24, 'Lua') - .1, 99, BR, AZE, 76), Pop(G.marca(False, 330), 960, 500, a))
@plano(p(24, 'Usa', 2) - .15, p(24, 'E', 1) - .12 if False else p(24, 'equinocio') - .35)
def h_tabela(q): return Lado('comp_b', q.dur + .3, 560, 760, 960, zoom=(1.0, 1.08), foco=(.5, .4), escuro=.35, borda=(236, 220, 190), y=520), J(ET('A LUA DE TABELA', 1420, 360, q.t(24, 'tabela') - .2, 99, AM, AZE, 76), ET('calculada com séculos', 1420, 520, q.t(24, 'calculada') - .1, 99, BR, AZE, 54), ET('de antecedência', 1420, 620, q.t(24, 'antecedencia') - .3, 99, BR, AZE, 54))
@plano(p(24, 'equinocio') - .35, t0(25) - .20)
def h_equinocio(q): return Terra(q.dur), J(ET('EQUINÓCIO', 1380, 150, q.t(24, 'equinocio') - .1, 99, AM, AZE, 76), Pilha(1380, 520, [(q.t(24, 'vinte') - .15, 'MARÇO', 21, 'na tabela')], 1.1), ET('NO CÉU, ÀS VEZES É DIA 20', 1380, 850, q.t(24, 'verdade') - .1, 99, BR, AZE, 50))
class Terra:
    """a Terra no dia do equinocio, foto do satelite, com o fundo limpo"""
    def __init__(s, dur): im = cv2.imread(acha_midia('terra_eq'))[..., ::-1]; h, w = im.shape[:2]; im = im[:int(h * .955)]; cy, cx, r = int(h * .487), w // 2, int(w * .485); m_ = np.zeros(im.shape[:2], np.uint8); cv2.circle(m_, (cx * 8, cy * 8), int(r * .985 * 8), 255, -1, cv2.LINE_AA, 3); im = cv2.multiply(im, cv2.merge([m_] * 3), scale=1 / 255.); s.im = cv2.resize(im, None, fx=1.45, fy=1.45, interpolation=cv2.INTER_CUBIC); s.d = dur; s.b = Luaz(dur=1.).b
    def __call__(s, t): k = 1. + .06 * t / s.d; M_ = np.float32([[k, 0, 560 - s.im.shape[1] / 2 * k], [0, k, 520 - s.im.shape[0] / 2 * k]]); return cv2.max(s.b, cv2.convertScaleAbs(cv2.warpAffine(s.im, M_, (W, H), flags=cv2.INTER_LINEAR), alpha=1.15))
@plano(t0(25) - .20, p(25, 'A', 2) - .15 if False else p(25, 'lua') - .22)
def h_2019(q): return Luaz(960, 500, (820, 760), q.dur, 40.), J(Pop(G.marca(True, 260), 960, 480, q.t(25, 'mesma') - .1, q.t(25, 'dois') - .2), Pop(_tit('2019', 330, '#ffd02e'), 960, 430, q.t(25, 'dois') - .1), Pop(G.marca(False, 190), 960, 730, q.t(25, 'nao') - .05))
@plano(p(25, 'lua') - .22, p(25, 'e', 4) - .1 if False else p(25, 'Pascoa') - .25)
def h_logo(q): return Luaz(960, 560, (820, 1000), q.dur, 12.), J(ET('LUA CHEIA, MARÇO DE 2019', 960, 120, q.t(25, 'apareceu') - .1, 99, AM, AZE, 66))
@plano(p(25, 'Pascoa') - .25, t0(26) - .20)
def h_duas(q): a, b = q.t(25, 'vinte') - .15, q.t(25, 'vinte', 2) - .15; return BO('comp_b', q, .32, 6.), J(ET('PELA LUA DO CÉU', 560, 140, a - .5, 99, '#35c4ff', AZE, 60), Pop(folha_('MARÇO', 24, 'Páscoa de 2019'), 560, 510, a, 99., -3., 1.25), ET('PELA TABELA', 1360, 140, q.t(25, 'tabela') - .1, 99, AM, AZE, 60), Pop(folha_('ABRIL', 21, 'Páscoa de 2019'), 1360, 510, b, 99., 3., 1.25))
@plano(t0(26) - .20, p(26, 'Um') - .15)
def h_result(q): return BO('esc_b', q, .45, 8.), J(ET('PELA TABELA', 1360, 140, .5, 99, AM, AZE, 60), Pop(folha_('MARÇO', 5, 'Carnaval de 2019'), 1360, 510, q.t(26, 'cinco') - .15, 99., 3., 1.25), ET('PELA LUA DO CÉU', 560, 140, q.t(26, 'Pela') - .1, 99, '#35c4ff', AZE, 60), Pop(folha_('FEVEREIRO', 5, 'Carnaval de 2019'), 560, 510, q.t(26, 'cinco', 2) - .15, 99., -3., 1.25))
@plano(p(26, 'Um') - .15, P0('k07'))
def h_mes(q): return BO('esc_b', q, .45, 8., (1.18, 1.3)), J(Pop(_tit('1 MÊS', 330, '#ffd02e'), 960, 400, q.t(26, 'Um') - .02), ET('DE DIFERENÇA', 960, 680, q.t(26, 'diferenca') - .15, 99, BR, AZE, 84))
TOON('k07')
# ================================================================ 9. O PAPA
@plano(P1('k07'), p(28, 'papa') - .35)
def i_dono(q): return FotoK('comp_a', (0, .5, .2, 1.05), (q.dur, .5, .5, 1.25)), J(ET('ESSA TABELA TEM DONO', 960, 480, q.t(28, 'dono') - .3, 99, AM, AZE, 88))
@plano(p(28, 'papa') - .35, p(28, 'Lembra') - .12)
def i_greg(q): return Lado('greg_a', q.dur + .3, 620, 700, 960, zoom=(1.0, 1.08), foco=(.5, .3), escuro=.35, borda=(201, 154, 60), y=520), J(ET('PAPA', 1450, 370, .3, 99, BR, AZE, 66), Pop(_tit('GREGÓRIO XIII', 104, '#ffd02e'), 1450, 520, q.t(28, 'Gregorio') - .1))
@plano(p(28, 'Lembra') - .12, p(28, 'Em', 1) - .15 if False else p(28, 'quinhentos') - .55)
def i_445(q): return BO('greg_c', q, .5, 6., (1.0, 1.2), (.5, .3)), J(Contador(960, 420, q.t(28, 'quatrocentos') - .2, 1.2, 0, 445, 99, 400), ET('DIAS NUM ANO SÓ', 960, 710, q.t(28, 'dias') - .2, 99, AM, AZE, 84))
@plano(p(28, 'quinhentos') - .55, p(28, 'equinocio') - .30)
def i_1582(q): return FotoK('bicc', (0, .5, .42, 1.05), (q.dur, .45, .36, 1.35)), J(Pop(_tit('1582', 270, '#ffd02e'), 960, 200, .35), ET('CALENDÁRIO ATRASADO', 960, 420, q.t(28, 'atrasado') - .15, 99, VEM, '#ffffff', 70, '#ffffff'))
@plano(p(28, 'equinocio') - .30, P0('k08'))
def i_onze(q): a, b = q.t(28, 'caia') - .2, q.t(28, 'onze') + .1; n = list(range(21, 10, -1)); return BO('astro', q, .52, 5.), J(ET('EQUINÓCIO', 960, 120, .15, 99, AM, AZE, 70), Pilha(960, 480, [(.12 if i == 0 else a + (b - a) * i / 10, 'MARÇO', k, 'em 1582' if i == 10 else '') for i, k in enumerate(n)], 1.3), ET('A PÁSCOA ESTAVA ESCORREGANDO', 960, 850, q.t(28, 'escorregando') - .5, 99, BR, AZE, 62))
TOON('k08')
class Outubro:
    """outubro de 1582: do dia 4 pula pro 15"""
    def __init__(s, q): s.a, s.b = q.t(30, 'dez') - .1, q.t(30, 'mandou') - .3; s.f = Tela2(Fundo(), s.des)
    def des(s, c, t):
        redondo(c, 330, 60, 1260, 800, 34); c.set_source_rgba(1, 1, 1, 1); c.fill(); redondo(c, 330, 60, 1260, 130, 34); c.set_source_rgba(*cor('#2f7fd0')); c.fill(); c.rectangle(330, 150, 1260, 40); c.fill(); texto(c, 'OUTUBRO DE 1582', 960, 126, 74, '#ffffff'); L_ = [1, 2, 3, 4] + list(range(5, 32)); w, h = 170, 124; u2 = sv(s.b, s.b + .9, t)
        pos = lambda i: (330 + 35 + (i % 7) * w + w / 2, 214 + (i // 7) * h + h / 2)
        for i, d in enumerate(L_):
            x, y = pos(i); al = 1.; g_ = 0.
            if 5 <= d <= 14: k = d - 5; v = max(0., t - s.a - .09 * k); y += 900 * v * v; g_ = (.6 if k % 2 else -.6) * v; al = 1 if y < 1200 else 0
            elif d >= 15: x1, y1 = pos(i - 10); x, y = x + (x1 - x) * u2, y + (y1 - y) * u2
            if al <= 0: continue
            c.save(); c.translate(x, y); c.rotate(g_); ca = 5 <= d <= 14
            if ca or (d in (4, 15) and t > s.b): redondo(c, -70, -52, 140, 104, 18); c.set_source_rgba(*cor('#ffd9d6' if ca else '#ffd02e')); c.fill()
            texto(c, str(d), 0, 0, 62, '#e5403c' if ca else AZE); c.restore()
    def __call__(s, t): return s.f(t)
@plano(P1('k08'), p(30, 'as') - .12)
def i_corte(q): return Outubro(q), None
@plano(p(30, 'as') - .12, p(30, 'Ou') - .12)
def i_tabelas(q): return Lado('comp_a', q.dur + .3, 560, 720, 960, zoom=(1.0, 1.06), foco=(.5, .35), escuro=.35, borda=(236, 220, 190), y=520), J(ET('TABELAS DA LUA', 1400, 440, q.t(30, 'tabelas') - .1, 99, AM, AZE, 80), ET('versão nova', 1400, 590, q.t(30, 'Lua') - .1, 99, BR, AZE, 58))
@plano(p(30, 'Ou') - .12, t0(31) - .20)
def i_segue(q): return FotoK('esc_d', (0, .45, .55, 1.05), (q.dur, .42, .50, 1.35)), J(ET('SEU CARNAVAL', 1330, 160, q.t(30, 'Carnaval') - .1, 99, ROSA, '#ffffff', 76, '#ffffff'), ET('UMA CONTA DE 1582', 1330, 310, q.t(30, 'conta') - .1, 99, AM, AZE, 76))
@plano(t0(31) - .20, p(31, 'As') - .12)
def i_antiga(q): return FotoK('rus_a', (0, .4, .5, 1.05), (q.dur, .5, .42, 1.3)), J(ET('SEM REFORMA, CONTA ANTIGA', 960, 160, q.t(31, 'conta') - .15, 99, AM, AZE, 74))
@plano(p(31, 'As') - .12, p(31, 'na') - .10)
def i_orto(q): m_ = Mapa(EUR, (0, 30, 46, 58), (q.dur, 29, 46.2, 52)); return m_, J(ET('IGREJAS ORTODOXAS', 480, 150, q.t(31, 'ortodoxas') - .1, 99, AM, AZE, 62), Ponto(m_, 23.7, 38.0, 'GRÉCIA', -200, -60, q.t(31, 'Grecia') - .12, co='#35c4ff', tam=60), Ponto(m_, 37.6, 55.75, 'RÚSSIA', 60, -70, q.t(31, 'Russia') - .12, co='#ff5a4d', tam=60))
@plano(p(31, 'na') - .10, p(31, 'Em', 2) - .15)
def i_velas(q): b = q.t(31, 'Pascoa') - .15; return Passa((0, FotoK('ort_a', (0, .5, .6, 1.05), (b, .5, .5, 1.25))), (b, FotoK('ort_ovo', (0, .5, .55, 1.05), (q.dur - b, .5, .5, 1.25)))), J(ET('PÁSCOA EM OUTRO DIA', 960, 160, q.t(31, 'outro') - .1, 99, BR, AZE, 72))
@plano(p(31, 'Em', 2) - .15, t0(32) - .20)
def i_2027(q): return BO('ort_b', q, .45, 8.), J(ET('A NOSSA', 560, 140, q.t(31, 'nossa') - .1, 99, AM, AZE, 66), Pop(folha_('MARÇO', 28, 'Páscoa de 2027'), 560, 510, q.t(31, 'vinte', 2) - .15, 99., -3., 1.25), ET('A DELES', 1360, 140, q.t(31, 'deles') - .1, 99, '#35c4ff', AZE, 66), Pop(folha_('MAIO', 2, 'Páscoa de 2027'), 1360, 510, q.t(31, 'dois', 2) - .15, 99., 3., 1.25))
# ================================================================ 10. TUDO JUNTO E FERIADO
@plano(t0(32) - .20, p(32, 'A', 1) - .12 if False else p(32, 'Sexta') - .22)
def j_corrente(q): a = q.t(32, 'presa') - .3; return BO('blo_b', q, .56, 6.), J(Reboque([(G.folha('PÁSCOA', 'DOM', '', '#7b4fc0'), 0, .1), (G.folha('CARNAVAL', 'TER', '', '#c2185b'), 640, .3)], [(0, 1260)], y=480), ET('MAIS COISA NESSA CORRENTE...', 960, 830, a, 99, AM, AZE, 66))
@plano(p(32, 'Sexta') - .22, p(32, 'andam') - .15)
def j_corpus(q): b = q.t(32, 'Corpus') - .20; return Passa((0, FotoK('proc', (0, .5, .75, 1.0), (b, .5, .62, 1.15))), (b, FotoK('cor_b', (0, .5, .62, 1.05), (3., .5, .5, 1.25), (q.dur - b, .5, .46, 1.35))), fus=.2), J(Ate(b, ET('SEXTA-FEIRA SANTA', 960, 830, q.t(32, 'Sexta') - .1, 99, BR, AZE, 78)), ET('CORPUS CHRISTI', 960, 160, q.t(32, 'Corpus') - .05, 99, AM, AZE, 86), ET('60 DIAS DEPOIS DA PÁSCOA', 960, 310, q.t(32, 'sessenta') - .1, 99, BR, AZE, 62))
@plano(p(32, 'andam') - .15, t0(33) - .20)
def j_junto(q): b = q.t(32, 'cedo') - .3; return BO('blo_b', q, .56, 6., (1.18, 1.3)), J(Reboque([(G.folha('CORPUS', 'QUI', 'Christi', '#2f9e6a'), 0, .1), (G.folha('PÁSCOA', 'DOM', '', '#7b4fc0'), 430, .15), (G.folha('SEXTA', 'SEX', 'Santa', '#39405a'), 860, .2), (G.folha('CARNAVAL', 'TER', '', '#c2185b'), 1290, .25)], [(0, 1620), (.7, 40, .8), (b, -90, 1.0)], y=470, esc=.82), ET('CEDO', 330, 850, b, 99, '#2f7fd0', '#ffffff', 70, '#ffffff'), Seta(700, 850, 480, 850, b + .1))
@plano(t0(33) - .20, p(33, 'Quem') - .15)
def j_feriado(q): return FotoK('esc_b', (0, .5, .5, 1.02), (q.dur, .5, .42, 1.3)), J(Carimbo_('NÃO É FERIADO NACIONAL', 960, 470, q.t(33, 'nacional') - .35, 118, -7))
@plano(p(33, 'Quem') - .15, p(33, 'No') - .15)
def j_estados(q): m_ = Mapa(BRA, (0, -52, -14.5, 74), (q.dur, -50, -15, 62)); return m_, J(ET('ESTADOS E CIDADES DECIDEM', 960, 130, q.t(33, 'estados') - .1, 99, AM, AZE, 72))
@plano(p(33, 'No') - .15, p(33, 'No', 2) - .15)
def j_rio(q): m_ = Mapa(BRA, (0, -45, -22.0, 24), (q.dur, -43.2, -22.7, 14)); return m_, J(Acende(m_, 'Rio de Janeiro', q.t(33, 'Rio') - .2, f=.55), ET('RIO DE JANEIRO', 960, 130, q.t(33, 'Rio') - .1, 99, BR, AZE, 66), Carimbo_('FERIADO ESTADUAL', 960, 790, q.t(33, 'feriado', 2) - .05, 120, -6, '#15803d'))
@plano(p(33, 'No', 2) - .15, P0('k09'))
def j_sp(q): m_ = Mapa(BRA, (0, -48.5, -21.6, 26), (q.dur, -48.5, -23.2, 17)); return m_, J(Acende(m_, 'São Paulo', q.t(33, 'Sao') - .2, f=.5), ET('SÃO PAULO', 960, 130, q.t(33, 'Sao') - .1, 99, BR, AZE, 66), Carimbo_('PONTO FACULTATIVO', 960, 780, q.t(33, 'ponto') - .05, 110, -5, '#c2410c'))
TOON('k09'); TOON('k10')
# ================================================================ 11. O GRANDE FINAL
@plano(P1('k10'), p(36, 'Como') - .15)
def k_final(q): return FotoK('esc_e', (0, .5, .40, 1.6), (q.dur, .5, .5, 1.05)), J(Pop(_tit('O GRANDE FINAL', 190, '#ffd02e'), 960, 470, q.t(36, 'grande') - .1))
class Faixa_:
    """a regua dos dias possiveis"""
    def __init__(s, x0, x1, y, ta, co): s.p = (x0, x1, y, ta, co)
    def __call__(s, im, t):
        x0, x1, y, ta, co = s.p
        if t < ta: return im
        u = sv(ta, ta + .7, t)
        def f(c, _):
            c.set_line_cap(C.LINE_CAP_ROUND); m_ = (x0 + x1) / 2
            for co_, w in ((AZE, 34), (co, 20)): c.set_source_rgba(*cor(co_)); c.set_line_width(w); c.move_to(x0, y); c.line_to(x0 + (x1 - x0) * u, y); c.stroke()
        return Anim(f)(im, t)
@plano(p(36, 'Como') - .15, p(36, 'a', 2) - .10 if False else p(36, 'terca') - .20)
def k_pascoa(q): return BO('pas', q, .56, 6.), J(ET('A PÁSCOA SÓ PODE CAIR ENTRE', 960, 130, .3, 99, BR, AZE, 62), Faixa_(620, 1300, 500, q.t(36, 'entre') - .1, '#7b4fc0'), Pop(folha_('MARÇO', 22, ''), 420, 500, q.t(36, 'vinte') - .15, 99., -3., 1.1), Pop(folha_('ABRIL', 25, ''), 1500, 500, q.t(36, 'vinte', 2) - .15, 99., 3., 1.1))
@plano(p(36, 'terca') - .20, t0(37) - .20)
def k_carna(q): return BO('esc_c', q, .56, 6.), J(ET('E O CARNAVAL, ENTRE', 960, 130, .25, 99, AM, AZE, 66), Faixa_(620, 1300, 500, q.t(36, 'entre', 2) - .1, ROSA), Pop(folha_('FEVEREIRO', 3, ''), 420, 500, q.t(36, 'tres') - .15, 99., -3., 1.1), Pop(folha_('MARÇO', 9, ''), 1500, 500, q.t(36, 'nove') - .15, 99., 3., 1.1))
@plano(t0(37) - .20, p(37, 'aconteceu') - .15)
def k_tarde(q): return FotoK('oli_b', (0, .5, .5, 1.05), (q.dur, .5, .42, 1.25)), J(ET('O MAIS TARDE', 480, 130, q.t(37, 'tarde') - .1, 99, VEM, '#ffffff', 72, '#ffffff'), Pop(folha_('MARÇO', 9, ''), 480, 510, q.t(37, 'nove') - .15, 99., -3., 1.25))
@plano(p(37, 'aconteceu') - .15, t0(38) - .20)
def k_1943(q): b = q.t(37, 'volta') - .1; return BO('oli_b', q, .56, 6., (1.2, 1.32)), J(ET('ÚLTIMA VEZ', 560, 230, q.t(37, 'ultima') - .1, 99, BR, AZE, 62), Pop(_tit('1943', 270, '#ffffff'), 560, 470, q.t(37, 'mil') - .1), Seta(880, 470, 1060, 470, b), ET('VOLTA EM', 1380, 230, b, 99, AM, AZE, 62), Pop(_tit('2038', 270, '#ffd02e'), 1380, 470, q.t(37, 'dois') - .1))
@plano(t0(38) - .20, p(38, 'aconteceu') - .15)
def k_cedo(q): return FotoK('galo_a', (0, .5, .55, 1.05), (q.dur, .52, .45, 1.3)), J(ET('O MAIS CEDO', 480, 130, q.t(38, 'cedo') - .1, 99, '#2f7fd0', '#ffffff', 72, '#ffffff'), Pop(folha_('FEVEREIRO', 3, ''), 480, 510, q.t(38, 'tres') - .15, 99., -3., 1.25))
@plano(p(38, 'aconteceu') - .15, p(38, 'proximo') - .30)
def k_1818(q): return FotoK('rio_b', (0, .35, .6, 1.05), (q.dur, .6, .6, 1.3)), J(ET('ÚLTIMA VEZ', 960, 140, q.t(38, 'ultima') - .1, 99, BR, AZE, 62), Pop(_tit('1818', 300, '#ffd02e'), 960, 340, q.t(38, 'mil') - .1), ET('O BRASIL NEM ERA INDEPENDENTE', 960, 590, q.t(38, 'Brasil') - .1, 99, AM, AZE, 60))
@plano(p(38, 'proximo') - .30, P0('k11'))
def k_2285(q): a, b = q.t(38, 'so') - .1, q.t(38, 'cinco') + .1; return BO('lua_c', q, .8, 2., (1.0, 1.15)), J(ET('O PRÓXIMO...', 960, 160, .15, 99, BR, AZE, 66), Conta(lambda t: 2027 + 258 * sv(a, b, t), 960, 460, a, 99, 380, fmt=lambda n: str(int(round(n)))))
TOON('k11')
@plano(P1('k11'), p(40, 'coisa') - .10)
def l_2028(q): return FotoK('blo_c', (0, .5, .5, 1.05), (q.dur, .5, .42, 1.25)), J(ET('E EM 2028...', 960, 130, q.t(40, 'dois') - .1, 99, AM, AZE, 76), Pilha(960, 520, [(q.t(40, 'cai') - .1, 'FEVEREIRO', 28, 'terça'), (q.t(40, 'nove') - .08, 'FEVEREIRO', 29, 'terça de Carnaval')], 1.35))
@plano(p(40, 'coisa') - .10, p(40, 'Depois') - .15)
def l_1876(q): a, b = q.t(40, 'acontecia') - .2, q.t(40, 'setenta') + .3; return antiga(FotoK('mar_a', (0, .4, .5, 1.05), (q.dur, .6, .5, 1.25))), J(Conta(lambda t: 2028 - 152 * sv(a, b, t), 960, 460, .05, 99, 330, fmt=lambda n: str(int(round(n)))))
@plano(p(40, 'Depois') - .15, p(40, 'Quem') - .15)
def l_2180(q): a, b = q.t(40, 'so') - .1, q.t(40, 'oitenta') + .1; return BO('blo_c', q, .56, 6., (1.2, 1.32)), J(ET('29 DE FEVEREIRO DE NOVO, SÓ EM', 960, 180, .2, 99, BR, AZE, 62), Conta(lambda t: 2028 + 152 * sv(a, b, t), 960, 470, a, 99, 360, fmt=lambda n: str(int(round(n)))))
@plano(p(40, 'Quem') - .15, t0(41) - .20)
def l_niver(q): return FotoK('esc_f', (0, .5, .5, 1.05), (q.dur, .5, .42, 1.3)), J(Pop(folha_('FEVEREIRO', 29, 'seu aniversário'), 480, 480, q.t(40, 'aniversario') - .1, 99., -4., 1.25), Confete(q.t(40, 'bem') - .1))
class Confete:
    def __init__(s, t0_, n=130): r = np.random.default_rng(5); s.t = t0_; s.p = [(r.uniform(0, W), r.uniform(-900, 0), r.uniform(420, 760), r.uniform(0, 6.28), r.uniform(4, 9), r.uniform(.6, 1.4), [(255, 79, 129), (255, 210, 62), (53, 199, 255), (126, 224, 74), (246, 246, 250)][int(r.integers(0, 5))]) for _ in range(n)]
    def __call__(s, im, t):
        if t < s.t: return im
        im = np.ascontiguousarray(im).copy(); u = t - s.t
        for x, y, v, f, g_, e, co in s.p:
            yy = y + v * u
            if not -20 < yy < H + 20: continue
            a = f + g_ * u; k = .25 + .75 * abs(math.cos(a)); L_ = 13 * e; ca, sa = math.cos(a * .6), math.sin(a * .6); P_ = np.array([(-L_, -L_ * .6 * k), (L_, -L_ * .6 * k), (L_, L_ * .6 * k), (-L_, L_ * .6 * k)]) @ np.array([[ca, sa], [-sa, ca]]) + [x + 26 * math.sin(u * 2 + f), yy]; cv2.fillConvexPoly(im, np.round(P_ * 8).astype(np.int32), co, cv2.LINE_AA, 3)
        return im
@plano(t0(41) - .20, p(41, 'Em') - .15)
def l_conta(q): return BO('blo_d', q, .42, 6.), J(ET('PÁSCOA', 470, 460, q.t(41, 'Pascoa') - .12, 99, '#7b4fc0', '#ffffff', 100, '#ffffff'), Pop(_tit('−', 220, '#ffd02e'), 820, 450, q.t(41, 'volta') - .1), ET('47 DIAS', 1130, 460, q.t(41, 'quarenta') - .12, 99, AM, AZE, 100), Pop(_tit('=', 180, '#ffd02e'), 1470, 450, q.t(41, 'dias') - .1), ET('CARNAVAL', 960, 710, q.t(41, 'dias') + .15, 99, ROSA, '#ffffff', 120, '#ffffff'), ET('O CARNAVAL DE QUALQUER ANO', 960, 180, .12, 99, BR, AZE, 72))
@plano(p(41, 'Em') - .15, t0(42) - .20)
def l_2027(q): a = q.t(41, 'dois') + .1; return BO('blo_a', q, .56, 6.), J(ET('2027', 960, 150, q.t(41, 'dois') - .1, 99, AM, AZE, 96), Pop(folha_('MARÇO', 28, 'Páscoa'), 1560, 520, .12, 99., 3., 1.0), Linha(610, 1310, 520, 47, a, a + 1.1), Pop(folha_('FEVEREIRO', 9, 'terça de Carnaval'), 350, 520, q.t(41, 'nove') - .15, 99., -3., 1.1))
# ================================================================ 12. O ECLIPSE
@plano(t0(42) - .20, p(42, 'No') - .15)
def m_convidado(q): return FotoK('blo_b', (0, .5, .5, 1.05), (q.dur, .5, .4, 1.3)), J(ET('CONVIDADO ESPECIAL', 960, 420, q.t(42, 'convidado') - .1, 99, AM, AZE, 96), Pop(_tit('?', 230, '#ffffff'), 960, 640, q.t(42, 'especial') - .05))
@plano(p(42, 'No') - .15, p(42, 'Lua') - .25)
def m_sabado(q): return BO('blo_b', q, .56, 6., (1.2, 1.3)), J(Pop(folha_('FEVEREIRO', 6, 'sábado de Carnaval'), 960, 470, q.t(42, 'seis') - .15, 99., 0., 1.45))
class Eclipse:
    """Sol e Lua de verdade no tamanho: a Lua entra na frente. modo 'anel' termina no anel; 'parcial' para com 84% coberto"""
    def __init__(s, q, ta, tb, modo='anel', x=960, y=470, r=330, k=.93, tc=None): s.p = (ta, tb, modo, x, y, r, k, tc); s.b = Luaz(dur=1.).b; yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32); d = np.hypot(xx * 2 - x, yy * 2 - y); s.h = cv2.resize(np.clip(np.exp(-(np.maximum(d - r, 0)) / 95.) * .55, 0, 1), (W, H))[..., None]; s.d = np.hypot(np.arange(W)[None] - x, np.arange(H)[:, None] - y).astype(np.float32)
    def area(s, d, k):
        if d >= 1 + k: return 0.
        if d <= abs(1 - k): return min(1., k * k)
        a, b = math.acos((d * d + 1 - k * k) / (2 * d)), math.acos((d * d + k * k - 1) / (2 * d * k)); return (a - math.sin(2 * a) / 2 + k * k * (b - math.sin(2 * b) / 2)) / math.pi
    def __call__(s, t):
        ta, tb, modo, x, y, r, k, tc = s.p; alvo = 0.
        if modo == 'parcial': lo, hi = 0., 2.; [None for _ in range(40) if (lambda m_: (lo := m_) if False else None)(0)]; alvo = s._d84(k)
        u = sv(ta, tb, t); dd = 2.15 + (alvo - 2.15) * u; ang = math.radians(28); mx, my = x + dd * r * math.cos(ang), y - dd * r * math.sin(ang) * .8; cob = s.area(math.hypot(mx - x, my - y) / r, k); s.cob = cob
        o = s.b.astype(np.float32) * (.4 + .6 * cob); o += np.array((255, 176, 66), np.float32) * s.h * (1 - .72 * cob); o = np.clip(o, 0, 255).astype(np.uint8)
        g_ = np.zeros((H, W, 3), np.uint8); e = np.clip(1 - (s.d / r) ** 2, 0, 1) ** .35; sol = (np.array((255, 222, 128), np.float32) * (.92 + .08 * e[..., None])).clip(0, 255).astype(np.uint8); m_ = np.zeros((H, W), np.uint8); cv2.circle(m_, (int(x * 8), int(y * 8)), int(r * 8), 255, -1, cv2.LINE_AA, 3); cv2.circle(m_, (int(mx * 8), int(my * 8)), int(r * k * 8), 0, -1, cv2.LINE_AA, 3); m3 = cv2.merge([m_] * 3); return cv2.add(cv2.multiply(o, 255 - m3, scale=1 / 255.), cv2.multiply(sol, m3, scale=1 / 255.))
    @functools.lru_cache(None)
    def _d84(s, k):
        lo, hi = 0., 2.; f = math.hypot(math.cos(math.radians(28)), math.sin(math.radians(28)) * .8)
        for _ in range(50):
            m_ = (lo + hi) / 2
            if s.area(m_ * f, k) > .84: lo = m_
            else: hi = m_
        return (lo + hi) / 2
@plano(p(42, 'Lua') - .25, t0(43) - .20)
def m_eclipse(q): return Eclipse(q, .3, q.t(42, 'anular') + .2), J(ET('ECLIPSE SOLAR ANULAR', 960, 900 - 780, q.t(42, 'eclipse') - .1, 99, AM, AZE, 80))
@plano(t0(43) - .20, p(43, 'No') - .15 if False else p(43, 'Rio') - .30)
def m_brasil(q): m_ = Mapa(BRA, (0, -52, -14.5, 78), (q.dur, -51, -14.8, 66)); T_ = ['Acre', 'Amazonas', 'Roraima', 'Rondônia', 'Pará', 'Amapá', 'Tocantins', 'Maranhão', 'Piauí', 'Ceará', 'Rio Grande do Norte', 'Paraíba', 'Pernambuco', 'Alagoas', 'Sergipe', 'Bahia', 'Minas Gerais', 'Espírito Santo', 'Rio de Janeiro', 'São Paulo', 'Paraná', 'Santa Catarina', 'Rio Grande do Sul', 'Mato Grosso do Sul', 'Mato Grosso', 'Goiás', 'Distrito Federal']; return m_, J(Acende(m_, T_, q.t(43, 'Brasil') - .2, f=.36), ET('O BRASIL INTEIRO VÊ', 420, 200, q.t(43, 'Brasil') + .1, 99, AM, AZE, 62), ET('pelo menos em parte', 420, 320, q.t(43, 'inteiro') + .1, 99, BR, AZE, 50))
class Pct:
    def __init__(s, e, x, y, ta): s.e, s.p = e, (x, y, ta)
    def __call__(s, im, t): x, y, ta = s.p; return cola(np.ascontiguousarray(im), _tit(f'{int(round(100 * s.e.cob))}%', 230, '#ffffff'), x, y, pop(t, ta, 99., .3)) if t > ta else im
@plano(p(43, 'Rio') - .30, p(43, 'numa') - .20)
def m_84(q): e = Eclipse(q, .4, q.t(43, 'quatro') + .3, 'parcial', x=600, y=490, r=300); return e, J(ET('NO RIO', 1370, 230, .25, 99, AM, AZE, 80), Pct(e, 1370, 480, q.t(43, 'cobrir') - .1), ET('do Sol coberto, no começo da tarde', 1370, 700, q.t(43, 'comeco') - .1, 99, BR, AZE, 46))
@plano(p(43, 'numa') - .20, p(43, 'da') - .1 if False else p(43, 'anel') - .55)
def m_chui(q): b = q.t(43, 'Chui') + .35; m_ = Mapa(RSB, (0, -53.2, -31.2, 9.8), (b, -53.0, -32.6, 5.4)); return Passa((0, m_), (b, FotoK('chui_f', (0, .5, .5, 1.05), (q.dur - b + .4, .5, .42, 1.2)))), Ate(b, J(Ponto(m_, -53.46, -33.69, 'CHUÍ', 230, -90, q.t(43, 'perto') - .15, co='#ff5a4d', tam=72), ET('SÓ NUMA FAIXA DO LITORAL', 960, 130, q.t(43, 'faixa') - .1, 99, AM, AZE, 66)))
@plano(p(43, 'anel') - .55, P0('k12'))
def m_anel(q): return FotoK('ecl_b', (0, .5, .52, 1.1), (q.dur, .5, .51, 2.3)), J(Pop(_tit('ANEL DE FOGO', 190, '#ffd02e'), 960, 850 - 640, q.t(43, 'anel') - .1))
TOON('k12')
@plano(P1('k12'), p(45, 'Mas') - .15)
def m_china(q): b = q.t(45, 'comeca') - .15; return Passa((0, FotoK('chin_b', (0, .6, .45, 1.05), (b, .72, .38, 1.3))), (b, FotoK('chin_a', (0, .45, .5, 1.05), (q.dur - b, .40, .42, 1.35)))), J(Pop(_tit('ANO NOVO CHINÊS', 160, '#ffd02e'), 960, 170, q.t(45, 'Ano') - .1), ET('TAMBÉM SEGUE A LUA', 960, 330, q.t(45, 'segue') - .1, 99, BR, AZE, 62))
class Proprios:
    """oculos de eclipse, de papelao, desenhados: esses protegem"""
    def __init__(s, ta, x=960, y=480): s.p = (ta, x, y)
    def __call__(s, im, t):
        ta, x, y = s.p
        if t < ta: return im
        def f(c, _):
            k = 1.45 * pop(t, ta, 99., .3); c.translate(x, y); c.rotate(.03 * math.sin(t * 1.6)); c.scale(k, k)
            c.move_to(-290, -78); c.line_to(290, -78); c.curve_to(306, -78, 312, -66, 308, -50); c.line_to(286, 62); c.curve_to(282, 82, 268, 90, 248, 90); c.line_to(78, 90); c.curve_to(48, 90, 40, 26, 0, 26); c.curve_to(-40, 26, -48, 90, -78, 90); c.line_to(-248, 90); c.curve_to(-268, 90, -282, 82, -286, 62); c.line_to(-308, -50); c.curve_to(-312, -66, -306, -78, -290, -78); c.close_path(); c.set_source_rgba(*cor('#ff8a2a')); c.fill_preserve(); c.set_source_rgba(*cor('#ffffff')); c.set_line_width(9); c.stroke()
            for sd in (-1, 1): redondo(c, sd * 162 - 88, -46, 176, 102, 20); c.set_source_rgba(*cor('#0b0d14')); c.fill_preserve(); c.set_source_rgba(*cor('#ffd9a8')); c.set_line_width(5); c.stroke(); c.arc(sd * 162 + 30, -8, 15, 0, 6.2832); c.set_source_rgba(*cor('#ffb03a')); c.fill(); c.arc(sd * 162 + 37, -14, 13.5, 0, 6.2832); c.set_source_rgba(*cor('#0b0d14')); c.fill()
        return Anim(f)(im, t)
@plano(p(45, 'Mas') - .15, p(45, 'Oculos', 2) - .15)
def m_atencao(q): return FotoK('oc_d', (0, .5, .5, 1.02), (q.dur, .55, .45, 1.25)), J(ET('ATENÇÃO!', 960, 150, q.t(45, 'atencao') - .1, 99, VEM, '#ffffff', 92, '#ffffff'), Proprios(q.t(45, 'com') - .1), Pop(G.marca(True, 170), 1390, 600, q.t(45, 'oculos') + .25), ET('SÓ COM ÓCULOS PRÓPRIOS PARA ECLIPSE', 960, 810, q.t(45, 'oculos') - .1, 99, AM, AZE, 62))
class Escuros:
    """oculos escuros comuns, desenhados: nao protegem"""
    def __init__(s, ta, x=960, y=430): s.p = (ta, x, y)
    def __call__(s, im, t):
        ta, x, y = s.p
        if t < ta: return im
        def f(c, _):
            k = 1.5 * pop(t, ta, 99., .3); c.translate(x, y); c.scale(k, k)
            for sd in (-1, 1): c.save(); c.scale(sd, 1); c.move_to(28, -70); c.curve_to(120, -96, 240, -84, 262, -62); c.curve_to(270, 40, 206, 96, 146, 92); c.curve_to(74, 88, 34, 20, 28, -70); c.close_path(); c.set_source_rgba(*cor('#11131c')); c.fill_preserve(); c.set_source_rgba(*cor('#ffffff')); c.set_line_width(9); c.stroke(); c.move_to(70, -52); c.line_to(150, -60); c.line_to(96, 30); c.line_to(60, -10); c.close_path(); c.set_source_rgba(1, 1, 1, .16); c.fill(); c.restore()
            c.move_to(-30, -52); c.curve_to(-12, -72, 12, -72, 30, -52); c.set_source_rgba(*cor('#ffffff')); c.set_line_width(13); c.stroke()
        return Anim(f)(im, t)
@plano(p(45, 'Oculos', 2) - .15, t0(46) - .25)
def m_escuros(q): return BO('ecl_par', q, .5, 5., (1.05, 1.2)), J(Escuros(.12), Pop(G.marca(False, 300), 960, 440, q.t(45, 'nao') - .05), ET('OLHAR DIRETO MACHUCA OS OLHOS', 960, 790, q.t(45, 'olhar') - .1, 99, VEM, '#ffffff', 68, '#ffffff'))
# ================================================================ 13. FECHO
TOON('k13')
@plano(P1('k13'), t0(47) - .20)
def n_cidade(q): m_ = Mapa(BRA, (0, -52, -14.5, 72), (q.dur, -49, -14.8, 58)); return m_, J(ET('NA SUA CIDADE É...', 960, 140, q.t(46, 'sua') - .1, 99, BR, AZE, 66), ET('FERIADO?', 560, 420, q.t(46, 'feriado') - .1, 99, VER, '#ffffff', 92, '#ffffff'), ET('PONTO FACULTATIVO?', 1300, 580, q.t(46, 'ponto') - .1, 99, '#d9702f', '#ffffff', 76, '#ffffff'), ET('CONTA AÍ NOS COMENTÁRIOS', 960, 820, q.t(46, 'Conta') - .1, 99, VEM, '#ffffff', 70, '#ffffff'))
@plano(t0(47) - .20, p(47, 'porque') - .15)
def n_445(q): return BO('greg_c', q, .5, 6., (1.0, 1.2), (.5, .3)), J(ET('ASSISTE TAMBÉM', 960, 150, q.t(47, 'assiste') - .1, 99, BR, AZE, 66), Contador(960, 420, q.t(47, 'quatrocentos') - .3, 1.2, 0, 445, 99, 400), ET('O ANO QUE TEVE 445 DIAS', 960, 720, q.t(47, 'dias') - .3, 99, AM, AZE, 72))
@plano(p(47, 'porque') - .15, P0('k14'))
def n_confusao(q): return FotoK('bicc', (0, .4, .4, 1.05), (q.dur, .55, .36, 1.35)), J(ET('É LÁ QUE COMEÇA A CONFUSÃO', 960, 160, q.t(47, 'comeca') - .1, 99, AM, AZE, 72))
TOON('k14')
@plano(P1('k14'), TOTAL)
def n_fim(q): return Fim(Borra(FotoK('esc_c', (0, .5, .5, 1.05), (q.dur, .5, .5, 1.25)), 7., .42)), J(ET('INSCREVA-SE', 560, 690, .25, 99, VEM, '#ffffff', 84, '#ffffff'), Preto(q.dur - .7, q.dur - .05))
