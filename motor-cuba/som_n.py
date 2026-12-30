"""Mapa de som do MERS (VanHalen): tudo preso nas palavras e nos cortes do filme.
Um verbo por parte: espantar, situar, prometer, investigar, assustar, explicar, acalmar, fechar."""
import os, sys, json; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme as V, voz_mapa as VM
from filme import p, t0, t1, ABRE, TOTAL, PL, ROT
N = {n: (a, z) for n, a, z, *_ in PL}; A = lambda n: N[n][0]; Z = lambda n: N[n][1]
vz, _ = VM.vozes(V.fb.NOME, ROT, t0, dict(tico=-.12, nino=.12, polly=.06, teo=-.06, nara=.06))

# ---------------------------------------------------------------- lugares
amb = []
def lugar(nome, a, z, nivel=0, **k): amb.append(dict(nome=nome, de=round(max(0, a), 3), ate=round(z, 3), nivel=nivel, **k))
def L(nome, a, z=None, nivel=0, **k): lugar(nome, A(a), Z(z or a), nivel, **k)
# 1. abre: o paradoxo, no estudio, frio
L('estudio', 'a_quatro', 'a_mesma', -7); L('rua', 'a_tres', None, -7); lugar('espaco', *ABRE, 0)
# 2. Urumqi
L('rua', 'b_morte', None, -4); L('laboratorio', 'b_virus', None, -3); L('saguao', 'b_oms', None, -3); L('rua', 'b_esq', None, -10); L('deserto', 'b_semcam', None, -4)
# 3. aposta
L('laboratorio', 'c_nome', None, -4); L('estudio', 'm00', 'c_inter', -3); L('noite', 'c_telhado', 'm01', -4); L('estudio', 'c_promessa', None, -3)
# 4. a cidade e os 367
L('espaco', 'd_mapa', None, -3); L('sala', 'd_nov', None, -4); L('estudio', 'd_tres', None, -3); L('sala', 'd_perfil', 'd_andares', -4); L('estudio', 'd_367', 'd_281', -3); L('sala', 'm02', None, -4)
# 5. o dono do virus
L('estudio', 'e_volta', None, -3); L('rua', 'e_jida', None, -5); L('laboratorio', 'e_zaki', None, -3); L('escritorio', 'e_mail', None, -3); L('rua', 'e_jord', 'm03', -5)
L('deserto', 'e_drom', 'm04', -2); L('estudio', 'e_2649', 'e_super', -3); L('deserto', 'e_onde', None, -4); L('laboratorio', 'e_vac', 'm05', -3)
# 6. a Coreia
L('estudio', 'f_perg', None, -3); L('saguao', 'f_tentou', 'f_volta', -4); L('sala', 'f_hosp', None, -3); L('laboratorio', 'f_diag', None, -3); L('estudio', 'f_num', None, -3); L('saguao', 'f_um', 'm06', -4); L('sala', 'f_onde', None, -3); L('estudio', 'f_vira', None, -4)
# 7. a fechadura
L('estudio', 'g_fech', 'm07', -3); L('estudio', 'g_predio', 'g_muito', -3); L('sala', 'g_quarto', 'm08', -4); L('estudio', 'g_dono', 'g_duas', -3); L('deserto', 'g_camelo', 'm09', -3); L('estudio', 'g_andar', None, -3)
# 8. o Brasil
L('praia', 'h_brasil', None, -4); L('espaco', 'h_27', None, -3); L('praia', 'h_zero', 'm10', -4); L('noite', 'h_mora', None, -4); L('laboratorio', 'h_estudo', None, -3); L('praia', 'h_423', None, -4)
L('noite', 'h_7', 'm11', -3); L('noite', 'h_nome', 'm12', -3); L('noite', 'h_nao', 'h_zoo', -4); L('estudio', 'h_calma', 'h_72', -3); L('laboratorio', 'h_spike', 'm13', -3)
# 9. de onde veio
L('rua', 'i_pergunta', None, -5); L('estudio', 'i_pista', 'i_gen', -3); L('espaco', 'i_3000', None, -3); L('estudio', 'i_prova', None, -3); L('saguao', 'i_reuniao', None, -3); L('deserto', 'i_quem', None, -4)
L('estudio', 'i_com', 'm14', -3); L('estudio', 'i_serio', None, -3); L('saguao', 'i_viagem', None, -4); L('sala', 'i_reve', None, -3); L('estudio', 'i_mudaria', 'i_enquanto', -3)
# 10. o fecho
L('estudio', 'j_367', 'j_sorte', -3); L('laboratorio', 'j_liga', None, -3); L('praia', 'j_quem', None, -4); L('noite', 'j_ceara', 'm15', -3); L('estudio', 'j_data', None, -3); L('deserto', 'j_fim', None, -4)
amb.sort(key=lambda a: a['de'])

