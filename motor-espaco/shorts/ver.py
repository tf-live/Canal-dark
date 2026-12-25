"""quadros do arquivo pronto, para olhar: ver.py video.mp4 saida.jpg ini fim passo [largura] [colunas]"""
import sys, subprocess, numpy as np, cv2
v, o, a, z, p = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]); w = int(sys.argv[6]) if len(sys.argv) > 6 else 300; c = int(sys.argv[7]) if len(sys.argv) > 7 else 8; h = w * 16 // 9; ims = []
for t in np.arange(a, z, p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', v, '-frames:v', '1', '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    if len(b) < w * h * 3: continue
    im = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy(); cv2.putText(im, f'{t:.2f}', (5, h - 8), 0, .45, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, f'{t:.2f}', (5, h - 8), 0, .45, (0, 255, 255), 1, cv2.LINE_AA); ims.append(im)
while len(ims) % c: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(o, np.vstack([np.hstack(ims[i:i + c]) for i in range(0, len(ims), c)]), [1, 88])
