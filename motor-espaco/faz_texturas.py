import cv2, numpy as np
n=cv2.imread('/tmp/texturas/x/package/example/img/earth-night.jpg'); H,W=n.shape[:2]; MID='/home/claude/work/starship/midia/'
R=n[...,2].astype(np.float32); L=np.clip((R-16)/150,0,1)
def cor(L): return np.clip(np.stack([L**1.35*.86, L**1.08*.95, L**.95*1.0],-1)*255,0,255).astype(np.uint8)
L2=np.clip(cv2.resize(L,(8192,4096),interpolation=cv2.INTER_CUBIC),0,1); cv2.imwrite(MID+'terra_noite.jpg', cor(L2), [1,95])
# recorte do Brasil em alta: as luzes borradas viram muitos pontinhos, na mesma densidade do mapa da NASA
lon0,lon1,lat1,lat0=-50.4,-19.8,0.,-27.; k=200; w,h=int((lon1-lon0)*k),int((lat1-lat0)*k)
mx=((np.arange(w)+.5)/k+lon0+180)/360*W-.5; my=(90-(lat1-(np.arange(h)+.5)/k))/180*H-.5
gx,gy=np.meshgrid(mx.astype(np.float32),my.astype(np.float32)); C=np.clip(cv2.remap(L,gx,gy,cv2.INTER_CUBIC),0,1); del gx,gy
rg=np.random.default_rng(5); r=rg.random((h,w),np.float32); b=rg.random((h,w),np.float32)
q=cv2.GaussianBlur(rg.random((h//6+1,w//6+1),np.float32),(0,0),1.1); q=cv2.resize((q-q.min())/(q.max()-q.min()),(w,h),interpolation=cv2.INTER_CUBIC); q=np.clip((q-.36)*4,0,1)  # manchas de bairro
D=np.clip(C*1.5,0,1)**1.25*(.25+.75*q)
p=(r<D*.42).astype(np.float32)*(.35+.65*b); p=cv2.GaussianBlur(p,(0,0),.75)*2.3; g=cv2.GaussianBlur(p,(0,0),5)
F=np.clip(p+.55*g+C*.16,0,1); cv2.imwrite(MID+'brasil_noite.jpg', cor(F), [1,93]); print(w,h, F.mean(), F.max())
v=lambda lo,la,s=300: cor(F)[int((lat1-la)*k)-s:int((lat1-la)*k)+s, int((lo-lon0)*k)-s:int((lo-lon0)*k)+s]
cv2.imwrite('/tmp/f/noite_br.jpg', np.hstack([v(-35.4,-7.8),v(-38.6,-4.6),v(-38.9,-12.7)]))
