from render import *
from data import *
from itertools import chain
panelw=760
ACT=[(g,r) for g in main for r in g['rows']]
def toptext(d,s,mode,clr):
 pill={0:'全段慢练',1:'第一遍   /   脚步',2:'第二遍   /   手位',3:'第三遍   /   合乐'}[mode]
 box(d,(0,0,760,10),clr,0)
 tt(d,(50,65),pill,32,clr,'b')
 tt(d,(710,65),'镜面    '+('{:g}'.format(s))+'×',31,gray,'b','rm')
 d.line((50,113,710,113),line,2)
def caption(d,y,lab,t,col,main=False,side=0):
 if main:
  tt(d,(52,y-40),lab,30,col)
  lines(d,52,y+60,t,14,45,657,white,60)
 else:
  tt(d,(52,y),lab,31,col)
  lines(d,148,y,t,15,36,560,pale,47)
def frame(n,h=0,s=.65,mode=0,preview=False):
 g,r=ACT[n];L=len(g['rows']);j=r['num']-1
 clr=[foam,foam,pink,gold][mode];cl2=[pink,gold,foam,foam][mode]
 im=Image.new('RGB',(panelw,1080),back);d=ImageDraw.Draw(im);toptext(d,s,mode,clr)
 label(d,50,177,g['code'],clr,97,59,ink,32)
 tt(d,(171,177),g['title'],44,white,'b','lm',539)
 tt(d,(50,249),g['part'],30,gray,'m')
 tt(d,(710,249),'08   '+g['clock']+' – '+g['finish'],27,gray,'m','rm')
 width=(660-9*(L-1))/L
 for z in range(L):
  x=50+(width+9)*z;C=clr if z==j else ('#324B5C' if z<j else navy2)
  box(d,(x,300,x+width,367),C,12)
  tt(d,(x+width/2,333),str(z+1),38,back if z==j else (pale if z<j else gray),'n','mm')
 if mode!=3:
  tt(d,(53,482),str(j+1)+(' &' if h else ''),92 if h else 111,clr,'n',maxw=177)
  tt(d,(710,481),r['b' if h else 'a'],82,white,'b','rm',465)
  upcoming=ACT[min(329,n+1)][1]
  nb=r['b'] if not h else upcoming['a']
  nt='&' if not h else str(upcoming['num'])
  if n==329 and h:nb='定住';nt='•'
  if mode and n==97:nb='定住';nt='•'
  box(d,(49,571,711,650),navy,17)
  tt(d,(76,610),'接着',31,gray)
  tt(d,(682,610),nt+'     '+nb,40,cl2,'b','rm')
  if mode==0:
   caption(d,742,'脚步',r['feet'],clr)
   d.line((50,819,710,819),line,2)
   caption(d,899,'手位',r['arms'],cl2)
   d.line((50,974,710,974),line,2)
   tt(d,(52,1026),'跟画面同侧动',26,gray,'m')
   tt(d,(708,1026),'左边跟左   /   右边跟右',26,pale,'m','rm')
  elif mode in [1,2]:
   caption(d,761,'看脚下和重心' if mode==1 else '看手指和手肘',r['feet'] if mode==1 else r['arms'],clr,True)
   d.line((50,944,710,944),line,2)
   tt(d,(52,1000),'&  是后半拍',30,gray,'m')
   tt(d,(708,1000),'先小步，再加高度' if mode==1 else '肩放松，手腕跟到位',30,pale,'m','rm')
 else:
  tt(d,(380,537),str(j+1)+('  &' if h else ''),210,clr,'n','mm')
  tt(d,(380,770),g['phrase'].split('｜')[0],52,white,'b','mm',650)
  tt(d,(380,857),g['phrase'].split('｜')[-1] if '｜' in g['phrase'] else '',52,white,'b','mm',650)
  d.line((50,944,710,944),line,2)
  tt(d,(380,1005),'这一遍跟音乐，自己数拍',31,gray,'m','mm')
 if preview:
  todo=Image.new('RGB',(1920,1080));todo.paste(Image.open(W/'center.jpg'));todo.paste(im,(1160,0))
  todo.resize((1440,810),Image.Resampling.LANCZOS).save(W/f'panel{n}.jpg',quality=93)
 return im
