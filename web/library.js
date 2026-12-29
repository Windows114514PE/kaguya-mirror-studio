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
