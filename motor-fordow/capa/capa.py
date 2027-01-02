"""Capa do video da usina de Fordow: maquete 3D nossa (montanha cortada, salao aceso). Nada no canto de baixo a direita (relogio do YouTube)."""
import numpy as np, cv2, glob, math
from PIL import Image, ImageDraw, ImageFont
AN=[x for x in glob.glob('/usr/share/fonts/**/Anton*.ttf',recursive=True)][0]; W,H=1920,1080
def tx(d,xy,s,tam,co,bd=18,an='la'): d.text(xy,s,font=ImageFont.truetype(AN,tam),fill=co,stroke_width=bd,stroke_fill=(10,10,14),anchor=an)
def base(zoom=1.0,dx=0,dy=0):
    im=cv2.imread('fundo.jpg')[...,::-1]; ceu=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(ceu,[np.int32([(0,0),(1250,0),(870,112),(670,176),(535,198),(430,455),(130,505),(0,505)])],255); im=np.where(ceu[...,None]>0,cv2.medianBlur(im,31),im).astype(np.float32)/255; l=im.max(2);   # ceu limpo, sem ponto quadrado
    M=np.float32([[zoom,0,dx],[0,zoom,dy]]); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    lum=im@np.array([.3,.59,.11],np.float32); luz=np.clip((lum-.60)/.25,0,1)                       # o salao aceso
    roc=im*np.array([1.02,.90,.80],np.float32); roc=np.clip((roc-.06)*1.28,0,1)**1.12; y=np.linspace(0,1,H)[:,None,None]
    o=roc*(1-luz[...,None])+np.clip((im-.30)*1.45*np.array([1.04,.90,.62]),0,1)*luz[...,None]
    for s,k,c in ((10,.12,(1.,.80,.42)),(48,.42,(1.,.58,.18)),(150,.60,(1.,.42,.10))): o=o+cv2.GaussianBlur(luz,(0,0),s)[...,None]*k*np.array(c,np.float32)
    return np.clip(o,0,1)
def lupa(im,cx,cy,r,alvo):
    q=cv2.imread('salao.jpg')[...,::-1].astype(np.float32)/255; z=2*r/760; q=cv2.resize(q[150:910,540:1380],None,fx=2*r/840,fy=2*r/760,interpolation=cv2.INTER_AREA); q=np.clip((q-.16)*1.38*np.array([1.04,.97,.88]),0,1); o=(im*255).astype(np.uint8).copy(); co=(255,196,40)
    for w,c in ((26,(10,10,14)),(12,co)): cv2.line(o,(cx,cy),alvo,c,w,cv2.LINE_AA)
    cv2.circle(o,alvo,24,(10,10,14),-1,cv2.LINE_AA); cv2.circle(o,alvo,16,co,-1,cv2.LINE_AA)
    m=np.zeros((H,W),np.float32); cv2.circle(m,(cx,cy),r,1.,-1,cv2.LINE_AA); t=np.zeros_like(im); t[cy-r:cy-r+q.shape[0],cx-r:cx-r+q.shape[1]]=q; o=(o/255.*(1-m[...,None])+t*m[...,None]); o=(np.clip(o,0,1)*255).astype(np.uint8); cv2.circle(o,(cx,cy),r+5,(10,10,14),26,cv2.LINE_AA); cv2.circle(o,(cx,cy),r+2,co,13,cv2.LINE_AA); return o
def faz(nome,modo):
    im=base(1.10,-172,-64)   # mais perto: some a quina do bloco cortado, a esquerda
    if modo=='a': o=lupa(im,385,760,262,(824,783)); im=Image.fromarray(o); d=ImageDraw.Draw(im); tx(d,(760,70),'O QUE TINHA',232,(255,255,255)); tx(d,(760,318),'AQUI?',330,(255,208,46))
    if modo=='b': o=(im*255).astype(np.uint8); im=Image.fromarray(o); d=ImageDraw.Draw(im); tx(d,(70,60),'O QUE TINHA',250,(255,255,255)); tx(d,(70,330),'AQUI?',330,(255,208,46))
    d.rounded_rectangle((70,60,70+d.textlength('FORDOW, IRÃ',font=ImageFont.truetype(AN,84))+60,176),14,fill=(206,38,32)) if modo=='a' else None
    if modo=='a': d.text((100,118),'FORDOW, IRÃ',font=ImageFont.truetype(AN,84),fill='white',anchor='lm')
    im.save(nome+'.png'); im.resize((1280,720),Image.LANCZOS).save(nome+'.jpg',quality=93)
faz('capa_a','a'); faz('capa_b','b')
a=cv2.imread('capa_a.jpg'); b=cv2.imread('capa_b.jpg'); m=np.zeros((180,1280,3),np.uint8); m[:,:320]=cv2.resize(a,(320,180),interpolation=cv2.INTER_AREA); m[:,340:660]=cv2.resize(b,(320,180),interpolation=cv2.INTER_AREA); cv2.imwrite('/tmp/capas.jpg',np.vstack([np.hstack([cv2.resize(a,(960,540)),cv2.resize(b,(960,540))]),cv2.copyMakeBorder(m,0,0,0,640,cv2.BORDER_CONSTANT)]))
