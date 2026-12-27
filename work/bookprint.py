from book import *
def contents(i,gs):
 h='按时间找动作　·　上' if i==7 else '按时间找动作　·　下'
 d='起势到第二遍副歌　/　A0 至 F5' if i==7 else '桥段到收尾　/　G1 至 K4 和补段'
 block=head(h,d)
 block+='<div class="index hdr"><i>编号</i><i>动作</i><i>08 起点</i><i>全长起点</i><i>记住前半句</i><i>页</i></div>'
 for g in gs:
  code=g['code'];t=g['clock'] if g['main'] else '补段'
  word=g['phrase'].split('｜')[0];cls='' if g['main'] else 'otherpage'
  block+=f'''<a class="index {cls}" href="#{code}"><span class="chapter">{code}</span><span class="name">{g['title']}</span><span class="mark">{t}</span><span class="mark">{stamp(g['start'])}</span><span class="q">{word}</span><span class="folio">{pageof[code]:02d}</span></a>'''
 if i==7:
  block+='<div class="hotbox"><b>查时间</b>　左列按 08 的播放进度，右列按全长镜面画面。两者相差 25 秒。短版只用 A0 到 C5，再接 D1 第一拍的框头。点任意一行直达该句。</div>'
 else:
  block+='<div class="indexnote">粉色为无原声补段。P0 至 P4 在 A0 之前，L1 至 L5 接在 K4 之后。点任意一行查动作。</div>'
 return page(i,'toc' if i==7 else 'toc2','06　/　动作索引',d,block)
def movement(g):
 code=g['code'];n=pageof[code];t1=stamp(g['start']);t2=stamp(g['end']);rg=g['rows'];L=len(rg)
 tone='pink' if code[0] in 'CFK' else ('gold' if not g['main'] else '')
 clock=f'<b>08　 {g["clock"]} – {g["finish"]}</b><br>全长　{t1} – {t2}' if g['main'] else f'<b>全长　{t1} – {t2}</b><br>画面补段　/　无原声'
 block=f'''<div class="bighead"><span class="code">{code}</span><h1>{g['title']}</h1><div class="clocks">{clock}</div></div>
 <div class="phrase"><b>跟着念</b><strong>{g['phrase']}</strong><span>{L} 拍</span></div>
 <div class="hint"><b>抓重点</b><span>{g['tip']}</span></div>
 <div class="tablehead"><span>{"08 时间" if g['main'] else "全长时间"}</span><span>主拍</span><span>&amp; 后半拍</span><span>动作顺序　 /　 脚步与重心、手位、视线和表情</span></div>'''
 for r in rg:
  clock=stamp(r['t']-25*g['main'])
  block+=f'''<article class="beat"><div class="number"><b>{r['num']}</b><span>{clock}</span></div>{pic(r['s1'])}{pic(r['s2'])}<div class="cues"><h3>{r['a']}<span>→</span><small>&amp;</small>{r['b']}</h3><p><b>脚步</b>{r['feet']}</p><p><b>手位</b>{r['arms']}</p><p><b>神态</b>{r['face']}</p></div></article>'''
 block+=f'<div class="easier"><b>简化跳法</b><span>{g["easy"]}</span></div>'
 j=g['index'] if 'index' in g else numbers[code]
 prev=groups[j-1] if j>0 else None; nxt=groups[j+1] if j+1<len(groups) else None
 if L<8:
  block+='<div class="transitions"><h2>把前后两句接起来</h2><div class="twocol">'
  for k,x in enumerate([prev,nxt]):
   cue=x['rows'][0 if k else -1];key=x['code'];z='接下来' if k else '从这里接';q=cue['s1' if k else 's2'];desc=cue['feet'] if k else cue['arms']
   if code=='A0' and not k:desc='从 08 开始跳就直接摆好起势，不用先跳补段。'
   if code=='K4' and k:desc='用 04B 演出到此定格。想接原编动作再跳 L1。'
   if key in ['C1','K1','F1']:q=cue['s2']
   block+=f'<a href="#{key}" class="transition">{pic(q)}<div><b>{z}　{key}</b><p>{x["title"]}<br>{desc}</p></div></a>'
  block+='</div></div>'
  extra={
    'A0':('音乐响之前就要站好','先伸左脚跟、抬脚尖，重量留给右脚。跟着四下应援把动作落在每拍后半。第四拍双手框脸后，马上把左臂沿着斜线伸出去，右掌落到眼前。'),
    'B3':('这一句只有五拍','在练习室里单点“副歌一”时，会把第 5 拍当作预备的“八”。这一拍右手先起，白光退时双臂已成高 V。唱到第 2 拍后半，右鞋才第一次抬起。'),
    'H4':('鞠躬不是整段结束','抬头后先用右手靠脸，等画面里绿色方块散开。双手摊到两侧，往左前方轻俯，再把右拳往上送。长版还有 I、J 和 K 三段。'),
    'K3':('最后一个低扫','手从右边嘴角起，横到左边，再贴着膝前向右送。左腿推地，把身体推回右腿上方。右手上挑时就要准备让左脚离地。'),
    'K4':('用长版音乐时在这里收尾','最后一拍，右臂从侧边往上绕。后半拍两肘朝外，指尖都向上，眼睛抬起来看前方。保持两拍，等尾音落下再松手。')}
  if code in extra:
   h,d=extra[code];block+=f'<div class="addition"><h2>{h}</h2><p>{d}</p></div>'
 section='镜面舞谱　/　'+g['part']
 nav='　　 '.join([jump('toc' if n<=35 else 'toc2','返回索引'),jump('card','短版速记'),jump(prev['code'],'上一句 '+prev['code']) if prev else '',jump(nxt['code'],'下一句 '+nxt['code']) if nxt else jump('book','回到首页')])
 return page(n,code,section,'画面左边跟左，右边跟右　·　& 读作“和”',block,nav,tone)
