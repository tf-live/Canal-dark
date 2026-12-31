"""Graficos da parte 'mesa' (o dinheiro, falas 87 a 119) do video EUA x Cuba. Tudo desenho nosso.
A balanca que nao pende (os dois verbos de Trump, um em cada prato), um ponto por preso (41 x 33 = 1.353), a linha de 1959 ate hoje,
a lista dos americanos, a vaga da licenca que ainda nao saiu, as duas perguntas com o mesmo tamanho e a peca que se afasta na mesa."""
from gn import *
import gn as _g
_tela, _img, _papel, _grupo = _g._tela, _g._img, _g._papel, _g._grupo
def ms_tem(i):
    """a midia pedida ja chegou? (as tres fotos que esta parte pediu em PEDIDOS_MIDIA.md tem plano B se nao chegarem)"""
    try: acha_midia(i); return True
    except FileNotFoundError: return False
# ---------------------------------------------------------------- a balanca desta parte
def ms_balanca(ang, t0=0., esq='LIBERTAR', dir_='TOMAR', cx=960, cy=200, L=430, e=1., t1=99., co=EUA, pousa=(None, None), brilho=None, letra='#ffffff'):
    """a balanca do video (a de gn.py), com o que esta parte precisa: as placas pousam nos pratos na hora em que a fala diz
    (pousa = (hora da esquerda, hora da direita); None = ja estava la), as duas da mesma cor (sao os dois verbos de Washington)
    e brilho(t) -> (esquerda, direita), de 0 a 1, acende um prato de cada vez. ang(t) em graus: positivo = o prato da direita desce.
    (Sem ponteiro no alto: com a marca do meio ele parecia uma cruz.)"""
    def f(c, t):
        k = sv(t0, t0 + .45, t) * (1 - sv(t1 - .3, t1, t))
        if k <= 0: return
        a = math.radians(ang(t)); ge, gd = brilho(t) if brilho else (0., 0.)
        def d():
            c.save(); c.translate(cx, cy); c.scale(e, e)
            mt = C.LinearGradient(0, -40, 0, 520); mt.add_color_stop_rgba(0, *cor('#f0d27a')); mt.add_color_stop_rgba(1, *cor('#9a7424')); bd = '#3a2a08'
            def metal(w=7): c.set_source(mt); c.fill_preserve(); c.set_source_rgba(*cor(bd)); c.set_line_width(w); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
            redondo(c, -16, -10, 32, 520, 10); metal(); redondo(c, -190, 500, 380, 44, 18); metal()
            c.save(); c.rotate(a); redondo(c, -L, -11, 2 * L, 22, 11); metal(); c.restore()
            c.arc(0, -6, 30, 0, TAU); metal()
            for sg, nome, tp, g in ((-1, esq, pousa[0], ge), (1, dir_, pousa[1], gd)):
                px, py = sg * (L - 20) * math.cos(a), sg * (L - 20) * math.sin(a); yb = py + 300
                c.set_source_rgba(*cor(bd)); c.set_line_width(4)
                for dx in (-150, 150): c.move_to(px, py); c.line_to(px + dx, yb); c.stroke()
                if g > .01: gl = C.RadialGradient(px, yb - 20, 20, px, yb - 20, 300); gl.add_color_stop_rgba(0, 1, .86, .45, .50 * g); gl.add_color_stop_rgba(1, 1, .8, .3, 0); c.set_source(gl); c.arc(px, yb - 20, 300, 0, TAU); c.fill()
                c.move_to(px - 176, yb); c.curve_to(px - 150, yb + 74, px + 150, yb + 74, px + 176, yb); c.close_path(); metal(6)
                u = 1. if tp is None else lp(tp, tp + .28, t)
                if u <= 0: continue
                q = 1 - (1 - u) ** 3; dy = -(1 - q) * 120 - 8 * g; al = min(1., u * 2.2); w_ = larg(nome, 62) + 70
                if g > .01: redondo(c, px - w_ / 2 - 11, yb - 103 + dy, w_ + 22, 114, 13); c.set_source_rgba(*cor(AMB, .95 * g)); c.set_line_width(9); c.stroke()
                redondo(c, px - w_ / 2, yb - 92 + dy, w_, 92, 8); c.set_source_rgba(*cor(co, al)); c.fill_preserve(); c.set_source_rgba(*cor(bd, al)); c.set_line_width(5); c.stroke(); tx(c, nome, px, yb - 46 + dy, 62, letra, a=al)
            c.restore()
        _grupo(c, k, d, 30)
    return f
