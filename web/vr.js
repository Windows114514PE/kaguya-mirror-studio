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
