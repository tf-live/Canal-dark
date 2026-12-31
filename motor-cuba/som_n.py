"""Mapa de som de EUA x Cuba (VanHalen): tudo preso nas palavras e nos cortes do filme.
Um verbo por parte: alertar (gancho), prometer, contar (1898), cobrar (o dono), apertar (misseis), secar (2026), investigar (a mesa),
medir (aliados), trazer pra casa (Brasil), fechar. Tema serio: nada de sirene nem de explosao, nenhum efeito em cima da palavra
"bombas", silencio no apagao e antes do dia 28. Humor so na papelada e na historia velha (o telefone de ouro, os charutos)."""
import os, sys, json; sys.argv = ['x', 'nada']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import filme as V, voz_mapa as VM
from filme import p, t0, t1, ABRE, TOTAL, PL, ROT
N = {n: (a, z) for n, a, z, *_ in PL}; A = lambda n: N[n][0]; Z = lambda n: N[n][1]
vz, _ = VM.vozes(V.fb.NOME, ROT, t0, dict(tico=-.12, nino=.12, polly=.06, teo=-.06, nara=.06))
AVISO = []
def w(b, palavra, n=1):
    """instante da palavra na voz; se a palavra nao existir no bloco, avisa (para consertar) e usa o comeco do bloco"""
    try: return p(b, palavra, n)
    except Exception as e: AVISO.append((b, palavra, n, repr(e)[:80])); return t0(b)

# ---------------------------------------------------------------- lugares: um por plano, pelo que se ve
MAPAS = set('''c_gtmo d_embargo e_porcos e_rota e_albino f_padrinho f_urss f_venezuela f_caiu g_3jan g_ny g_seca g_mexico g_visitas g_contra g_dez g_rompe
h_abril h_quinta h_500 h_moa h_800 h_russia i_quem i_russia i_nenhuma i_ucrania i_china i_taiwan i_venezuela i_nota i_apoio j_brasil j_160 j_voos j_dentro
j_risco j_mariel j_gente j_42 j_caminho j_precedente j_rachou k_2026 k_128'''.split())
NOITE = set('a_noite g_apagao g_dia28 g_ferido j_volta k_povo'.split())
PORTO = set('a_porto c_volta c_maine c_destroco c_guerra c_4085 k_porto k_1898'.split())
PAPEL = set('c_cond c_copia c_platt c_aceita e_telegramas h_lei h_5913 d_5913'.split())
SAGUAO = set('e_semanas g_congresso h_congresso i_onu j_condena'.split())
RUA = set('d_anos50 g_rotina'.split())
def lugar_de(n):
    if n in NOITE: return 'noite', -6
    if n in MAPAS: return 'espaco', -4
    if n in PORTO: return 'praia', -9
    if n in PAPEL: return 'biblioteca', -4
    if n in SAGUAO: return 'saguao', -9
    if n in RUA: return 'rua', -9
    return 'estudio', -3
amb = []
for n, a, z, *_ in PL:
    lu, nv = lugar_de(n)
    if amb and amb[-1]['nome'] == lu and amb[-1]['nivel'] == nv and abs(amb[-1]['ate'] - a) < .05: amb[-1]['ate'] = round(z, 3)
    else: amb.append(dict(nome=lu, de=round(max(0, a), 3), ate=round(z, 3), nivel=nv))
amb.append(dict(nome='espaco', de=round(ABRE[0], 3), ate=round(ABRE[1], 3), nivel=0)); amb.sort(key=lambda a: a['de'])

# ---------------------------------------------------------------- trilha
tr = []
def T(clima, a, z, forca, marcos=(), fecho='segue', **k):
    if z - a > 1.2: tr.append(dict(clima=clima, de=round(a, 3), ate=round(z, 3), forca=forca, marcos=[round(m, 3) for m in marcos if a + .8 < m < z - .8], fecho=fecho, **k))
