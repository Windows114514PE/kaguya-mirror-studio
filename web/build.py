"""Build the public website and a single offline document from the checked-in media."""
from __future__ import annotations
from pathlib import Path
from base64 import b64encode
from html import escape
import argparse,json,re,os,shutil
APP=Path(__file__).resolve().parent
ROOT=APP.parent
W=ROOT/'work'
DOCS=ROOT/'docs'
MEDIA=DOCS/'media'
GITHUB='https://github.com/Windows114514PE/kaguya-mirror-studio'
HOME='https://windows114514pe.github.io/kaguya-mirror-studio/'
DOWNLOAD=GITHUB+'/releases/latest'
FILES=[
 ('副歌与整段','按需选练',[
 ('chorus.mp4','副歌三遍','02:08','06-副歌三遍','第一遍只走脚，第二遍加手，最后跟原速。'),
 ('slow.mp4','全段慢练','0.65 倍','02-全段慢练','原片有声段。四拍预备，默认音乐和中文数拍。'),
 ('guide.pdf','逐拍图解','62 页','03-辉夜逐拍舞谱','第 3 页练副歌，第 7、8 页按时间查动作。'),
 ('prompt.mp3','短版听口令','01:05','07-短版听口令','提前数四拍，闭屏练习时也可以跟动作。')]),
 ('短版','01:02.30',[
 ('short.mp4','原速彩排','四拍预备','05-短版彩排','先摆好起势，听完四拍再开始。'),
 ('short.mp3','上台音乐','无数拍','04-元旦上台短版','开播前摆好起势。第一遍副歌后框头定格。'),
 ('short.png','手机速记','竖图','03A-短版上台速记','从 A0 到第一遍副歌，最后接 D1 框头。')]),
 ('长版','03:26.55',[
 ('long.mp4','原速彩排','四拍预备','05B-长版彩排','默认预备四拍后进原声。支持切音轨的播放器还可选动作口令或数拍。'),
 ('long.mp3','上台音乐','无数拍','04B-元旦上台长版','从 A0 到 K4，框头定格。收尾用了同一段录音前面的副歌尾音。'),
 ('long.png','手机速记','竖图','03B-长版上台速记','从主歌到尾副歌，低位段注意保留层次。')])]