# ---------------------------------------------------------------- um ponto por pessoa
def ms_grade(n, t0=0., x0=985, y0=150, cols=41, lin=33, passo=21, r=7., co=PAP, t1=99.):
    """grade de pontos que enche da esquerda para a direita e de cima para baixo: n(t) pontos acesos; a linha que esta enchendo fica na cor do numero.
    41 colunas x 33 linhas = 1.353: cada ponto e uma pessoa da contagem"""
    tot = cols * lin
    def f(c, t):
        if t < t0 or t > t1: return
        k = int(max(0, min(tot, round(n(t))))); al = min(1., (t1 - t) / .2)
        if k <= 0: return
        cheias = (k // cols) * cols if k < tot else tot
        for a_, b_, cc in ((0, cheias, co), (cheias, k, AMB)):
            if b_ <= a_: continue
            c.new_path()
            for i in range(a_, b_): c.new_sub_path(); c.arc(x0 + (i % cols) * passo, y0 + (i // cols) * passo, r, 0, TAU)
            c.set_source_rgba(*cor(cc, .93 * al)); c.fill()
    return f
# ---------------------------------------------------------------- a linha de 1959 ate hoje
def ms_linha(ta, tb, t0=0., x0=300, x1=1620, y=760, a0=1959, a1=2026, co=CUB, rot='O MESMO GRUPO NO GOVERNO', t1=99.):
    """faixa escura com uma barra so, que sai de a0 e chega em a1 entre ta e tb; o ano corre no canto. Sem numero inventado: so os dois anos das pontas"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            u = 1 - (1 - lp(ta, tb, t)) ** 2; W_ = x1 - x0
            redondo(c, x0 - 50, y - 124, W_ + 100, 214, 14); c.set_source_rgba(*cor('#0e0d0c', .88)); c.fill()
            tx(c, rot, x0, y - 76, 46, '#ffffff', ali=-1); tx(c, str(int(round(a0 + (a1 - a0) * u))), x1, y - 76, 62, AMB, ali=1)
            redondo(c, x0, y - 28, W_, 56, 10); c.set_source_rgba(1, 1, 1, .12); c.fill()
            c.set_source_rgba(1, 1, 1, .30); c.set_line_width(3)
            for ano in range(a0 - a0 % 10 + 10, a1, 10): xx = x0 + (ano - a0) / (a1 - a0) * W_; c.move_to(xx, y + 34); c.line_to(xx, y + 48)
            c.stroke()
            ww = max(24., W_ * u); redondo(c, x0, y - 28, ww, 56, 10); c.set_source_rgba(*cor(co)); c.fill_preserve(); c.set_source_rgba(*cor('#0e0d0c')); c.set_line_width(4); c.stroke()
            tx(c, str(a0), x0, y + 62, 38, '#ffffff', ali=-1)
            if u > .97: tx(c, str(a1), x1, y + 62, 38, '#ffffff', ali=1, a=lp(.97, 1., u))
        _grupo(c, k, d, 24)
    return f
# ---------------------------------------------------------------- a lista dos americanos
def ms_lista(t0, ta, x=1400, y=520, w=560, h=600, giro=2., titulo='LISTA DOS AMERICANOS', item='INDENIZAÇÃO', onde=2, n=6, co=EUA, t1=99.):
    """folha de lista com a faixa de quem escreveu. Os outros itens sao riscos cinza (a fala nao diz quais eram, entao a tela nao inventa);
    na hora ta, um deles vira o item dito, com marca-texto e o quadradinho marcado"""
    def f(c, t):
        k = sv(t0, t0 + .35, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            c.save(); c.translate(x, y); c.rotate(math.radians(giro)); c.translate(-w / 2, -h / 2)
            c.set_source_rgba(0, 0, 0, .30); redondo(c, 8, 14, w, h, 6); c.fill(); _papel(c, 0, 0, w, h, 6, '#f4efe2', '#b9ab8c')
            c.save(); redondo(c, 0, 0, w, h, 6); c.clip(); c.rectangle(0, 0, w, 100); c.set_source_rgba(*cor(co)); c.fill(); c.restore(); tx(c, titulo, w / 2, 52, cabe(titulo, 54, w - 60), '#ffffff')
            for j in range(n):
                yy = 168 + j * (h - 210) / (n - 1); a = sv(ta, ta + .3, t) if j == onde else 0.
                redondo(c, 38, yy - 21, 42, 42, 7); c.set_source_rgba(*cor('#8d8778', .9)); c.set_line_width(4); c.stroke()
                if a < 1: redondo(c, 104, yy - 9, (w - 160) * (.92, .66, 1., .78, .58, .86)[j % 6], 18, 9); c.set_source_rgba(*cor('#8d8778', .55 * (1 - a))); c.fill()
                if a > 0:
                    redondo(c, 96, yy - 34, (w - 130) * min(1., a * 1.25), 68, 8); c.set_source_rgba(*cor(AMB, .62 * a)); c.fill(); tx(c, item, 112, yy + 1, cabe(item, 56, w - 170), TIN, ali=-1, a=a)
                    c.set_source_rgba(*cor(TIN, a)); c.set_line_width(8); c.set_line_cap(C.LINE_CAP_ROUND); c.set_line_join(C.LINE_JOIN_ROUND); c.move_to(45, yy); c.line_to(57, yy + 13); c.line_to(79, yy - 19); c.stroke()
            c.restore()
        _grupo(c, k, d, 30)
    return f
# ---------------------------------------------------------------- seta entre duas pecas, vaga de documento que ainda nao saiu
def ms_seta(t0, x0, y0, x1, y1, co=AMB, w=13, d=.45, t1=99.):
    def f(c, t):
        if t0 <= t <= t1: seta(c, x0, y0, x1, y1, co, w, lp(t0, t0 + d, t))
    return f
def ms_vaga(t0, x, y, w=560, h=240, titulo='LICENÇA', sub='do governo americano', co=EUA, t1=99.):
    """lugar de um documento que ainda nao existe: caixa de borda tracejada (os tracos andam devagar) com o nome do que falta"""
    def f(c, t):
        k = sv(t0, t0 + .3, t) * (1 - sv(t1 - .25, t1, t))
        if k <= 0: return
        def d():
            redondo(c, x - w / 2, y - h / 2, w, h, 16); c.set_source_rgba(*cor('#0e0d0c', .62)); c.fill_preserve(); c.set_dash([26, 16], -t * 16); c.set_source_rgba(*cor(co)); c.set_line_width(6); c.stroke(); c.set_dash([])
            tx(c, titulo, x, y - 34, cabe(titulo, 96, w - 80), '#ffffff'); tx(c, sub, x, y + 52, cabe(sub, 40, w - 60, FC), co, FC)
        _grupo(c, k, d, 20)
    return f
# ---------------------------------------------------------------- cartao de pergunta (os dois tem o mesmo tamanho)
@functools.lru_cache(8)
def ms_pergunta_sp(linhas, w=800, h=470, tam=62, co=CIN):
    """cartao de papel com a pergunta em cima e lugar embaixo para o carimbo da resposta"""
    m = 46; s, c = _tela(w + 2 * m, h + 2 * m); _papel(c, m, m, w, h, 12); c.save(); redondo(c, m, m, w, h, 12); c.clip(); c.rectangle(m, m, w, 16); c.set_source_rgba(*cor(co)); c.fill(); c.restore()
    hl = tam * 1.3
    for i, l in enumerate(linhas): tx(c, l, m + w / 2, m + 86 + i * hl, cabe(l, tam, w - 80, FC), TIN, FC)
    yy = m + 86 + (len(linhas) - 1) * hl + hl * .9; c.rectangle(m + 60, yy, w - 120, 3); c.set_source_rgba(*cor('#b9ab8c')); c.fill()
    return som(_img(s), 12, 16, .5)
# ---------------------------------------------------------------- peca que se afasta
class MsAnda:
    """peca que ja esta na mesa e anda de (x0, y0) para (x1, y1) entre ta e tb, girando um tico e perdendo um pouco da cor (a socia que se afasta)"""
    def __init__(s, sp, x0, y0, x1, y1, ta, tb, t0=0., t1=99., giro=0., apaga=1.): s.p = (sp, x0, y0, x1, y1, ta, tb, t0, t1, giro, apaga)
    def __call__(s, im, t):
        sp, x0, y0, x1, y1, ta, tb, t0, t1, gi, ap = s.p
        if not t0 <= t <= t1: return im
        u = sv(ta, tb, t); return cola(np.ascontiguousarray(im), sp, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 1., gi * u, min(1., (t - t0) / .22) * min(1., (t1 - t) / .2) * (1 - (1 - ap) * u))
