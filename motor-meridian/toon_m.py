"""Personagens do video Projeto Meridian: 10 cenas curtas (uns 32 s) de Polly, Teo, Vo Nino, Dra. Nara e TiCo em cima de foto real fora de foco.
Tom do video: assunto serio (guerra, dinheiro publico, Justica). Ninguem sorri em cima de arma; o sorriso leve fica so na lembranca do Vo Nino (t02)
e no fecho (t10). Maos: gestos de conversa, sem dedo apontado para a camera."""
from cena import *
from tt_m import T
def plan(n): a, b = T[n]; return a, b - a
cam2 = lambda d, a, b, f=23: D.caminho([(0, *a, f), (d, *b, f)])
# fundo de cada cena: (midia, recorte (cx, cy, zoom), desfoque, luz, claridade da foto)
F = dict(t00=('m_pentagono2', (.5, .42, 1.25), 9, 'dia', 1.), t01=('m_mitre', (.5, .5, 1.18), 9, 'dia', 1.), t02=('m_capitolio2', (.5, .40, 1.25), 10, 'dia', 1.),
         t03=('m_pentagono', (.5, .5, 1.20), 9, 'dia', 1.), t04=('m_laser', (.5, .5, 1.18), 9, 'dia', 1.), t05=('m_tribunal', (.5, .5, 1.18), 9, 'dia', 1.),
         t06=('m_tribunal2', (.5, .5, 1.22), 9, 'dia', 1.), t07=('m_congresso_br', (.5, .5, 1.20), 9, 'dia', 1.), t09=('m_capitolio', (.5, .5, 1.18), 9, 'ocaso', .95),
         t10=('m_capitolio', (.42, .5, 1.28), 10, 'ocaso', .85))
def cena_(n, d, cam, at): f, rec, bo, lz, cl = F[n]; return Cena(n, d, cam, at, f, rec, borra=bo, luz=lz, clara=cl)
UM = lambda s=1: (((.12 * s, .95, 2.66), (0, .83, 0)), ((.03 * s, .95, 2.24), (0, .85, 0)))   # exame de 01/01: parar a aproximacao antes (cabeca longe da borda, maos acima da legenda)
TEO = lambda s=1: (((.12 * s, .96, 2.76), (0, .85, 0)), ((.02 * s, .96, 2.42), (0, .87, 0)))
SUSTO = dict(arregala=1.0, sobe=1.1, sorriso=.1, pupila=-.1)   # a 'surpresa' do kit abre a boca: antes da voz, le como boca fora da fala
SERIO = dict(franze=.30, sorriso=-.35, sobe_e=.30, sobe_d=-.05)   # rosto de fala seria: 'atento', 'desconfiado' e 'pensativo' trazem sorriso embutido
def fala_f(b, T0, forca):
    """a fala com a boca menos aberta (a vogal aberta, com dentes, le como sorriso largo no quadro parado)"""
    orig = Fa.boca; Fa.boca = functools.partial(orig, forca=forca)
    try: return fala(b, T0)
    finally: Fa.boca = orig

@plano
def t00():   # Polly: "Pera. O Elon Musk vai comandar soldado?"
    T0, d = plan('t00'); g = p(22, 'O') - T0; cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, -6, cam, caras=[(0, SUSTO), (max(.5, g + .2), 'confuso', .22)], falas=[fala_f(22, T0, .9)], seed=401); return cena_('t00', d, cam, [a])
@plano
def t01():   # Teo: "Entao os tres fazem o que?"
    T0, d = plan('t01'); cam = cam2(d, *TEO(1))
    a = ator('teo', d, [('rb:m_gestic_shrug_02', .35, 6.)], 0, 0, 6, cam, caras=[(0, 'desconfiado'), (.6, 'confuso', .2)], falas=[fala(61, T0)], seed=402); return cena_('t01', d, cam, [a])
