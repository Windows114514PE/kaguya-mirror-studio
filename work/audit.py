from data import *
import numpy as np,cv2 as cv,re
z=np.load(W/'xy.npz');p=z['p'];k=z['k']
m=np.mean(p,axis=1)
dist=np.linalg.norm((p[:,0]-p[:,1])[:,:,:2],axis=-1)
def summary(gs):
 for g in gs:
  a=g['n']*8+322;b=a+len(g['rows'])*8
  an=m[a:b,10,1]-m[a:b,9,1]
  lift=m[a:b,16,1]-m[a:b,15,1]
  def code(vals,v):
   return ''.join(('R' if h>=v*2 else 'r' if h>=v else 'L' if h< -v*2 else 'l' if h< -v else '.') for h in vals)
  print(g['code'], ' '.join(code(sub,27) for sub in lift.reshape(-1,8)),' | ',' '.join(code(sub,50) for sub in an.reshape(-1,8)))
def compare(gs):
 for g in gs:
  for r in g['rows']:
   if g.get('ref'):continue
   a=r['n']*8+322;b=a+8
   lift=m[a:b,16,1]-m[a:b,15,1];arm=m[a:b,10,1]-m[a:b,9,1]
   for d,i in [('左',-1),('右',1)]:
    if re.search(f'(勾|抬|提|踢){d}|{d}(脚|腿|膝|鞋).{{0,4}}(抬|挑|提|勾|离地|踢|折)|{d}(勾|踢|提|抬)',r['a']+r['b']+r['feet']):
     if np.max(lift*i)<23 or np.min(lift*i)<-51:
      print(g['code'],r['num'],r['n'],d,'脚',r['feet'],(lift+0.5).astype(int))
    if re.search(f'{d}(拳|臂|手).{{0,3}}(上冲|举高|直上|斜上|最高|朝天)|{d}举',r['a']+r['b']+r['arms']):
     if np.max(arm*i)<23:print(g['code'],r['num'],r['n'],d,'手',r['arms'],(arm+0.5).astype(int))
if __name__=='__main__':
 summary([g for g in groups if not g.get('ref')])
 print('POSSIBLE');compare(groups)
