/* The network version uses byte ranges. The portable version only uses embedded bytes.
   Browser requests for unrelated assets are never needed to start practising. */
const distribution=(()=>{
  const setup=JSON.parse(document.getElementById('edition').textContent);
  const standalone=setup.kind==='offline', urlMap=new Map(), buttons=new Map();
  const firstPage=setup.home, relative=name=>(setup.resources[name]||'media/'+name);
  const typeOf=name=>({mp4:'video/mp4',mp3:'audio/mpeg',m4a:'audio/mp4',png:'image/png',pdf:'application/pdf'})[name.split('.').pop()];
  let segments=[],receive=0,last=-1;
  function picture(k){
    return standalone?'data:image/webp;base64,'+pics[k]:'media/p/'+k+'.webp';
  }
  function receivePart(name,final){
    // Free each small piece of encoded text as soon as it is decoded. Never form
    // one enormous data URL or a second in-memory copy of the full document.
    const entry=document.currentScript, raw=entry.previousElementSibling, txt=raw.textContent;
    let bytes;
    if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(txt);
    else{
      const a=atob(txt);bytes=new Uint8Array(a.length);
      for(let i=0;i<a.length;i++)bytes[i]=a.charCodeAt(i);
    }
    raw.remove();entry.remove();
    segments.push(new Blob([bytes]));receive+=bytes.length;
    const portion=Math.min(100,Math.floor(100*receive/setup.total));
    if(portion!==last){
      document.getElementById('packState').textContent=portion===100?'离线资源已就绪':'载入配套内容 '+portion+'%';
      if(name==='dance.mp4')document.getElementById('waiting').textContent='正在准备示范 '+Math.min(100,Math.round(receive*100/setup.dance))+'%';
      last=portion;
    }
    if(final){
      const blob=new Blob(segments,{type:typeOf(name)});segments=[];
      wire(name,URL.createObjectURL(blob));
    }
  }
  function wire(name,src){
    urlMap.set(name,src);
    if(name==='dance.mp4'){
      $('waiting').hidden=false;txt('waiting','正在载入镜面示范…');
      v.src=src;v.load();return;
    }
    if(name==='coach.m4a'){
      player.src=src;player.load();return;
    }
    const item=buttons.get(name);
    if(item){item.disabled=false;item.removeAttribute('aria-busy')}
  }
  function retry(){
    if(!urlMap.has('dance.mp4'))return;
    $('waiting').hidden=false;$('error').hidden=true;
    wire('dance.mp4',urlMap.get('dance.mp4'));
  }
  function closeFile(){
    for(const el of all('#preview video,#preview audio')){el.pause();el.removeAttribute('src');el.load()}
    $('preview').replaceChildren();
  }
  function openFile(btn){
    halt();stopSpeech();closeFile();
    const name=btn.dataset.file,src=urlMap.get(name),kind=typeOf(name).split('/')[0];
    if(!src)return;
    const file=$('fileSave');
    file.href=src;file.download=btn.dataset.save;file.target='_blank';file.rel='noopener noreferrer';
    txt('mediaTitle',btn.dataset.title);txt('mediaHint',btn.dataset.hint);
    const container=$('preview');
    if(kind==='application'){
      const link=document.createElement('a');link.href=src;link.target='_blank';link.rel='noopener noreferrer';
      link.textContent='在新标签页打开舞谱';container.appendChild(link);
      if(navigator.pdfViewerEnabled && matchMedia('(min-width:770px)').matches){
        const frame=document.createElement('iframe');frame.title='逐拍舞谱';frame.src=src;container.appendChild(frame);
      }
    }else if(kind==='image'){
      const img=document.createElement('img');img.alt=btn.dataset.title;img.src=src;container.appendChild(img);
    }else{
      const media=document.createElement(kind);media.controls=true;media.playsInline=true;
      media.preload='metadata';media.src=src;
      media.onError=null;
      media.addEventListener('error',()=>{if(media.hasAttribute('src'))txt('mediaHint','当前浏览器无法预览，可保存后播放。')});
      container.appendChild(media);
    }
    $('extras').showModal();
    const media=container.querySelector('audio,video');
    if(media)media.play().catch(()=>{});
  }
  function followHash(){
    const code=location.hash.slice(1).toUpperCase();
    if(Object.hasOwn(by,code))goGroup(by[code],false);
    else if(Object.hasOwn(plans,code.toLowerCase()))route(code.toLowerCase());
  }
  function bootstrap(){
    for(const btn of all('[data-file]')){
      buttons.set(btn.dataset.file,btn);
      btn.addEventListener('click',()=>openFile(btn));
    }
    $('extras').addEventListener('close',closeFile);
    on('share',()=>{
      halt();stopSpeech();
      const link=firstPage+'#'+activeG.code;
      $('shareLink').value=link;txt('copyLink','复制 '+activeG.code+' 链接');
      txt('copyHint','扫码和分享链接需要联网。练习记录留在本机。');
      $('sharing').showModal();
    });
    on('copyLink',async()=>{
      try{
        await navigator.clipboard.writeText($('shareLink').value);txt('copyHint','已复制，打开后直接定位到 '+activeG.code+'。');
      }catch{
        $('shareLink').focus();$('shareLink').select();txt('copyHint','链接已选中，长按或按 Ctrl+C 复制。');
      }
    });
    $('shareLink').onclick=()=>$('shareLink').select();
    $('shareLink').onfocus=()=>$('shareLink').select();
    window.addEventListener('hashchange',followHash);followHash();
    if(!standalone){
      for(const name of ['dance.mp4','coach.m4a',...buttons.keys()])wire(name,relative(name));
      // The first teaching phrases are in the initial response.
      const t=document.createElement('script');t.src='assets/commands.js';
      t.onerror=()=>flash('部分口令未载入，仍可切到数拍子');
      document.head.appendChild(t);
    }
    let buffering=0;
    const clearLoad=()=>{
      clearTimeout(buffering);
      if(loaded&&v.readyState>=2&&!v.seeking)$('waiting').hidden=true;
    };
    const hint=()=>{
      clearTimeout(buffering);
      buffering=setTimeout(()=>{
        if(v.error||!loaded||!v.seeking&&v.readyState>=3)return;
        txt('waiting',standalone?'定位画面中…':'正在缓冲示范…');$('waiting').hidden=false;
      },450);
    };
    for(const ev of ['waiting','seeking'])v.addEventListener(ev,hint);
    for(const ev of ['seeked','playing','canplay','loadeddata'])v.addEventListener(ev,clearLoad);
  }
  return {picture,bootstrap,receivePart,retry};
})();

