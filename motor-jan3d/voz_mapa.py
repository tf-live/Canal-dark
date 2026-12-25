"""Poe cada fala ja gravada no lugar certo do filme (serve aos dois videos)."""
import sys, os, json
RP = '/home/claude/canal-dark'; sys.path.insert(0, RP + '/vanhalen'); sys.path.insert(0, '/home/claude/factory')
import rascunho as R, montar_audio_ano as MA
def vozes(nome, roteiro, t0, lado):
    past = f'{RP}/narracoes/{nome}'; info = json.load(open(past + '/info.json')); cen = json.load(open(roteiro))['cenas']; o = []; dif = []
    for pt in info['partes']:
        tj = json.load(open(f"{past}/{pt['arquivo'][:-4]}.json")); al = tj['alignment']; pos = 0
        for c, a, z in R.cenas_da_parte(past, pt):
            tv = cen[c].get('fala_voz') or cen[c]['fala']; i = tj['texto'].index(tv, pos); pos = i + len(tv); w = MA.palavras_com_offset(tv); q = al['character_start_times_seconds'][i + w[0][1]]; f = al['character_end_times_seconds'][i + w[-1][1] + len(w[-1][0]) - 1]
            o.append(dict(quem=cen[c]['voz'], arquivo=f"narracoes/{nome}/{pt['arquivo']}", em=round(t0(c) - (q - a), 3), de=round(float(a), 3), ate=round(float(z), 3), jeito='narracao', lado=lado.get(cen[c]['voz'], 0), cena=c)); dif.append((c, cen[c]['voz'], f - q))
    o.sort(key=lambda v: v['em'])
    for a, b in zip(o, o[1:]):
        s = a['em'] + a['ate'] - a['de'] - b['em']
        if s > .02: a['ate'] = round(a['ate'] - s, 3)
    return o, sorted(dif)
