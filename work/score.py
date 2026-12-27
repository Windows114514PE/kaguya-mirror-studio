import numpy as np,wave
w=wave.open('work/track.wav'); sr=w.getframerate()
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype('float32')/32768
a0=.104; beat=120/193
t0=np.arange(1320)*beat/4+a0
s=np.array([np.abs(np.fft.rfft(x[int((t-.02)*sr):int((t+.125)*sr)]*np.hanning(len(x[int((t-.02)*sr):int((t+.125)*sr)])),4096)) for t in t0])
def level(a,b):return np.sqrt(np.mean(s[:,a:b]**2,axis=1))
f=np.array([level(7,14),level(14,22),level(27,54),level(800,1600)]).T
def bar(f):return ''.join(' .~+=ox*#@'[i] for i in np.clip(np.floor(f*6/np.percentile(f,85)),0,9).astype(int))
for k in range(0,1320,32):
 print('%3d %7.3f'%(k//4,t0[k]),'  '.join(bar(y[k:k+32]) for y in f.T[:2]),bar(f[k:k+32,-1]))
for i in range(16):
 print('%2d'%i, np.round(np.mean(f[i::16],axis=0),2))
np.savez('work/env.npz',s=s,t=t0)
