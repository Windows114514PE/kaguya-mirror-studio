from data import *
from sound import source
import numpy as np,cv2 as cv,subprocess as sub
import os,sys
cv.setNumThreads(1)
clips={z.name.split('-')[0]:z for z in O.glob('0*.mp*')};clips['mirror']=O/'练习室素材/mirror.mp4';clips['coach']=O/'练习室素材/coach.m4a'
fs=12000
def decode(f,t=0,ss=0,idx=0):
 ff=['ffmpeg','-v','error','-xerror']
 if ss: ff+=['-ss',str(ss)]
 ff+=['-i',str(f),'-vn','-map',f'0:a:{idx}']
 if t:ff+=['-t',str(t)]
 ff+=['-ar',str(fs),'-ac','1','-f','f32le','-']
 return np.frombuffer(sub.check_output(ff),dtype='<f4')
def sim(x,y):
 return np.dot(x,y)/np.linalg.norm(x)/np.linalg.norm(y)
def align(x,y,p,d,length=2,r=240):
 i=round(p*fs);j=round((p+d)*fs);n=int(fs*length)
 a=x[i:i+n];b=y[j-r:j+n+r]
 cor=np.correlate(b,a,'valid');m=cor.argmax()
 return round(float(sim(a,b[m:m+n])),3),int(m-r)
def env(x):
 a=np.lib.stride_tricks.sliding_window_view(x,384)[::48]
 z=[]
 for j in range(0,len(a),5000):
  a0=a[j:j+5000]
  vals=np.abs(np.fft.rfft(a0*np.hanning(384),axis=-1))
  bands=np.stack([np.log(.08+vals[:,lo:hi].sum(axis=1)) for lo,hi in [(1,4),(4,11),(11,22),(22,43),(43,80),(80,130),(130,190)]],axis=1)
  z.append(bands)
 return np.concatenate(z)
def measure(a,b,p,speed,pre,offset=0,span=5):
 secs=np.arange(p,p+span,.004);x=a[np.round((secs-.016)/.004).astype('int')]
 x=x-x.mean(axis=0)
 idx=np.round(((secs-offset)/speed+pre-.016)/.004).astype('int')
 scores=[]
 for h in np.arange(-70,71):
  y=b[idx+h];y=y-y.mean(axis=0)
  scores.append(sim(x.ravel(),y.ravel()))
 k=int(np.argmax(scores))
 return round(float(scores[k]),3),(k-70)*4
def checkaudio():
 info={}
 for key,f in clips.items():
  detail=json.loads(sub.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,duration,codec_name,nb_frames,avg_frame_rate,width,height','-of','json',str(f)]))
  info[key]=detail
  print(key,round(float(detail['format']['duration']),3),[x['codec_name'] for x in detail['streams']])
 x=decode(source);e=env(x)
 for key,d,ps,index in [('mirror',25,[.5,32,82,130,191,202],0),('04',0,[.5,24,58],0),('05',158/60,[.5,24,58],0),('04B',0,[.5,32,82,130,191,202],0),('05B',158/60,[.5,32,82,130,191,202],0),('07',158/60,[.5,24,58],0)]:
  y=decode(clips[key],idx=index)
  vals=[align(x,y,p,d)for p in ps]
  print('sync',key,vals,flush=True)
  assert all(abs(j)<=2 and v>(.14 if key=='07' else .96) for v,j in vals)
  if key=='mirror':
   assert np.max(abs(y[:round(24.9*fs)]))<.0001 and np.max(abs(y[round(230.5*fs):]))<.0001
 y=decode(clips['02'],idx=2);g=env(y);opt=json.loads((W/'lesson-config.json').read_text())
 drift=[measure(e,g,t,opt['speed'],opt['pre'])for t in range(1,201,6)]
 print('02 onset drift ms',drift,flush=True)
 assert min(v for v,j in drift)>.55 and max(abs(j) for v,j in drift)<100
 for tag in ['feet','arms','music']:
  c=json.loads((W/(tag+'-config.json')).read_text())
  yd=decode(W/(tag+'-bg.wav'));z=env(yd)
  drift=[measure(e,z,t,c['speed'],c['pre'],c['fr0'],span=3) for t in [36,39,43,48,52,57]]
  print(tag,drift)
  assert max(abs(j) for v,j in drift)<100
 c=decode(clips['06'])
 for t,p in [(0,'feet'),(58.7666667,'arms'),(98.05,'music')]:
  y=decode(W/(p+'.mp4'))
  print('06',p,[align(y,c,j,t,length=3,r=900)for j in [2,10,19]])
 (W/'mediaQA.json').write_text(json.dumps(info))
def checkframes():
 cap=cv.VideoCapture(str(clips['02']))
 ctl=json.loads((W/'lesson-config.json').read_text())
 def pmain(k,s):
  code=f'b{k*2+s}.png';t=next(t for t,img in ctl['ev'] if img==code)
  idx=int(round((t+.07)*60))
  cap.set(1,idx);ok,x=cap.read();assert ok
  ref=cv.imread(str(W/'lesson'/code))
  return round(float(cv.absdiff(x[:,1160:],ref).mean()),2)
 print('panels',[(k,h,pmain(k,h))for k,h in [(0,0),(2,1),(57,1),(58,0),(65,1),(97,0),(102,1),(138,1),(195,0),(223,0),(244,1),(288,1),(320,0),(329,1)]],flush=True)
 cap.release()
 for key,delay,offset,speed,ns in [('mirror',25,0,1,[0,22,85,145,188,202]),('05',158/60,0,1,[1,3,27,58,60]),('05B',158/60,0,1,[1,29,112,166,202,205]),('02',ctl['pre'],0,.65,[1,27,57,89,130,175,203]),('06',.021354+4.05,sec(56)-25,.5,[36,39,47,57,59]),('06',.021354+58.766667+2.8,sec(56)-25,.75,[36,39,47,57,59]),('06',.021354+98.05+2.183333,sec(56)-25,1,[36,39,47,57,59])]:
  cap=cv.VideoCapture(str(clips[key]));raw=cv.VideoCapture(source)
  lag=[]
  for t in ns:
   idx=round((delay-(.021354 if key=='06' else 0)+(t-offset)/speed)*60)
   cap.set(1,idx);ok,frame=cap.read();assert ok
   if key in ('02','06'):
    xs=frame[:,0:1160];j=380
    if key=='02':
     drift=[(5.8,2.0,64),(8.95,.83,-77),(20.5,1.9,-110),(74.2,.9,-109),(77.85,1,71),(89,2.3,-109),(125.3,1,45),(137.43,.55,50),(138.96,.79,-277),(140.94,.95,152),(143.1,.47,-65),(155.15,.7,-60)]
     j=int(round(380+sum(amount*np.exp(-((t-m)/w)**2) for m,w,amount in drift)))//2*2
   else:xs=frame[:,380:1540];j=380
   xs=cv.resize(xs,(145,135),interpolation=cv.INTER_AREA)
   raw.set(1,max(0,t*60-5))
   delta=[]
   for i in range(max(0,t*60-5),t*60+6):
    ok,u=raw.read();assert ok
    cropped=cv.resize(u[:1080,j:j+1160],(145,135),interpolation=cv.INTER_AREA)
    delta.append((round(float(cv.absdiff(xs,cropped)[6:-6,16:-16].mean()),2),i-t*60))
   lag.append(min(delta))
  print('frames',key,speed,lag,flush=True)
  cap.release();raw.release()
if __name__=='__main__':
 if 'audio' in sys.argv:checkaudio()
 if 'frames' in sys.argv:checkframes()
