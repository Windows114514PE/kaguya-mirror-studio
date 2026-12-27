from audit import *
cv.setNumThreads(1)
q=p[:,:,[10,9,16,15],:]
conf=q[:,:,:,2].min(axis=1)
mean=q.mean(axis=1)[:,:,:2]; delta=np.linalg.norm(q[:,0,:,:2]-q[:,1,:,:2],axis=-1)
# The two model passes use different scales and are horizontally flipped. Both must agree.
valid=(conf>[.50,.50,.60,.60])&(delta<[18,18,13,13])
# A tighter full-body crop protects narrow wrists where the sleeve dominates one of the two earlier passes.
extra=np.load(W/'refine.npz')['p'][:,:,[10,9,16,15],:]
est=np.concatenate([q,extra],axis=1)
weights=est[:,:,:,2]
spread=np.linalg.norm(est[:,:,None,:,:2]-est[:,None,:,:,:2],axis=-1)
support=(spread<np.array([16,16,12,12]))&(weights[:,None,:,:]>.465)
medoid=(support*weights[:,None,:,:]).sum(axis=2).argmax(axis=1)
good=support[np.arange(len(q))[:,None],medoid,:,np.arange(4)[None,:]].transpose(0,2,1)
cnt=good.sum(axis=1)
blend=good*weights**3
fused=(est[:,:,:,:2]*blend[:,:,:,None]).sum(axis=1)/np.maximum(blend.sum(axis=1)[:,:,None],1e-8)
qual=(good*weights).sum(axis=1)/np.maximum(cnt,1)
accept=((cnt>=3)&(qual>[.575,.575,.63,.63]))|((cnt==2)&(qual>[.77,.77,.78,.78])&(good[:,2]|good[:,3]))
mean[accept]=fused[accept];valid|=accept
valid&=(mean[:,:,1]>15)&(mean[:,:,1]<518)
valid&=(np.linalg.norm(m[:,[8,7,14,13],:2]-mean,axis=-1)<[103,103,135,135])
close=np.linalg.norm(mean[:,:2]-mean[:,1::-1],axis=2)<32
valid[:,:2]&=~close
valid[:,2:]&=np.logical_and(np.linalg.norm(mean[:,2]-mean[:,3],axis=1)>30,mean[:,2,0]<mean[:,3,0]+20)[:,None]
valid&=np.logical_and(m[:,5,0]>m[:,6,0]+12,(m[:,5,2]+m[:,6,2])*.5>.45)[:,None]
valid&=np.logical_and(m[:,11,0]>m[:,12,0]+7,(m[:,11,2]+m[:,12,2])*.5>.47)[:,None]
skip=[(-42,-38.5),(-33.5,-30),(-21,-16.3),(-.32,.2),(32.2,33.85),(56.7,57.46),(98,98.65),(113,114.2),(130.5,135.1),(163.3,166.85),(166.85,167.55),(200.55,203.28),(223.8,227.4),(266.6,267.4),(304.5,305.65),(354,355.95),(364.15,365.98),(368.9,370)]
fog=np.zeros(len(k),bool)
for lo,hi in skip:fog|=(k>=lo*8)&(k<=hi*8)
valid[fog]=False
# During the turn or when a shoe overlaps a caption, err on the side of leaving the frame clear.
valid[(k>=136.25*8)&(k<=138*8),3]=False
valid[(k>=26*8)&(k<=27.85*8),2:]=False
valid[(k>=100*8)&(k<101.7*8),2:]=False
valid[(k>=248*8)&(k<248.65*8),2:]=False
valid[(k>=102.15*8)&(k<102.75*8),:2]=False
cc0=np.load(W/'loc.npy');cx0=cc0[:,1][np.searchsorted(cc0[:,0],k)].astype(float)
cx0[fog&((k<0)|((k>446)&(k<460))|((k>1340)&(k<1346))|((k>2421)&(k<2446))|(k>2912))]=480
cx=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(cx0,5,mode='edge'),11),axis=1)
kernel=np.exp(-np.arange(-10,11)**2/(2*4.7**2));kernel/=kernel.sum()
cx=np.convolve(np.pad(cx,10,mode='edge'),kernel,mode='valid')
cx=480+np.sign(cx-480)*np.maximum(0,np.abs(cx-480)-42)*.9
cx=np.clip(cx,315,630)
for i,x in enumerate(k):
 if not valid[i].any():continue
 im=cv.imread('work/raw/%05d.jpg'%x)
 for j,ok in enumerate(valid[i]):
  if not ok:continue
  X,Y=np.round(mean[i,j,:]).astype(int)
  t=im[Y-15:Y+15,X-15:X+15].astype('int32')
  if t.shape[:2]!=(30,30):valid[i,j]=False;continue
  b,g,r=cv.split(t)
  if j>=2:
   if Y>400 and np.mean((r>182)&(b>57)&(b<177)&(g<65))>.10 and np.mean((r>232)&(g>230)&(b>230))>.18:valid[i,j]=False
  else:
   if np.mean((r>142)&(g>130)&(b>120)&(abs(r-g)<55)&(abs(b-r)<66))<.10:valid[i,j]=False
# Reject isolated outliers, keep short smooth motions and bridge only very short, concordant gaps.
for j in range(4):
 a=mean[:,j];ok=valid[:,j]
 for i in range(1,len(ok)-1):
  if ok[i] and ok[i-1] and ok[i+1]:
   if np.linalg.norm(a[i]-(a[i-1]+a[i+1])*.5)>(46 if j<=1 else 33):ok[i]=False
 ks=np.flatnonzero(ok)
 for i,b in zip(ks,ks[1:]):
  if b-i in [2,3] and not fog[i:b].any() and np.linalg.norm(a[i]-a[b])<42 and np.max(np.linalg.norm(a[i+1:b]-a[i],axis=-1))<50:
   ok[i+1:b]=True
   for g in range(i+1,b):a[g]=a[i]+(a[b]-a[i])*(g-i)/(b-i)
 runs=np.where(np.diff(np.r_[0,ok,0].astype(int)))[0].reshape(-1,2)
 for i,b in runs:
  if b-i<3:ok[i:b]=False
  else:
   aa=a[i:b].copy()
   sm=aa[1:-1]*.68+(aa[:-2]+aa[2:])*.16
   a[i+1:b-1]=sm
print('valid',len(k),valid.sum(axis=0),'any',valid.any(axis=1).sum())
points=[]
for i,x in enumerate(k):
 points.append([round(float(cx[i]),1)]+[np.round(mean[i,j]).astype(int).tolist() if valid[i,j] else None for j in range(4)])
(W/'points.json').write_text(json.dumps(points,separators=(',',':')))
# See key rehearsal positions with and without accepted markers.
for a in [0,57,65,81,89,97,136,223,245]:
 print(a,' '.join(''.join('+-+-'[d] if ok else '.' for d,ok in enumerate(valid[u+322])) for u in range(a*8,(a+8)*8,4)))
