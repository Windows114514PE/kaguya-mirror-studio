from render import *
def merge(bonus=False):
 a=next(O.glob('02-*.mp4'));p=W/'fix02.mp4'
 args=['-i',W/'lesson-final.mp4' if (W/'lesson-final.mp4').exists() else a,'-i',W/'lesson-bg.wav','-i',W/'lesson-count.wav']
 filt='[1:a]volume=.64[bg];[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];[bg][vo]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=.93:level=0:latency=1[a]'
 opt=['-map','0:v','-map','[a]']
 if bonus:
  args+=['-i',W/'calls.wav']
  filt+=';[1:a]volume=.62[bg2];[3:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo2];[bg2][vo2]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=.93:level=0:latency=1[b]'
  opt+=['-map','[b]']
 opt+=['-map','1:a']
 for j,z in enumerate(['音乐与中文数拍']+(['音乐与动作口令'] if bonus else [])+['仅原片声音']):
  opt+=['-metadata:s:a:'+str(j),'title='+z,'-metadata:s:a:'+str(j),'handler_name='+z,'-disposition:a:'+str(j),'default' if not j else '0']
 ff([*args,'-filter_complex',filt,*opt,'-c:v','copy','-c:a','aac','-ar','48000','-b:a','224k','-movflags','+faststart',p])
 os.replace(p,a)
if __name__=='__main__':merge(len(sys.argv)>1)
