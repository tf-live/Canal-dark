"""Mapa de som do video da cheia (VanHalen): tudo preso nas palavras e nos cortes do filme."""
import sys, os, json, numpy as np
sys.argv = ['x', 'nada']; sys.path.insert(0, '/home/claude/factory/agua'); import filme as V
from filme import p, t0, t1, ABRE, TOTAL, PL
RP = '/home/claude/canal-dark'; sys.path.insert(0, RP + '/vanhalen'); import rascunho as R, banda, base as B
import soundfile as sf
N = {n: (a, z) for n, a, z, *_ in PL}; A = lambda n: N[n][0]; Z = lambda n: N[n][1]
info = json.load(open(RP + '/narracoes/itaipu-cheia/info.json')); past = RP + '/narracoes/itaipu-cheia'; vozes = []
import importlib.util; sys.path.insert(0, '/home/claude/factory'); import montar_audio_ano as MA
cen = json.load(open(RP + '/roteiros/itaipu-cheia.json'))['cenas']
LADO = dict(teo=-.10, nino=.10, tico=-.08, nara=.10, polly=.06)
for pt in info['partes']:
    tj = json.load(open(f"{past}/{pt['arquivo'][:-4]}.json")); al = tj['alignment']; pos = 0
    for c, a, z in R.cenas_da_parte(past, pt):
        tv = cen[c].get('fala_voz') or cen[c]['fala']; i = tj['texto'].index(tv, pos); pos = i + len(tv); w = MA.palavras_com_offset(tv); q = al['character_start_times_seconds'][i + w[0][1]]; vozes.append(dict(quem=cen[c]['voz'], arquivo=f"narracoes/itaipu-cheia/{pt['arquivo']}", em=round(t0(c) - (q - a), 3), de=round(float(a), 3), ate=round(float(z), 3), jeito='narracao', lado=LADO.get(cen[c]['voz'], 0), cena=c))
vozes.sort(key=lambda v: v['em'])
for a, b in zip(vozes, vozes[1:]):
    s = a['em'] + a['ate'] - a['de'] - b['em']
    if s > .02: a['ate'] = round(a['ate'] - s, 3)
# ---------------------------------------------------------------- a pedra que canta: as cinco notas da casa em marimba, vibrafone de arco e mar
def pedra(arq, dur, vezes, fim=False):
    bn = banda.Banda(7); T_ = 62 if False else __import__('musica').CASA['menor']; ev = []; L = [7, 12, 10, 14, 12] if fim else [7, 12, 10, 15, 14]
    for t, f, n in vezes:
        for k, g in enumerate(L[:n]):
            u = t + .46 * k; ev += [(u, 'marimba', T_ + g + 12, 1.6, .62 * f), (u, 'vibrafone_arco', T_ + g + 12, 3.2 if k == n - 1 else 1.1, .46 * f), (u + .01, 'kalimba', T_ + g + 24, 1.2, .30 * f)]
        ev.append((t - .15, 'mar_tambor', 0, 5., .34 * f))
    ev += [(.0, 'cellos_longo', T_ - 12, dur - .4, .20), (.0, 'violas_longo', T_ + 7, dur - .4, .13)]
    s, m = bn.toca(ev, dur); y = (s + 1.4 * m).astype(np.float32); y /= max(1e-6, float(np.abs(y).max())) / .6; sf.write(arq, y, B.SR, subtype='PCM_16')