# ---------------------------------------------------------------- trilha
tr = []
def T(clima, a, z, forca, marcos=(), fecho='segue', **k):
    if z - a > 1.2: tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
T('misterio', .15, A('a_tres') - .4, [.24, .42], [A('a_desde'), A('a_nunca')], 'seco')
T('espaco', ABRE[0], ABRE[1], [.6, .6], (), 'segue')
T('tensao', ABRE[1] + .2, Z('b_semcam') - .3, [.24, .42], [A('b_oms'), A('b_esq')], 'seco')
T('curioso', A('c_nome'), Z('c_promessa') - .3, [.30, .48], [A('c_inter'), A('c_telhado')])
T('suspense', A('d_mapa'), Z('d_andares') - .25, [.26, .46], [A('d_tres'), A('d_perfil')])
T('tecnico', A('d_367'), Z('m02') - .25, [.30, .54], [A('d_281')], 'seco')
T('epoca', A('e_volta'), Z('m03') - .25, [.26, .46], [A('e_zaki'), A('e_mail')])
T('curioso', A('e_drom'), Z('m04') - .25, [.28, .48], [A('e_90')])
T('tensao', A('e_2649'), Z('m05') - .25, [.30, .56], [A('e_967'), A('e_letal')], 'seco')
T('suspense', A('f_perg'), Z('f_diag') - .25, [.28, .54], [A('f_tentou'), A('f_hosp')])
T('tensao', A('f_num'), Z('f_vira') - .2, [.34, .62], [A('f_um'), A('m06')], 'seco')
T('tecnico', A('g_fech'), Z('m08') - .25, [.26, .48], [A('g_nomes'), A('g_errado'), A('g_cima')])
T('curioso', A('g_dono'), Z('g_andar') - .25, [.30, .54], [A('g_camelo'), A('g_andar')], 'seco')
T('emocao', A('h_brasil'), Z('m10') - .25, [.26, .46], [A('h_zero')])
T('curioso', A('h_mora'), Z('m12') - .25, [.28, .50], [A('h_423'), A('h_7')])
T('tecnico', A('h_nao'), Z('m13') - .25, [.26, .48], [A('h_72'), A('h_spike')])
T('misterio', A('i_pergunta'), Z('i_prova') - .25, [.28, .52], [A('i_gen'), A('i_3000')], 'seco')
T('tensao', A('i_reuniao'), Z('m14') - .25, [.28, .52], [A('i_com')])
T('epico', A('i_serio'), Z('i_enquanto') - .2, [.34, .62], [A('i_mudaria')], 'seco')
T('emocao', A('j_367'), TOTAL - .6, [.30, .58], [A('j_sorte'), A('j_quem'), A('m15')], 'fim')

