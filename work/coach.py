from render import *
import wave,base64
C={}; sr=22050; out= W/'coaches';out.mkdir(exist_ok=True)
def clean(id):
 with wave.open(str(W/'voice-cues'/(id+'.wav')),'r') as w:
  assert w.getframerate()==sr
  x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('float32')/32768
  x=x-x.mean()
 q=np.where(abs(x)>.003)[0];x=x[max(0,q[0]-245):q[-1]+900];x=x-x.mean()
 x[:200]*=np.linspace(0,1,200);x[-425:]*=np.linspace(1,0,425)
 rms=(np.mean(x*x)+1e-10)**0.5
 x=.89*np.tanh(x*.208/rms)
 x=x*.162/np.sqrt(np.mean(x*x))
 wav(out/(id+'.wav'),x,sr)
 return x
def prepare():
 calls={}; all={}
 for l in (W/'calls.txt').read_text(encoding='utf8').splitlines():
  code,*zz=l.split()
  assert len(zz)==len(by[code]['rows']),(l,len(zz))
  calls[code]=zz
  for z in zz:
   if z not in C:
    C[z]=clean(z)
    all[z]=base64.b64encode((out/(z+'.wav')).read_bytes()).decode()
 (W/'calls.json').write_text(json.dumps(dict(cue=calls,all=all),ensure_ascii=False),encoding='utf-8')
 def gen(speed,length,pre,count,filename):
  x=np.zeros(round(length*sr),dtype=np.float32)
  u=pre+zero/speed
  events=[]
  if count:
   for k in range(4):events.append((u-(4-k)*step/speed,V[5+k]*.93))
  for g in main:
   for r,z in zip(g['rows'],calls[g['code']]):
    if r['n']>=330 or ((length<100) and r['n']>97):break
    arr=C[z]
    delta=min(.165,(step/speed)*.22)
    t=u+step*r['n']/speed-delta
    events.append((max(.005,t),arr))
  prev=-1
  for t,arr in events:
   i=round(t*sr);j=i+len(arr)
   if i<prev: print('overlap',t,round((prev-i)/sr,3))
   assert j<=len(x)
   x[i:j]+=arr;prev=j
  wav(W/(filename+'.wav'),x,sr)
 conf=json.loads((W/'lesson-config.json').read_text())
 gen(.65,conf['total'],conf['pre'],True,'calls')
 gen(1,62.30+158/60,158/60,True,'shortcalls')
 ff(['-i',W/'stage.wav','-i',W/'shortcalls.wav','-filter_complex','[0:a]volume=0.57,adelay=126400S:all=1[bg];[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];[bg][vo]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=.93:level=0:latency=1[a]','-map','[a]','-ar','48000','-b:a','256k','-metadata','title=辉夜 · 短版听口令练习｜有预备拍，排练用',O/'07-短版听口令-闭屏也能练.mp3'])
 ff(['-i',O/'07-短版听口令-闭屏也能练.mp3','-ss','37.90','-t',9,'-ar',sr,'-ac',1,W/'checkcall.wav'])
 print(len(C),max(map(len,C.values()))/sr)
if __name__=='__main__': prepare()