# 1. gancho: alertar, frio
T('suspense', .15, Z('a_dizem') - .3, [.26, .44], [A('a_cacas'), A('a_dizem')], 'seco')
T('misterio', A('a_jornal'), ABRE[0] - .15, [.30, .50], [A('a_mesa')], 'seco')
T('epico', ABRE[0], ABRE[1], .8, (), 'segue', assina=True)
# 2. promessa
T('curioso', ABRE[1] + .1, Z('t00') - .3, [.30, .44], [A('b_aviso'), A('b_vale'), A('t00')], 'nota')
# 3. o porto, 1898: contar
T('epoca', A('c_volta'), Z('c_aceita') - .25, [.26, .46], [A('c_maine'), A('c_guerra'), A('c_cond'), A('c_platt')])
T('curioso', A('c_gtmo'), Z('c_guarda') - .3, [.28, .46], [A('c_4085'), A('c_gaveta'), A('c_fidel'), A('c_guarda')], 'nota')
# 4. o dono: cobrar
T('epoca', A('d_anos50'), Z('t03') - .25, [.28, .48], [A('d_kennedy'), A('d_conta'), A('d_batista'), A('d_telefone')], 'seco')
T('suspense', A('d_rev'), Z('d_19bi') - .3, [.26, .48], [A('d_toma'), A('d_5913'), A('d_19bi')], 'seco')
T('curioso', A('d_embargo'), Z('d_poise') - .2, [.28, .46], [A('d_kennedy2'), A('d_salinger'), A('d_charutos'), A('d_assina')], 'nota')
# 5. misseis: apertar
T('tensao', A('e_porcos'), Z('e_semanas') - .2, [.28, .56], [A('e_derrota'), A('e_u2'), A('e_semanas')], 'seco')
T('emocao', A('e_acordo'), Z('t05') - .25, [.30, .40], (), 'segue')
T('curioso', A('e_jango'), Z('e_telegramas') - .3, [.30, .48], [A('e_rota'), A('e_albino'), A('e_telegramas')], 'nota')
# 6. o padrinho
T('epoca', A('f_padrinho'), Z('f_caiu') - .3, [.28, .50], [A('f_urss'), A('f_venezuela'), A('f_2015'), A('f_caiu')], 'seco')
# 7. 2026: secar. A musica para no apagao e antes do dia 28
T('tensao', A('g_3jan'), Z('g_ordem') - .3, [.30, .54], [A('g_seca'), A('g_mexico'), A('g_ordem')], 'seco')
T('misterio', A('g_rotina'), Z('g_segura') - .3, [.26, .48], [A('g_fev'), A('g_mar'), A('t06')], 'seco')
T('suspense', A('g_longe'), Z('g_travou') - .3, [.28, .52], [A('g_rubio'), A('g_visitas'), A('g_recado'), A('g_vaza'), A('g_contra'), A('g_travou')], 'seco')
T('tensao', A('g_congresso'), A('g_dia28') - .55, [.30, .60], [A('g_dez')], 'seco')
T('suspense', A('g_fotos'), Z('g_disser') - .3, [.28, .50], [A('g_prova'), A('g_rompe'), A('g_fase'), A('g_disser')], 'seco')
# 8. a mesa: investigar
T('misterio', A('h_pergunta'), Z('h_presos') - .3, [.28, .46], [A('h_justo'), A('h_partido'), A('h_presos')], 'seco')
T('suspense', A('h_mesa0'), Z('h_naoprova') - .3, [.28, .52], [A('h_jornal'), A('h_queria'), A('h_imoveis'), A('h_leilao'), A('h_extorsao'), A('h_naoprova')], 'nota')
T('misterio', A('h_5913'), Z('h_abril') - .3, [.28, .46], [A('h_lei'), A('h_abril')], 'seco')
T('tecnico', A('h_terra'), Z('h_sete') - .3, [.30, .50], [A('t08'), A('h_usos'), A('h_quinta'), A('h_500'), A('h_sete')])
T('suspense', A('h_moa'), Z('h_acoes') - .3, [.30, .58], [A('h_parou'), A('h_candidato'), A('h_washburne'), A('h_preliminar'), A('h_acoes')], 'seco')
T('curioso', A('h_800'), Z('h_40') - .3, [.28, .46], [A('h_analista'), A('h_evidencia'), A('h_congresso'), A('h_cubano')], 'seco')
T('emocao', A('h_talvez'), Z('h_julga') - .2, [.30, .44], (), 'nota')
# 9. aliados: medir
T('suspense', A('i_quem'), Z('i_taiwan') - .3, [.28, .50], [A('i_russia'), A('i_putin'), A('i_nenhuma'), A('i_ucrania'), A('i_china'), A('i_taiwan')])
T('misterio', A('i_venezuela'), Z('i_placar') - .3, [.28, .50], [A('i_nota'), A('i_apoio'), A('i_onu'), A('i_placar')], 'seco')
T('epoca', A('i_62'), Z('t11') - .2, [.30, .40], (), 'nota')
# 10. o Brasil
T('curioso', A('j_brasil'), Z('j_dentro') - .3, [.28, .46], [A('j_160'), A('j_voos'), A('j_condena'), A('j_dentro')])
T('tecnico', A('j_bolso'), Z('j_volta') - .3, [.28, .50], [A('j_risco'), A('j_divida'), A('j_mariel'), A('j_atraso'), A('j_volta')], 'seco')
T('emocao', A('j_gente'), Z('j_caminho') - .3, [.28, .50], [A('j_42'), A('j_33'), A('j_caminho')])
T('suspense', A('j_precedente'), Z('j_sinuca') - .3, [.30, .54], [A('j_rachou'), A('j_sinuca')], 'nota')
# 11. o fecho
T('misterio', A('k_agora'), Z('k_fase2') - .3, [.28, .44], [A('k_fase2')], 'seco')
T('emocao', A('k_porto'), Z('t12') - .25, [.30, .62], [A('k_1898'), A('k_2026'), A('k_128'), A('k_gaveta'), A('k_cheque'), A('k_povo'), A('t12')])
T('curioso', A('k_pergunta'), TOTAL - 5.0, [.42, .55], [A('k_fim')])
T('curioso', TOTAL - 4.9, TOTAL - .1, .7, (), 'segue', assina='fim')

