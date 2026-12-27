from playtest import *
with sync_playwright() as pl:
 b,p,err=openstudio(pl,1366,812)
 log=[]
 ev=p.evaluate
 p.set_default_timeout(5500)
 ev("""()=>{window.callsPlayed=[];window.oldSay=say; say=(k,at)=>{window.callsPlayed.push([k,at,performance.now()/1000,v.currentTime]);window.oldSay(k,at)}}""")
 def state(label):
  a=ev("()=>[v.currentTime,activeG.code,activeR.num,activeHalf,sel,loop,ended,round,v.paused,running,preparing!==null,$('action').innerText,$('where').innerText]")
  print(label,a,flush=True);log.append((label,a));return a
 def click(sel):p.locator(sel).click()
 def wait(t):p.wait_for_timeout(t)
 click('[data-speed="1"]')
 click('#play');wait(320);assert state('pre')[10]
 wait(3420);s=state('after');assert s[0]>25.5 and s[9]
 click('#play');calls=ev('()=>callsPlayed');print(calls);assert [c[0] for c in calls[:5]]==[5,6,7,8,'勾左']
 click('#tools');click('#withIntro')
 click('#one');click('#play');wait(3400);s=state('loop');assert s[7]==2 and s[9]
 click('#play');click('#one');click('[data-route="chorus"]');click('#withIntro');p.locator('#voice').select_option('count')
 ev('()=>{callsPlayed=[]}');click('#play');wait(3620);click('#play');s=state('chorus')
 print('chorus voice',ev('()=>callsPlayed'),flush=True)
 click('#withIntro');click('#markA')
 click('#next');click('#next');click('#markB')
 s=state('marks');assert s[4]=='ab'
 click('#play');wait(1740);s=state('AB loop');assert s[7]>=2
 click('#play');click('#unmark');click('#frameMore');wait(80);t=ev('()=>v.currentTime');click('#frameLess');wait(80);assert abs(ev('()=>v.currentTime')-t+1/60)<.001
 click('#tools')
 click('#nextG');wait(60);s=state('next');assert s[1]=='C2'
 click('#mastered');assert ev("()=>learned.has('C2')")
 click('#mastered')
 click('#focus');wait(200);snap(p,'focus');click('#exit')
 click('[data-route="short"]');ev('()=>toTime(stop-.37)');wait(80);click('#play');wait(750)
 s=state('short stop');assert s[6] and s[1]=='D1' and s[2:4]==[1,1]
 click('[data-route="end"]');s=state('last');assert s[1]=='L1'
 ev('()=>toTime(stop-.34)');wait(180);click('#play');wait(710);s=state('final');assert s[6] and s[1]=='L5'
 click('[data-route="all"]');ev('()=>toTime(24.77)');wait(125);click('#play');wait(750);s=state('cross');assert s[1]=='A0'
 click('#play')
 test=ev("""async()=>{
 let fails=[];let checks=0;
 for(let g of G){
   goGroup(g,false);
   let imgs=[...document.querySelectorAll('#rows img')];await Promise.all(imgs.map(x=>x.decode()));
   if(imgs.length!==g.rows.length*2||imgs.some(x=>!x.naturalWidth))fails.push(g.code+' imgs');
   for(let r of g.rows){
    for(let t of [r.t,r.mid]){
     refresh(t);checks++;
     if(activeG.code!==g.code||activeR.n!==r.n||activeHalf!==(t===r.mid?1:0))fails.push([g.code,r.num,t])
     for(let id of ['coach','action','beatTitle','directions']){
      let e=$(id);if(e.clientHeight+4<e.scrollHeight||e.clientWidth+4<e.scrollWidth)fails.push([g.code,r.num,id,e.clientWidth,e.scrollWidth,e.clientHeight,e.scrollHeight])
     }
    }
   }
 }
 return [checks,fails.slice(0,12),fails.length]
}""")
 print('all groups/DOM',test,'errors',err,flush=True)
 (W/'browser-audit.json').write_text(json.dumps(dict(results=log,all=test,errors=err),ensure_ascii=False),encoding='utf8')
 b.close()
 assert not test[-1] and not err
