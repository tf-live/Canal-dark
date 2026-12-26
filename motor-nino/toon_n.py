"""Personagens do video do El Nino: TiCo, Polly, Vo Nino, Dra. Nara e Teo em cima de foto real fora de foco."""
from cena import *
from tt_n import T
def plan(n): a, b = T[n]; return a, b - a
cam2 = lambda d, a, b, f=23: D.caminho([(0, *a, f), (d, *b, f)])
# fundo de cada cena: (midia, recorte (cx, cy, zoom), desfoque, luz)
F = dict(n00=('m_seca_b', (.5, .5, 1.15), 9, 'dia'), n01=('m_senado_a', (.5, .62, 1.25), 9, 'dentro'), n02=('m_senado_a', (.6, .62, 1.4), 10, 'dentro'), n03=('m_seca_d', (.5, .5, 1.2), 9, 'dia'),
         n04=('pac_mundo2', (.5, .5, 1.25), 7, 'dentro'), n05=('m_mar', (.5, .62, 1.1), 8, 'dia'), n06=('m_mar', (.45, .62, 1.25), 8, 'dia'), n07=('goes_20261120', (.5, .5, 1.25), 8, 'dentro'),
         n08=('m_fort_b', (.5, .5, 1.12), 9, 'dia'), n09=('m_acude_c', (.4, .4, 1.25), 8, 'ocaso'))
def cena_(n, d, cam, at): f, rec, bo, lz = F[n]; return Cena(n, d, cam, at, f, rec, borra=bo, luz=lz)
UM = lambda s=1: (((.12 * s, .95, 2.60), (0, .83, 0)), ((.03 * s, .95, 2.08), (0, .86, 0)))
@plano
def n00():
    T0, d = plan('n00'); g = t0(10) - T0 - .12; cam = cam2(d, ((.10, .93, 3.35), (0, .80, 0)), ((.02, .92, 2.98), (0, .81, 0)))
    a = ator('tico', d, [('rb:m_gestic_talk_excited_01', .3, 1.9), ('rb:m_gestic_listen_neutral_02', 1., 8.)], -.35, 0, 13, cam, troca((0, None), (g - .15, cab('nino', .35))), caras=[(0, 'surpresa'), (g - .2, 'confuso', .22)], falas=[fala(9, T0)], seed=91)
    b = ator('nino', d, [('rb:m_gestic_listen_neutral_01', .5, .5 + g), ('rb:m_gestic_talk_self_assured_02', .4, 6.)], .35, 0, -13, cam, troca((0, cab('tico', -.35)), (g + .9, None)), caras=[(0, 'atento'), (g, 'confiante', .25), (d - .8, 'sorriso', .3)], falas=[fala(10, T0)], seed=92); return cena_('n00', d, cam, [a, b])
@plano
def n01():
    T0, d = plan('n01'); g = p(22, 'Ficou') - T0; cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .5, 8.)], 0, 0, -6, cam, caras=[(0, 'desconfiado'), (g, 'bravo', .22)], falas=[fala(22, T0)], seed=93); return cena_('n01', d, cam, [a])
@plano
def n02():
    T0, d = plan('n02'); g0 = t1(26) - T0 + .1; g = t0(28) - T0 - .2; cam = D.caminho([(0, (.12, .96, 2.65), (0, .85, 0), 23), (g, (.06, .96, 2.35), (0, .86, 0), 23), (d, (.02, .96, 2.15), (0, .87, 0), 23)])
    a = ator('teo', d, [('rb:m_gestic_talk_relaxed_02', .3, .3 + g), ('rb:m_gestic_shrug_02', .1, 4.)], 0, 0, 6, cam, troca((0, None), (g0, np.array([1.3, 1.25, 1.2])), (g - .1, None)), caras=[(0, 'desconfiado'), (g0, 'atento', .2), (g, 'tedio', .2)], falas=[fala(26, T0), fala(28, T0)], seed=94); return cena_('n02', d, cam, [a])
@plano
def n03():
    T0, d = plan('n03'); g = p(34, 'Castigo') - T0; cam = cam2(d, *UM(1))
    a = ator('nino', d, [('rb:m_gestic_thoughtful_01', .5, 8.)], 0, 0, 5, cam, caras=[(0, 'pensativo'), (g, 'triste', .25)], falas=[fala(34, T0)], seed=95, livre=False); return cena_('n03', d, cam, [a])
@plano
def n04():
    T0, d = plan('n04'); g = p(39, 'quem') - T0; cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_excited_02', .3, 6.5)], 0, 0, -6, cam, caras=[(0, 'pensativo'), (g, 'confiante', .22), (d - .7, 'sorriso', .25)], falas=[fala(39, T0)], seed=96); return cena_('n04', d, cam, [a])
@plano
def n05():
    T0, d = plan('n05'); g = p(50, 'O') - T0; cam = cam2(d, *UM(1))
    a = ator('nara', d, [('rb:f_gestic_talk_excited_01', .3, 6.)], 0, 0, 5, cam, caras=[(0, 'surpresa'), (g, 'alegre', .2)], falas=[fala(50, T0)], seed=97); return cena_('n05', d, cam, [a])
@plano
def n06():
    T0, d = plan('n06'); g = p(55, 'Sabe') - T0; cam = cam2(d, *UM(-1))
    a = ator('nara', d, [('rb:f_gestic_talk_neutral_02', .5, 8.)], 0, 0, -5, cam, caras=[(0, 'confiante'), (g, 'sorriso', .22)], falas=[fala(55, T0)], seed=98); return cena_('n06', d, cam, [a])
@plano
def n07():
    T0, d = plan('n07'); g = p(69, 'panico') - T0; cam = cam2(d, *UM(1))
    a = ator('tico', d, [('rb:m_gestic_talk_nervous_01', .4, 5.)], 0, 0, 6, cam, caras=[(0, 'confuso'), (g - .1, 'surpresa', .2)], falas=[fala(69, T0)], seed=99, livre=False); return cena_('n07', d, cam, [a])
@plano
def n08():
    T0, d = plan('n08'); g = p(80, 'faco') - T0; cam = cam2(d, *UM(-1))
    a = ator('polly', d, [('rb:f_gestic_talk_neutral_02', .5, 8.)], 0, 0, -6, cam, caras=[(0, 'pensativo'), (g, 'confuso', .2)], falas=[fala(80, T0)], seed=100); return cena_('n08', d, cam, [a])
@plano
def n09():
    T0, d = plan('n09'); g = p(87, 'tudo') - T0; cam = cam2(d, *UM(1))
    a = ator('nino', d, [('rb:m_gestic_talk_self_assured_02', .4, 6.)], 0, 0, 5, cam, caras=[(0, 'confiante'), (g, 'piscadela', .14), (g + .6, 'alegre', .22)], falas=[fala(87, T0)], seed=101); return cena_('n09', d, cam, [a])
if __name__ == '__main__': main(PL)
