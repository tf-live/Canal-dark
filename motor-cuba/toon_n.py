"""Personagens do video EUA x Cuba: 13 cenas curtas (uns 41 s) de Polly, Vo Nino, TiCo, Teo e Dra. Nara em cima de foto real fora de foco.
Tom do video: conflito em andamento. Ninguem sorri em cima de bomba, ferido, preso ou apagao; o riso leve fica na historia antiga (t00, t03, t05)."""
from cena import *
from tt_n import T
def plan(n): a, b = T[n]; return a, b - a
cam2 = lambda d, a, b, f=23: D.caminho([(0, *a, f), (d, *b, f)])
# fundo de cada cena: (midia, recorte (cx, cy, zoom), desfoque, luz, claridade da foto)
F = dict(t00=('c_hotel', (.5, .52, 1.12), 9, 'dia', 1.), t01=('c_gtmo1', (.5, .5, 1.20), 9, 'dia', 1.), t02=('c_gtmo_portao', (.5, .45, 1.18), 9, 'dia', 1.),
         t03=('c_hotel50', (.5, .5, 1.20), 9, 'dia', 1.), t04=('c_charutos2', (.5, .5, 1.25), 10, 'dentro', .9), t05=('c_capitolio_hav', (.55, .45, 1.15), 10, 'dia', 1.),
         t06=('c_baia', (.42, .5, 1.20), 9, 'ocaso', 1.), t07=('c_porto_hoje', (.5, .5, 1.18), 9, 'ocaso', .92), t08=('c_moa_mina', (.5, .5, 1.15), 9, 'dia', 1.),
         t09=('c_moa_mina', (.42, .5, 1.25), 9, 'dia', 1.), t10=('c_baia', (.58, .5, 1.28), 9, 'ocaso', 1.), t11=('c_onu', (.5, .5, 1.18), 9, 'dentro', .95),
         t12=('c_baia', (.5, .5, 1.15), 10, 'ocaso', .82))
def cena_(n, d, cam, at): f, rec, bo, lz, cl = F[n]; return Cena(n, d, cam, at, f, rec, borra=bo, luz=lz, clara=cl)
UM = lambda s=1: (((.12 * s, .95, 2.60), (0, .83, 0)), ((.03 * s, .95, 2.08), (0, .86, 0)))
TEO = lambda s=1: (((.12 * s, .96, 2.70), (0, .85, 0)), ((.02 * s, .96, 2.25), (0, .86, 0)))
SERIO = dict(franze=.30, sorriso=-.35, sobe_e=.30, sobe_d=-.05)   # rosto de fala seria: 'atento', 'desconfiado' e 'pensativo' trazem sorriso embutido
def fala_f(b, T0, forca):
    """a fala com a boca menos aberta (a vogal aberta, com dentes, le como sorriso largo no quadro parado)"""
    orig = Fa.boca; Fa.boca = functools.partial(orig, forca=forca)
    try: return fala(b, T0)
    finally: Fa.boca = orig

@plano
def t00():   # Polly: "Ta, mas essa briga e de agora?"  Vo Nino: "De agora? Ela e mais velha que eu."
    T0, d = plan('t00'); g = t0(11) - T0 - .12; cam = cam2(d, ((.10, .93, 3.35), (0, .80, 0)), ((.02, .92, 2.98), (0, .81, 0)))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, .4 + g), ('rb:f_gestic_listen_excited_01', .6, 8.)], -.35, 0, 13, cam, troca((0, None), (g - .25, cab('nino', .35))), caras=[(0, 'confuso'), (g + .2, 'atento', .22), (d - 1.4, 'sorriso', .3)], falas=[fala(10, T0)], seed=301)
    b = ator('nino', d, [('rb:m_gestic_listen_neutral_01', .5, .5 + g), ('rb:m_gestic_talk_relaxed_02', .6, 6.)], .35, 0, -13, cam, troca((0, cab('polly', -.35)), (g + 1.1, None)), caras=[(0, 'atento'), (g, 'surpresa', .2), (g + 1.0, 'sorriso', .3)], falas=[fala(11, T0)], seed=302); return cena_('t00', d, cam, [a, b])
@plano
def t01():   # TiCo: "E hoje, quanto ta?"
    T0, d = plan('t01'); cam = cam2(d, ((.12, .97, 2.80), (0, .88, 0)), ((.03, .97, 2.42), (0, .90, 0)))
    a = ator('tico', d, [('rb:m_gestic_talk_relaxed_02', .4, 5.)], 0, 0, 6, cam, caras=[(0, 'atento'), (.3, 'confuso', .2)], falas=[fala(22, T0)], seed=303); return cena_('t01', d, cam, [a])
