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
 if(player.error){stopSpeech('请把 coach.m4a 放回练习室素材文件夹');return}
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
  if(player.error){stopSpeech('请检查练习室素材中的讲解文件');return}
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
