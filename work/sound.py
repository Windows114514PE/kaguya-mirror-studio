from pathlib import Path
import numpy as np,wave,subprocess as sub,sys,json,base64
W=Path('work'); O=Path('outputs')
source=str(next(Path(r'inputs').glob('08-*.mp4')))
def wav(path,x,sr):
 with wave.open(str(path),'wb') as w:
  w.setnchannels(1 if x.ndim==1 else x.shape[-1]);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(x,-1,1)*32765).astype('<i2').tobytes())
def read_voice(id):
 with wave.open(str(W/'sapi'/f'{id}.wav'),'rb') as w:
  x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('float32')/32768;sr=w.getframerate()
  q=np.where(abs(x)>.003)[0];x=x[max(0,q[0]-235):q[-1]+900];x=x-x.mean()
  x[:100]*=np.linspace(0,1,100);x[-350:]*=np.linspace(1,0,350)
  # compress spiky consonants slightly, then equalize spoken syllable level
  rms=(np.mean(x*x)+1e-10)**0.5
  x=.91*np.tanh(x*.22/rms)
  x=x*.177/np.sqrt(np.mean(x*x))
  return x
V=[None]+[read_voice(i) for i in range(1,41)]
def voices():
 t=np.zeros(22050*7,dtype='float32')
 (W/'voice').mkdir(exist_ok=True);voices={}
 for i in range(1,41):
  x=V[i];p=W/'voice'/f'{i}.wav';wav(p,x,22050)
  if i<=14:voices[i]=base64.b64encode(p.read_bytes()).decode()
 for j,i in enumerate([5,6,7,8,1,2,3,4,5,6,7,8]):
  p=int((j*.55+.05)*22050);x=V[i];t[p:p+len(x)]=x
 wav(W/'speak.wav',t,22050)
 (W/'voices.json').write_text(json.dumps(voices))
def stage():
 sr=48000
 z=np.frombuffer(sub.check_output(['ffmpeg','-loglevel','error','-i',source,'-t','61.15','-vn','-ar',str(sr),'-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2).copy()
 z[:480]*=np.linspace(0,1,480)[:,None]
 n=len(z);p=round(sr*60.95); tail=round(sr*1.15)
 dry=z.copy();dry[p:]*=(np.cos(np.linspace(0,np.pi/2,n-p))**2)[:,None]
 out=np.vstack((dry,np.zeros((tail,2))))
 # Let only the last hit decay in a short virtual room.
 for c in [0,1]:
  rng=np.random.default_rng(c+42)
  t=np.arange(tail)/sr
  ir=rng.normal(size=tail)*np.exp(-t*5.8)*np.minimum(1,t/.045);ir[t<.026]=0
  ir=np.convolve(ir,[.2,.6,.2],mode='same')
  ir=ir/np.linalg.norm(ir)
  seg=dry[p-7200:,c]*np.minimum(1,np.arange(n-p+7200)/7200)
  k=2**17
  wet=np.fft.irfft(np.fft.rfft(seg,k)*np.fft.rfft(ir,k))
  out[p-7200:,c]+=wet[:len(seg)+tail]*.54
 out*=min(.95/np.max(abs(out)),1)
 wav(W/'stage.wav',out,sr)
 sub.run(['ffmpeg','-v','error','-y','-ss','57.4','-i',str(W/'stage.wav'),'-ar','24000','-ac','1',str(W/'testStage.wav')],check=True)
if __name__=='__main__':voices();stage()

