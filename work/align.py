import cv2,numpy as np
from pathlib import Path
d=Path(r'inputs')
a=cv2.VideoCapture(str(next(d.glob('08-*.mp4'))))
b=cv2.VideoCapture(str(d/'official-visual-1080p60.mp4'))
def sample(cap,n,rev=False):
 cap.set(1,n)
 ok,x=cap.read()
 if ok:
  if rev:x=x[:,::-1]
  return cv2.resize(x[:1080],(144,81),interpolation=cv2.INTER_AREA).astype('float32')
for n in [0,60*35,60*120,12300]:
 ref=sample(a,n)
 start=n+(19 if n==0 else off//60-1)*60
 b.set(1,start)
 res=[]
 for idx in range(start,start+(6 if n==0 else 3)*60):
  ok,x=b.read()
  x=cv2.resize(x,(144,81),interpolation=cv2.INTER_AREA)[:,::-1].astype('float32')
  res.append((round(float(np.abs(x-ref)[5:76,28:116].mean()),4),idx-n))
 off=min(res)[1]
 print(n,sorted(res)[:6],off/60)
print(a.get(7),b.get(7))
