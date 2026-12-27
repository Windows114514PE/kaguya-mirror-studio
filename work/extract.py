from pathlib import Path
import cv2, numpy as np, time
cv2.setNumThreads(2)
d=Path(r'inputs')
for sub in ['raw','high','sheets']:(Path('work')/sub).mkdir(exist_ok=True)
cap=cv2.VideoCapture(str(d/'official-visual-1080p60.mp4'))
a0=.104; beat=120/193
start=time.time()
wanted={max(0, min(17172,round((25+a0+i*beat/8)*60))):i for i in range(-323,3361)}
wanted[0]=-324
print(len(wanted),flush=True)
m=[]
for i in range(17173):
 if not cap.grab():break
 if i not in wanted:continue
 ok,x=cap.retrieve()
 k=wanted[i]
 x=cv2.flip(x,1)
 # analyze central range
 cv2.imwrite('work/high/%05d.jpg'%k,x[:,150:1770],[1,95])
 z=cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA)
 cv2.imwrite('work/raw/%05d.jpg'%k,z,[1,93])
 m.append((i,k))
 if k%400==0:print(i,k,time.time()-start,flush=True)
np.save('work/map.npy',np.array(m))
print('finished',time.time()-start,flush=True)
