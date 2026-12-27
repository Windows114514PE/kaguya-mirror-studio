from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18765/'
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
 for width in [320,375,390,430]:
  context=browser.new_context(viewport={'width':width,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
  p=context.new_page();p.goto(url);p.wait_for_function('loaded&&!v.seeking&&v.readyState>=2')
  result=p.evaluate("()=>{let box=id=>{let r=document.getElementById(id).getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,b:r.bottom}};return {overflow:document.documentElement.scrollWidth-innerWidth,movie:box('movie'),deck:box('deck'),coach:box('coach'),targets:['play','again','prev','next','loop','one','prevG','nextG'].map(id=>({id,...box(id)}))}}")
  print(width,result,flush=True)
  assert result['overflow']<=1
  assert result['deck']['b']<=result['coach']['y']+1,'controls should precede long explanations'
  assert all(x['h']>=44 and x['w']>=44 for x in result['targets']), 'touch targets too small'
  assert result['deck']['b']<800,'main controls should be visible on portrait screen'
  p.locator('#nextG').tap();p.wait_for_function("activeG.code==='A1'&&!v.seeking")
  p.locator('#prevG').tap();p.wait_for_function("activeG.code==='A0'&&!v.seeking")
  p.locator('[data-speed=".5"]').tap();assert p.evaluate('speed')==.5
  p.locator('#one').tap();assert p.evaluate('loop&&sel==="single"')
  p.locator('#play').tap();p.wait_for_function('running');p.locator('#play').tap();assert p.evaluate('!running')
  p.evaluate('scrollTo(0,0)');p.screenshot(path=f'work/mobile-finish-{width}.png')
  context.close()
 browser.close()
print('Portrait touch controls verified at all four widths.')
