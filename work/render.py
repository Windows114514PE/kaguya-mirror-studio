from data import *
from sound import V,wav,source
from PIL import Image,ImageFont,ImageDraw
import subprocess as sub, functools,numpy as np,sys,os,math,re
FP=60
ink='#101828'; back='#101829';navy='#162238'; navy2='#22344C'; line='#334159'; gray='#BBC7D7'; white='#FFFFFF';foam='#7AF0D7';pink='#FF96AE';gold='#FFDB84';pale='#DFE8F4'
folder=Path(r'C:/Windows/Fonts')
@functools.lru_cache(None)
def font(size,kind='b'):
 name={'r':'Noto Sans SC (TrueType).otf','b':'Noto Sans SC Bold (TrueType).otf','m':'Noto Sans SC Medium (TrueType).otf','n':'arialbd.ttf','num':'bahnschrift.ttf'}[kind]
 return ImageFont.truetype(str(folder/name),size)
def tt(d,xy,t,s,fill=white,kind='b',align='lm',maxw=1000):
 f=font(s,kind)
 while d.textlength(t,font=f)>maxw and s>16:
  s-=1;f=font(s,kind)
 box=d.textbbox((0,0),t,font=f)
 x,y=xy
 if align[0]=='m': x-=(box[2]-box[0])/2
 if align[0]=='r': x-=box[2]-box[0]
 d.text((round(x-box[0]),round(y-(box[3]-box[1])/2-box[1])),t,font=f,fill=fill)
def box(d,xy,fill,r=15):d.rounded_rectangle(xy,r,fill=fill)
def label(d,x,y,t,c,w=120,h=52,bg=ink,s=27):
 box(d,(x,y-h//2,x+w,y+h//2),c,h//3)
 tt(d,(x+w/2,y),t,s,bg,'b','mm',w-12)
def splitcn(t,lim=16):
 if len(t)<=lim:return [t]
 poss=[i+1 for i,a in enumerate(t) if a in '，、。 ' and i+1<=lim and (len(t)-i-1)<=lim]
 cut=min(poss,key=lambda k:abs(k-len(t)*.55)) if poss else min(lim,math.ceil(len(t)*.55))
 return [t[:cut].rstrip('，。'),t[cut:]]
def lines(d,x,y,t,lim,s,width,fg=white,leading=51):
 a=splitcn(t,lim)
 for j,u in enumerate(a):tt(d,(x,y+leading*(j-(len(a)-1)/2)),u,s,fg,'m','lm',width)
def concat(name,events,finish,dir):
 path=W/(name+'.ffconcat');q=['ffconcat version 1.0']
 for j,(start,img) in enumerate(events):
  end=events[j+1][0] if j+1<len(events) else finish
  ns=round(start*FP);ne=round(end*FP)
  assert ne>ns,(j,ns,ne,img)
  q+=["file '"+dir+'/'+img+"'","option framerate 60",f'duration {(ne-ns)/FP:.10f}']
 q+=["file '"+dir+'/'+events[-1][1]+"'","option framerate 60"]
 path.write_text('\n'.join(q)+'\n',encoding='ascii');return str(path)
def ff(args,progress=None):
 c=['ffmpeg','-y','-nostdin','-v','error']
 if progress:c+=['-progress',str(W/(progress+'-progress.txt'))]
 c+=list(map(str,args));sub.run(c,check=True)
def speak(name,events,total,level=1):
 sr=22050; x=np.zeros(round(total*sr),dtype='float32')
 for t,i in events:
  p=int(t*sr); r=V[i]*level;end=min(len(x),p+len(r))
  assert p>=0,(p,t,i)
  x[p:end]+=r[:end-p]
 wav(W/(name+'-count.wav'),x,sr);return str(W/(name+'-count.wav'))
def enc(br='6500k',qp=21,fast=False):
 return ['-c:v','h264_nvenc','-preset','p5' if fast else 'p6','-tune','hq','-pix_fmt','yuv420p','-rc','vbr','-cq',str(qp),'-b:v',br,'-maxrate','12M','-bufsize','16M','-spatial-aq','1','-aq-strength','7','-bf','3','-g','60','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-ar','48000','-b:a','224k','-movflags','+faststart']
def short():
 name='dress';directory='pre';(W/directory).mkdir(exist_ok=True)
 pre=158/60;end=pre+62.30
 clicks=[(pre+zero-step*(4-i),i+5) for i in range(4)]
 count=speak(name,clicks,end)
 ev=[]
 for i in range(5):
  img=Image.new('RGBA',(1920,1080),(0,0,0,0))
  if i<4:
   d=ImageDraw.Draw(img)
   box(d,(1340,256,1840,814),(16,24,41,243),38)
   tt(d,(1590,324),'元旦短版   /   预备',35,foam,'b','mm')
   tt(d,(1590,506),str(5+i),242,white,'n','mm')
   for j in range(4):box(d,(1420+j*87,651,1498+j*87,661),foam if j<=i else line,5)
   tt(d,(1590,712),'右腿站稳，左跟向前',38,white,'b','mm')
   tt(d,(1590,768),'右拳在额旁  ·  音乐响就动',29,gray,'m','mm')
  fn=str(i)+'.png';img.save(W/directory/fn)
  ev.append((0 if i==0 else (clicks[i][0] if i<4 else pre),fn))
 mask=concat(name,ev,end,directory)
 f=f'[0:v]trim=start=0:end=60.8166,crop=1920:1080:0:0,setpts=PTS-STARTPTS,tpad=start_mode=clone:start=158:stop_mode=clone:stop=100[v];[1:v]format=rgba[pan];[v][pan]overlay=0:0:format=yuv420:repeatlast=1,format=yuv420p[out];[2:a]adelay={round(pre*48000)}S:all=1[bg];[3:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];[bg][vo]amix=inputs=2:normalize=0:duration=longest[a]'
 ff(['-t','61','-i',source,'-f','concat','-safe','0','-i',mask,'-i',W/'stage.wav','-i',count,'-filter_complex',f,'-map','[out]','-map','[a]','-t',f'{end:.8f}',*enc('7800k',20),'-metadata','title=辉夜 · 元旦短版彩排｜预备四拍后原速',O/'05-短版彩排-四拍预备后原速.mp4'],name)
if __name__=='__main__' and sys.argv[1]=='short':short()