b6 = p(6, 'batia'); pi, pf = A('b_ilha') - .1, Z('b_guarda') + .1; pedra(RP + '/som/pedra-que-canta.wav', pf - pi + .8, [(b6 - pi, 1., 5), (p(6, 'volta') - pi, .7, 3)])
li, lf = A('l_pedra') - .25, Z('l_pedra') + 1.4; pedra(RP + '/som/pedra-que-canta-2.wav', lf - li + 1.2, [(.35, .9, 4)])
# ---------------------------------------------------------------- lugares
amb = []
def lugar(nome, a, z, nivel=0, **k): amb.append(dict(nome=nome, de=round(max(0, a), 3), ate=round(z, 3), nivel=nivel, **k))
def L(nome, a, z=None, nivel=0, **k): lugar(nome, A(a), Z(z or a), nivel, **k)
L('deserto', 'a_povo', 'a_larga', 2); L('rio', 'a_sobe', 'a_muro', 3); L('mar', 'a_nao', None, 0); lugar('espaco', *ABRE, 0)
L('rio', 'm01', 'm02', 0); L('nascente', 'b_ilha', 'b_guarda', 2); L('sala', 'b_perguntas', None, -4); L('rio', 'b_checar', None, 0)
L('chuva', 'c_chove', None, 4); L('chuva', 'c_registro', None, -4); L('chuva', 'c_mapachuva', None, -3); L('sala', 'c_quadrado', None, -4); lugar('rio', p(11, 'quatrocentos') - .1, Z('c_quadrado'), 4, entra=.12); L('mar', 'c_nino', None, -4); L('tempestade', 'c_madrugada', None, 4); L('chuva', 'c_sentiu', None, 0); L('rio', 'c_trinta', 'c_media', 0)
L('rio', 'm03', None, 0); L('mar', 'c_pisc1', None, 2); L('rio', 'm04', None, 0); L('mar', 'c_pisc2', None, 3); L('rio', 'm05', None, 0); L('museu', 'c_quarta', None, -3)
L('rio', 'm06', None, 0); L('cerrado', 'd_partes', None, 0); L('servidor', 'd_turbinas', None, 3); L('sala', 'd_sobra', None, -3); L('rio', 'm07', None, 0); L('deserto', 'd_lago', None, -2); L('biblioteca', 'd_conta', None, -3); L('rio', 'm08', None, 0); L('rio', 'd_metro', 'd_folga', -4); L('rio', 'm09', None, 0); L('mar', 'd_acabou', None, 0)
L('mar', 'e_fundos', None, -2); L('cerrado', 'e_quatorze', 'e_medida', 1); L('mar', 'e_levanta', None, 4); L('mar', 'e_dia23', None, 1); L('mar', 'e_cataratas', None, -2); L('rio', 'm10', None, 0); L('mar', 'e_embora', None, 4); L('fazenda', 'e_caixa', None, 3); L('quarto', 'e_alerta', None, -2); L('mar', 'e_trabalha', None, 3); L('mar', 'e_triplo', None, -3)
L('rio', 'f_briga', 'f_vira', 1); L('deserto', 'f_mapa', None, -3); L('rio', 'f_trava', None, 2); L('rio', 'm11', None, 0); L('nascente', 'f_pousada', None, 4); L('transito', 'f_transito', None, 6); L('mar', 'f_dez', 'f_passarela', 5); L('rio', 'f_ponte', 'f_oitenta', 1); L('rio', 'f_pergunta', None, -3)
L('deserto', 'h_porque', None, 0); L('rio', 'm12', None, -1); L('museu', 'h_fronteira', None, -3); L('mar', 'h_sete', None, 4); L('mar', 'h_1965', None, -1); L('biblioteca', 'h_acordo', None, -1); L('rio', 'm13', 'm14', -3); L('obra', 'h_paredao', 'h_concreto', 3); L('servidor', 'h_potente', None, 3); L('museu', 'h_fecha', None, -3); L('rio', 'h_sobe', None, 2)
pr = p(58, 'parou'); lugar('mar', A('h_silencio'), pr + .7, 6, sai=2.6); lugar('quarto', pr + .7, Z('h_silencio'), -7, entra=1.8)
L('mata', 'h_barcos', None, 1); L('rio', 'h_gente', None, -3); L('noite', 'h_ava', None, 0); L('servidor', 'h_metade', None, -2)
L('praia', 'i_pronto', None, 0); L('deserto', 'i_2021', 'i_regua', 3); L('rio', 'i_2026', None, 3); L('tempestade', 'i_muro', None, -1)
L('chuva', 'j_beira', None, 2); L('rio', 'j_cde', 'j_abrigo', -1); L('chuva-janela', 'j_catastrofe', None, -1); L('chuva', 'j_mortos', None, -2); L('deserto', 'j_argentina', None, 0); L('rio', 'j_rios', None, -2)
L('rio', 'k_entao', None, 0); L('mar', 'k_hora', None, 4); L('sala', 'k_baixou', 'k_picos', -4); L('mar', 'k_fecha', None, 3, sai=1.6); L('mata', 'k_abre', None, 3); lugar('mar', A('k_abre') + .9, Z('k_abre'), 1, entra=1.2); L('chuva-janela', 'k_natal', None, 0); L('rio', 'k_espaco', None, -3); L('escritorio', 'k_aviso', None, -2); L('mata', 'k_barra', None, 0); L('noite', 'm15', None, 1); L('noite', 'k_noite', None, 5); lugar('rio', A('k_noite'), Z('k_noite'), -6)
L('nascente', 'l_pedra', None, 3); L('rio', 'l_paredao', None, 0); L('mar', 'l_canta', None, 4); L('mata', 'l_amanhece', None, 4); am = p(81, 'amanhecer'); lugar('mar', am - .1, Z('l_amanhece'), 2, entra=2.2); L('rio', 'l_voce', None, 0); L('rio', 'l_fim', None, -5)
amb.sort(key=lambda a: a['de'])
# ---------------------------------------------------------------- trilha
tr = []
def T(clima, a, z, forca, marcos=(), fecho='segue', **k): tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
T('misterio', .15, t1(2) + .15, [.35, .75], [A('a_larga'), A('a_sobe'), A('a_predio'), A('a_muro')], 'seco')
T('epico', ABRE[0], ABRE[1], .8, assina=True)
T('curioso', ABRE[1] + .1, A('b_ilha') - .2, .42, [A('m02')], 'nota')
tr.append(dict(arquivo='som/pedra-que-canta.wav', de=round(pi, 3), ate=round(pf + .6, 3), nivel=1, sai=.9))
q7 = [p(7, 'De'), p(7, 'Por'), p(7, 'E')]; T('curioso', A('b_perguntas') + .1, Z('b_checar') - .1, [.5, .75], q7 + [A('b_checar')], 'nota')
T('aprontando', A('c_chove'), p(9, 'perdido') + .02, .55, [A('c_registro')], 'seco')
T('curioso', A('c_mapachuva'), A('c_madrugada') - .1, [.45, .62], [A('c_quadrado'), A('c_nino')], 'nota')
T('suspense', A('c_madrugada'), Z('c_media') - .05, [.45, .9], [A('c_sentiu'), A('c_trinta'), A('c_media')], 'seco')
T('tecnico', A('c_quarta'), Z('c_quarta') - .1, [.45, .6], [p(20, 'Acima')], 'nota')
T('tecnico', A('d_partes'), Z('d_sobra') - .1, [.42, .68], [A('d_turbinas'), A('d_sobra')], 'seco')
T('curioso', A('d_lago'), Z('d_conta'), .5, [A('d_conta')], 'segue')
T('suspense', A('m08'), Z('d_folga') - .05, [.4, .7], [A('d_metro'), A('d_folga')], 'seco')
T('tensao', A('d_acabou') + .05, Z('d_acabou'), [.5, .75], [], 'seco')
T('epico', A('e_fundos'), Z('e_levanta'), [.5, .8], [p(31, 'vertedouro'), A('e_quatorze'), A('e_medida'), A('e_levanta')])
T('epico', A('e_dia23'), t1(34) + .55, [.55, .66], [A('e_cataratas')], 'seco', semente=3)
T('comedia', A('e_embora'), Z('e_caixa') - .1, .42, [A('e_caixa')], 'nota')
T('suspense', A('e_alerta'), p(38, 'mentira') - .06, .5, [], 'seco')
T('tecnico', p(38, 'mentira') + .5, Z('e_triplo') - .1, [.42, .7], [A('e_trabalha'), A('e_triplo')], 'nota')
T('misterio', A('f_briga'), Z('f_vira'), [.4, .6], [A('f_vira')])
T('curioso', A('f_mapa'), Z('f_trava') - .05, [.45, .75], [p(41, 'Cataratas'), p(41, 'E'), A('f_trava')], 'seco')
T('samba', A('f_pousada'), p(45, 'efeito') - .12, .6, [], 'seco')
T('tensao', A('f_dez'), Z('f_oitenta'), [.45, .75], [A('f_passarela'), A('f_ponte'), A('f_regua'), p(47, 'Marcou'), A('f_oitenta')])
T('misterio', A('f_pergunta'), Z('f_pergunta') - .1, .5, [p(49, 'quem')], 'nota')
T('epoca', A('h_porque'), Z('h_acordo') - .2, [.42, .62], [A('m12'), A('h_fronteira'), A('h_sete'), A('h_1965'), A('h_acordo')], 'nota')
T('epico', A('h_paredao'), Z('h_potente') - .1, [.6, .92], [A('h_concreto'), A('h_potente')], 'nota', semente=5)
T('suspense', A('h_fecha'), Z('h_sobe') - .05, [.45, .85], [A('h_sobe')], 'seco')
T('emocao', A('h_barcos'), Z('h_ava') - .2, [.30, .52], [A('h_gente'), A('h_ava')], 'nota')
T('curioso', A('h_metade'), Z('i_pronto') - .1, .45, [A('i_pronto')], 'seco')
T('misterio', A('i_2021'), Z('i_regua'), .45, [A('i_regua')])
T('tensao', A('i_2026'), Z('i_muro') - .15, [.5, .7], [A('i_muro')], 'nota')
T('emocao', A('j_beira') + .3, Z('j_rios') - .3, [.22, .42], [A('j_cde'), A('j_abrigo'), A('j_catastrofe'), A('j_mortos'), A('j_argentina'), A('j_rios')], 'nota', semente=2)
T('misterio', A('k_entao') + .1, t1(71) + .15, .45, [], 'seco')
T('epico', p(72, 'Ela') + .02, A('k_baixou') - .05, .55, [], 'nota', semente=8)
T('curioso', A('k_baixou'), Z('k_espaco') - .1, [.42, .62], [A('k_picos'), A('k_fecha'), A('k_abre'), A('k_natal'), A('k_espaco')], 'nota', semente=4)
T('misterio', A('k_aviso'), Z('k_barra') - .1, [.38, .6], [A('k_barra')], 'seco')
tr.append(dict(arquivo='som/pedra-que-canta-2.wav', de=round(li, 3), ate=round(lf + .9, 3), nivel=1, sai=.9))
T('emocao', A('l_paredao') + 1.2, t1(80) + .1, [.4, .6], [A('l_canta')])
T('epico', A('l_amanhece') + .1, Z('l_amanhece') + .2, [.45, .95], [am], 'nota', semente=9)
T('curioso', A('l_voce') + .4, TOTAL - 5.0, .52, [A('l_fim')])
T('curioso', TOTAL - 4.9, TOTAL - .15, .7, [], assina='fim')
# ---------------------------------------------------------------- efeitos
ef = []
def E(nome, t, nivel=0, lado=0, **k): ef.append(dict(nome=nome, t=round(t, 3), nivel=nivel, lado=lado, **k))
seco = dict(cena=False)
E('ar-sobe', p(1, 'chegou') - .1, -2, 0, **seco); E('grave-cai', p(1, 'agua') + .05, 0, **seco)
E('baque-grao', p(3, 'Nao') - .03, -1, **seco); E('ar-metal', ABRE[0] - .55, -4, **seco); E('baque', ABRE[0] + .52, 0, **seco); E('revela', ABRE[0] + 3.6, -6, **seco)
E('agua-splash', p(6, 'batia') - .02, -5, -.2); E('agua-splash', p(6, 'batia') + .84, -8, .2)
for i, q in enumerate(q7): E('ar-rapido', q - .10, -3, (-.5, 0, .5)[i], **seco); E('baque', q + .26, -4, (-.4, 0, .4)[i], **seco)
E('baque-mesa', p(8, 'tudo') + .02, 2, **seco); E('tensao-catraca', A('c_registro') + .05, -4); E('mola', p(9, 'perdido') - .02, 0); E('agua-splash', p(9, 'perdido') + .05, 0, .3); E('bonk', p(9, 'perdido') + 1.0, -3, .5)
E('ar-passa', p(10, 'trezentos') - .35, -4, .4, **seco); E('ar-passa', p(10, 'quatrocentos') - .25, -4, .4, **seco); E('ar-sobe', p(12, 'El') - .7, -3, -.3, **seco); E('baque', p(12, 'muito') - .02, -1, **seco)
for i, r in enumerate((.9, 2.3, p(13, 'forte') - .02 - A('c_madrugada'), Z('c_madrugada') - A('c_madrugada') - .6)): E('trovao', A('c_madrugada') + r + .18, (4, 5, 7, 6)[i], (-.4, .3, 0, .2)[i])
E('relogio', A('c_sentiu') + .3, 4, -.5); E('ar-sobe', p(14, 'trinta') - .2, -2, **seco); E('baque', p(14, 'Por') - .02, 1, **seco); E('relogio', A('c_media') + .1, 4)
for a, bt, ks in (('c_pisc1', 1.30, (0, 1)), ('c_pisc2', .55, (-1, 0, 1, 2))):
    for k in ks:
        x = A(a) + bt + k
        if A(a) <= x < Z(a) - .1: E('agua-splash', x, 3, 0); E('baque-grao', x + .03, 1, **seco)
