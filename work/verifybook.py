from book import *
import pymupdf as fitz
from PIL import Image
import numpy as np,re
d=fitz.open(W/'proof.pdf')
toc=[[1,'辉夜 · 元旦排练手册',1]]
for j,title in enumerate(['短版速记 · 一页上台','副歌三个难点','转身与连踢','长版路线','五天排练表','索引 A0 至 F5','索引 G1 至 K4 与前后补段'],2):toc.append([2,title,j])
last=''
for g in order:
 c=g['code'];pg=pageof[c];reg=c[0]
 if reg!=last:
  title=dict(A='起势与主歌一',B='预副歌一',C='副歌一',D='间奏',E='第二段主歌与预副歌',F='副歌二',G='桥段',H='间奏二',I='过门',J='轻唱',K='末次副歌',P='补段 · 开场',L='补段 · 原编结尾')[reg]
  toc.append([1,reg+'  '+title,pg]);last=reg
 toc.append([2,f"{c}　{g['clock']}　{g['title']}",pg])
d.set_toc(toc)
d.set_metadata({**d.metadata,'title':'辉夜 · 我喜欢我自己｜逐拍舞谱与元旦排练手册','subject':'镜面动作、双图对照、脚步重心、手臂路线与长短版演出速记','author':'元旦练舞手册'})
tmp=W/'annotated.pdf'; d.save(tmp,garbage=3,deflate=True);d.close()
d=fitz.open(tmp)
assert len(d)==62
ids=0;checked=[]
for p in d:
 i=p.number+1;text=p.get_text()
 assert ('%02d'%i) in text and '62' in text,i
 assert chr(0xfffd) not in text
 for link in p.get_links():
  if 'uri' in link:assert link['uri']=='https://www.youtube.com/watch?v=aLafw8LK3ok'
  else:assert 0<=link['page']<62,(i,link)
  ids+=1
 if i>8:
  g=order[i-9];norm=lambda tt:re.sub(r'\s','',tt)
  assert g['code'] in text and norm(g['title']) in norm(text),(i,g['title'])
  for r in g['rows']:
   for key in ['a','b','feet','arms','face']:
    if norm(r[key]) not in norm(text):print('check',i,r['num'],r[key]);raise ValueError((i,r['num'],key))
   checked.append(r['n'])
  assert len(p.get_images())>=len(g['rows'])*2,(i,len(p.get_images()))
 if i in [7,8]:
  nums=[l['page']+1 for l in p.get_links()[:27]]
  assert nums==list(range(9,36) if i==7 else range(36,63)),nums
# Rasterize every page in addition to the higher resolution Poppler samples.
proof=Image.new('RGB',(8*154,8*220),'#b9c4d0')
for j,p in enumerate(d):
 pix=p.get_pixmap(matrix=fitz.Matrix(.65,.65),alpha=False)
 im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
 a=np.array(im);assert np.mean(a<145)>.015,j
 assert np.mean(a[:6])>249 and np.mean(a[-4:])>249,j
 proof.paste(im.resize((150,212),Image.Resampling.LANCZOS),(j%8*154,j//8*220))
proof.save(W/'allproof.jpg',quality=86)
assert len(checked)==410 and len(set(checked))==410
print('62 pages, unique beats',len(checked),'links',ids,'bookmarks',len(d.get_toc()))
d.close()
os.replace(tmp,O/'03-辉夜逐拍舞谱.pdf')
