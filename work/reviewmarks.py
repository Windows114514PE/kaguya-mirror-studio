from data import *
import cv2 as cv,numpy as np,sys
cv.setNumThreads(1)
pt=json.load(open(W/'points.json'))
def get(k,w):
 a=cv.imread('work/raw/%05d.jpg'%k);x=int(pt[k+322][0])
 for j,t in enumerate(pt[k+322][1:]):
  if not t:continue
  cv.circle(a,t,15,(3,22,36),-1);cv.circle(a,t,10,[(223,255,21),(6,209,255)][j%2],-1)
 cv.putText(a,str(k),(x-210,40),cv.FONT_HERSHEY_SIMPLEX,1.35,(219,255,200),3,cv.LINE_AA)
 return cv.resize(a[:,x-225:x+225],(w,round(w*1.2)),interpolation=cv.INTER_AREA)
def assess(keys,name,w=145,n=8):
 a=np.vstack([np.hstack([get(k,w) for k in keys[i:i+n]])for i in range(0,len(keys)-n+1,n)])
 cv.imwrite('work/'+name+'.jpg',a,[1,94])
if __name__=='__main__':
 for j,(a,b) in enumerate([(0,28),(28,56),(57,81),(81,109),(160,184),(211,239),(243,267),(300,328)]):
  keys=[r[x] for r in prime[a:b] for x in ['s1','s2']]
  assess(keys,'checkmarks'+str(j))