PRIMARY=['dance.mp4','coach.m4a']
ATTACHMENTS=[f[0] for _,_,items in FILES for f in items]
ORDER=PRIMARY+[n for n in ATTACHMENTS if n!='slow.mp4']+['slow.mp4']
def read(f):return f.read_text(encoding='utf8')
def encode(b):return b64encode(b).decode('ascii')
def js(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def resource_cards():
    html=''
    for head,sub,items in FILES:
        html+=f'<section><h3>{head}<small>{sub}</small></h3>'
        for name,label,detail,stem,hint in items:
            headline=(head+' · ' if head!='副歌与整段' else '')+label
            save=stem+Path(name).suffix
            html+=f'<button type="button" disabled aria-busy="true" data-file="{name}" data-title="{headline}" data-hint="{hint}" data-save="{save}"><span>{label}</span><small>{detail}</small></button>'
        html+='</section>'
    return html
def check():
    for name in ORDER:assert (MEDIA/name).is_file(),name
    groups=json.loads(read(W/'data.json'))
    keys={str(r[tag]) for g in groups for r in g['rows'] for tag in ['s1','s2']}
    assert len(keys)==820 and keys=={f.stem for f in (MEDIA/'p').glob('*.webp')}
    return sorted(keys,key=int)
def get_template(standalone,hosted_media=None):
    keys=check()
    images=({n:encode((MEDIA/'p'/(n+'.webp')).read_bytes()) for n in keys} if standalone else {})
    style=read(W/'studio.css')+'\n'+read(APP/'portable.css')
    runtime='\n'.join(read(APP/file) for file in ['library.js','app.js','controls.js','narration.js','vr.js'])+'\ndistribution.bootstrap();vrStudio.init();\n'
    voice=json.loads(read(W/'calls.json'))
    if standalone:
        style='<style>'+style+'</style>'
        script='<script>\n'+runtime+'</script>'
    else:
        assets=DOCS/'assets'
        assets.mkdir(parents=True,exist_ok=True)
        (assets/'studio.css').write_text(style,encoding='utf8',newline='\n')
        (assets/'studio.js').write_text(runtime,encoding='utf8',newline='\n')
        # Keep initial interaction responsive while the rest of the 150 calls load.
        ready={k for group in ['A0','A1','B3','C1','P0','L1'] for k in voice['cue'][group]}
        late={k:v for k,v in voice['all'].items() if k not in ready}
        voice['all']={k:v for k,v in voice['all'].items() if k in ready}
        (assets/'commands.js').write_text('Object.assign(call.all,'+js(late)+');\n',encoding='utf8',newline='\n')
        style='<link rel="stylesheet" href="assets/studio.css?v=1.1.0">'
        script='<script src="assets/studio.js?v=1.1.0"></script>'
    cfg={'kind':'offline' if standalone else 'online','home':HOME,'total':sum((MEDIA/n).stat().st_size for n in ORDER),'dance':(MEDIA/'dance.mp4').stat().st_size,'resources':hosted_media or {}}
    if not standalone:
        cfg['videos']={n:(MEDIA/n).stat().st_size for n in ORDER if n.endswith('.mp4')}
    edition='<script type="application/json" id="edition">'+js(cfg)+'</script>'
    icon='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="13" fill="#87eed3"/><path d="M25 8a13 13 0 1 0 7 19A13 13 0 0 1 25 8Z" fill="#111b2b"/></svg>'
    values={
      'ICON':'data:image/svg+xml;base64,'+encode(icon.encode()),'POSTER':'data:image/webp;base64,'+encode((APP/'first.webp').read_bytes()),
      'QR':'data:image/png;base64,'+encode((APP/'qr.png').read_bytes()),
      'WAIT':'正在展开示范…' if standalone else '正在载入镜面示范…',
      'ERROR':'请确认 HTML 下载完整，再用 Chrome 或 Edge 打开。' if standalone else '请确认网络连接后重试。也可以先看下方的分拍图解。',
      'STATE':'载入配套内容…' if standalone else '点击预览或保存',
      'ONLINE':HOME,'RESOURCES':resource_cards(),'STYLE':style,
      'FOOT':('单文件版 · 排练无需联网。' if standalone else '<a href="'+DOWNLOAD+'" rel="noreferrer noopener" target="_blank">下载离线版</a>'),
      'THUMBS':js(images),'CALLS':js(voice),'SCRIPT':edition+'\n'+script,
      **{k:js(json.loads(read(W/v))) for k,v in [('NARRATION','narration.json'),('DATA','data.json'),('VOICE','voices.json'),('POINTS','points.json')]}}
    html=re.sub(r'__([A-Z]+)__',lambda m:values.get(m[1],m[0]),read(APP/'index.template'))
    assert not any(tag in html for tag in ['练习室素材/','type="file"','file:///','C:\\Users','mirror.mp4'])
    return html
def online():
    html=get_template(False).replace('__PAYLOAD__','')
    (DOCS/'index.html').write_text(html,encoding='utf8',newline='\n')
    (DOCS/'.nojekyll').write_text('',encoding='utf8')
    print('Website',DOCS/'index.html',len(html.encode()),flush=True)
def bundle(target):
    target.parent.mkdir(exist_ok=True,parents=True)
    front,end=get_template(True).split('__PAYLOAD__')
    dest=target.with_suffix('.building')
    block=768*1024
    with dest.open('wb') as out:
        out.write(front.encode('utf8'))
        for name in ORDER:
            path=MEDIA/name
            with path.open('rb') as f:
                size=path.stat().st_size
                while chunk:=f.read(block):
                    out.write(b'<script type="application/octet-stream">')
                    out.write(b64encode(chunk))
                    done='true' if f.tell()==size else 'false'
                    out.write(f'</script><script>distribution.receivePart("{name}",{done})</script>\n'.encode('ascii'))
        out.write(end.encode('utf8'))
    os.replace(dest,target)
    print('Offline',target,target.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--offline',type=Path,help='Write a standalone HTML file to this path as well.')
    args=p.parse_args()
    online()
    if args.offline:bundle(args.offline)