# ---------------------------------------------------------------- efeitos (t = quadro do contato)
ef = []
DUR = {'papel': 1.2, 'pagina': 1.3, 'madeira-range': 1.3, 'telefone': 1.7, 'cascalho': 1.4, 'relogio': 3.4}   # som comprido nao fica roendo a fala
def E(nome, t, nivel=0, lado=0, **k):
    if nome in DUR: k.setdefault('dur', DUR[nome])
    ef.append(dict(nome=nome, t=round(t, 3), nivel=nivel, lado=lado, **k))
S = dict(cena=False)
# gancho
E('relogio', w(0, 'Faltam') - .1, -3, .25, **S); E('ar-passa', A('a_cacas') + .25, -3, **S); E('ar-fino', A('a_porto') + .12, -3, **S)
E('papel', w(2, 'destruiu') - .25, -2, -.3, **S); E('papel', w(3, 'falso') - .5, -2, .3, var=2, **S)
E('pagina', w(4, 'jornal') - .45, 1, **S); E('baque-mesa', w(4, 'outra') - .1, 0, .2, **S)
E('botao', w(5, 'porto') - .12, -2, -.4, **S); E('tecla', w(5, 'mina') - .12, -1, -.15, **S); E('estalo-dedo', w(5, 'petroleo') - .12, -2, .15, **S); E('baque-grao', w(5, 'turismo') - .12, -4, .4, **S)
# promessa
E('pagina', w(6, 'Como') - .15, -1, -.2, **S); E('pagina', w(7, 'Quem') - .15, -1, .2, var=2, **S)
E('botao', w(8, 'data') - .08, -2, -.3, **S); E('tecla', w(8, 'numero') - .08, -1, 0, **S); E('estalo-dedo', w(8, 'fonte') - .08, -2, .3, **S)
E('baque-mesa', w(9, '30') - .1, 1, **S)
# o porto, 1898
E('ar-sobe', w(12, 'So') - .25 + .55, -3, **S); E('baque', w(15, 'estopim') - .08, -3, **S); E('ar-passa', A('c_guerra') + .3, -4, **S)
E('papel', w(16, 'fica') - .3 + .25, -2, **S); E('baque-mesa', w(17, 'condicao') - .12, 0, **S)
E('pagina', w(18, 'copiar') - .1, 0, .2, **S); E('revela', w(19, 'Platt') - .15, -4, **S); E('botao', w(19, 'intervir') - .12, -2, -.2, **S); E('tecla', w(19, 'bases') - .12, -1, .2, **S)
E('baque-mesa', w(20, '1901') - .1, 1, **S)
E('ar-sobe', A('c_gtmo') + .75, -3, **S); E('baque-grao', w(21, '2') - .25, -2, **S)
E('baque', A('c_4085') + .22, -3, **S); E('madeira-range', A('c_gaveta') + .05, 7, **S); E('baque-mesa', w(24, 'desconta') - .12, 0, .2, **S)
E('pagina', w(25, '1959') - .15, 0, **S); E('trava', Z('c_guarda') - .5, -1, **S)
# o dono
E('ar-fino', A('d_anos50') + .12, -3, **S); E('papel', A('d_kennedy') + .3, -2, **S)
E('botao', w(30, '40') - .08, -1, -.3, **S); E('tecla', w(31, '90') - .08, 0, 0, **S); E('estalo-dedo', w(31, '80') - .08, -2, .3, **S); E('baque-grao', w(31, 'quase') - .08, -3, **S)
E('papel', A('d_batista') + .3, 5, var=2, **S); E('telefone', w(33, 'telefone') - .48, -5, **S)
E('baque', w(35, 'derruba') - .08, -3, **S)
E('baque-mesa', w(36, 'Usina') + .25, -1, -.4, **S); E('baque-grao', w(36, 'refinaria') + .25, -3, -.15, **S); E('baque-mesa', w(36, 'banco') + .25, -1, .15, **S); E('baque-grao', w(36, 'hotel') + .25, -3, .4, **S)
E('pagina', A('d_5913') + .2, 0, **S); E('revela', A('d_19bi') + .2, -4, **S); E('baque-mesa', w(39, 'Nunca') - .05, 1, **S)
E('ar-sobe', A('d_embargo') + .75, -3, **S); E('trava', w(40, 'comprar') + .25, -1, -.3, **S); E('trava', w(40, 'vender') + .25, -1, .3, var=2, **S)
E('papel', A('d_kennedy2') + .3, -3, **S); E('papel', A('d_salinger') + .3, -3, var=3, **S)
E('revela', w(43, 'mil') - .12, -4, **S); E('botao', w(44, 'voltou') + .3, -1, **S)
E('madeira-range', w(44, 'abriu') - .45, 7, **S); E('caneta-risco', w(44, 'assinou') - .12, 2, **S); E('trava', Z('d_poise') - .4, -1, var=2, **S)
# misseis
E('ar-sobe', A('e_porcos') + .75, -3, **S); E('papel', A('e_derrota') + .3, -2, **S); E('baque-mesa', w(48, 'derrotados') - .12, 0, **S)
E('ar-passa', A('e_u2') + .6, -3, **S); E('camera', w(49, 'fotografa') - .13, 1, **S)
E('relogio', A('e_semanas') + .35, 5, dur=4.2, **S)
E('papel', w(51, 'sovieticos') - .35, -2, -.3, **S); E('papel', w(51, 'Estados') - .55, -2, .3, var=2, **S)
E('pagina', A('e_jango') + .3, -1, var=2, **S); E('ar-sobe', w(54, 'manda') + .4, -3, **S); E('revela', w(55, 'assuntos') - .5, -4, **S)
E('pagina', A('e_telegramas') + .25, 0, -.2, **S); E('baque-mesa', w(56, 'abertos') - .1, 0, **S)
# o padrinho
E('baque-mesa', w(58, 'acabou') - .02, 1, .3, **S); E('ar-passa', A('f_venezuela') + .3, -4, **S); E('papel', A('f_2015') + .3, -3, **S); E('grave-cai', w(60, 'caiu') - .05, -5, **S)
# 2026
E('pagina', A('g_3jan') + .2, 0, **S); E('ar-passa', A('g_ny') + .35, -4, **S); E('trava', w(62, 'para') - .05, -1, **S)
E('trava', w(63, 'suspende') - .05, -2, -.3, var=2, **S); E('caneta-risco', w(63, 'assina') - .12, 2, .2, **S); E('baque-mesa', w(63, 'tarifa') - .1, 0, .2, **S)
E('papel', A('g_fev') + .3, 5, **S); E('papel', A('g_mar') + .3, -3, var=2, **S); E('baque-grao', w(69, 'Segura') - .08, -3, **S)
E('ar-fino', A('g_longe') + .12, -3, **S); E('pagina', A('g_rubio') + .25, 0, **S); E('ar-sobe', A('g_visitas') + .75, -3, **S); E('papel', A('g_recado') + .3, -3, var=3, **S)
E('pagina', w(74, 'relatorio') - .25, 0, **S); E('baque-grao', w(74, '300') - .1, -2, **S); E('baque-mesa', w(76, 'pretexto') - .12, 0, **S); E('trava', w(77, 'travou') - .05, -1, **S)
E('pagina', A('g_congresso') + .25, 0, **S); E('ar-sobe', A('g_dez') + .75, -3, **S)
E('baque-grao', w(80, 'Trinta') - .08, -4, **S)
E('camera', A('g_fotos') + .4, -2, **S); E('trava', w(84, 'rompeu') + .3, -1, var=2, **S); E('baque', w(84, 'fase') - .08, -4, **S); E('papel', A('g_disser') + .3, -3, **S)
# a mesa
E('revela', A('h_pergunta') + .25, -4, **S); E('pagina', A('h_partido') + .25, 0, **S); E('baque', w(90, 'presos') - .1, -4, **S)
E('ar-fino', A('h_mesa0') + .12, -3, **S); E('pagina', A('h_jornal') + .2, 1, **S); E('botao', w(92, 'ano') - .08, -2, -.2, **S); E('tecla', w(92, '30') - .08, -1, .2, **S)
E('botao', w(93, 'Porto') - .08, -2, -.4, **S); E('tecla', w(93, 'energia') - .08, -1, -.15, **S); E('estalo-dedo', w(93, 'mineracao') - .08, -2, .15, **S); E('baque-grao', w(93, 'turismo') - .08, -4, .4, **S)
E('revela', w(94, 'bilhoes') - .12, -4, **S); E('baque-mesa', w(95, 'leiloariam') - .05, 1, **S); E('papel', A('h_extorsao') + .3, 5, **S); E('baque-mesa', w(97, 'prova') - .1, -1, **S)
E('pagina', A('h_5913') + .2, 0, **S); E('trava', w(99, 'amarra') - .05, -1, **S); E('ar-sobe', A('h_abril') + .75, -3, **S)
E('cascalho', A('h_terra') + .2, -3, **S)
E('botao', w(102, 'bateria') - .08, -2, -.3, **S); E('tecla', w(102, 'aviao') - .08, -1, 0, **S); E('estalo-dedo', w(102, 'militar') - .08, -2, .3, **S)
E('ar-sobe', A('h_quinta') + .75, -3, **S); E('baque', w(103, '500') - .08, -3, **S); E('baque-grao', w(104, 'sete') - .08, -2, **S)
E('ar-passa', A('h_moa') + .35, 4, **S); E('trava', w(106, 'parou') - .05, -1, **S); E('papel', w(107, 'candidato') - .25, -3, **S)
E('pagina', A('h_washburne') + .25, 0, **S); E('baque-mesa', w(109, 'preliminar') - .12, -1, **S); E('ar-sobe', w(110, 'subiram') + .2, -2, **S); E('baque', w(110, '60') - .08, -3, **S)
E('baque-grao', w(112, 'Calma') - .06, -3, **S); E('papel', A('h_analista') + .3, 5, var=2, **S); E('ar-passa', A('h_russia') + .3, -4, **S); E('baque-grao', w(115, '40') - .08, -3, **S)
E('baque-mesa', w(116, 'Nao') - .06, 0, -.3, **S); E('baque-mesa', w(117, 'Tambem') - .06, 0, .3, **S); E('revela', w(119, 'quem') - .15, -4, **S)
# aliados
E('ar-sobe', A('i_quem') + .75, -3, **S); E('papel', A('i_putin') + .3, -3, **S); E('baque-grao', w(123, 'nenhuma') - .08, -2, **S)
E('ar-passa', A('i_ucrania') + .35, -4, **S); E('ar-sobe', A('i_china') + .75, -3, **S); E('pagina', w(128, 'nota') - .25, 0, **S); E('pagina', w(129, 'apoio') - .25, -1, .2, var=2, **S)
E('baque-mesa', w(130, 'sem') - .1, 1, **S); E('botao', w(131, 'muita') - .08, -1, -.3, **S); E('baque-grao', w(131, 'Nenhum') - .08, -2, .3, **S)
# o Brasil
E('ar-sobe', A('j_brasil') + .75, -3, **S); E('baque-mesa', w(134, 'feriu') - .05, 0, .2, **S); E('botao', w(134, '160') - .08, -1, -.3, **S)
E('trava', w(135, 'cancelou') - .05, -1, **S); E('papel', w(136, 'violacao') - .3, -3, **S)
E('botao', w(137, 'aplauda') - .08, -2, -.4, **S); E('tecla', w(137, 'critique') - .08, -1, .4, **S); E('baque-grao', w(138, 'quase') - .08, -3, **S)
E('ar-passa', w(139, 'briga') + .2, -4, **S); E('baque', w(140, 'deve') + .1, -3, **S); E('ar-sobe', A('j_mariel') + .75, -3, **S); E('baque-mesa', w(141, '2018') - .1, 0, **S)
E('baque', w(143, '42') - .1, -3, **S); E('baque-mesa', w(144, 'primeira') - .1, -1, .3, **S); E('botao', w(144, '33') - .08, -1, **S)
E('ar-sobe', A('j_caminho') + .75, -3, **S); E('revela', A('j_precedente') + .25, -4, **S); E('baque-grao', w(147, 'rachou') - .08, -2, **S); E('bambu', w(148, 'sinuca') - .25, 0, **S)
# o fecho
E('papel', A('k_agora') + .3, -3, -.3, **S); E('papel', w(150, 'presidente') - .2, -3, .3, var=2, **S); E('revela', w(151, 'fase') - .12, -4, **S)
E('ar-fino', A('k_porto') + .12, -3, **S); E('baque', w(154, '128') - .08, -2, **S)
E('madeira-range', A('k_gaveta') + .05, 7, **S); E('baque-mesa', w(155, 'Continuam') + .15, 0, .2, **S); E('baque-mesa', w(156, 'acabou') - .15, 1, **S)
E('botao', w(159, 'Seguranca') - .08, -1, -.4, **S); E('tecla', w(159, 'liberdade') - .08, 0, 0, **S); E('estalo-dedo', w(159, 'dinheiro') - .08, -1, .4, **S)
ef = sorted([e for e in ef if e], key=lambda e: e['t'])

