import sys,subprocess,os
sys.argv=['x']
import filme as F
ok=f_=0; falta=[]
for i,(n,a,z,f,fps) in enumerate(F.PL):
    q=f'/home/claude/work/fordow/video/{i:03d}_{n}.mp4'
    if os.path.exists(q):
        k=int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',q],capture_output=True,text=True).stdout.strip().strip(','))
        if k!=F.qd(z)-F.qd(a): print('REFAZER',q,k,F.qd(z)-F.qd(a)); os.remove(q); f_+=1
        else: ok+=1
    else: falta.append(n)
print('prontos',ok,'apagados',f_,'faltam',len(falta), sum(z-a for n,a,z,*_ in F.PL if n in falta),'s')
