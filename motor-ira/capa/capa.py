import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import glob
AN=[x for x in glob.glob('/usr/share/fonts/**/Anton*.ttf',recursive=True)][0]
W,H=1920,1080
def duo(g,cs):
    g=g.astype(np.float32)/255; xs=np.linspace(0,1,len(cs)); o=np.zeros((*g.shape,3),np.float32)
    for k in range(3): o[...,k]=np.interp(g,xs,[c[k] for c in cs])
    return o
def tx(d,xy,s,f,co,bd=18,an='la'): d.text(xy,s,font=f,fill=co,stroke_width=bd,stroke_fill=(10,10,14),anchor=an)
def faz(nome,linhas,t=18.6,cx=.44):
    g=cv2.imread(f'p_{t}.png',0); g=g[60:700]                          # tira o selo verde do alto
    g=cv2.fastNlMeansDenoising(g,None,6,7,21); h,w=g.shape; z=H/h*1.16; g=cv2.resize(g,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
    x0=int(g.shape[1]*.37-W*.70); pad=max(0,-x0); g=cv2.copyMakeBorder(g,0,0,pad,pad,cv2.BORDER_REFLECT); x0+=pad; g=g[g.shape[0]-H:, x0:x0+W] if g.shape[0]>=H else g[:, x0:x0+W]
    g=cv2.resize(g,(W,H)); lo,hi=np.percentile(g,[1,99.5]); g=np.clip((g.astype(np.float32)-lo)/(hi-lo)*255,0,255); g=cv2.createCLAHE(2.2,(8,8)).apply(g.astype(np.uint8))
    im=duo(g,[(5,5,10),(38,16,20),(150,46,22),(232,122,40),(255,206,120)]); x=np.linspace(0,1,W)[None,:,None]; im*=np.clip(1/(1+np.exp(-(x-.47)*11)),.0,1)*1.0+.05
    im=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); y=150
    for s,tam,co in linhas: f=ImageFont.truetype(AN,tam); tx(d,(70,y),s,f,co); y+=int(tam*1.13)
    f=ImageFont.truetype(AN,74); d.rounded_rectangle((70,905,70+d.textlength('IRÃ, 1º JAN 2027',font=f)+56,1015),14,fill=(206,38,32)); d.text((98,960),'IRÃ, 1º JAN 2027',font=f,fill='white',anchor='lm')
    im.save(nome+'.png'); im.resize((1280,720),Image.LANCZOS).save(nome+'.jpg',quality=93)
faz('capa_a',[('A MÃE',250,(255,255,255)),('DAS BOMBAS',250,(255,208,46))])
faz('capa_b',[('EUA vs IRÃ',240,(255,255,255)),('A MÃE',190,(255,208,46)),('DAS BOMBAS',190,(255,208,46))],t=18.6)
a=cv2.imread('capa_a.jpg'); b=cv2.imread('capa_b.jpg'); m=cv2.resize(a,(320,180),interpolation=cv2.INTER_AREA); n=cv2.resize(b,(320,180),interpolation=cv2.INTER_AREA); s=np.zeros((180,1280,3),np.uint8); s[:,:320]=m; s[:,340:660]=n
cv2.imwrite('/tmp/capas.jpg',np.vstack([np.hstack([a,b])[:, ::2][:, :1280] if False else cv2.resize(np.hstack([a,b]),(1280,360)),s]))