# ---------------------------------------------------------------- efeitos
ef = []
def E(nome, t, nivel=0, lado=0, **k): ef.append(dict(nome=nome, t=round(t, 3), nivel=nivel, lado=lado, **k))
S = dict(cena=False)
# abre
E('baque', p(0, 'quase') + .35, -1, **S); E('ar-sobe', A('a_desde') + .1, -6, **S); E('botao', p(1, '2012') - .06, -3, -.3, **S)
E('baque-grao', p(2, 'Nenhuma') - .06, -8, .3, **S); E('ar-fino', A('a_mesma') + .15, -5, **S); E('botao', p(3, 'Uma') - .05, -3, .2, **S)
# Urumqi
E('pagina', p(5, '2') - .12, 1, .4, **S); E('baque', p(6, 'outro') - .08, -1, **S)
E('botao', p(7, 'Dezesseis') - .06, -3, -.2, **S); E('ar-sobe', p(7, 'tres') - .3, -5, **S)
E('baque-mesa', p(8, 'viajado') - .06, -2, -.3, **S); E('baque-mesa', p(8, 'camelo') - .06, -8, .3, var=1, **S); E('baque-mesa', p(9, 'conheciam') - .06, -1, 0, var=2, **S)
# a cidade
E('mouse', A('d_mapa') + .35, -5, **S); E('botao', p(18, 'Xinjiang') - .06, -4, **S)
E('botao', p(20, '54') - .06, -3, -.35, **S); E('tecla', p(21, '83') - .06, -3, 0, **S); E('estalo-dedo', p(22, '79') - .06, -2, .35, **S)
E('revela', p(25, 'rastreou') - .1, -3, **S); E('botao', p(27, '281') - .06, -2, **S); E('baque-grao', p(28, 'Nenhum') - .06, -1, **S)
# o dono
E('pagina', p(32, 'Junho') - .1, 0, -.3, **S); E('tecla', p(34, 'escreve') - .08, -3, .25, **S); E('ar-fino', p(35, 'Um') - .12, -4, **S)
E('revela', p(39, '90') - .1, -3, **S); E('botao', p(42, 'contou') - .06, -3, **S); E('revela', p(42, 'contou') + .05, -3, **S)
E('baque', p(43, 'perto') + .25, -2, **S); E('baque-mesa', p(47, 'remedio') - .06, -2, **S)
# a Coreia
E('pagina', p(52, 'Maio') - .1, 0, -.3, **S); E('baque-grao', p(53, 'troca') - .06, -3, -.3, **S); E('baque-grao', p(53, 'novo') - .06, -2, .3, var=1, **S)
E('botao', p(55, '186') - .06, -3, -.3, **S); E('tecla', p(55, 'mortes') - .06, -2, .3, **S); E('revela', p(56, 'quase') - .08, -3, **S)
E('baque', p(57, 'Um', 2) - .08, -1, **S); E('ar-sobe', A('f_vira') + .1, -4, **S)
# a fechadura
E('botao', p(64, 'ACE2') - .06, -4, -.35, **S); E('tecla', p(65, 'Chama') + .2, -3, .35, **S)
E('ar-fino', A('g_errado') + .15, -5, **S); E('baque-grao', p(69, 'fala') - .06, -4, **S)
E('baque', p(73, 'pneumonia') - .08, -2, **S); E('baque-grao', p(75, 'Mata') - .06, -2, -.3, **S); E('baque-grao', p(75, 'Contagia') - .06, -2, .3, var=1, **S)
E('ar-sobe', A('g_camelo') + .1, -5, **S); E('baque', p(80, 'andar') - .08, -1, **S)
# o Brasil
E('mouse', A('h_27') + .3, -5, **S); E('revela', p(83, 'notificou') - .08, -3, **S); E('botao', p(84, 'nenhum') - .06, -2, **S)
E('pagina', p(87, 'Janeiro') - .1, 0, -.3, **S); E('revela', p(88, 'amostras') - .12, -3, **S)
E('botao', p(89, 'cinco') - .06, -3, .3, **S); E('baque-mesa', p(93, 'vampiro') - .06, -2, **S) if False else None
E('botao', p(98, 'bate') + .15, -3, **S)
# de onde veio
E('mouse', A('i_gen') + .2, -5, **S); E('botao', p(104, 'identico') - .08, -2, **S); E('mouse', A('i_3000') + .3, -5, **S)
E('baque-mesa', p(106, 'parecido' if False else 'prova') - .06, -2, **S); E('pagina', p(107, 'No') - .1, 0, -.3, **S)
E('baque', p(115, 'serio') - .08, -2, **S); E('ar-fino', A('i_mudaria') + .15, -5, **S); E('baque', p(119, 'para') - .06, -1, **S)
# o fecho
E('revela', A('j_367') + .25, -3, **S); E('botao', p(121, '281') - .06, -2, **S); E('baque-mesa', p(123, 'sorte') - .06, -2, **S)
E('botao', p(124, 'um') - .06, -4, -.35, **S); E('tecla', p(124, 'dois') - .06, -4, 0, **S); E('estalo-dedo', p(124, 'catorze') - .06, -3, .35, **S)
E('ar-sobe', A('j_fim') + .2, -5, **S)
ef = sorted([e for e in ef if e], key=lambda e: e['t'])

# ---------------------------------------------------------------- silencios
sil = [(A('a_nunca') - .45, p(2, 'nunca') - .06), (p(9, 'conheciam') + .45, p(10, 'Tres') - .08),
       (p(28, 'Nenhum') - .5, p(28, 'Nenhum') - .06), (p(57, 'Um', 2) - .5, p(57, 'Um', 2) - .06),
       (p(73, 'pneumonia') - .5, p(73, 'pneumonia') - .08), (p(80, 'andar') - .5, p(80, 'andar') - .08),
       (p(84, 'nenhum') - .45, p(84, 'nenhum') - .06), (p(119, 'para') - .4, p(119, 'para') - .06),
       (A('j_367') - .35, A('j_367') + .05)]
sil = [dict(de=round(a, 3), ate=round(z, 3)) for a, z in sil if z - a > .12]

m = dict(video='mers-china-2026', canal='dark', duracao=round(TOTAL, 3), semente=57, vozes=vz, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.7)
json.dump(m, open('/home/claude/canal-dark/som/mers-china-2026.json', 'w'), ensure_ascii=False, indent=1)
print(len(vz), 'falas', len(amb), 'lugares', len(tr), 'musicas', len(ef), 'efeitos', len(sil), 'silencios')
print('buracos', [(round(a['ate'], 2), round(b['de'], 2)) for a, b in zip(amb, amb[1:]) if b['de'] - a['ate'] > .06])
print('musicas em cima uma da outra', [(x['clima'], round(x['ate'], 2), y['clima'], round(y['de'], 2)) for x, y in zip(tr, tr[1:]) if y['de'] < x['ate'] - .01])
