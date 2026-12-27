from data import *
path=W/'points.json';d=json.loads(path.read_text())
# Only draw an aid when it corresponds to a visible side of the body.
def skip(lo,hi,mask=(1,2)):
 for k in range(lo,hi+1):
  for j in mask:d[k+322][j]=None
def hands(start,xy):
 for k,(lx,ly,rx,ry) in enumerate(xy,start):
  d[k+322][1:3]=[[lx,ly],[rx,ry]]
for a,b in [(49,55),(63,75),(87,94),(112,120),(194,199),(817,823),(1630,1645),(1695,1710),(2899,2959)]:skip(a,b)
for phrase in ['C2','C4','F2','F4','K2']:
 i=by[phrase]['n']*8
 skip(i+2,i+7);skip(i+15,i+22)
 if phrase in ['C2','F2']:skip(i+30,i+48)
 else:skip(i+30,i+34)
for phrase in ['C5','K3']:
 i=by[phrase]['n']*8
 skip(i+6,i+17,(2,))
hands(-2,[(378,192,505,128),(397,232,498,186),(426,275,495,206),(468,277,493,158),(491,285,505,95),(500,275,515,109),(501,252,523,145),(482,227,533,176),(456,214,530,240)])
hands(465,[(441,84,525,89),(445,100,522,108),(457,139,510,160),(456,132,510,148),(448,105,517,113),(435,80,524,81),(429,83,523,85),(425,93,520,91)])
hands(776,[(472,107,615,151),(465,110,583,103),(462,123,554,94),(452,149,504,112),(445,174,478,145),(445,174,478,146),(445,167,478,144),(445,153,478,138)])
hands(2632,[(445,99,603,179),(430,93,581,114),(422,106,535,78),(410,139,485,89),(406,154,459,116),(405,165,442,137),(403,165,441,137),(402,160,440,136)])
# Give the two high jumps in D1 distinct right-hand positions.
hands(818,[(383,201,458,93),(411,198,450,65),(430,207,450,92)])
# Keep only traceable ankle labels where the sleeves overlap the feet.
for k in range(-3,3):d[k+322][3:]=[None,None]
path.write_text(json.dumps(d,separators=(',',':')))
