"""tres quadros de cada cena, com as marcas da narracao. uso: prova3.py cena1,cena2.. [fracoes]"""
import json,sys,subprocess
PE=len(sys.argv)>3; M=json.load(open('dados/marcas_pe.json' if PE else 'dados/marcas.json')); q=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='todas' else list(M); fr=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else (.08,.5,.93); N=[]
for c in q:
    ts=[round(M[c]['dur']*f,2) for f in fr]; r=subprocess.run(['node','desenha.mjs','foto',('s_' if PE else '')+c,','.join(map(str,ts))],capture_output=True,text=True); e=[l for l in (r.stdout+r.stderr).split('\n') if 'ERRO' in l or 'rror' in l]; e and print(c,e[:3]); N+=[f'{"s_" if PE else ""}{c}_{t:g}' for t in ts]
subprocess.run(['python3','folha.py',('pe' if PE else '480' if len(fr)>3 else '640')]+N)
