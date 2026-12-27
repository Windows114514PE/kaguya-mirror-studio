from data import *
import sys,time
import numpy as np,cv2 as cv
sys.path.insert(0,'work/ml')
import onnxruntime as ort
cv.setNumThreads(1)
locs=np.load(W/'loc.npy');xs=dict(locs[:,:2])
def center(k):
 v=np.median([xs.get(ki,480) for ki in range(k-3,k+4)])
 if k in range(444,463) or k in range(1331,1343) or k in range(2433,2450) or k in range(894,919) or k in range(2127,2145) or k< -230 or k>2890:v=480
 return round(np.clip(v,263,700))
def rgb(k):
 return cv.imread(str(W/'raw'/('%05d.jpg'%k)))[:,:,::-1].copy()
def prep(img,k,variant=False):
 x=round(.86*center(k)+.14*480);y=259; h=594 if not variant else 614; scale=384/h
 tf=np.float32([[scale,0,144-x*scale],[0,scale,192-y*scale]])
 a=cv.warpAffine(img,tf,(288,384))
 if variant:a=a[:,::-1]
 a=(a.astype(np.float32)-np.float32([123.675,116.28,103.53]))/np.float32([58.395,57.12,57.375])
 return np.ascontiguousarray(a.transpose((2,0,1))),np.float32([x,y,scale])
def decode(z,origin,flip=False):
 x,y=z
 v=np.stack([np.argmax(x,-1),np.argmax(y,-1)],-1)/2
 score=(np.max(x,-1)+np.max(y,-1))/2
 if flip:v[:,:,0]=287.-v[:,:,0]
 coords=(v-[144,192])/origin[:,None,2:]+origin[:,None,:2]
 r=np.concatenate([coords,score[:,:,None]],-1)
 if flip:r=r[:,[0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,17,18,19,21,20,23,22,25,24]]
 return r
def draw(img,pos,label):
 c=img[:,:,::-1].copy()
 for side in [0,1]:
  co=[(0,253,255),(253,255,0)][side]
  for line in [(5,7),(7,9),(5,11),(11,13),(13,15),(15,20),(15,24)]:
   a,b=pos[np.array(line)+side,:]
   if min(b[2],a[2])<.25:continue
   p,q=tuple(np.round(a[:2]).astype(int)),tuple(np.round(b[:2]).astype(int))
   cv.line(c,p,q,(0,0,0),6,cv.LINE_AA)
   cv.line(c,p,q,co,3,cv.LINE_AA)
   cv.circle(c,q,7,(0,0,0),-1,cv.LINE_AA);cv.circle(c,q,5,co,-1,cv.LINE_AA)
 cv.putText(c,str(label),(238,50),cv.FONT_HERSHEY_SIMPLEX,1.2,(0,235,255),2,cv.LINE_AA)
 return cv.resize(c[:,210:750],(290,290),interpolation=cv.INTER_AREA)
def run(keys,b=6,useflip=False):
 opt=ort.SessionOptions();opt.intra_op_num_threads=8; opt.inter_op_num_threads=1
 m=ort.InferenceSession(str(W/'dance.onnx'),opt,providers=['CPUExecutionProvider'])
 st=time.time();all=[]
 for j in range(0,len(keys),b):
  kset=keys[j:j+b];ims=[rgb(k) for k in kset];pr=[]
  for flip in ([False,True] if useflip else [False]):
   batch,ori=zip(*[prep(i,k,flip) for i,k in zip(ims,kset)])
   out=m.run(None,{'input':np.stack(batch)})
   pr.append(decode(out,np.array(ori),flip))
  all.append(np.stack(pr,1))
  if (j//b)%20==1: print(j,'/',len(keys),round(time.time()-st,2),round((j+b)/(time.time()-st),2),'fps',flush=True)
 return np.concatenate(all).astype(np.float32)
if __name__=='__main__':
 demo=[0,4,36,138,254,283,468,476,532,545,744,781,937,1040,1600,1747,1785,1827,1932,2908]
 if sys.argv[1]=='tiny':
  out=run(demo,5,True)
  for i in range(2):
   vis=[draw(rgb(k),a[i],k) for k,a in zip(demo,out)]
   cv.imwrite('work/sample'+str(i)+'.jpg',np.concatenate([np.concatenate(vis[j:j+5],1) for j in range(0,20,5)]))
  print(np.round(out[:,0,[9,10,15,16],2],2))
 if sys.argv[1]=='all':
  keys=np.arange(-322,2960)
  out=run(keys,6,True)
  np.savez('work/refine.npz',k=keys,p=out)