'use strict';
const $=id=>document.getElementById(id),all=q=>Array.from(document.querySelectorAll(q)),read=id=>JSON.parse($(id).textContent);
const G=read('data'),pics=read('thumbs'),nums=read('voiceData'),call=read('callData'),pts=read('points');
const v=$('film'),canvas=$('overlay'),ctx=canvas.getContext('2d'),beat=120/193,origin=25.104,fps=60;
const rows=G.flatMap((g,i)=>{g.index=i;return g.rows.map(r=>{r.group=g;return r;})}),by=Object.fromEntries(G.map(g=>[g.code,g]));
const shortEnd=85.81666, longEnd=G.at(-1).end;
const plans={cut:[25,230.25,'08 有声全段'],short:[25,shortEnd,'元旦短版'],chorus:[by.C1.start-beat,shortEnd,'副歌一'],start:[0,25,'开场补段'],end:[230.25,longEnd,'结尾补段'],all:[0,longEnd,'正舞全长']};
const txt=(key,s)=>$(key).textContent=s,html=(key,s)=>$(key).innerHTML=s,clamp=(t,a,b)=>Math.max(a,Math.min(t,b)),on=(id,f)=>$(id).addEventListener('click',f);
const safeGet=key=>{try{return JSON.parse(localStorage.getItem('dance2.'+key))}catch{return null}},save=(key,val)=>{try{localStorage.setItem('dance2.'+key,JSON.stringify(val))}catch{}};
const stamp=t=>{let val=Math.max(0,Math.round(t*100)),pad=n=>String(n).padStart(2,'0');return pad(Math.floor(val/6000))+':'+pad(Math.floor(val/100)%60)+'.'+pad(val%100)};
const clock=(t,g)=>stamp(t-(g.main?25:0)),groupAt=t=>G.find(g=>t<g.end-.00005)||G.at(-1);
function rowAt(t,g=groupAt(t)){return g.rows[clamp(Math.floor((t-g.rows[0].t+.001)/beat),0,g.rows.length-1)]}
let activeG=null,activeR=null,activeHalf=-1,drag=false,wasRolling=false,originalRoute='cut',sel='cut',start=25,stop=230.25,rangeName='',speed=.65;
let loop=false,preparing=null,running=false,loaded=false,ended=false,markA=null,markB=null,override=null,chosenTime=25,epoch=0,round=1,lastSaved=-2,spokenPickup=false;
let aCtx=null,voiceGain=null,activeSounds=new Set(),sounds={},lastScheduled=-999,timeout=0,drawer='core',spot=null,prior=safeGet('last');
const learned=new Set(safeGet('learned')||[]);
const body=document.body, movie=$('movie'), topStage=()=>$('stage').scrollIntoView({block:'start',behavior:'instant'});
function flash(s){txt('toast',s);$('toast').hidden=false;clearTimeout(timeout);timeout=setTimeout(()=>$('toast').hidden=true,2300)}
function updateButtons(){
 txt('play',preparing?'Ⅱ 取消':running?'Ⅱ 暂停':ended?'▶ 重播':'▶ 开始');
 $('play').disabled=!loaded;
 $('loop').classList.toggle('sel',loop);txt('loop',loop?'循环开':'循环关');
 $('one').classList.toggle('sel',sel==='single');txt('one',sel==='single'?'回到整段':'循环这句');
 all('[data-route]').forEach(b=>b.classList.toggle('sel',b.dataset.route===sel));
 all('[data-speed]').forEach(b=>b.classList.toggle('sel',+b.dataset.speed===speed));
 $('withIntro').parentNode.title='每次从选区开头播放时先数五、六、七、八';
}
function updateMarks(){
 const isDone=activeG&&learned.has(activeG.code);
 txt('doneTag','已掌握 '+G.filter(g=>learned.has(g.code)&&g.main).length+' / 44');
 txt('mastered',isDone?'✓ 已学会':'☆ 学会了');$('mastered').classList.toggle('sel',isDone);
 txt('master2',isDone?'✓ 已学会，再练':'标为学会');
}
function markLearned(){const c=activeG.code;if(!learned.delete(c))learned.add(c);save('learned',[...learned]);updateMarks();buildList();flash(c+(learned.has(c)?' 已记为学会':' 已放回待练'))}
function buildList(){
 let s=$('find').value.trim().toLowerCase(),str='',last='';
 const arr=[...G.filter(g=>g.main),...G.filter(g=>!g.main)].filter(g=>{
  if(s)return (g.part+g.code+g.title+g.phrase+g.rows.map(r=>r.a+r.b+r.feet+r.arms).join('')).toLowerCase().includes(s);
  return drawer==='core'?g.main:drawer==='bonus'?!g.main:!learned.has(g.code);
 });
 all('[data-list]').forEach(b=>b.classList.toggle('sel',drawer===b.dataset.list&&!s));
 for(const g of arr){
  const sec=(g.main?'08 · ':'全长 · ')+g.part;
  if(sec!==last){str+='<p>'+sec+'</p>';last=sec}
  str+='<button data-go="'+g.code+'" title="'+g.title+'"><b>'+g.code+'</b><span>'+g.title+'</span>'+(learned.has(g.code)?'<i>✓</i>':'')+'<small>'+g.clock.slice(0,5)+'</small></button>';
 }
 html('list',str||'<p>'+(s?'没有找到，试试“勾右”':'这一栏都学会了')+'</p>');lightList(false);
}
function lightList(move=true){
 if(!activeG)return;
 all('#list [data-go]').forEach(b=>{
  const on=b.dataset.go===activeG.code;
  b.classList.toggle('sel',on);
  if(on&&move&&matchMedia('(min-width:981px)').matches){
   const box=$('list'),a=b.getBoundingClientRect(),z=box.getBoundingClientRect();
   if(a.top<z.top||a.bottom>z.bottom)box.scrollTop+=a.top-z.top-box.clientHeight*.28;
  }
 });
}
function textPanel(r){return '<div class="rtext"><h3>'+r.a+'　→　'+r.b+'</h3><p><b>脚步</b><span>'+r.feet+'</span></p><p><b>手位</b><span>'+r.arms+'</span></p><p><b>神态</b><span>'+r.face+'</span></p></div>'}
function shot(r,h){
 const f=h?r.f2:r.f1,key=h?r.s2:r.s1,t=h?r.b:r.a;
 return '<button class="photo" data-still="'+r.n+'" data-h="'+h+'" title="暂停到 '+clock(f,r.group)+'"><img decoding="async" alt="'+(h?'后半拍':'主拍')+' '+t+'" src="'+distribution.picture(key)+'"><span>'+(h?'&amp;':'主拍')+' · '+t+'</span></button>';
}
function fill(g){
 activeG=g;activeR=null;activeHalf=-1;
 txt('flag',g.code);txt('part',g.part);txt('title',g.title);txt('tip',g.tip);txt('easy',g.easy);txt('mnemonic',g.phrase);
 txt('dtitle',g.code+'　'+g.title+' · '+g.rows.length+' 拍');
 txt('dtime',(g.main?'08　'+g.clock+' – '+g.finish+'　 / 　':'')+'全长　'+stamp(g.start)+' – '+stamp(g.end)+(g.main?'':'　补段仅画面'));
 html('progress',g.rows.map(r=>'<button data-beat="'+r.num+'" title="'+r.a+' → '+r.b+'">'+r.num+'</button>').join(''));
 html('rows',g.rows.map(r=>'<article id="row'+r.n+'" class="beatRow"><div class="seq"><strong>'+r.num+'</strong><span>'+clock(r.t,g)+'</span><button data-pair="'+r.n+'">详解</button></div>'+shot(r,0)+shot(r,1)+textPanel(r)+'</article>').join(''));
 for(const id of ['prevG','backPrev'])$(id).disabled=g.index===0;
 for(const id of ['nextG','backNext'])$(id).disabled=g.index===G.length-1;
 if((drawer==='core'&&!g.main||drawer==='bonus'&&g.main)&&!$('find').value){drawer=g.main?'core':'bonus';buildList()}
 lightList();updateMarks();
}
function refresh(t,force=false){
 const g=groupAt(t);
 if(g!==activeG)fill(g);
 let r=rowAt(t,g),h=t>=r.mid-.001?1:0;
 if(override&&Math.abs(t-override.at)<.025&&override.r.group===g){r=override.r;h=override.h}
 if(activeR!==r||activeHalf!==h||force){
  activeR=r;activeHalf=h;
  txt('num',(sel==='chorus'&&r.n===56?'8':r.num)+(h?' &':''));txt('action',h?r.b:r.a);txt('feet',r.feet);txt('arms',r.arms);txt('face',r.face);
  const next=rows[r.n+41];
  if(h&&(!next||next.t>=stop-.0005))txt('nextAct',loop?'重来　↺':'定住');
  else if(!h&&r.mid>=stop-.001)txt('nextAct',loop?'重来　↺':'停');
  else txt('nextAct',h?(next.group!==g?next.group.code+'   ':'')+next.num+'　'+next.a:'&　'+r.b);
  all('#progress button').forEach((b,j)=>{b.classList.toggle('active',j===r.num-1);b.classList.toggle('past',j<r.num-1)});
  all('#rows .hot,#rows .now').forEach(e=>e.classList.remove('hot','now'));
  const row=$('row'+r.n);row.classList.add('hot');row.querySelectorAll('.photo')[h].classList.add('now');
  html('where',rangeName+(loop?' · 第 '+round+' 遍':'')+'　'+(g.main?'08 '+clock(t,g)+'　':'')+'全长 '+stamp(t)+(g.main?'':'　<strong>补段无原声</strong>'));
 }
 const idx=$('progress').children[r.num-1];if(idx)idx.style.setProperty('--part',clamp((t-r.t)/beat*100,0,100)+'%');
 if(!drag){$('seek').value=clamp(t-start,0,stop-start);$('seek').style.setProperty('--p',clamp((t-start)/(stop-start)*100,0,100)+'%')}
 txt('time',stamp(t-((start>=25&&stop<=230.25)?25:0)));txt('duration',stamp(stop-((start>=25&&stop<=230.25)?25:0)));
 if(!preparing){
  let val=rangeName+(loop?' · 第 '+round+' 遍':'')+'　'+(g.main?'08 '+clock(t,g)+'　':'')+'全长 '+stamp(t);
  if(!g.main)val+='　<strong>补段无原声</strong>';
  if(ended)val+='　<strong>已到选区结尾</strong>';
  if($('where').innerHTML!==val)html('where',val);
 }
 draw(t);
}
function showPair(r){
 spot=r;
 txt('cap',r.group.code+'　第 '+r.num+' 拍　'+clock(r.t,r.group));
 html('pair',shot(r,0)+shot(r,1));html('pairtext',textPanel(r));
 $('shotPrev').disabled=r.n===-40;$('shotNext').disabled=r.n===369;
 if(!$('lightbox').open)$('lightbox').showModal();
}
function helpPair(button){
 const r=rows[+button.dataset.still+40],h=+button.dataset.h;
 if($('lightbox').open){stopSpeech();$('lightbox').close();}
 const at=h?r.f2:r.f1;fitTime(at);toTime(at,{r,h,at});topStage();
}
function setBounds(a,b,label,id){
 start=a;stop=b;rangeName=label;sel=id;round=1;ended=false;
 $('seek').max=(stop-start).toFixed(8);$('seek').min=0;
 $('seek').setAttribute('aria-label',label+'时间线');
 updateButtons();
}
function clearAB(){markA=markB=null;txt('abInfo','')}
function route(id){
 halt();clearAB();originalRoute=id;loop=false;
 const [a,b,s]=plans[id];setBounds(a,b,s,id);toTime(a);
 if(id==='start'||id==='end'){flash('补段无原声，可以跟中文口令练')}
}
function fitTime(t){
 if(t>=start-.0001&&t<stop-.0001)return;
 let p=t>=25&&t<230.25?'cut':'all';originalRoute=p;loop=false;clearAB();setBounds(...plans[p],p);
}
function goGroup(g,scroll=true){
 if(!g)return;
 halt();
 if(sel==='single'){setBounds(g.start,g.end,'只练 '+g.code,'single');loop=true}
 else if(g.start<start-.0001||g.start>=stop-.0001||sel==='ab') {
  const id=g.main?'cut':g.index<5?'start':'end';originalRoute=id;clearAB();loop=false;setBounds(...plans[id],id);
 }
 toTime(g.start);
 if(scroll)topStage();
}
function only(){
 if(sel==='single'){
  const t=now();halt();let p=originalRoute;
  if(!(plans[p][0]<=t&&plans[p][1]>t))p=groupAt(t).main?'cut':'all';
  loop=false;clearAB();setBounds(...plans[p],p);toTime(t);return;
 }
 const g=sel==='chorus'&&activeG===by.B3?by.C1:activeG,keep=running;halt();clearAB();loop=true;setBounds(g.start,g.end,'只练 '+g.code,'single');toTime(g.start);
 if(keep)begin(false);else flash(g.code+' 已选中，点开始循环练');
}
function now(){return loaded&&!v.seeking?v.currentTime:chosenTime}
function toTime(t,hold=null){
 halt();t=clamp(t,start,stop-.001);chosenTime=t;ended=false;override=hold;
 if(loaded)v.currentTime=t;
 refresh(t,true);updateButtons();
}
function stepBy(d,amount='half'){
 const t=now();
 let q;
 if(amount==='frame')q=(Math.round(t*fps)+d)/fps;
 else{const p=(t-origin)*2/beat;
  q=origin+(d>0?Math.floor(p+.012)+1:Math.ceil(p-.012)-1)*beat/2;
 }
 toTime(clamp(q,start,stop-.001));
}
function audioInit(){
 if(aCtx){if(aCtx.state!=='running')aCtx.resume();return}
 const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
 aCtx=new AC();voiceGain=aCtx.createGain();voiceGain.connect(aCtx.destination);voiceGain.gain.value=Number($('speech').value)/100;
 if(aCtx.state!=='running')aCtx.resume();
}
function clip(key){
 if(sounds[key])return sounds[key];
 const raw=nums[key]||call.all[key];if(!raw||!aCtx)return;
 const s=atob(raw),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);
 const dv=new DataView(a.buffer);let p=12;while(p<a.length-8&&dv.getUint32(p,false)!==0x64617461){p+=8+dv.getUint32(p+4,true)}
 if(p>=a.length-8)return;
 let n=dv.getUint32(p+4,true)/2,arr=new Int16Array(a.buffer,p+8,n),b=aCtx.createBuffer(1,n,dv.getUint32(24,true)),z=b.getChannelData(0);for(let i=0;i<n;i++)z[i]=arr[i]/32768;
 return sounds[key]=b;
}
function say(key,at){
 if(!aCtx)return;
 const buf=clip(key);if(!buf)return;
 let s=aCtx.createBufferSource();s.buffer=buf;s.connect(voiceGain);s.onended=()=>{s.disconnect();activeSounds.delete(s)};
 activeSounds.add(s);s.start(Math.max(at,aCtx.currentTime));
}
function hush(){for(const s of activeSounds){try{s.stop()}catch{}}activeSounds.clear();lastScheduled=-999}
function schedule(t){
 if(!aCtx||$('voice').value==='off'||!running||v.paused||v.seeking||v.readyState<2)return;
 let isCall=$('voice').value==='call',lead=isCall?Math.min(.165*speed,.22*beat):0;
 let n=Math.floor((t-origin+lead)/beat);
 for(let k=n;k<=n+1;k++){
  if(k< -40||k>=370||k<=lastScheduled||k===56&&spokenPickup)continue;
  const r=rows[k+40];
  if(r.t<start-.015||r.t>=stop-.008)continue;
  const scheduled=Math.max(start,r.t-lead),dt=(scheduled-t)/speed;
  if(dt>.105||dt<-.13)continue;
  say(isCall?call.cue[r.group.code][r.num-1]:(k===56&&sel==='chorus'?8:r.num),aCtx.currentTime+Math.max(0,dt));
  lastScheduled=k;
 }
}
function halt(){
 epoch++;running=false;preparing=null;spokenPickup=false;v.pause();hush();$('prepare').hidden=true;
 if(loaded&&!v.seeking)chosenTime=v.currentTime;
 updateButtons();
}
function capture(){if(loaded&&now()>.01)save('last',{time:now(),code:groupAt(now()).code})}
function startVideo(){
 let id=epoch;
 preparing=null;$('prepare').hidden=true;running=true;
 v.playbackRate=speed;v.defaultPlaybackRate=speed;
 const p=v.play();updateButtons();
 if(p)p.catch(e=>{if(epoch===id){halt();flash('播放没有启动，请再点一次开始')}});
}
function begin(intro=$('withIntro').checked){
 if(!loaded)return;
 halt();ended=false;override=null;audioInit();const t=now();
 if(t>=stop-.035||t<start-.025){chosenTime=start;v.currentTime=start;refresh(start);round=1}
 if(intro&&Math.abs(now()-start)<.035){
  const time=performance.now()/1000+.075,period=beat/speed;
  const g=groupAt(start),r=rowAt(start,g);
  const seed=sel==='chorus'?3:4;
  const lag=sel==='chorus'?0:clamp((r.t-start)/speed,0,.35);
  preparing={at:time,period,until:time+period*seed-lag,seed};
  $('prepare').hidden=false;txt('preCount','5');
  txt('initPose',g===by.A0?'右腿站，左脚跟向前':sel==='chorus'?'双手低放，八上起右臂':g.code+'　'+r.a);
  spokenPickup=seed===3;
  if(aCtx)for(let j=0;j<4;j++)say(5+j,aCtx.currentTime+.075+period*j);
  updateButtons();
 }else startVideo();
}
function playPause(){
 if(preparing||running){halt();capture();return}
 if(ended){toTime(start);round=1}
 begin();
}
function boundary(){
 halt();
 if(loop){round++;chosenTime=start;v.currentTime=start;activeR=null;refresh(start);begin($('preLoop').checked)}
 else{ended=true;chosenTime=stop-.017;v.currentTime=chosenTime;refresh(chosenTime);updateButtons();capture()}
}
function tick(){
 if(preparing){
  const t=performance.now()/1000;
  const num=5+clamp(Math.floor((t-preparing.at)/preparing.period),0,preparing.seed-1);
  if($('preCount').textContent!==String(num))txt('preCount',num);
  if(t>=preparing.until)startVideo();
 }else if(running&&loaded&&!drag&&!v.seeking){
  let t=v.currentTime;
  if(t>=stop-.008){boundary()}
  else{
   refresh(t);schedule(t);
   if(Math.abs(lastSaved-t)>2){capture();lastSaved=t}
  }
 }
 requestAnimationFrame(tick);
}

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
function focusMode(enable=!body.classList.contains('focus')){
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
 on('focus',()=>focusMode());on('exit',()=>focusMode(false));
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
  const shortcut={' ':playPause,'arrowright':()=>stepBy(1),'arrowleft':()=>stepBy(-1),',':()=>stepBy(-1,'frame'),'.':()=>stepBy(1,'frame'),'[':()=>goGroup(G[activeG.index-1],false),']':()=>goGroup(G[activeG.index+1],false),l:only,f:()=>focusMode(),escape:()=>focusMode(false)};
  if(shortcut[key]){e.preventDefault();shortcut[key]()}
 });
 window.addEventListener('pagehide',capture);
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&(running||preparing)){halt();capture()}});
 new ResizeObserver(sizeMovie).observe(movie);
}
bind();buildList();route('cut');sizeMovie();tick();
if(prior&&prior.time>0&&prior.time<longEnd&&by[prior.code]){$('resume').hidden=false;txt('resume','续练 '+prior.code)}
if(v.readyState>=1&&!loaded){v.dispatchEvent(new Event('loadedmetadata'));if(v.readyState>=2)$('waiting').hidden=true}
if(v.error)v.dispatchEvent(new Event('error'));