@plano
def t02():   # Vo Nino: "Desse eu lembro."
    T0, d = plan('t02'); cam = cam2(d, *UM(1))
    a = ator('nino', d, [('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 5, cam, caras=[(0, 'confiante'), (.5, 'sorriso', .25)], falas=[fala(103, T0)], seed=403); return cena_('t02', d, cam, [a])
@plano
def t03():   # Polly: "E quem decide o que e apropriado?"
    T0, d = plan('t03'); g = p(133, 'apropriado') - T0; cam = cam2(d, *UM(1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, 6, cam, caras=[(0, SERIO), (max(.4, g - .2), 'confuso', .22)], falas=[fala_f(133, T0, .85)], seed=404); return cena_('t03', d, cam, [a])
@plano
def t04():   # Dra. Nara: "A conta e simples."
    T0, d = plan('t04'); cam = cam2(d, *UM(-1))
    a = ator('nara', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, -5, cam, caras=[(0, 'atento'), (.4, 'confiante', .22)], falas=[fala(138, T0)], seed=405); return cena_('t04', d, cam, [a])
@plano
def t05():   # Teo: "E isso pode?"
    T0, d = plan('t05'); cam = cam2(d, *TEO(-1))
    a = ator('teo', d, [('rb:m_gestic_talk_nervous_01', .3, 6.)], 0, 0, -6, cam, caras=[(0, 'desconfiado'), (.5, 'confuso', .2)], falas=[fala(179, T0)], seed=406); return cena_('t05', d, cam, [a])
@plano
def t06():   # Vo Nino: "Isso ja aconteceu uma vez."
    T0, d = plan('t06'); cam = cam2(d, *UM(-1))
    a = ator('nino', d, [('rb:m_gestic_talk_neutral_03', .5, 7.)], 0, 0, -5, cam, caras=[(0, SERIO), (1.2, 'neutro', .3)], falas=[fala_f(221, T0, .8)], seed=407); return cena_('t06', d, cam, [a])
@plano
def t07():   # Polly: "Ta. E o Brasil nisso?"
    T0, d = plan('t07'); g = p(295, 'Brasil') - T0; cam = cam2(d, *UM(1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, 6, cam, caras=[(0, 'atento'), (max(.4, g - .1), 'confuso', .22)], falas=[fala_f(295, T0, .9)], seed=408); return cena_('t07', d, cam, [a])
@plano
def t09():   # TiCo: "E voce? Deixava quem fabrica a arma ajudar a escolher a arma?"  Polly: "Ou acha que so quem fabrica sabe o que da pra fazer?"
    T0, d = plan('t09'); g = t0(360) - T0 - .12; cam = cam2(d, ((.10, .93, 3.35), (0, .80, 0)), ((.02, .92, 2.98), (0, .81, 0)))
    a = ator('tico', d, [('rb:m_gestic_talk_relaxed_02', .4, .4 + g), ('rb:m_gestic_listen_neutral_01', .5, 8.)], -.35, 0, 13, cam, troca((0, None), (g - .15, cab('polly', .35))), abre=15., caras=[(0, 'atento'), (1.0, SERIO, .3), (g + .3, 'atento', .3)], falas=[fala_f(359, T0, .75)], seed=409)   # abre=15: o rosto do TiCo nao passa de 15 graus da camera (de perfil o topete abre um vao); o olho vai ate a Polly
    b = ator('polly', d, [('rb:m_gestic_listen_neutral_02', .6, .6 + g), ('rb:f_gestic_talk_neutral_02', .4, 7.)], .35, 0, -13, cam, troca((0, cab('tico', -.35)), (g + .1, None)), caras=[(0, 'atento'), (g, 'confuso', .22), (d - .9, 'atento', .3)], falas=[fala_f(360, T0, .9)], seed=410); return cena_('t09', d, cam, [a, b])
@plano
def t10():   # Vo Nino: "Pode checar: e tudo verdade. As fontes tao na descricao."
    T0, d = plan('t10'); g = p(361, 'As') - T0; cam = cam2(d, ((.12, .95, 2.70), (0, .84, 0)), ((.02, .95, 2.36), (0, .86, 0)))
    a = ator('nino', d, [('rb:m_gestic_talk_neutral_03', .5, 7.)], 0, 0, 5, cam, caras=[(0, 'neutro'), (max(.8, g - .05), 'confiante', .35)], falas=[fala(361, T0)], seed=411); return cena_('t10', d, cam, [a])
if __name__ == '__main__': main(PL)
