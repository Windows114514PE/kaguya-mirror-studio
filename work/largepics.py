from data import *
import cv2 as cv,numpy as np,base64
cv.setNumThreads(1)
locs=np.load(W/'loc.npy');xs=dict(locs[:,:2])
keys=sorted(set(r[k] for r in rows for k in ['s1','s2']))
def position(k):
 h=xs.get(k,480)
 median=np.median([xs.get(ki,480) for ki in range(k-4,k+5)])
 if abs(h-median)>48:h=median
 if k in range(447,463) or k in range(1331,1343) or k in range(2433,2450):h=480
 if k in range(894,919) or k in range(2127,2145):h=468
 if k< -230 or k>2890:h=480
 return round(max(275,min(685,h)))*2-150
web={}
for k in keys:
 im=cv.imread(str(W/'high'/('%05d.jpg'%k)))
 cx=position(k);a=max(0,min(540,cx-540));p=im[:,a:a+1080]
 web[k]=base64.b64encode(cv.imencode('.jpg',cv.resize(p,(480,480),interpolation=cv.INTER_AREA),[1,87])[1]).decode()
(W/'pics.json').write_text(json.dumps(web))
print((W/'pics.json').stat().st_size)
