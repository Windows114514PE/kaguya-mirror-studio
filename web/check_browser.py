"""Optional end-to-end browser test with Playwright. Accepts a file path or an HTTP(S) URL."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,shutil,time,json
target=sys.argv[1]
offline=not target.startswith(('http:','https:'))
url=Path(target).resolve().as_uri() if offline else target
snap=Path(sys.argv[2]) if len(sys.argv)>2 else None
home=Path(__file__).resolve().parent.parent
commandline=os.environ.get('CHROME_PATH',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
def report(*args):print(*args,flush=True)
def run(pw):
    browser=pw.chromium.launch(headless=True,executable_path=commandline if Path(commandline).is_file() else None)
    context=browser.new_context(viewport={'width':1440,'height':910},accept_downloads=True,offline=offline)
    if offline:context.set_offline(True)
    requests=[];errors=[];bad=[]
    p=context.new_page()
    p.on('request',lambda r:requests.append(r.url[:120]))
    p.on('pageerror',lambda e:errors.append(str(e)[:150]))
    p.on('response',lambda r:bad.append(str(r.status)+' '+r.url[:150]) if r.status>=400 else None)
    p.on('console',lambda s:report('console',s.type,s.text[:110]) if s.type in ('error','warning') else None)
    p.set_default_timeout(24000)
    t=time.time()
    p.goto(url,wait_until='domcontentloaded',timeout=160000)
    report('DOM ready in',round(time.time()-t,2),'s',errors[:4],bad[:4])
    report(p.evaluate('''()=>[document.getElementById('packState').innerText,film.readyState,film.currentTime,film.videoWidth,narrator.duration,film.error?.message,document.querySelector('#title').textContent,document.querySelectorAll('[data-file]:disabled').length]'''))
    p.wait_for_function('window.film.readyState>=2 && !film.seeking && window.narrator.readyState>=1 && !document.querySelector("#play").disabled',timeout=125000)
    p.wait_for_function('Array.from(document.querySelectorAll("#rows img")).every(i=>i.naturalWidth>0)')
    report('Ready',round(time.time()-t,2),'s',p.evaluate('()=>[v.currentTime,v.duration,v.playbackRate,player.duration,G.length,rows.length,Object.keys(pics).length,Object.keys(call.all).length]'))
    assert p.evaluate('()=>v.videoWidth===1280 && Math.abs(v.currentTime-25)<.06 && G.length===54&&rows.length===410')
    def photo(label):
        if snap:p.screenshot(path=str(snap)+label+'.jpg',quality=87,type='jpeg')
    def click(s):p.locator(s).first.click()
    photo('start')
    click('#share');assert p.locator('#shareLink').input_value().endswith('#A0');click('#sharing .close')
    p.evaluate("()=>location.hash='C1'");p.wait_for_function("activeG.code==='C1'&&!v.seeking")
    click('#tools');p.select_option('#joint','both');p.select_option('#zoom','foot')
    p.locator('#withIntro').uncheck();click('#frameMore');p.wait_for_function('!v.seeking')
    p.select_option('#zoom','all');click('#tools');click('[data-speed=".5"]');click('#one')
    click('#play');p.wait_for_function('!v.paused&&v.currentTime>start+.12')
    click('#play');report('half speed',p.evaluate("()=>[v.currentTime,activeG.code,speed,loop,sel,v.paused,canvas.style.display]"))
    click('#lecture');p.wait_for_function('player.currentTime>0 && !player.paused && !player.seeking',timeout=60000)
    p.select_option('#listenTo','1');p.wait_for_function('stageIndex===1 && !player.paused && !player.seeking',timeout=60000)
    report('voice',p.evaluate('()=>[stageIndex,player.currentTime,player.readyState,spot.group.code]'))
    click('#lightbox .close')
    click('#mastered');assert p.locator('#doneTag').inner_text()=='已掌握 1 / 44';click('#mastered')
    for label in ['P0','A4','B2','C1','D1','F5','G3','K4','L5','A0']:
        p.evaluate("c=>goGroup(by[c],false)",label)
        p.wait_for_function("!v.seeking && v.readyState>=2",timeout=65000)
        assert p.evaluate("a=>Math.abs(v.currentTime-by[a].start)<.08",label), label
    report('Seeks OK')
    if offline:
        result=p.evaluate('''async()=>{const result=await Promise.all(Object.values(pics).map(async encoded=>{let i=new Image();i.src="data:image/webp;base64,"+encoded;await i.decode();return i.naturalWidth===480&&i.naturalHeight===480}));return result.filter(Boolean).length}''')
        assert result==820
        report('Decoded all',result,'photos')
    p.evaluate("()=>window.scrollTo({top:document.body.scrollHeight,behavior:'instant'})")
    p.wait_for_timeout(180);photo('library')
    for item in p.locator('[data-file]').all():
        key=item.get_attribute('data-file')
        assert not item.is_disabled(),key
        item.click()
        if key.endswith(('.mp3','.mp4')):
            p.wait_for_function("()=>{const m=document.querySelector('#preview video,#preview audio');return m&&m.readyState>=2&&m.currentTime>.025}",timeout=65000)
            info=p.evaluate("()=>{const m=document.querySelector('#preview video,#preview audio');return [m.duration,m.videoWidth||0]}")
        elif key.endswith('.png'):
            p.wait_for_function("document.querySelector('#preview img').naturalWidth>0");info='image'
        else:
            assert p.locator('#preview a').count()==1
            info='PDF'
        report('extra',key,info)
        if key=='short.mp3':
            with p.expect_download() as infoSave:click('#fileSave')
            dl=infoSave.value
            assert dl.path().stat().st_size==2494284
        click('#extras .close')
    click('[data-route="cut"]')
    for width in [1440,1024,820,768,430,390,360,320]:
        p.set_viewport_size({'width':width,'height':850})
        p.evaluate("()=>window.scrollTo({top:0,behavior:'instant'})")
        p.wait_for_timeout(100)
        ow=p.evaluate("()=>[document.documentElement.scrollWidth-innerWidth,Array.from(document.querySelectorAll('.brand,.view,.ctrl,.move,#coach,#deck,.sectionTitle')).filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>e.id||e.className)]")
        report(width,ow)
        assert ow[0]<2
        if width in (390,320,820):photo(str(width))
    report('requests',len(requests),'js',errors[:5],'http',bad[:5])
    if offline:
        # Chrome's built-in PDF viewer appears as a chrome-extension: document.
        nonblob=[r for r in requests if not r.startswith(('data:','blob:','chrome-extension://mhjfbmdgcfjbbpaeojofohoefgiehjai/'))]
        report('Non-embedded requests',len(nonblob))
        assert nonblob==[url[:120]],nonblob[:6]
    assert not errors and not bad
    browser.close()
with sync_playwright() as pw:run(pw)
