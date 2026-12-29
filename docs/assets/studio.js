/* Online video playback starts only after a complete local copy is available.
   Extracted sites and standalone documents already have local media. */
const distribution=(()=>{
  const setup=JSON.parse(document.getElementById('edition').textContent);
  const standalone=setup.kind==='offline', urlMap=new Map(), buttons=new Map();
  const firstPage=setup.home, relative=name=>(setup.resources[name]||'media/'+name);
  const typeOf=name=>({mp4:'video/mp4',mp3:'audio/mpeg',m4a:'audio/mp4',png:'image/png',pdf:'application/pdf'})[name.split('.').pop()];
  let segments=[],receive=0,last=-1;
  const downloadVideos=!standalone&&location.protocol!=='file:';
  let previewDownload=null;
  async function localVideo(name,progress,controller,refresh=false){
    const size=setup.videos[name],src=relative(name);
    const key=new URL(src,location.href);
    key.searchParams.set('videoBytes',size);
    let cache;
    try{
      cache=await caches.open('kaguya-videos-v1');
      const stored=!refresh&&await cache.match(key);
      if(stored){
        const blob=await stored.blob();
        if(blob.size===size)return blob;
        await cache.delete(key);
      }
    }catch{} // Private browsing or quota restrictions still allow in-tab playback.
    const {signal}=controller;
    let timer;
    const resetTimeout=()=>{
      clearTimeout(timer);
      timer=setTimeout(()=>controller.abort(),45000);
    };
    let blob;
    try{
      resetTimeout();
      const response=await fetch(src,{signal,cache:'no-store'});
      if(response.status!==200||!response.body){
        controller.abort();throw new Error('Incomplete video response');
      }
      let received=0,lastPercent=0;
      const meter=new TransformStream({transform(chunk,out){
        resetTimeout();
        received+=chunk.byteLength;
        if(received>size)throw new Error('Unexpected video size');
        const percent=Math.floor(100*received/size);
        if(percent!==lastPercent){progress(percent);lastPercent=percent}
        out.enqueue(chunk);
      }});
      blob=await new Response(response.body.pipeThrough(meter),{headers:{'Content-Type':'video/mp4'}}).blob();
      if(blob.size!==size)throw new Error('Incomplete video');
    }finally{clearTimeout(timer)}
    if(cache)cache.put(key,new Response(blob)).catch(()=>{});
    return blob;
  }
  async function loadDance(refresh=false){
    $('waiting').hidden=false;$('error').hidden=true;
    const progress=p=>txt('waiting','正在下载示范（'+Math.round(setup.dance/1e6)+' MB）· '+p+'%');
    progress(0);
    try{
      const blob=await localVideo('dance.mp4',progress,new AbortController(),refresh);
      txt('movieError','无法播放本地视频。请重新载入或更换浏览器。');
      wire('dance.mp4',URL.createObjectURL(blob));
    }catch{
      txt('movieError','示范视频未下载完整。检查网络连接后重新载入。');
      $('waiting').hidden=true;$('error').hidden=false;
    }
  }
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
    if(downloadVideos){
      const old=urlMap.get('dance.mp4');
      if(old)URL.revokeObjectURL(old);
      loadDance(true);return;
    }
    if(!urlMap.has('dance.mp4'))return;
    $('waiting').hidden=false;$('error').hidden=true;
    wire('dance.mp4',urlMap.get('dance.mp4'));
  }
  function closeFile(){
    previewDownload?.abort();previewDownload=null;
    for(const el of all('#preview video,#preview audio')){el.pause();el.removeAttribute('src');el.load()}
    if(downloadVideos&&$('fileSave').href.startsWith('blob:'))URL.revokeObjectURL($('fileSave').href);
    $('preview').replaceChildren();
  }
  async function openFile(btn){
    halt();stopSpeech();closeFile();
    const name=btn.dataset.file,src=urlMap.get(name),kind=typeOf(name).split('/')[0];
    if(!src)return;
    const file=$('fileSave');
    file.href=src;file.download=btn.dataset.save;file.target='_blank';file.rel='noopener noreferrer';
    txt('mediaTitle',btn.dataset.title);txt('mediaHint',btn.dataset.hint);
    const container=$('preview');
    $('extras').showModal();
    if(downloadVideos&&kind==='video'){
      const controller=previewDownload=new AbortController();
      const progress=p=>txt('mediaHint','下载视频到本地 · '+p+'%');
      progress(0);
      try{
        const blob=await localVideo(name,progress,controller);
        if(previewDownload!==controller)return;
        file.href=URL.createObjectURL(blob);
        txt('mediaHint',btn.dataset.hint);
      }catch{
        if(previewDownload===controller)txt('mediaHint','下载未完成。关闭后重新打开可重试。');
        return;
      }
    }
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
      media.preload='metadata';media.src=file.href;
      media.onError=null;
      media.addEventListener('error',()=>{if(media.hasAttribute('src'))txt('mediaHint','当前浏览器无法预览，可保存后播放。')});
      container.appendChild(media);
    }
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
      if(downloadVideos)loadDance();
      else wire('dance.mp4',relative('dance.mp4'));
      for(const name of ['coach.m4a',...buttons.keys()])wire(name,relative(name));
      // The first teaching phrases are in the initial response.
      const t=document.createElement('script');t.src='assets/commands.js';
      t.onerror=()=>flash('部分口令未载入，仍可切到数拍子');
      document.head.appendChild(t);
    }
    let buffering=0;
    if(downloadVideos)v.addEventListener('loadeddata',()=>flash('本地播放就绪'),{once:true});
    const clearLoad=()=>{
      clearTimeout(buffering);
      if(loaded&&v.readyState>=2&&!v.seeking)$('waiting').hidden=true;
    };
    const hint=()=>{
      clearTimeout(buffering);
      buffering=setTimeout(()=>{
        if(v.error||!loaded||!v.seeking&&v.readyState>=3)return;
        txt('waiting','定位画面中…');$('waiting').hidden=false;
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
function tickFrame(){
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
}
function tick(){if(!body.classList.contains('xr-active'))tickFrame();requestAnimationFrame(tick);}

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

/* Fixed-screen VR practice. No movement, external assets or external engine.
   The media and beat clock are the same objects used by the normal studio. */
const vrStudio=(()=>{
 const W=1280,H=800,screenW=3.6,screenH=2.25,distance=2.8;
 const surface=$('vrSurface'),paint=surface.getContext('2d',{alpha:false});
 let supported=null,starting=false,session=null,reference=null,gl=null,layer=null,program=null,buffer=null,texture=null,loc=null,anchor=null,lastPaint=-Infinity,frameId=0,resetAnchor=false,toastMessage='',toastUntil=0,flatZoom=null;
 const svgColor={bg:'#0c1627',panel:'#152339',line:'#2b405e',white:'#f1f7ff',sub:'#b9c8dd',green:'#83eed1',yellow:'#ffd37d'};
 const speeds=[.4,.5,.65,.8,1],routeList=['cut','short','chorus','start','end','all'];
 const getLabel=id=>$(id).textContent.trim();
 const selectVoice=()=>{const el=$('voice');const vals=['call','count','off'];el.value=vals[(vals.indexOf(el.value)+1)%vals.length];el.dispatchEvent(new Event('change',{bubbles:true}));notify('中文提示：'+el.selectedOptions[0].textContent)};
 const stepSpeed=dir=>chooseSpeed(speeds[clamp(speeds.indexOf(speed)+dir,0,speeds.length-1)]);
 const nextRoute=()=>{const index=routeList.indexOf(sel);route(routeList[(index+1)%routeList.length]);notify(rangeName)};
 const buttons=[];
 const add=(row,index,id,label,action,selected=()=>false,disabled=()=>false)=>buttons.push({id,label,action,selected,disabled,x:20+index*208,y:row===0?550:632,w:200,h:70});
 add(0,0,'previous',()=> '上一句',()=>goGroup(G[activeG.index-1],false),()=>false,()=>activeG.index===0);
 add(0,1,'play',()=>getLabel('play'),()=>playPause(),()=>running||!!preparing,()=>!loaded);
 add(0,2,'next',()=> '下一句',()=>goGroup(G[activeG.index+1],false),()=>false,()=>activeG.index===G.length-1);
 add(0,3,'loop',()=>getLabel('loop'),()=>$('loop').click(),()=>loop);
 add(0,4,'single',()=>getLabel('one'),()=>only(),()=>sel==='single');
 add(0,5,'again',()=> '↺ 重来',()=>$('again').click());
 add(1,0,'slower',()=> '− 慢一点',()=>stepSpeed(-1),()=>false,()=>speed===speeds[0]);
 add(1,1,'faster',()=> '+ 快一点',()=>stepSpeed(1),()=>false,()=>speed===1);
 add(1,2,'voice',()=> $('voice').selectedOptions[0].textContent,selectVoice);
 add(1,3,'route',()=> '切换练习范围',nextRoute);
 add(1,4,'center',()=> '重新居中',()=>{resetAnchor=true;notify('已重新定位屏幕')});
 add(1,5,'exit',()=> '退出 VR',()=>{if(session)session.end().catch(()=>cleanup())});
 function notify(s){toastMessage=s;toastUntil=performance.now()+2200;lastPaint=-Infinity}
 function rect(x,y,w,h,color,stroke=null,radius=14){paint.beginPath();paint.roundRect(x,y,w,h,radius);paint.fillStyle=color;paint.fill();if(stroke){paint.strokeStyle=stroke;paint.lineWidth=2;paint.stroke()}}
 function text(s,x,y,size=28,color=svgColor.white,bold=false,align='left'){paint.font=`${bold?'700':'500'} ${size}px "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif`;paint.textBaseline='middle';paint.textAlign=align;paint.fillStyle=color;paint.fillText(s??'',x,y)}
 function lines(s,x,y,width,size=24,color=svgColor.white,max=3,line=31,bold=false){paint.font=`${bold?'700':'500'} ${size}px "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif`;let out=[],lineText='';for(const c of String(s||'')){if(paint.measureText(lineText+c).width>width&&lineText){out.push(lineText);lineText=c}else lineText+=c}if(lineText)out.push(lineText);if(out.length>max){out=out.slice(0,max);let a=out.at(-1);while(a&&paint.measureText(a+'…').width>width)a=a.slice(0,-1);out[max-1]=a+'…'};out.forEach((q,i)=>text(q,x,y+i*line,size,color,bold));return out.length*line}
 function hitButton(p){return p&&buttons.find(b=>p.u>=b.x&&p.u<=b.x+b.w&&p.v>=b.y&&p.v<=b.y+b.h&&!b.disabled())}
 function renderPanel(pointers){
  paint.fillStyle=svgColor.bg;paint.fillRect(0,0,W,H);
  text('辉夜 · VR 镜面练习室',20,33,29,svgColor.green,true);
  text(`${speed===1?'原速':speed+' 倍'}  ·  ${rangeName}  ·  ${getLabel('time')} / ${getLabel('duration')}`,W-20,33,25,svgColor.white,true,'right');
  rect(20,70,820,461,'#030915',svgColor.line,12);
  if(v.readyState>=2){try{paint.save();paint.beginPath();paint.roundRect(20,70,820,461,12);paint.clip();paint.drawImage(v,20,70,820,461);if($('joint').value!=='off')paint.drawImage(canvas,20,70,820,461);paint.restore()}catch{paint.restore();text('视频暂未就绪',430,285,34,svgColor.sub,true,'center')}}
  else text(v.error?'视频载入失败，退出 VR 后重试':'正在准备镜面示范…',430,285,31,svgColor.sub,true,'center');
  rect(31,82,322,42,'#091421d9',null,8);text('镜面 · 左跟左 / 右跟右',45,103,22,svgColor.white,true);
  if(preparing){rect(304,190,252,185,'#0a172be8',svgColor.green,18);text('预备',430,224,29,svgColor.green,true,'center');text(getLabel('preCount'),430,304,92,svgColor.white,true,'center')}
  else if(loaded&&(v.seeking||running&&v.readyState<3)){rect(292,455,276,48,'#0a172be8',null,9);text('正在缓冲定位…',430,479,24,svgColor.white,true,'center')}
  rect(858,70,402,461,svgColor.panel,svgColor.line,14);
  text(`${activeG?.code||''}  ·  ${activeG?.part||''}`,876,96,23,svgColor.green,true);
  lines(activeG?.title,876,133,366,29,svgColor.white,1,34,true);
  text(getLabel('num'),876,190,46,svgColor.green,true);
  lines(getLabel('action'),969,189,275,32,svgColor.white,2,35,true);
  text('接着',876,254,22,svgColor.sub,true);lines(getLabel('nextAct'),953,254,290,25,svgColor.yellow,2,29,true);
  paint.strokeStyle=svgColor.line;paint.beginPath();paint.moveTo(876,294);paint.lineTo(1242,294);paint.stroke();
  // Fixed rows prevent long annotations from overlapping the control strip.
  for(const [i,label,id,color] of [[0,'脚步','feet',svgColor.green],[1,'手位','arms',svgColor.yellow],[2,'神态','face',svgColor.sub]]){const y=319+i*65,s=getLabel(id);text(label,876,y,22,color,true);lines(s,945,y,298,s.length>26?19:22,svgColor.white,2,26);}
  const hovered=new Set(pointers.map(hitButton).filter(Boolean));
  for(const b of buttons){const sel=b.selected(),hover=hovered.has(b),disabled=b.disabled();rect(b.x,b.y,b.w,b.h,disabled?'#172438':hover?'#315972':sel?'#24584f':'#192b43',hover?svgColor.green:sel?'#4ac4a8':svgColor.line,11);text(b.label(),b.x+b.w/2,b.y+b.h/2,26,disabled?'#73849b':sel?svgColor.green:svgColor.white,true,'center')}
  text(toastUntil>performance.now()?toastMessage:'扳机点击按钮 · 单手可用 · 面向固定屏幕练习',20,731,24,toastUntil>performance.now()?svgColor.green:svgColor.sub,true);
  text('先清理身边空间、留意头显安全边界；不必移动或跟着画面走。',20,770,23,svgColor.sub);
  for(const p of pointers){paint.beginPath();paint.arc(p.u,p.v,8,0,2*Math.PI);paint.fillStyle='#e5fff8';paint.fill();paint.strokeStyle='#104941';paint.lineWidth=3;paint.stroke()}
 }
 function makeAnchor(pose){const m=pose.transform.matrix,p=pose.transform.position||{x:m[12],y:m[13],z:m[14]};let dx=-m[8],dz=-m[10],n=Math.hypot(dx,dz);if(n<.001){dx=anchor?.forward[0]||0;dz=anchor?.forward[2]||-1;n=Math.hypot(dx,dz)}dx/=n;dz/=n;return {center:[p.x+dx*distance,p.y-.14,p.z+dz*distance],right:[-dz,0,dx],forward:[dx,0,dz]}}
 function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}
 function rayHit(transform){if(!anchor||!transform)return null;const m=transform.matrix,o=[m[12],m[13],m[14]],d=[-m[8],-m[9],-m[10]],n=anchor.forward;const denom=dot(n,d);if(Math.abs(denom)<.0001)return null;const t=dot(n,anchor.center.map((c,i)=>c-o[i]))/denom;if(t<0)return null;const delta=o.map((v,i)=>v+d[i]*t-anchor.center[i]);const u=(.5+dot(delta,anchor.right)/screenW)*W,vv=(.5-delta[1]/screenH)*H;return u>=0&&u<=W&&vv>=0&&vv<=H?{u,v:vv}:null}
 function vertices(){const a=anchor;return new Float32Array([[0,1],[1,1],[0,0],[1,0]].flatMap(([u,v])=>{let x=(u-.5)*screenW,y=(.5-v)*screenH;return [a.center[0]+a.right[0]*x,a.center[1]+y,a.center[2]+a.right[2]*x,u,v]}))}
 function compile(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s}
 function setupGL(){
  const vs=compile(gl.VERTEX_SHADER,'attribute vec3 position;attribute vec2 uv;uniform mat4 projection;uniform mat4 view;varying vec2 tex;void main(){gl_Position=projection*view*vec4(position,1.);tex=uv;}');
  const fs=compile(gl.FRAGMENT_SHADER,'precision mediump float;varying vec2 tex;uniform sampler2D panel;void main(){gl_FragColor=texture2D(panel,tex);}');
  program=gl.createProgram();gl.attachShader(program,vs);gl.attachShader(program,fs);gl.linkProgram(program);gl.deleteShader(vs);gl.deleteShader(fs);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));
  loc={position:gl.getAttribLocation(program,'position'),uv:gl.getAttribLocation(program,'uv'),projection:gl.getUniformLocation(program,'projection'),view:gl.getUniformLocation(program,'view'),panel:gl.getUniformLocation(program,'panel')};
  buffer=gl.createBuffer();texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,W,H,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.disable(gl.CULL_FACE);gl.disable(gl.DEPTH_TEST);gl.clearColor(.027,.042,.069,1);
 }
 function getPointer(frame,source){try{return rayHit(frame.getPose(source.targetRaySpace,reference)?.transform)}catch{return null}}
 function drawFrame(time,frame){
  if(!session)return;frameId=session.requestAnimationFrame(drawFrame);
  try{
  const pose=frame.getViewerPose(reference);if(!pose)return;
  if(!anchor||resetAnchor){anchor=makeAnchor(pose);resetAnchor=false;gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,vertices(),gl.STATIC_DRAW)}
  // The normal window RAF can be suspended by an immersive session. Keep beats,
  // voice prompts and loop boundaries on the headset's RAF instead.
  tickFrame();
  const points=Array.from(session.inputSources,s=>getPointer(frame,s)).filter(Boolean);
  if(time-lastPaint>=32||lastPaint===-Infinity){renderPanel(points);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,surface);lastPaint=time}
  gl.bindFramebuffer(gl.FRAMEBUFFER,layer.framebuffer);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(program);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.enableVertexAttribArray(loc.position);gl.vertexAttribPointer(loc.position,3,gl.FLOAT,false,20,0);gl.enableVertexAttribArray(loc.uv);gl.vertexAttribPointer(loc.uv,2,gl.FLOAT,false,20,12);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);gl.uniform1i(loc.panel,0);
  for(const view of pose.views){const z=layer.getViewport(view);gl.viewport(z.x,z.y,z.width,z.height);gl.uniformMatrix4fv(loc.projection,false,view.projectionMatrix);gl.uniformMatrix4fv(loc.view,false,view.transform.inverse.matrix);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
  }catch(error){const s=session;if(frameId)s.cancelAnimationFrame(frameId);s.end().catch(()=>{}).finally(()=>{if(session===s)cleanup();flat('VR 渲染未能继续')})}
 }
 function choose(e){const p=getPointer(e.frame,e.inputSource),b=hitButton(p);if(!b)return;try{b.action();lastPaint=-Infinity}catch{notify('操作未完成，请再试一次')}}
 function flat(reason){halt();stopSpeech();flatZoom=$('zoom').value;$('zoom').value='wide';body.classList.remove('focus');$('exit').hidden=true;txt('focus','专注全屏');body.classList.add('vr-flat');$('vrBanner').hidden=false;txt('vrStatus',reason+' · 平面大屏模式');requestAnimationFrame(sizeMovie);$('vrExit').focus()}
 function leaveFlat(){halt();capture();if($('zoom').value==='wide'&&flatZoom!==null)$('zoom').value=flatZoom;flatZoom=null;body.classList.remove('vr-flat');$('vrBanner').hidden=true;requestAnimationFrame(sizeMovie);$('vrEnter').focus()}
 function cleanup(){const old=session;session=null;if(old&&frameId)try{old.cancelAnimationFrame(frameId)}catch{};halt();capture();body.classList.remove('xr-active');$('vrEnter').disabled=false;txt('vrEnter','VR练舞');starting=false;anchor=null;reference=null;layer=null;frameId=0;lastPaint=-Infinity;if(gl){if(texture)gl.deleteTexture(texture);if(buffer)gl.deleteBuffer(buffer);if(program)gl.deleteProgram(program)}gl=null;texture=null;buffer=null;program=null;loc=null;requestAnimationFrame(sizeMovie)}
 async function enter(){
  if(starting||session)return;
  if(!window.isSecureContext||!navigator.xr||supported===false||!window.XRWebGLLayer){flat('此浏览器未提供沉浸式 WebXR');return}
  starting=true;$('vrEnter').disabled=true;txt('vrEnter','进入中…');halt();stopSpeech();audioInit();let s=null;
  try{
   // Must be called directly from the user's click, not after an awaited capability check.
   s=await navigator.xr.requestSession('immersive-vr',{optionalFeatures:['local-floor']});session=s;body.classList.add('xr-active');
   s.addEventListener('end',cleanup,{once:true});s.addEventListener('select',choose);s.addEventListener('visibilitychange',()=>{if(s.visibilityState!=='visible'){halt();capture()}});
   const canvasGL=document.createElement('canvas');canvasGL.width=1280;canvasGL.height=800;gl=canvasGL.getContext('webgl',{xrCompatible:true,alpha:false,antialias:false});if(!gl)throw Error('WebGL unavailable');
   canvasGL.addEventListener('webglcontextlost',e=>{e.preventDefault();if(session)session.end().catch(cleanup)});
   if(gl.makeXRCompatible)await gl.makeXRCompatible();if(session!==s)return;
   layer=new XRWebGLLayer(s,gl,{alpha:false,antialias:false});s.updateRenderState({baseLayer:layer,depthNear:.1,depthFar:30});
   try{reference=await s.requestReferenceSpace('local-floor')}catch{reference=await s.requestReferenceSpace('local')}
   if(session!==s)return;setupGL();anchor=null;resetAnchor=false;lastPaint=-Infinity;starting=false;frameId=s.requestAnimationFrame(drawFrame);
  }catch(error){if(s)try{await s.end()}catch{};cleanup();flat('沉浸模式未能开启（设备、权限或浏览器限制）')}
 }
 function init(){
  on('vrEnter',enter);on('vrExit',leaveFlat);document.addEventListener('keydown',e=>{if(e.key==='Escape'&&body.classList.contains('vr-flat'))leaveFlat()});
  if(navigator.xr&&window.isSecureContext&&typeof navigator.xr.isSessionSupported==='function'){navigator.xr.isSessionSupported('immersive-vr').then(ok=>{supported=ok;$('vrEnter').title=ok?'进入沉浸式 VR 固定大屏（先清理身边空间）':'沉浸式不可用，打开平面大屏'}).catch(()=>{supported=false})}else supported=false;
 }
 return {init};
})();

distribution.bootstrap();vrStudio.init();
