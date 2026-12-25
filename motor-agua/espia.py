import sys,cv2,numpy as np,glob,subprocess
o,cols,w,*it=sys.argv[1:]; cols=int(cols); w=int(w); ims=[]
for q in it:
    n,t=q.split('@'); f=sorted(x for x in glob.glob(f'/home/claude/work/itaipu/video/*_{n}.mp4'))[0]; r=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    if len(r)<1920*1080*3: print('sem quadro',q); continue
    im=cv2.resize(np.frombuffer(r,np.uint8).reshape(1080,1920,3),(w,w*9//16),interpolation=cv2.INTER_AREA).copy(); cv2.putText(im,q,(6,16),0,.45,(0,255,255),1,cv2.LINE_AA); ims.append(im)
while len(ims)%cols: ims.append(ims[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,90])
