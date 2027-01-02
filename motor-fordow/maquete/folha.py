import cv2,numpy as np,sys
f=sys.argv[2:]; pe=sys.argv[1]=='pe'; w=270 if pe else int(sys.argv[1]); n=9 if pe else max(1,int(1920//w)); h=w*16//9 if pe else w*9//16; L=[]
for x in f:
    im=cv2.imread(f'/tmp/foto/{x}.jpg'); im=np.zeros((h,w,3),'uint8') if im is None else cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); cv2.putText(im,x,(8,18),0,.5,(0,255,255),1); L.append(im)
while len(L)%n: L.append(np.zeros((h,w,3),'uint8'))
cv2.imwrite('/tmp/folha.jpg',np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)]),[1,86])