const narration=read('narrate'),player=$('narrator'),pick=$('listenTo'),rates=$('speakRate');
let story=0,inTalk=false,speechTimer=0,stageIndex=0,partTime=0;
function stopSpeech(msg='从当前拍开始'){
 story++;player.pause();clearTimeout(speechTimer);inTalk=false;
 txt('speak','▶ 听这一拍');txt('saying',msg);stageIndex=0;partTime=0;
 all('#pairtext .here').forEach(el=>el.classList.remove('here'));
}
function moveTalk(d){
 let r=rows[spot.n+40+d];if(!r)return;
 let active=inTalk;stopSpeech();showPair(r);
 if(active)narrateFrom();
}
function narrateFrom(){
 if(!spot||!$('lightbox').open)return;
 stopSpeech('载入讲解…');
 if(player.error){player.load()}
 const token=++story;
 let fields=+pick.value?[0,+pick.value]:[0,1,2,3];
 inTalk=true;txt('speak','Ⅱ 停下讲解');
 async function nextSlide(seq){
  if(story!==token||!$('lightbox').open)return;
  if(seq>=fields.length){
   if($('through').checked&&spot.num<spot.group.rows.length){showPair(rows[spot.n+41]);seq=0}
   else{stopSpeech(spot.num===spot.group.rows.length?'本句讲完了':'本拍讲完了');return}
  }
  stageIndex=seq;
  const id=fields[seq],key=narration.groups[spot.group.code][spot.num-1][id],bounds=narration.slots[key];
  const [a,b]=bounds;
  const el=all('#pairtext .rtext>*');
  el.forEach((e,j)=>e.classList.toggle('here',j===id));
  txt('saying',spot.num+' / '+spot.group.rows.length+'　'+['主拍','脚步','手位','神态'][id]);
  if(player.readyState===0&&!player.error){
   speechTimer=setTimeout(()=>nextSlide(seq),80);return;
  }
  if(player.error){stopSpeech('请关闭讲解后再试一次');return}
  player.playbackRate=+rates.value;
  player.currentTime=a;player.volume=Number($('speech').value)/100;
  if(!player.volume){stopSpeech('请在“更多”里调高口令音量');return}
  try{await player.play()}catch(e){if(token===story)stopSpeech('请再点一次听讲');return}
  if(story!==token)return;
  let check=()=>{
   if(story!==token||!inTalk)return;
   const left=(b-player.currentTime)/player.playbackRate;
   if(!player.seeking&&left<=.014){
    player.pause();
    speechTimer=setTimeout(()=>nextSlide(seq+1),id===0?95:id===fields.at(-1)?400:225);
   }else speechTimer=setTimeout(check,player.seeking?14:clamp(left*1000-15,8,135));
  };check();
 }
 nextSlide(0);
}
on('lecture',()=>{halt();stopSpeech();showPair(activeR);narrateFrom()});
on('speak',()=>inTalk?stopSpeech('已停下，点听讲重听'):narrateFrom());
$('lightbox').addEventListener('close',()=>stopSpeech());
pick.onchange=()=>{if(inTalk)narrateFrom()};
rates.onchange=()=>{player.playbackRate=+rates.value};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopSpeech()});
document.addEventListener('keydown',e=>{if($('lightbox').open&&e.key===' '&&!['INPUT','SELECT'].includes(e.target.tagName)){e.preventDefault();$('speak').click()}});

distribution.bootstrap();
