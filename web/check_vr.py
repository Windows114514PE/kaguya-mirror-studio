"""Local-only VR fallback and immersive controller simulation; not headset certification."""
import sys,base64,time
from pathlib import Path
from playwright.sync_api import sync_playwright
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18765/'
folder=Path(sys.argv[2]) if len(sys.argv)>2 else Path('.')
mock=r"""
(()=>{
 const identity=()=>new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
 const projection=new Float32Array([1.15,0,0,0,0,1.15,0,0,0,0,-1.002,-1,0,0,-.2002,0]);
 const ref={};let aimed={matrix:identity()};
 const target={};let width=1280,height=800;let session;
 class Session extends EventTarget{
   constructor(){super();this.inputSources=[{targetRaySpace:target,handedness:'left',targetRayMode:'tracked-pointer'}];this.renderState={};this.visibilityState='visible';this.active=true;this.frames=0;this.cancels=0;}
   async requestReferenceSpace(){return ref}
   updateRenderState({baseLayer}){this.renderState.baseLayer=baseLayer}
   requestAnimationFrame(cb){return window.requestAnimationFrame(t=>{if(!this.active)return;this.frames++;cb(t,frame)})}
   cancelAnimationFrame(id){window.cancelAnimationFrame(id);this.cancels++}
   async end(){this.active=false;this.dispatchEvent(new Event('end'))}
 }
 const pose={transform:{matrix:identity(),position:{x:0,y:0,z:0}},views:[{projectionMatrix:projection,transform:{inverse:{matrix:identity()}}}]};
 const frame={getViewerPose:()=>pose,getPose:space=>space===target?{transform:aimed}:null};
 Object.defineProperty(navigator,'xr',{configurable:true,value:{isSessionSupported:async()=>true,requestSession:async(type)=>{if(type!=='immersive-vr')throw Error('wrong mode');session=new Session();return session}}});
 window.XRWebGLLayer=class{constructor(s,gl){this.framebuffer=null;this.framebufferWidth=width;this.framebufferHeight=height;gl.canvas.width=width;gl.canvas.height=height;}getViewport(){return {x:0,y:0,width,height}}};
 // WebXR-compatible context is simulated; exercise real WebGL shader and texture draws.
 WebGLRenderingContext.prototype.makeXRCompatible=async()=>{};
 if(window.WebGL2RenderingContext)WebGL2RenderingContext.prototype.makeXRCompatible=async()=>{};
 let drawCalls=0,glErrors=[];const origDraw=WebGLRenderingContext.prototype.drawArrays;WebGLRenderingContext.prototype.drawArrays=function(...args){origDraw.apply(this,args);drawCalls++;const err=this.getError();if(err)glErrors.push(err)};
 window.mockXR={get drawCalls(){return drawCalls},get glErrors(){return glErrors},get frames(){return session?.frames||0},aim(u,v){const x=(u/1280-.5)*3.6,y=-.14+(.5-v/800)*2.25,z=-2.8;let n=Math.hypot(x,y,z);let m=identity();m[8]=-x/n;m[9]=-y/n;m[10]=-z/n;aimed={matrix:m};},select(){let e=new Event('select');Object.defineProperties(e,{inputSource:{value:session.inputSources[0]},frame:{value:frame}});session.dispatchEvent(e)},end:()=>session.end()};
})();
"""
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1440,'height':900});p.add_init_script("Object.defineProperty(navigator,'xr',{value:undefined,configurable:true})")
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);p.wait_for_function('loaded&&!v.seeking&&v.readyState>=2');p.locator('#vrEnter').click();p.wait_for_function("document.body.classList.contains('vr-flat')")
 assert '平面' in p.locator('#vrStatus').inner_text();assert p.evaluate("document.getElementById('zoom').value==='wide'");p.locator('[data-speed=".5"]').click();assert p.evaluate('speed')==.5;p.locator('#nextG').click();p.wait_for_function("activeG.code==='A1'&&!v.seeking");p.locator('#one').click();assert p.evaluate('loop&&sel==="single"');p.screenshot(path=str(folder/'vr-flat.png'));p.locator('#vrExit').click();assert not p.evaluate("document.body.classList.contains('vr-flat')");assert not errors,errors;p.close();print('No-XR fallback controls and exit pass.',flush=True)
 p=b.new_page(viewport={'width':1440,'height':900});p.add_init_script(mock);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);p.wait_for_function('loaded&&!v.seeking&&v.readyState>=2');p.locator('#vrEnter').click();p.wait_for_function("document.body.classList.contains('xr-active')&&mockXR.frames>=5&&mockXR.drawCalls>=4");assert p.evaluate('mockXR.glErrors.length===0');p.wait_for_function("document.getElementById('vrSurface').getContext('2d').getImageData(0,0,1,1).data[3]===255")
 def trigger(x,y):
  p.evaluate('(a)=>{mockXR.aim(...a);mockXR.select()}',[x,y]);p.wait_for_timeout(150)
 trigger(555,585);p.wait_for_function("activeG.code==='A1'&&!v.seeking")
 trigger(110,585);p.wait_for_function("activeG.code==='A0'&&!v.seeking")
 trigger(110,663);assert p.evaluate('speed')==.5
 trigger(950,585);assert p.evaluate('loop&&sel==="single"')
 p.evaluate("document.getElementById('withIntro').checked=false")
 trigger(330,585);p.wait_for_function('running&&v.currentTime>start+.06');p.evaluate('v.currentTime=stop-.05');p.wait_for_function('round>=2&&running');trigger(330,585);assert p.evaluate('!running');assert p.evaluate('mockXR.glErrors.length===0')
 data=p.evaluate("document.getElementById('vrSurface').toDataURL('image/png')");(folder/'vr-panel.png').write_bytes(base64.b64decode(data.split(',')[1]));trigger(1150,663);p.wait_for_function("!document.body.classList.contains('xr-active')")
 assert not errors,errors;print('Simulated WebXR session, real WebGL rendering, left controller rays, playback, loop, speed and exit pass.',flush=True)
 p.close()
 p=b.new_page(viewport={'width':390,'height':844});p.add_init_script("Object.defineProperty(navigator,'xr',{value:{isSessionSupported:async()=>true,requestSession:async()=>{throw Error('denied')}},configurable:true});window.XRWebGLLayer=class{}");p.goto(url);p.wait_for_function('loaded&&!v.seeking&&v.readyState>=2');p.locator('#vrEnter').click();p.wait_for_function("document.body.classList.contains('vr-flat')");assert '未能开启' in p.locator('#vrStatus').inner_text();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.locator('#vrExit').click();assert not p.evaluate("document.body.classList.contains('vr-flat')");print('Denied session falls back and exits on narrow viewport.',flush=True)
 b.close()