def bookHTML():
 sections=parts()+[contents(7,order[:27]),contents(8,order[27:])]+[movement(g) for g in order]
 assert len(sections)==62
 css=(W/'book.css').read_text(encoding='utf8')
 s='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>辉夜 · 我喜欢我自己　元旦逐拍舞谱</title><style>'+css+'</style></head><body>'+join(sections)+'</body></html>'
 (W/'book.html').write_text(s,encoding='utf8')
def printbook():
 bookHTML()
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True,args=['--disable-extensions'])
  pg=b.new_page(viewport={'width':950,'height':1290},device_scale_factor=1)
  pg.emulate_media(media='print')
  pg.goto((W/'book.html').resolve().as_uri(),wait_until='load')
  pg.evaluate('()=>document.fonts.ready')
  status=pg.evaluate("""()=>{const bad=[];let spaces=[];let img=0;let ids=[...document.querySelectorAll('.page')].map(x=>x.id);
  for(let node of document.querySelectorAll('.page')){
    const m=node.querySelector('main'),f=node.querySelector('.foot');
    const margin=(f.getBoundingClientRect().top-m.getBoundingClientRect().bottom)*25.4/96;
    spaces.push([node.id,Number(margin.toFixed(1))]);
    for(let a of node.querySelectorAll('a')){if(a.hash&& !ids.includes(a.hash.slice(1)))bad.push(['url',a.hash])}
    for(let a of node.querySelectorAll('img')){img++;if(!a.complete||a.naturalWidth<300)bad.push(['img',a.src])}
    for(let a of node.querySelectorAll('main,section,article,div,.cues p,.index span,.cuecard span,h1,h2,.hint,.route')){
     if(a.clientWidth<1)continue;
     if(a.scrollWidth>a.clientWidth+3||a.scrollHeight>a.clientHeight+3)bad.push([node.id,a.className,a.scrollWidth-a.clientWidth,a.scrollHeight-a.clientHeight,a.textContent.slice(0,18)])
    }
  }
  return {spaces,bad,img}
  }""")
  (W/'bookcheck.json').write_text(json.dumps(status,ensure_ascii=False),encoding='utf8')
  print('space mm',status['spaces'][:9],sorted(status['spaces'],key=lambda a:a[1])[:6],flush=True)
  print('bad',len(status['bad']),status['bad'][:10],'images',status['img'],flush=True)
  if 'measure' not in sys.argv:
   path=W/'proof.pdf'
   pg.pdf(path=str(path),print_background=True,prefer_css_page_size=True,tagged=True,outline=True,display_header_footer=False,margin=dict(top='0',right='0',bottom='0',left='0'))
   print(path,path.stat().st_size,flush=True)
  b.close()
if __name__=='__main__':printbook()