for i, w in enumerate(((20, 'oitenta', 2), (20, 'noventa', 1), (20, 'noventa', 2))): E('plop', p(*w) - .04, -2, (-.6, -.4, -.2)[i], **seco)
E('plop', A('c_quarta') + .95, -2, .6, **seco); E('ar-passa', p(23, 'treze') - .3, -5, **seco); E('grave-cai', p(23, 'Mais') - .1, -1, **seco)
for k in (.06, .52, 1.07, 1.57): E('caneta-risco', A('d_conta') + k, -2, -.1)
E('relogio', A('d_metro') + .4, 6, .4); E('ar-sobe', p(27, 'folga') - .1, -6, **seco); E('baque-grao', p(30, 'Meio'), 1, **seco); E('grave-cai', p(30, 'acabou'), 0, **seco)
E('baque-grao', p(31, 'vertedouro') - .05, -7, **seco); E('ar-rapido', p(32, 'catorze') - .15, -4, **seco); E('ar-passa', p(32, 'vinte') - .15, 3, -.2, **seco); E('ar-rapido', p(32, 'mais') - .1, 0, .3, **seco); E('portao', p(32, 'levanta') - .5, 9, .1); E('grave-cai', p(32, 'levanta') - .1, -2, **seco)
E('ar-sobe', p(33, 'vinte', 2) - .1, -2, **seco); E('baque-grao', p(33, 'Por') - .04, -2, .1, **seco); E('ar-rapido', A('e_cataratas') + .05, -3, **seco); E('baque-grao', p(34, 'Juntas') - .04, -10, **seco)
E('apito-desce', p(37, 'caixa') + .1, -7, .1); E('bonk', p(37, 'caixa') + .62, -5, .1); E('celular-vibra', p(38, 'correu') - .40, 0, .1); E('baque-mesa', p(38, 'mentira') - .02, 4, **seco); E('ar-passa', A('e_triplo') + .15, -5, **seco); E('ar-sobe', p(39, 'triplo') - .7, -4, .3, **seco)
E('ar-passa', A('f_vira') + .1, -3, **seco); E('plop', p(41, 'Itaipu') - .05, -3, .1, **seco); E('plop', p(41, 'Cataratas') - .05, -3, .3, **seco); E('ar-sobe', p(42, 'cheio') - .3, -5, .3, **seco); E('trava', p(42, 'freia') - .04, 2, -.2, **seco); E('ar-sobe', p(42, 'sobe') - .1, -4, -.2, **seco)
E('vinil-para', p(45, 'efeito') - .16, -2, **seco); E('portao', p(46, 'passarela') - .1, 9, .2); E('ar-sobe', p(47, 'Marcou') - .2, -4, **seco); E('baque', p(47, 'sete') - .02, 0, **seco)
for i, k in enumerate((.35, .75, 1.15)): E('pagina', p(48, 'Na') + k, -3, (-.2, .1, .3)[i])
E('caneta-risco', p(49, 'segura') + .05, 1); E('baque', p(49, 'quem') - .14, 0, **seco)
E('papel', A('h_acordo') + .08, 0, -.3); E('caneta', A('h_acordo') + .72, -1, -.4); E('caneta', A('h_acordo') + 1.32, -1, -.1, var=1); E('ar-passa', p(53, 'repartiam') - .25, -5, .3, **seco); E('baque-mesa', p(53, 'meio') + .05, -3, .3)
E('baque-grao', A('h_paredao') + .30, 0, **seco); E('baque', p(56, 'duzentos') - .12, -1, -.4, **seco); E('baque', p(56, 'trezent') - .12, -1, .4, **seco); E('pagina', A('h_fecha') + .16, 0); E('portao', p(57, 'fechada') - .1, 3, **seco)
E('ar-passa', A('i_2026') + .30, -2, 0, **seco); E('baque-grao', p(72, 'Ela') - .05, -1, **seco); E('ar-passa', p(73, 'ideia') - .1, 4, **seco); E('portao', p(74, 'fechar') - .1, 12); E('pagina', A('k_natal') + .1, -2, -.3); E('pagina', A('k_natal') + .35, -3, .3, var=1)
E('papel', A('k_aviso') + .06, -1); E('caneta-risco', p(76, 'ninguem') - .5, 0, -.1); E('ar-sobe', p(76, 'aumento') - .55, -5, **seco); E('coruja', A('k_noite') + 1.2, 1, -.5, longe=.5); E('ar-metal', am - .75, -7, **seco); E('revela', am - .05, -3, **seco); E('ar-passa', A('l_fim') + .05, -4, -.2, **seco)
ef.sort(key=lambda e: e['t'])
sil = [dict(de=round(t1(2) + .12, 3), ate=round(p(3, 'Nao') - .03, 3)), dict(de=round(t1(29) + .06, 3), ate=round(t0(30) - .03, 3)), dict(de=round(t1(71) + .16, 3), ate=round(p(72, 'Ela') - .03, 3))]
m = dict(video='itaipu-cheia', canal='dark', duracao=round(TOTAL, 3), semente=12, vozes=vozes, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.7); json.dump(m, open(RP + '/som/itaipu-cheia.json', 'w'), ensure_ascii=False, indent=1); print(len(vozes), 'falas', len(amb), 'lugares', len(tr), 'trechos de musica', len(ef), 'efeitos')
g_ = [(round(a['ate'], 2), round(b['de'], 2)) for a, b in zip([x for x in amb], [x for x in amb][1:]) if b['de'] - a['ate'] > .06]; print('buracos de lugar', g_)
