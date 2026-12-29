let vW=0,vH=0;
function sizeMovie(){vW=movie.clientWidth;vH=movie.clientHeight;draw(now())}
function pointAt(t){
 const p=clamp((t-origin)*8/beat+322,0,pts.length-1),idx=Math.floor(p),u=p-idx;
 const a=pts[idx]||[480],b=pts[idx+1]||a;
 const arr=[a[0]*(1-u)+b[0]*u];
 for(let j=1;j<=4;j++){
  if(!a[j]||!b[j]){arr.push(u<.18?a[j]:u>.82?b[j]:null);continue}
  const [x,y]=a[j],[m,n]=b[j];
  arr.push(Math.hypot(x-m,y-n)<110?[x*(1-u)+m*u,y*(1-u)+n*u]:null);
 }
 return arr;
}
function draw(t){
 if(vW<10||vH<10)return;
 const mode=$('zoom').value,guide=$('joint').value,values=pointAt(t);
 const cx=values[0]||480;
 let scale=vH/540;
 if(mode==='wide')scale=Math.min(vW/960,vH/540);
 else if(mode==='arm'||mode==='foot')scale=Math.max(vW/960,scale*1.64);
 let width=960*scale,height=540*scale;
 let left=width<vW?(vW-width)/2:clamp(vW/2-cx*scale,vW-width,0);
 let top=mode==='arm'?0:mode==='foot'?vH-height:(vH-height)/2;
 for(const o of [v,canvas]){
  let st=o.style;st.width=width+'px';st.height=height+'px';st.left='0';st.top='0';st.transform='translate3d('+left.toFixed(2)+'px,'+top.toFixed(2)+'px,0)';
 }
 if(guide==='off'){canvas.style.display='none';return}
 canvas.style.display='block';ctx.clearRect(0,0,1920,1080);
 for(let j=1;j<=4;j++){
  if(!values[j]||guide==='feet'&&j<3||guide==='hand'&&j>2)continue;
  let [x,y]=values[j];x*=2;y*=2;
  const col=j%2?'#6bffea':'#ffdb60';
  ctx.beginPath();ctx.arc(x,y,21,0,2*Math.PI);ctx.strokeStyle='#0b172bd9';ctx.lineWidth=11;ctx.stroke();ctx.strokeStyle=col;ctx.lineWidth=6;ctx.stroke();
  const dx=clamp(x+(j%2?-40:40),24,1896),dy=clamp(y-23,26,1054);
  ctx.beginPath();ctx.arc(dx,dy,21,0,2*Math.PI);ctx.fillStyle='#0b172bea';ctx.fill();ctx.fillStyle=col;ctx.font='bold 26px "Microsoft YaHei UI",sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(j%2?'左':'右',dx,dy);
 }
}
function showCoach(folded){
 body.classList.toggle('coach-folded',folded);
 $('toggleCoach').setAttribute('aria-expanded',String(!folded));
 txt('toggleCoach',folded?'展开数拍栏':'收起数拍栏');
}
function toggleCoach(){
 if(!body.classList.contains('focus'))return;
 const folded=!body.classList.contains('coach-folded');
 showCoach(folded);save('foldCoach',folded);
}
function focusMode(enable=!body.classList.contains('focus')){
 showCoach(enable&&safeGet('foldCoach')===true);
 body.classList.toggle('focus',enable);$('exit').hidden=!enable;txt('focus',enable?'退出专注':'专注全屏');
 if(enable&&document.fullscreenEnabled&&!document.fullscreenElement){document.documentElement.requestFullscreen().catch(()=>{})}
 if(!enable&&document.fullscreenElement)document.exitFullscreen().catch(()=>{});
 requestAnimationFrame(sizeMovie);
}
function longClock(t){return (t>=25&&t<230.25?'08 '+stamp(t-25):'全长 '+stamp(t))}
function refreshAB(){txt('abInfo',(markA===null?'':'A '+longClock(markA))+(markB===null?'':'　B '+longClock(markB)))}
function unbind(){
 const t=now();halt();clearAB();const a=plans[originalRoute];
 if(t<a[0]||t>=a[1])originalRoute=t>=25&&t<230.25?'cut':'all';
 loop=false;setBounds(...plans[originalRoute],originalRoute);toTime(t);
}
function chooseSpeed(rate){
 const inProgress=!!preparing;speed=rate;v.playbackRate=speed;v.defaultPlaybackRate=speed;
 if(inProgress){halt();begin(true)}else hush();
 updateButtons();
}
function bind(){
 v.addEventListener('loadedmetadata',()=>{
  if(!Number.isFinite(v.duration)||Math.abs(v.duration-255.35)>.3||v.videoWidth!==1280||v.videoHeight!==720){loaded=false;$('error').hidden=false;$('waiting').hidden=true;flash('视频时长或画面尺寸异常，请重新载入');return}
  loaded=true;$('error').hidden=true;v.volume=+$('music').value/100;v.playbackRate=speed;v.currentTime=chosenTime;updateButtons();sizeMovie();
 });
 v.addEventListener('loadeddata',()=>{$('waiting').hidden=true});
 v.addEventListener('error',()=>{loaded=false;halt();$('waiting').hidden=true;$('error').hidden=false});
 v.addEventListener('seeked',()=>{if(!drag&&loaded){chosenTime=v.currentTime;refresh(now())}});
 v.addEventListener('ended',()=>{if(running)boundary()});
 v.addEventListener('pause',()=>{if(running&&!v.ended&&v.paused){running=false;hush();updateButtons()}});
 document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&body.classList.contains('focus'))focusMode(false)});
 on('retry',()=>distribution.retry());
 on('play',playPause);on('again',()=>{const p=running||preparing;round=1;toTime(start);if(p)begin()});
 movie.onclick=e=>{if(e.target.closest('button,#error')||!loaded)return;playPause()};
 on('prev',()=>stepBy(-1));on('next',()=>stepBy(1));on('frameLess',()=>stepBy(-1,'frame'));on('frameMore',()=>stepBy(1,'frame'));
 on('prevG',()=>goGroup(G[activeG.index-1],false));on('nextG',()=>goGroup(G[activeG.index+1],false));
 on('backPrev',()=>goGroup(G[activeG.index-1]));on('backNext',()=>goGroup(G[activeG.index+1]));
 on('backUp',topStage);on('mastered',markLearned);on('master2',markLearned);
 on('loop',()=>{loop=!loop;round=1;updateButtons();activeR=null;refresh(now());flash(loop?'到选区末尾后自动重来':'到选区末尾暂停')});
 on('one',only);on('tools',()=>{const z=$('setting');z.hidden=!z.hidden;txt('tools',z.hidden?'更多 ▾':'收起 ▴');$('tools').setAttribute('aria-expanded',String(!z.hidden))});
 $('zoom').onchange=()=>draw(now());$('joint').onchange=()=>{draw(now());if($('joint').value!=='off')flash('青色跟左，黄色跟右。遮挡处会省略标记')};
 $('music').oninput=()=>{v.volume=+$('music').value/100};$('speech').oninput=()=>{if(voiceGain)voiceGain.gain.value=+$('speech').value/100};
 $('voice').onchange=()=>{if(!preparing)hush();audioInit()};
 on('markA',()=>{const t=now();if(sel==='ab'||sel==='single')unbind();markA=t;markB=null;refreshAB();flash('已记起点，再选终点 B')});
 on('markB',()=>{if(markA===null){flash('先用 A 记下开头');return}
  if(now()-markA<.15){flash('请在起点后至少 0.15 秒设 B');return}
  markB=now();refreshAB();halt();loop=true;setBounds(markA,markB,'A–B 区间','ab');toTime(markA);flash('已选好，点开始循环');
 });
 on('unmark',unbind);
 for(const b of all('[data-route]'))b.onclick=()=>route(b.dataset.route);
 for(const b of all('[data-speed]'))b.onclick=()=>chooseSpeed(+b.dataset.speed);
 for(const b of all('[data-list]'))b.onclick=()=>{drawer=b.dataset.list;$('find').value='';buildList()};
 $('list').onclick=e=>{const b=e.target.closest('[data-go]');if(b)goGroup(by[b.dataset.go])};
 $('find').oninput=buildList;
 $('progress').onclick=e=>{const b=e.target.closest('[data-beat]');if(!b)return;const t=activeG.rows[+b.dataset.beat-1].t;fitTime(t);toTime(t)};
 $('rows').onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.pair!==undefined){halt();stopSpeech();showPair(rows[+b.dataset.pair+40])}
  else if(b.dataset.still!==undefined)helpPair(b);
 };
 $('pair').onclick=e=>{let b=e.target.closest('button');if(b)helpPair(b)};
 on('shotPrev',()=>moveTalk(-1));on('shotNext',()=>moveTalk(1));
 on('goShot',()=>{$('lightbox').close();fitTime(spot.t);toTime(spot.t);topStage()});
 on('focus',()=>focusMode());on('exit',()=>focusMode(false));on('toggleCoach',toggleCoach);
 on('help',()=>{halt();$('guide').showModal()});all('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
 on('resume',()=>{if(!prior)return;fitTime(prior.time);toTime(prior.time);topStage()});
 $('seek').addEventListener('input',()=>{
  if(!drag){wasRolling=running;halt();drag=true;override=null;ended=false}
  let t=clamp(start+Number($('seek').value),start,stop-.017);chosenTime=t;
  if(loaded)v.currentTime=t;
  $('seek').style.setProperty('--p',(t-start)/(stop-start)*100+'%');refresh(t);
 });
 $('seek').addEventListener('change',()=>{drag=false;refresh(chosenTime);if(wasRolling)begin(false);wasRolling=false});
 document.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;
  if($('guide').open||$('sharing').open||$('extras').open)return;
  if($('lightbox').open){if(e.key==='ArrowLeft')$('shotPrev').click();if(e.key==='ArrowRight')$('shotNext').click();return}
  let key=e.key.toLowerCase();
  if(key==='h'&&!e.repeat&&!e.isComposing)toggleCoach();
  const shortcut={' ':playPause,'arrowright':()=>stepBy(1),'arrowleft':()=>stepBy(-1),',':()=>stepBy(-1,'frame'),'.':()=>stepBy(1,'frame'),'[':()=>goGroup(G[activeG.index-1],false),']':()=>goGroup(G[activeG.index+1],false),l:only,f:()=>focusMode(),escape:()=>focusMode(false)};
  if(shortcut[key]){e.preventDefault();shortcut[key]()}
 });
 window.addEventListener('pagehide',capture);
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&!body.classList.contains('xr-active')&&(running||preparing)){halt();capture()}});
 new ResizeObserver(sizeMovie).observe(movie);
}
bind();buildList();route('cut');sizeMovie();tick();
if(prior&&prior.time>0&&prior.time<longEnd&&by[prior.code]){$('resume').hidden=false;txt('resume','续练 '+prior.code)}
if(v.readyState>=1&&!loaded){v.dispatchEvent(new Event('loadedmetadata'));if(v.readyState>=2)$('waiting').hidden=true}
if(v.error)v.dispatchEvent(new Event('error'));
