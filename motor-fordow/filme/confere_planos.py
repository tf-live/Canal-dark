import sys; sys.argv=['x','nada']
import filme as V
F=V._c; L=V.confere_tempos(); print(len(V.PL),'planos')
for n,a,z,*_ in V.PL: print(f'{a:7.2f} {z-a:5.2f} {n:11s} {F.TIPO.get(n)}', end='\n')
print('3d:', round(sum(z-a for n,a,z,*_ in V.PL if F.TIPO.get(n)=='3d'),1)); 
import json; json.dump(F.C3, open('/home/claude/canal-dark/motor-fordow/maquete/dados/marcas.json','w'), indent=0); print(json.dumps(F.C3))
