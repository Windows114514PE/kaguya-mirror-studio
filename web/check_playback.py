"""Run against a local web/serve.py URL. Requires Playwright and Chrome."""
import os, sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765/'
chrome = os.environ.get('CHROME_PATH', r'C:\Program Files\Google\Chrome\Application\chrome.exe')
ready = 'loaded && !v.seeking && v.readyState>=2'

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, executable_path=chrome)
    ctx = browser.new_context(viewport={'width':1440,'height':900})
    page = ctx.new_page()
    page.set_default_timeout(30000)
    errors, requests = [], []
    page.on('pageerror',lambda e: errors.append(str(e)))
    def video(route):
        requests.append(route.request.headers.get('range'))
        if len(requests)==1:
            route.fulfill(status=200, content_type='video/mp4', body=b'incomplete')
        elif len(requests)==2:
            route.continue_()
        else:
            route.abort()
    page.route('**/media/dance.mp4',video)
    page.goto(url)
    page.wait_for_selector('#error')
    assert page.is_disabled('#play') and not page.evaluate('v.src')
    page.click('#retry')
    page.wait_for_function(ready)
    assert page.evaluate("v.currentSrc.startsWith('blob:')")
    page.wait_for_function("async()=> (await (await caches.open('kaguya-videos-v1')).keys()).length>0")
    page.reload()
    page.wait_for_function(ready)
    assert requests==[None,None], requests
    page.click('[data-file="short.mp4"]')
    page.wait_for_function("document.querySelector('#preview video')?.readyState>=2")
    assert page.evaluate("document.querySelector('#preview video').src.startsWith('blob:')")
    page.click('#extras .close')
    ctx.set_offline(True)
    page.evaluate("()=>{toTime(180);$('withIntro').checked=false}")
    page.wait_for_function(ready+' && v.currentTime>=179.9')
    page.keyboard.press('f')
    page.wait_for_selector('#toggleCoach')
    width = page.locator('#movie').bounding_box()['width']
    page.click('#play')
    page.wait_for_function('running && v.currentTime>180.1')
    page.click('#toggleCoach')
    assert page.is_hidden('#coach') and page.evaluate('running && !v.paused')
    assert page.locator('#movie').bounding_box()['width']>width
    page.keyboard.press('h')
    assert page.is_visible('#coach')
    page.keyboard.press('h')
    page.click('#exit')
    assert page.is_visible('#coach') and page.is_hidden('#toggleCoach')
    page.wait_for_function('!document.fullscreenElement')
    page.set_viewport_size({'width':390,'height':844})
    page.click('#focus')
    assert page.is_hidden('#coach')
    page.set_viewport_size({'width':667,'height':375})
    page.wait_for_function("$('deck').getBoundingClientRect().bottom <= innerHeight+1")
    assert page.evaluate("$('stage').scrollWidth <= innerWidth+1")
    page.click('#toggleCoach')
    assert page.is_visible('#coach')
    page.click('#exit')
    assert not errors,errors
    assert len(requests)==2
    print('Short download, retry, persistent cache, preview, offline seek and fullscreen controls passed.')
    browser.close()