def prep(number,s=.65,mode=0,ending=False):
 im=Image.new('RGB',(panelw,1080),back);d=ImageDraw.Draw(im)
 clr=[foam,foam,pink,gold][mode];toptext(d,s,mode,clr)
 if ending:
  label(d,50,192,'定格',clr,130,64,ink,34)
  tt(d,(50,349),'框头，停两拍',78)
  info=['右前臂斜过头顶，左手靠额','两肘打开，指尖都朝上','双脚收近，笑着看前面']
  for j,z in enumerate(info):tt(d,(52,494+83*j),z,43,pale,'m')
  d.line((50,834,710,834),line,2)
  t=['08 到这里结束','下一遍，加上手臂','下一遍，跟原速音乐','完成三遍副歌'][mode]
  tt(d,(50,916),t,40,clr)
  tt(d,(50,1000),['原编结尾见练习室 L1 至 L5','这次先记住左右脚的顺序','抬眼看前，减少看提示的次数','上台短版也在这个动作收尾'][mode],32,gray,'m')
  return im
 tt(d,(50,205),['开场预备','脚步先走顺','把手臂加上','原速连起来'][mode],64)
 tt(d,(54,439),str(number),248,clr,'n')
 tt(d,(709,405),'准  备',51,white,'b','rm')
 tt(d,(709,485),'五  六  七  八',34,gray,'m','rm')
 for i in range(4):box(d,(50+i*169,601,201+i*169,614),clr if i<=number-5 else line,6)
 if mode:
  for j,z in enumerate(['并脚站，双手低放','数到八，右手先起','白光过后先勾右脚']):tt(d,(54,706+83*j),z,45,white,'b')
 else:
  for j,z in enumerate(['右腿站，左脚跟向前','右拳在额旁，左肘弯','听到音乐就动']):tt(d,(54,706+83*j),z,45,white,'b')
 d.line((50,944,710,944),line,2)
 tt(d,(52,1004),'跟画面同侧动    /    & 是后半拍',32,gray,'m')
 return im
