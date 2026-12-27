from playtest import *
with sync_playwright() as pl:
 b,p,err=openstudio(pl,1440,915)
 p.set_default_timeout(6000)
 e=p.evaluate;c=lambda s:p.locator(s).click(); wait=p.wait_for_timeout
 e("""()=>{window.cuebuff=[]; window.chunks=[];player.addEventListener('playing',()=>{window.chunks.push(['start',player.currentTime,spot.n,$('saying').innerText])});player.addEventListener('pause',()=>{window.chunks.push(['pause',player.currentTime,spot.n,$('saying').innerText])});window.sayPrev=say;say=(k,t)=>{window.cuebuff.push(k);window.sayPrev(k,t)}}""")
 c('[data-route="chorus"]');c('[data-speed="1"]');p.locator('#voice').select_option('count');c('#play');wait(3750);c('#play')
 print('counts',e('()=>cuebuff'),flush=True);assert e('()=>cuebuff')[:6]==[5,6,7,8,1,2]
 e("()=>toTime(by.C1.rows[1].mid)");wait(300);c('#lecture');wait(1300);snap(p,'readMode')
 print('speaking',e('()=>[player.duration,player.currentTime,inTalk,$("saying").innerText,player.error?.message]'))
 assert e("()=>inTalk&&!player.paused&&player.duration>4450")
 p.locator('#speakRate').select_option('1.2');p.wait_for_function('()=>spot.num===3',timeout=18500)
 print(e('()=>chunks'),flush=True)
 assert e('()=>spot.num')>=3
 c('#speak');wait(150);assert e('()=>player.paused&&!inTalk')
 c('#shotPrev');p.locator('#listenTo').select_option('2');c('#through');c('#speak');wait(1330)
 snap(p,'hearHands');p.set_viewport_size({'width':390,'height':844});wait(200);snap(p,'phoneTalk')
 p.wait_for_function('()=>!inTalk',timeout=7000);print('end',e("()=>[inTalk,player.paused,spot.num,$('saying').innerText,chunks.slice(-4)]"),flush=True)
 assert e('()=>!inTalk&&player.paused')
 c('#goShot');wait(150)
 assert e('()=>activeR.n===spot.n')
 e("()=>{fitTime(by.L5.rows[7].t);toTime(by.L5.rows[7].t)}");c('#lecture');wait(1000);print('last',e("()=>[player.currentTime,spot.n,$('saying').innerText,player.error?.message]"));assert e("()=>inTalk&&spot.n===369")
 p.keyboard.press("Escape");wait(80);assert e('()=>player.paused&&v.paused')
 print('errors',err)
 b.close()
 assert not err
