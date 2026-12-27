from data import *
import cv2 as cv,numpy as np
def make(ks,x0=300,y0=26,x1=660,y1=506,col=4,name='reference'):
 frames=[]
 for k in ks:
  a=cv.imread('work/raw/%05d.jpg'%k);a=a[y0:y1,x0:x1].copy();b=a.copy()
  for x in range(0,x1-x0,20):cv.line(b,(x,0),(x,y1-y0),(39,201,225),1)
  for y in range(0,y1-y0,20):cv.line(b,(0,y),(x1-x0,y),(39,201,225),1)
  a=cv.addWeighted(a,.77,b,.23,0)
  for x in range(0,x1-x0,40):cv.putText(a,str(x+x0),(x,14),cv.FONT_HERSHEY_SIMPLEX,.38,(224,245,176),1,cv.LINE_AA)
  for y in range(40,y1-y0,40):cv.putText(a,str(y+y0),(0,y),cv.FONT_HERSHEY_SIMPLEX,.38,(164,246,174),1,cv.LINE_AA)
  cv.putText(a,str(k),(x1-x0-65,y1-y0-14),cv.FONT_HERSHEY_SIMPLEX,.68,(250,206,3),2,cv.LINE_AA)
  frames.append(a)
 cv.imwrite('work/'+name+'.jpg',np.vstack([np.hstack(frames[i:i+col]) for i in range(0,len(ks),col)]),[1,94])
make([-1,0,1,2,3,4,5,6],300,40,660,520,4,'ref1')
make([465,466,467,468,469,470,471,472],320,40,640,240,4,'ref2')
make([776,777,778,779,780,781,782,783,784,785,786,787],320,20,640,260,4,'ref3')
