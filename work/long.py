from render import *
import wave
sr=48000; pre=158/60
off=round(232*step*sr)
length=round((off/sr+62.3)*60)/60
end=pre+length
def music():
 x=np.frombuffer(sub.check_output(['ffmpeg','-v','error','-i',source,'-vn','-ar','48000','-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2).copy()
 with wave.open(str(W/'stage.wav')) as f:y=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float).reshape(-1,2)/32765
 print('gain',np.max(abs(x)),np.max(abs(y)),np.linalg.norm(y[40*sr:49*sr])/np.linalg.norm(x[40*sr:49*sr]),'offset',off,off/sr)
 z=np.zeros((round(length*sr),2))
 x[:480]*=np.linspace(0,1,480)[:,None]
 a=round(60.205*sr);b=round(60.345*sr);p=off+a;q=off+b
 z[:p]=x[:p]
 fade=.5-.5*np.cos(np.linspace(0,np.pi,b-a))
 gain=np.sqrt((1-fade)**2+fade**2+2*.60*fade*(1-fade))
 z[p:q]=(x[p:q]*(1-fade[:,None])+y[a:b]*fade[:,None])/gain[:,None]
 m=min(len(z)-q,len(y)-b)
 z[q:q+m]=y[b:b+m]
 print('duration',length,end,'peak',np.max(abs(z)),'seam steps',np.max(abs(z[p]-z[p-1])),np.max(abs(z[q]-z[q-1])))
 wav(W/'long.wav',z,48000)
 fn=O/'04B-元旦上台长版-原速无数拍.mp3'
 ff(['-i',W/'long.wav','-c:a','libmp3lame','-b:a','320k','-ar',48000,'-metadata','title=辉夜 · 元旦上台长版｜原速无数拍','-metadata','album=我喜欢我自己 · 元旦排练',fn])
 ff(['-ss','199.2','-i',fn,'-ar',22050,'-ac','1',W/'longtail.wav'])
def subtime(v):
 z=round(v*1000)
 return f'{z//3600000:02d}:{z//60000%60:02d}:{z//1000%60:02d},{z%1000:03d}'
def voices():
 import coach
 calls=json.loads((W/'calls.json').read_text(encoding='utf8'))['cue']
 co=[(pre+zero-beat*step,j) for beat,j in [(4,5),(3,6),(2,7),(1,8)]]
 speech=list(co)
 subs=[(0,'预备　右腿站稳，左脚跟向前，右拳在额旁')]
 for g in main:
  for r,key in zip(g['rows'],calls[g['code']]):
   t=pre+r['t']-25
   subs.append((t,f"{g['code']}   {r['num']}    {r['a']}  →  {r['b']}"))
   co.append((t,r['num']))
   if key not in coach.C:coach.C[key]=coach.clean(key)
   speech.append((t-.133,key))
 subs.append((pre+205.25,'头顶框住，保持笑容，停两拍'))
 srt=[]
 for i,(t,label) in enumerate(subs):
  u=subs[i+1][0] if i+1<len(subs) else end
  srt.append(f'{i+1}\n{subtime(t)} --> {subtime(u)}\n{label}\n')
 (W/'long.srt').write_text('\n'.join(srt),encoding='utf8')
 speak('long',co,end,.95)
 x=np.zeros(round(22050*end))
 yy=x.copy()
 for t,j in speech:
  v=V[j]*.93 if type(j)==int else coach.C[j]
  a=round(t*22050)
  x[a:a+len(v)]+=v
  if type(j)==int:yy[a:a+len(v)]+=v
 wav(W/'long-coach.wav',x,22050);wav(W/'long-start.wav',yy,22050)
def video():
 prep=158; dur=round(end*60)
 clean=Path(source).with_name('official-visual-1080p60.mp4')
 f=f'[0:v]trim=end_frame=12315,hflip,setpts=PTS-STARTPTS,tpad=start_mode=clone:start=158:stop_mode=clone:stop=96[v];[1:v]format=rgba[pan];[v][pan]overlay=0:0:format=yuv420:repeatlast=1,trim=end_frame={dur},format=yuv420p[out];[2:a]adelay=126400S:all=1,asplit=3[d0][d1][d2];'
 for j,l in enumerate([.99,.62,.62]):
  f+=f'[d{j}]volume={l}[bg{j}];[{3+j}:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo{j}];[bg{j}][vo{j}]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=.93:level=0:latency=1[a{j}];'
 args=['-ss','25','-t','205.25','-i',clean,'-f','concat','-safe','0','-i',W/'dress.ffconcat','-i',W/'long.wav','-i',W/'long-start.wav','-i',W/'long-coach.wav','-i',W/'long-count.wav','-i',W/'long.srt','-filter_complex',f[:-1],'-map','[out]']
 for j,t in enumerate(['四拍预备后原声','动作口令','中文数拍']):
  args+=['-map',f'[a{j}]',f'-metadata:s:a:{j}',f'handler_name={t}',f'-disposition:a:{j}','default' if not j else '0']
 args+=['-map','6:s','-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=中文动作提示','-disposition:s:0','0']
 ff([*args,'-t',f'{end:.8f}',*enc('6700k',21),'-metadata','title=辉夜 · 元旦长版彩排｜预备四拍、原速镜面',O/'05B-长版彩排-四拍预备后原速.mp4'],'fullrehearse')
if __name__=='__main__':
 if 'setup' in sys.argv: music();voices()
 if 'video' in sys.argv: video()
