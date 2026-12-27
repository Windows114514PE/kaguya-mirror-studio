import numpy as np, wave
w=wave.open('work/track.wav'); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype('float32')/32768
step=120
a=np.lib.stride_tricks.sliding_window_view(x,1024)[::step]
s=np.abs(np.fft.rfft(a*np.hanning(1024).astype('float32'),axis=-1))
t=(np.arange(len(a))*step+512)/sr
def feature(s): 
 r=np.maximum(0,np.diff(np.log(0.2+s),axis=0,prepend=s[:1])).mean(axis=-1)
 return r/np.mean(r)
f=np.array([feature(s),feature(s[:,1:7]),feature(s[:,7:45]),feature(s[:,100:]),np.sqrt(np.mean(a*a,axis=-1))])
np.savez('work/f.npz',f=f,t=t)
for i,y in enumerate(f[:4]):
 hz=np.fft.rfftfreq(2**18,d=step/sr); z=np.abs(np.fft.rfft((y-y.mean()),2**18))
 ix=np.where((z>np.roll(z,1))&(z>np.roll(z,-1))&(hz>0.25)&(hz<11))[0]
 top=ix[np.argsort(-z[ix])[:18]]
 print(i,[(round(float(hz[j]*60),2),round(float(z[j]))) for j in top])
for st in np.arange(0,205,10):
 print('%5.1f'%st, end='  ')
 for bpm in [96,192,384]:
  for y in f[:2]:
   ix=(t>=st)&(t<st+10)
   c=np.exp(2j*np.pi*bpm*t[ix]/60) @ y[ix]
   print('%6.3f/%2d'%(np.angle(c)/(2*np.pi)*60/bpm,100*abs(c)/y[ix].sum()),end=' ')
 print('amp=%f'%np.mean(f[-1][ix]))
