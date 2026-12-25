"""Carnaval com 2027 na frente: troca as falas 0 e 2 pelas novas, junta a frase do 29 de fevereiro (fala 2 antiga) com o resto da fala 40
e empurra o resto do video em passos de 1/60 s, para os planos ja desenhados continuarem valendo."""
import json, os, re, sys, shutil
RP = '/home/claude/canal-dark'; sys.path.insert(0, '/home/claude/factory'); sys.path.insert(0, RP + '/vanhalen'); import montar_audio_ano as MA, rascunho as R
AU = '/home/claude/work/jan3d/carnaval/audio'; AN = AU + '-2028'
if not os.path.exists(AN): shutil.copytree(AU, AN)
T0 = json.load(open(AN + '/tempos.json')); P0 = json.load(open(AN + '/palavras.json')); velho = json.load(open(f'{RP}/roteiros/carnaval-data.json')); q60 = lambda x: round(x * 60) / 60
NV = f'{RP}/narracoes/carnaval-2027-falas'; info = json.load(open(NV + '/info.json')); cn = json.load(open(f'{RP}/roteiros/carnaval-2027-falas.json'))['cenas']; nova = {}
def alinha(past, pt, cen, c, pos=0):
    tj = json.load(open(f"{past}/{pt['arquivo'][:-4]}.json")); al = tj['alignment']; tv = cen[c].get('fala_voz') or cen[c]['fala']; i = tj['texto'].index(tv, pos); w = MA.palavras_com_offset(tv); return [(x[0], al['character_start_times_seconds'][i + x[1]], al['character_end_times_seconds'][i + x[2] - 1]) for x in w], i + len(tv)
for pt in info['partes']:
    pos = 0
    for c, a, z in R.cenas_da_parte(NV, pt): w, pos = alinha(NV, pt, cn, c, pos); nova[c] = dict(arq=f"narracoes/carnaval-2027-falas/{pt['arquivo']}", a=float(a), z=float(z), w=w)
iv = json.load(open(f'{RP}/narracoes/carnaval-data/info.json'))['partes']; PV = f'{RP}/narracoes/carnaval-data'
def velha(c):
    pt = [x for x in iv if c in x['cenas']][0]; pos = 0
    for k, a, z in R.cenas_da_parte(PV, pt):
        w, pos = alinha(PV, pt, velho['cenas'], k, pos)
        if k == c: return dict(arq=f"narracoes/carnaval-data/{pt['arquivo']}", a=float(a), z=float(z), w=w)
B = [dict(b) for b in T0['blocos']]; pal = [list(map(tuple, x)) for x in P0]; pecas = {}; des = 0.; ini = {b['i']: b['t0'] for b in B}; fim = {b['i']: b['t1'] for b in B}; dez = {}
def poe(c, n, em):
    """fala nova c no tempo em: devolve as palavras no tempo do video"""
    o = em - n['w'][0][1]; return [(w, round(a + o, 6), round(b + o, 6)) for w, a, b in n['w']]
for b in B:
    i = b['i']; b['t0'] = round(ini[i] + des, 6)
    if i in (0, 2):
        n = nova[0 if i == 0 else 1]; pal[i] = poe(i, n, b['t0']); pecas[i] = [dict(arquivo=n['arq'], em=round(b['t0'] - (n['w'][0][1] - n['a']), 3), de=round(n['a'], 3), ate=round(n['z'], 3))]; t1 = pal[i][-1][2]
    elif i == 40:
        a, r = velha(2), velha(40); k = [j for j, x in enumerate(a['w']) if x[0].startswith('seis')][0]; j = [m_ for m_, x in enumerate(r['w']) if x[0].startswith('Depois')][0]; wa = a['w'][:k + 1]; wb = r['w'][j:]; fa = min(a['w'][k][2] + .16, (a['w'][k][2] + a['w'][k + 1][1]) / 2); ib = max(wb[0][1] - .12, (r['w'][j - 1][2] + wb[0][1]) / 2)
        oa = b['t0'] - wa[0][1]; t2 = wa[-1][2] + oa + .55; ob = t2 - wb[0][1]; pal[i] = [(w, round(x + oa, 6), round(y + oa, 6)) for w, x, y in wa] + [(w, round(x + ob, 6), round(y + ob, 6)) for w, x, y in wb]
        pecas[i] = [dict(arquivo=a['arq'], em=round(a['a'] + oa, 3), de=round(a['a'], 3), ate=round(fa, 3)), dict(arquivo=r['arq'], em=round(ib + ob, 3), de=round(ib, 3), ate=round(r['z'], 3))]; t1 = pal[i][-1][2]
    else: pal[i] = [(w, round(x + des, 6), round(y + des, 6)) for w, x, y in pal[i]]; t1 = fim[i] + des
    if i in (0, 2, 40): des = q60(des + (t1 - b['t0']) - (fim[i] - ini[i]))
    b['t1'] = round(t1, 6); dez[i] = des
    b['palavras'] = [dict(w=w, ini=x, fim=y) for w, x, y in pal[i]]
s2 = dez[2]; T1 = dict(T0, blocos=B, dur=round(T0['dur'] + des, 6), vinheta=[round(x + s2, 6) for x in T0['vinheta']]); json.dump(T1, open(AU + '/tempos.json', 'w'), ensure_ascii=False); json.dump(pal, open(AU + '/palavras_fixas.json', 'w'), ensure_ascii=False); json.dump({str(k): v for k, v in pecas.items()}, open(AU + '/pecas.json', 'w'), indent=1)
novo = json.loads(json.dumps(velho)); novo['cenas'][0].update(fala=cn[0]['fala'], fala_voz=cn[0]['fala_voz']); novo['cenas'][2].update(fala=cn[1]['fala'], fala_voz=cn[1]['fala_voz'])
novo['cenas'][40].update(fala='Em 2028, a terça de Carnaval cai num 29 de fevereiro, coisa que não acontecia desde 1876. Depois dele, só em 2180. Quem faz aniversário nesse dia vai poder dizer que o Carnaval caiu bem no dia dele.', fala_voz='Em dois mil e vinte e oito, a terça de Carnaval cai num vinte e nove de fevereiro, coisa que não acontecia desde mil oitocentos e setenta e seis. Depois dele, só em dois mil cento e oitenta. Quem faz aniversário nesse dia vai poder dizer que o Carnaval caiu bem no dia dele.')
json.dump(novo, open('/home/claude/factory/jan3d/roteiro-carnaval-2027.json', 'w'), ensure_ascii=False, indent=1)
print('deslocamentos', {k: round(v, 3) for k, v in dez.items() if k in (0, 2, 40, 47)}, 'total', T1['dur'], 'abertura', T1['vinheta'])
for i in (0, 2, 40): print(i, B[i]['t0'], B[i]['t1'], ' '.join(f'{w}:{a:.2f}' for w, a, _ in pal[i]))