def lesson(mode=0,refresh=True):
 speed=[.65,.5,.75,1.][mode]
 tag=['lesson','feet','arms','music'][mode]
 a,b=(0,330) if not mode else (57,98)
 fr0=0 if not mode else sec(56)-25
 stop=205.25 if not mode else 60.8166666667
 start=sec(a)-25
 pre=round((.32+(step*4-(start-fr0))/speed)*FP)/FP
 stopAt=pre+(stop-fr0)/speed
 total=math.ceil((stopAt+max(1.8,step*2.35/speed))*FP)/FP
 d=W/tag;d.mkdir(exist_ok=True)
 ev=[];co=[]
 def add(t,name,fun):
  fn=str(name)+'.png';ev.append((t,fn))
  if refresh or not (d/fn).exists():fun().save(d/fn,compress_level=2)
 for i in range(4):
  t=pre+(start-fr0-step*(4-i))/speed
  add(t if i else 0,'p'+str(i),lambda:prep(5+i,speed,mode));co.append((t,5+i))
 for k in range(a,b):
  t=pre+(sec(k)-25-fr0)/speed
  if mode!=3:co.append((t,ACT[k][1]['num']))
  add(t,'b'+str(k*2),lambda:frame(k,0,speed,mode))
  ht=t+step/2/speed
  if ht<stopAt-.055:add(ht,'b'+str(k*2+1),lambda:frame(k,1,speed,mode))
 add(stopAt,'end',lambda:prep(0,speed,mode,True))
 mask=concat(tag,ev,total,tag)
 count=speak(tag,co,total,.96)
 nf=round(pre*FP); tot=round(total*FP)
 srca=source if not mode else W/'stage.wav'
 # Render the native cut at the chosen speed, keeping the same pitch. The first and last frames hold while the counts run.
 bg=W/(tag+'-bg.wav')
 if (refresh and mode) or not bg.exists():
  ff(['-ss',f'{fr0:.9f}','-i',srca,'-vn','-af',f'atrim=duration={(205.25 if not mode else 62.30)-fr0:.9f},asetpts=N/SR/TB,'+(f'rubberband=tempo={speed}:transients=crisp:detector=compound:channels=together:pitchq=quality,' if speed!=1 else '')+f'adelay={nf*800}S:all=1,apad=whole_dur={total:.9f},atrim=duration={total:.9f}','-ar','48000','-ac','2','-c:a','pcm_s16le',bg])
 level=.64 if mode<3 else .91
 # Follow the wide steps lightly. In particular the G3 fingertip is left of x=300.
 drift=[(5.8,2.0,64),(8.95,.83,-77),(20.5,1.9,-110),(74.2,.9,-109),(77.85,1,71),(89,2.3,-109),(125.3,1,45),(137.43,.55,50),(138.96,.79,-277),(140.94,.95,152),(143.1,.47,-65),(155.15,.7,-60)]
 pan='380'+''.join(f'{amount:+d}*exp(-((t-{t})/{w})^2)' for t,w,amount in drift) if not mode else '380'
 clean=Path(source).with_name('official-visual-1080p60.mp4')
 f=(f'[0:v]trim=duration={stop-fr0:.9f},hflip,crop=1160:1080:{pan}:0,settb=AVTB,setpts=(PTS-STARTPTS)/{speed},fps=60,tpad=start_mode=clone:start={nf}:stop_mode=clone:stop=600,pad=1920:1080:0:0:black[vid];'
    f'[1:v]format=yuv420p[pan];[vid][pan]overlay=1160:0:format=yuv420:repeatlast=1,trim=end_frame={tot},format=yuv420p[out];'
    f'[2:a]volume={level}[bg];[3:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];[bg][vo]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=.93:level=0:latency=1[a]')
 out=W/'lesson-final.mp4' if not mode else W/(tag+'.mp4')
 opts=['-map','2:a','-metadata:s:a:0','title=音乐与中文数拍','-metadata:s:a:1','title=仅原片音乐','-disposition:a:0','default','-disposition:a:1','0'] if not mode else []
 config=dict(tag=tag,pre=pre,fr0=fr0,stop=stop,stopAt=stopAt,total=total,speed=speed,co=co,ev=ev)
 (W/(tag+'-config.json')).write_text(json.dumps(config))
 print(tag,pre,fr0,stopAt,total,flush=True)
 ff(['-ss',f'{fr0+25:.9f}','-t',stop-fr0+.2,'-i',clean,'-f','concat','-safe','0','-i',mask,'-i',bg,'-i',count,'-filter_complex',f,'-map','[out]','-map','[a]',*opts,'-t',f'{total:.8f}',*enc('5600k',22),'-metadata','title=辉夜 · 镜面数拍练习',out],tag)
if __name__=='__main__':
 if sys.argv[1]=='preview':
  for n,h in [(58,1),(207,0),(65,0),(164,1)]:frame(n,h,preview=True)
  prep(5).save(W/'pre.png')
 if sys.argv[1]=='main':lesson(0,len(sys.argv)<3)
 if sys.argv[1]=='chorus':
  for m in [1,2,3]:lesson(m,len(sys.argv)<3)
  (W/'triple.ffconcat').write_text("ffconcat version 1.0\nfile 'feet.mp4'\nfile 'arms.mp4'\nfile 'music.mp4'\n")
  ff(['-f','concat','-safe','0','-i',W/'triple.ffconcat','-c:v','copy','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart','-metadata','title=辉夜 · 副歌三遍｜脚步、手位、原速',W/'triple-final.mp4'])
