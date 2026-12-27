import cv2 as c, numpy as np,sys
from pathlib import Path
c.setNumThreads(1)
def sheet(start,n=32,step=.25,w=175,h=211,cnt=8,tag='wx',cut=0):
 a=np.empty(((n+cnt-1)//cnt*(h+25),cnt*w,3),np.uint8);a[:]=20
 for i in range(n):
  k=round((start+step*i)*8); v=k/8; t=0.104+120/193*v; l=i//cnt*(h+25);r=i%cnt*w
  path=Path('work/raw/%05d.jpg'%k)
  if not path.exists():continue
  im=c.imread(str(path))
  H=540 if cut==0 else (240 if cut==1 else 265)
  y0=0 if cut==0 else (300 if cut==1 else 20)
  W=min(int(w*H/h),960)
  X=480
  if cut in [3,4]:X=480+(60 if cut==3 else -60)
  if cut==5:H=490;y0=40;W=int(w*H/h)
  if cut in [6,7]:im=c.imread('work/high/%05d.jpg'%k); X=810;H=520 if cut==7 else 1080;y0=0;W=int(w*H/h)
  s=c.resize(im[y0:y0+H,X-W//2:X+W//2],(w-1,h),interpolation=c.INTER_AREA)
  a[l:l+h,r:r+w-1]=s
  color=(150,240,190) if k%8==0 else ((12,197,255) if k%4==0 else (160,160,160))
  c.putText(a,'%g %.2f'%(v,t),(r+3,l+h+17),0,min(.48,w/270),color,1,c.LINE_AA)
 c.imwrite('work/sheets/%s.jpg'%tag,a,[1,95])
if __name__=='__main__':
 p=sys.argv
 sheet(float(p[1]),int(p[2]),float(p[3]),int(p[4]),int(p[5]),int(p[6]),p[7],int(p[8]))
