from data import *
from sound import wav
import re,subprocess as sub,wave,numpy as np,sys
def prepare(s):
 s=s.replace('08','有声片段').replace('高V','高位V字').replace('跳V','跳成V字').replace('呈X','呈交叉形').replace('成X','成交叉形').replace('保持X','保持交叉').replace('靠腰','靠腰').replace('从低到高一次完成','从低到高，一次完成')
 s=s.replace('接重','接住重心').replace('换重','换重心').replace('承重','支撑身体').replace('双掌高V','双掌到高位V字').replace('头顶心','头顶心形').replace('头顶心形形','头顶心形').replace('脚跟向前','脚跟向前')
 s=s.replace('左腿支撑身体心','左腿支撑身体').replace('换重心心','换重心').replace('转背','转到背面').replace('向右走步','向右走步').replace('前臂','前臂').replace('小V','小V字')
 s=s.replace('接住重心量','接住重量').replace('接 A0','接第一句').replace('保持 K4 最后','保持上一句最后')
 return re.sub('V(?!字)','V字',s).rstrip('。')
speeches={};reg=[];labels={};chapters={}
def key(s):
 s=prepare(s)+'。'
 if s not in speeches:speeches[s]=f'{len(speeches):04d}';reg.append(s)
 return speeches[s]
for p in ['脚步','手位','神态']:labels[p]=key(p)
for g in groups:
 chapters[g['code']]=[]
 for r in g['rows']:
  intro=key('第'+'一二三四五六七八'[r['num']-1]+'拍')
  cues=[key(r[f]) for f in ['feet','arms','face']]
  chapters[g['code']].append([intro,*cues])
def generate():
 (W/'narrate.txt').write_text('\n'.join(reg),encoding='utf-8-sig')
 print(len(reg),[s for s in reg if ('重心心' in s or '心形形' in s or '背面面' in s or 'V字字' in s)])
def read(id):
 fn=W/'notes'/f'{id}.wav'
 with wave.open(str(fn),'r') as a:
  assert a.getframerate()==22050 and a.getnchannels()==1
  x=np.frombuffer(a.readframes(a.getnframes()),'<i2').astype('float32')/32768
  t=np.where(np.abs(x)>.002)[0]; x=x[max(0,t[0]-420):t[-1]+1300]
  x-=np.mean(x);x[:180]*=np.linspace(0,1,180);x[-680:]*=np.linspace(1,0,680)
  x=.85*np.tanh(x*.15/np.sqrt(np.mean(x*x)))
  x=x*.122/np.sqrt(np.mean(x*x))
  return x
def merge():
 meta={'intro':labels,'groups':chapters,'slots':{}};fs=22050
 tmp=W/'explain.wav';p=0
 with wave.open(str(tmp),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(fs)
  def silence(t):
   nonlocal p
   arr=np.zeros(round(t*fs),dtype='<i2');f.writeframes(arr.tobytes());p+=len(arr)
  silence(.35)
  for i,t in enumerate(reg):
   id=f'{i:04d}';x=read(id);a=p
   f.writeframes((x.clip(-.96,.96)*32767).astype('<i2').tobytes());p+=len(x)
   meta['slots'][id]=[round(a/fs-.045,4),round(p/fs+.045,4)]
   silence(.36)
 total=p/fs
 print('voice',total,'clips',len(reg),'count',len(meta['slots']),'est teaching time',sum(sum((meta['slots'][x][1]-meta['slots'][x][0]+.16) for x in a)for y in chapters.values() for a in y)/60)
 (W/'narration.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 sub.run(['ffmpeg','-loglevel','error','-y','-i',str(tmp),'-ar','22050','-ac','1','-c:a','aac','-b:a','64k','-movflags','+faststart','-metadata','title=辉夜 · 分拍语音素材',str(O/'练习室素材'/'coach.m4a')],check=True)
 y=[]
 for a in [chapters['C1'][1],chapters['A4'][4]]:
  for i in a:y.extend([read(i),np.zeros(int(fs*.25))])
 wav(W/'nartest.wav',np.concatenate(y)[:fs*17],fs)
if __name__=='__main__':
 generate()
 if 'merge' in sys.argv:merge()
