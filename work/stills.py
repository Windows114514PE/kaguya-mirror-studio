from data import *
import cv2 as cv,numpy as np,base64,os
cv.setNumThreads(1)
(W/'poses').mkdir(exist_ok=True)
(W/'pdfshots').mkdir(exist_ok=True)
(W/'webshots').mkdir(exist_ok=True)
locs=np.load(W/'loc.npy');xs=dict(locs[:,:2])
keys=sorted(set([r['s1'] for r in rows]+[r['s2'] for r in rows]+[-1,0,20,24,32,36,42,44,64,128,135,142,149,199,229,254,258,260,262,264,283,284,285,286,287,288,289,290,291,292,370,386,403,410,430,437,439,440,445,452,453,454,457,460,462,463,464,466,468,470,472,474,476,478,480,482,484,486,488,490,492,494,496,498,500,502,504,506,508,510,513,518,524,530,532,538,544,546,550,554,560,573,586,596,620,676,685,699,706,717,723,727,730,736,744,749,756,768,772,777,779,780,781,782,783,925,972,1031,1070,1082,1362,1600,1633,1640,1686,1747,1785,1786,1932,1950,1992,2070,2309,2412,2454,2638,2908,2944]))
web={};warn=[]
def position(k):
 h=xs.get(k,480)
 median=np.median([xs.get(ki,480) for ki in range(k-4,k+5)])
 if abs(h-median)>48:h=median
 if k in range(447,463) or k in range(1331,1343) or k in range(2433,2450):h=480
 if k in range(894,919) or k in range(2127,2145):h=468
 if k< -230 or k>2890:h=480
 return round(max(275,min(685,h)))*2-150
for k in keys:
 im=cv.imread(str(W/'high'/('%05d.jpg'%k)))
 cx=position(k)
 a=max(0,min(540,cx-540))
 p=im[:,a:a+1080]
 if np.mean(p)>200 or np.mean(p)<24:warn.append((k,k/8,int(np.mean(p))))
 cv.imwrite(str(W/'pdfshots'/f'{k}.jpg'),cv.resize(p,(336,336),interpolation=cv.INTER_AREA),[1,90])
 web[k]=base64.b64encode(cv.imencode('.jpg',cv.resize(p,(220,220),interpolation=cv.INTER_AREA),[1,85])[1]).decode()
 if k%4==0 or k in (781,-1):
  cv.imwrite(str(W/'poses'/f'{k}.jpg'),cv.resize(p,(720,720),interpolation=cv.INTER_AREA),[1,92])
print('stills',len(keys),warn)
(W/'thumbs.json').write_text(json.dumps(web))
print('done')
