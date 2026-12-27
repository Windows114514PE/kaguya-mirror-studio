from pathlib import Path
import json,copy,math
W=Path('work');O=Path('outputs')
step=120/193; zero=.104; off=25.
def sec(n):return off+zero+n*step
def stamp(v):
 i=round(max(0,v)*100)
 return f'{i//6000:02d}:{i//100%60:02d}.{i%100:02d}'
def load():
 groups=[]; by={}
 for letter in 'PABCDEFGHI KL'.replace(' ',''):
  for l in (W/(letter+'.txt')).read_text(encoding='utf-8-sig').strip().splitlines():
   if not l.strip():continue
   f=l.strip().split('|')
   if l[0]=='#':
    n,code,part,title,phrase,tip,easy=f
    g=dict(n=int(n[1:]),code=code,part=part,title=title,phrase=phrase,tip=tip,easy=easy,rows=[])
    groups.append(g);by[code]=g
   elif l[0]=='=':
    prev,n,code,part,title,tip=f
    g=copy.deepcopy(by[prev[1:]])
    g.update(n=int(n),code=code,part=part,title=title,tip=tip,ref=prev[1:])
    groups.append(g);by[code]=g
   else:
    assert len(f) in [4,5],l
    a,b=f[0].split('/')
    pos=list(map(int,f[4].split(','))) if len(f)>4 else [0,4]
    g['rows'].append(dict(a=a,b=b,feet=f[1],arms=f[2],face=f[3],pos=pos))
 # Adjust pauses and repeated choreography where the entrances differ.
 by['K1']['rows'][0].update(a='双肘绕高',b='双掌朝上',arms='两手从肩旁绕过额头，伸成双臂高V',feet='从开立收脚到较窄的位置，抬高重心',face='白光遮住部分动作，光退时看正前',pos=[2,6])
 by['F1']['rows'][0].update(a='白光举臂',b='双手高V',arms='右手先抬，左臂沿侧面绕上追成高V',face='从侧面回到正前方，眼睛跟着抬高',pos=[2,6])
 by['F4']['rows'][7].update(face='右掌翻上再回到嘴边，准备下一拍向右转')
 by['K2']['rows'][7].update(face='左手落腰，右手回嘴边，接下一组低扫')
 for i,g in enumerate(groups):
  n=g['n'];end=n+len(g['rows']);expected=groups[i+1]['n'] if i+1<len(groups) else 370
  assert end==expected,(g['code'],n,end,expected)
  main=0<=n<330
  g.update(main=main,start=0 if n==-40 else (25 if n==0 else 230.25 if n==330 else sec(n)),end=25 if end==0 else (230.25 if end==330 else sec(end)))
  for j,r in enumerate(g['rows']):
   k=n+j;at=sec(k)
   i1,i2=r.pop('pos')
   assert 0<=i1<4 and 2<=i2<8,(k,i1,i2)
   r.update(n=k,num=j+1,t=at,mid=at+step/2,end=min(at+step,g['end']),s1=k*8+i1,s2=k*8+i2,f1=round(sec(k+i1/8)*60)/60,f2=round(sec(k+i2/8)*60)/60)
   assert r['f1']<r['f2'] and r['f2']<g['end']+.01
  g['clock']=stamp(g['start']-25*main)
  g['finish']=stamp(g['end']-25*main)
 return groups,by
groups,by=load()
main=[g for g in groups if g['main']];rows=[r for g in groups for r in g['rows']];prime=[r for g in main for r in g['rows']]
if __name__=='__main__':
 print(len(groups),len(main),len(rows),len(prime))
 for g in groups:print(g['code'],g['n'],len(g['rows']),g['clock'],g['finish'],g['title'])
 for key in ['a','b','arms','feet','face']:print(key,sorted([(len(r[key]),r[key]) for r in rows])[-4:])
 for key in ['tip','easy','phrase']:print(key,sorted([(len(g[key]),g[key]) for g in groups])[-3:])
 (W/'data.json').write_text(json.dumps(groups,ensure_ascii=False,indent=1),encoding='utf8')