@plano
def t02():   # Teo: "Perai. Bombardearam um pais onde eles pagam aluguel?"
    T0, d = plan('t02'); g = p(26, 'Bombardearam') - T0; cam = cam2(d, *TEO(1))
    a = ator('teo', d, [('rb:m_gestic_talk_nervous_01', .3, 7.)], 0, 0, 6, cam, caras=[(0, 'desconfiado'), (max(.3, g - .1), 'surpresa', .22), (d - .9, 'confuso', .25)], falas=[fala(26, T0)], seed=304); return cena_('t02', d, cam, [a])
@plano
def t03():   # Polly: "Telefone de ouro?!"
    T0, d = plan('t03'); cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_excited_01', .4, 6.)], 0, 0, -6, cam, caras=[(0, 'surpresa'), (1.2, 'confuso', .25)], falas=[fala(34, T0)], seed=305); return cena_('t03', d, cam, [a])
@plano
def t04():   # Teo: "Garantiu o dele e fechou a porta."
    T0, d = plan('t04'); cam = cam2(d, *TEO(-1))
    a = ator('teo', d, [('rb:m_gestic_shrug_02', .1, 5.)], 0, 0, -6, cam, caras=[(0, 'desconfiado'), (1.3, 'tedio', .25)], falas=[fala(45, T0)], seed=306); return cena_('t04', d, cam, [a])
@plano
def t05():   # Vo Nino: "E e ai que o Brasil entra na historia."
    T0, d = plan('t05'); g = p(52, 'Brasil') - T0; cam = cam2(d, *UM(1))
    a = ator('nino', d, [('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 5, cam, caras=[(0, 'confiante'), (max(.4, g), 'sorriso', .25)], falas=[fala(52, T0)], seed=307); return cena_('t05', d, cam, [a])
@plano
def t06():   # Polly: "Libertar ou tomar. Qual dos dois?"
    T0, d = plan('t06'); g = p(68, 'Qual') - T0; cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, -6, cam, caras=[(0, SERIO), (max(.4, g - .15), 'confuso', .22)], falas=[fala_f(68, T0, .58)], seed=308); return cena_('t06', d, cam, [a])
@plano
def t07():   # Teo: "Fase um de que?"
    T0, d = plan('t07'); cam = cam2(d, *TEO(1))
    a = ator('teo', d, [('rb:m_gestic_shrug_02', .35, 6.)], 0, 0, 6, cam, caras=[(0, 'desconfiado'), (.5, 'confuso', .2)], falas=[fala(85, T0)], seed=309); return cena_('t07', d, cam, [a])
@plano
def t08():   # Dra. Nara: "Cobalto e niquel."
    T0, d = plan('t08'); cam = cam2(d, *UM(1))
    a = ator('nara', d, [('rb:f_gestic_talk_neutral_02', .4, 7.)], 0, 0, 5, cam, caras=[(0, 'atento'), (.4, 'confiante', .22)], falas=[fala(102, T0)], seed=310); return cena_('t08', d, cam, [a])
@plano
def t09():   # Teo: "Entao foi pelo cobalto!"
    T0, d = plan('t09'); cam = cam2(d, ((.10, .96, 2.75), (0, .85, 0)), ((.02, .96, 2.30), (0, .86, 0)))
    a = ator('teo', d, [('rb:m_gestic_talk_excited_01', .3, 6.)], 0, 0, 7, cam, caras=[(0, 'surpresa'), (1.3, 'atento', .25)], falas=[fala(111, T0)], seed=311); return cena_('t09', d, cam, [a])
@plano
def t10():   # Polly: "Libertar ou tomar..."
    T0, d = plan('t10'); cam = cam2(d, *UM(1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', 2.0, 8.)], 0, 0, 6, cam, caras=[(0, 'pensativo'), (1.5, 'atento', .3)], falas=[fala(118, T0)], seed=312); return cena_('t10', d, cam, [a])
@plano
def t11():   # Vo Nino: (...) "Agora tem telefonema."
    T0, d = plan('t11'); cam = cam2(d, *UM(-1))
    a = ator('nino', d, [('rb:m_gestic_shrug_02', .1, 5.)], 0, 0, -5, cam, caras=[(0, SERIO)], falas=[fala_f(132, T0, .8)], seed=336); return cena_('t11', d, cam, [a])
@plano
def t12():   # Vo Nino: "Pode checar: e tudo verdade. As fontes tao na descricao."
    T0, d = plan('t12'); g = p(158, 'As') - T0; cam = cam2(d, ((.12, .95, 2.65), (0, .84, 0)), ((.02, .95, 2.20), (0, .85, 0)))
    a = ator('nino', d, [('rb:m_gestic_talk_neutral_03', .5, 7.)], 0, 0, 5, cam, caras=[(0, 'neutro'), (max(.8, g - .05), 'confiante', .35)], falas=[fala(158, T0)], seed=327); return cena_('t12', d, cam, [a])
if __name__ == '__main__': main(PL)