# ---------------------------------------------------------------- silencios: o apagao, o dia 28 e antes dos numeros que pesam
sil = [(A('g_apagao') + .25, Z('g_apagao') - .15), (A('g_dia28') - .5, Z('g_ferido') - .1),
       (w(33, 'Um') - .5, w(33, 'Um') - .06), (w(39, 'Nunca') - .45, w(39, 'Nunca') - .06), (w(90, 'presos') - .5, w(90, 'presos') - .1),
       (w(103, '500') - .45, w(103, '500') - .08), (w(116, 'Nao') - .45, w(116, 'Nao') - .06), (w(117, 'Tambem') - .45, w(117, 'Tambem') - .06),
       (w(123, 'nenhuma') - .45, w(123, 'nenhuma') - .08), (A('k_2026') - .35, A('k_2026') + .05), (w(154, '128') - .45, w(154, '128') - .08)]
sil = [dict(de=round(a, 3), ate=round(z, 3)) for a, z in sorted(sil) if z - a > .12]

m = dict(video='eua-cuba', canal='dark', duracao=round(TOTAL, 3), semente=31, vozes=vz, ambientes=amb, trilha=tr, efeitos=ef, silencios=sil, fim=.7)
json.dump(m, open('/home/claude/canal-dark/som/eua-cuba.json', 'w'), ensure_ascii=False, indent=1)
print(len(vz), 'falas', len(amb), 'lugares', len(tr), 'musicas', len(ef), 'efeitos', len(sil), 'silencios')
print('buracos', [(round(a['ate'], 2), round(b['de'], 2)) for a, b in zip(amb, amb[1:]) if b['de'] - a['ate'] > .06])
print('lugares em cima um do outro', [(a['nome'], round(a['ate'], 2), b['nome'], round(b['de'], 2)) for a, b in zip(amb, amb[1:]) if b['de'] < a['ate'] - .06])
print('musicas em cima uma da outra', [(x['clima'], round(x['ate'], 2), y['clima'], round(y['de'], 2)) for x, y in zip(tr, tr[1:]) if y['de'] < x['ate'] - .01])
por = {}
for e in ef: por.setdefault(e['nome'], []).append(e['t'])
print('repetidos (mais de 4 em 60 s)', [(n, round(t, 1), sum(1 for u in T_ if t <= u < t + 60)) for n, T_ in por.items() if n not in ('botao', 'tecla', 'relogio', 'caneta-risco') for t in T_ if sum(1 for u in T_ if t <= u < t + 60) > 4][:12])
print('efeitos por tipo', sorted(((len(v), k) for k, v in por.items()), reverse=True))
print('palavras nao achadas', AVISO)
