import cv2 as c, numpy as np
from pathlib import Path
c.setNumThreads(1)
vx=[]
for f,k in np.load('work/map.npy'):
 a=c.imread('work/raw/%05d.jpg'%k)
 b,g,r=c.split(a)
 row,x=np.where((g.astype(int)<r.astype(int)*0.47)&(r>126)&(b.astype(int)<r.astype(int)*.55)&(np.indices(b.shape)[0]>99)&(np.indices(b.shape)[0]<390))
 x=x[(x>128)&(x<830)]
 vx.append([k,int(np.median(x)) if len(x)>50 else 480,len(x)])
z=np.array(vx)
np.save('work/loc.npy',z)
for t in range(-40,420,8):
 sub=z[(z[:,0]>=t*8)&(z[:,0]<(t+8)*8)]
 print('%4d '%t,sub[:,1].min(),sub[:,1].max(),'    ', ' '.join(str(q) for q in sub[:,1][::8]))
