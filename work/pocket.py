from book import *
base='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{margin:0;font:500 35px/1.45 "Microsoft YaHei UI","Noto Sans SC",sans-serif;color:#fff;background:#0b1425}
article{width:1080px;height:2250px;position:relative;padding:58px 50px;background:linear-gradient(160deg,#172a40 0%,#0c1628 62%)}
.eyebrow,.head,footer,.strip,.t{display:flex;align-items:center;justify-content:space-between}
.eyebrow{color:#91efd4;font-size:30px;font-weight:bold;letter-spacing:2.8px;border-bottom:2px solid #365067;padding-bottom:22px}
.eyebrow i{font:600 30px Arial;letter-spacing:2px;color:#bec9df}
h1,h2,p,figure{margin:0}h1{font-size:75px;line-height:1.26;letter-spacing:2px;margin:26px 0 18px}
.head b{color:#8eefd4;font:700 52px Consolas;letter-spacing:-1px}
.intro{font-size:35px;color:#d9e4f3;margin:2px 0 26px}figure{width:31.9%;position:relative;overflow:hidden;border-radius:20px;background:#1b3046}
img{display:block;width:100%;aspect-ratio:1;object-fit:cover}
figcaption{font-size:32px;font-weight:bold;text-align:center;padding:14px 0 17px;font-weight:700}
.menu{margin:26px 0 32px}section{display:grid;align-items:center;grid-template-columns:94px 188px 1fr;gap:8px;height:82px;border-bottom:2px solid #2c4055}
section b{font:700 37px Arial;color:#88f0d3}section i{color:#b8cde5;font:500 34px Consolas;letter-spacing:-1px}section strong{font-size:36px;white-space:nowrap;font-weight:600;letter-spacing:.22px}
section.alt b{color:#ffaabb}section.key strong{color:#ffd787}section.end strong{color:#89efd6}
.remind{border:2px solid #345062;border-radius:21px;padding:22px 25px;background:#182c3e}
.remind b{color:#85f1d3;margin-right:13px}.remind p{font-size:33px;line-height:1.67;white-space:nowrap}footer{position:absolute;bottom:44px;left:50px;right:50px;font-size:29px;color:#a7bcd2}
.long section{height:82px;grid-template-columns:95px 176px 1fr}.long section strong{font-size:34px}
</style></head>'''
def card(long):
 name=('长版' if long else '短版')
 body='<body><article class="'+('long' if long else 'short')+'"><div class="eyebrow"><span>辉夜　/　我喜欢我自己</span><i>元旦  ·  '+('04B' if long else '04')+'</i></div>'
 body+='<div class="head"><h1>'+name+'上台速记</h1><b>'+('03:26.55' if long else '01:02.30')+'</b></div>'
 body+='<p class="intro">先站右腿，左脚跟向前，右拳靠额。音乐一响就动。</p>'
 hs=[(0,'右腿先站稳'),(468,'副歌先勾右'),(781,'框头停两拍')] if not long else [(135,'头顶画心'),(531,'左踢右手高'),(2637,'框头停两拍')]
 body+='<div class="strip">'+join(f'<figure>{pic(k,True)}<figcaption>{s}</figcaption></figure>' for k,s in hs)+'</div><div class="menu">'
 lshort=[
 ('A0','左勾　右提　收胸　框脸'),
 ('A1','遮眼　开掌　抱胸　展｜沉举放收'),
 ('A2','开托抱展｜举高　画心　压　勾右'),
 ('A3','开　落　推右　推左｜拳　放　俯　亮'),
 ('A4','开跳落左｜右转　回正　踢右　提右'),
 ('B1','脸　举　推　摆｜冲左　冲右　俯　起'),
 ('B2','跳　勾左　勾右　指｜右　收　听　听'),
 ('B3','指　收　跳　停　右手起　·　五拍'),
 ('C1','举　右　左　指｜蹲　右　左　指'),
 ('C2','叉　踢左　叉　踢右｜抱　蹲　开　摆'),
 ('C3','摆　右　左　指｜蹲　右　左　指'),
 ('C4','叉　踢左　叉　踢右｜伸　递　捂　开'),
 ('C5','捂　左低　扫右　起｜勾左　换　划　举'),
 ('D1','右臂斜过头，左手靠额，指尖朝上')]
 llong=[
 ('A0','右拳起　遮眼　抱胸画心　推掌　右转'),
 ('B1','左右冲拳　俯身　跳开　左勾　右勾'),
 ('C1','先勾右　两轮斜踢　抱肩后换捂嘴'),
 ('D1','框头　右拳过顶跳　双拳跳　左右摆'),
 ('E1','翻掌　左膝先抬　转背　左侧弯'),
 ('E5','右点　右提　冲拳　击掌　勾左换右'),
 ('F1','右勾起　斜踢　抱肩　再勾　再捂嘴'),
 ('F5','挥拳右转　开脚　胸前蹲　膝前蹲'),
 ('G1','托脸　低探　右左右提膝　指左指右'),
 ('H1','右左右提膝　快踢　手腕摆　鞠躬'),
 ('I1','两次右拳　向前拥抱　高举　前探'),
 ('J1','头顶合手　向前递手　指脸　摆肘'),
 ('K1','右勾起　斜踢　短抱　捂嘴　低扫'),
 ('K4','勾左　遮额　横划　左手举　框头')]
 for c,d in (llong if long else lshort):
  mode=(' alt' if c[0] in 'CFK' else '')+(' key' if c in ['B2','C1','F5','J1'] else '')+(' end' if c==('K4' if long else 'D1') else '')
  body+=f'<section class="{mode}"><b>{c}</b><i>{by[c]["clock"]}</i><strong>{d}</strong></section>'
 notes=[('F5','第二遍捂嘴后转圈，不接低扫。'),('J1','轻唱时合手停住，等末次白光再勾右脚。')] if long else [('别抢','先勾左再勾右。副歌换成右、左。'),('收住','01:00.73 框头，笑着看前面，留两拍。')]
 body+='</div><div class="remind">'+join(f'<p><b>{t}</b>{d}</p>' for t,d in notes)+'</div>'
 body+='<footer><span>镜面　左跟左 · 右跟右</span><span>'+('音乐 04B　/　彩排 05B' if long else '音乐 04　/　彩排 05')+'</span></footer></article></body></html>'
 return base+body
if __name__=='__main__':
 with sync_playwright() as pl:
  b=pl.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
  p=b.new_page(viewport={'width':1080,'height':2250})
  for j,s in enumerate(['短版','长版']):
   x=W/'pocket.html';x.write_text(card(j),encoding='utf8');p.goto(x.resolve().as_uri(),wait_until='load')
   print(p.evaluate("""()=>[document.querySelector('footer').getBoundingClientRect().top-document.querySelector('.remind').getBoundingClientRect().bottom,[...document.querySelectorAll('section,section strong,p')].filter(a=>a.scrollWidth>a.clientWidth+1).map(a=>a.textContent)]"""),flush=True)
   path=O/('03'+['A','B'][j]+'-'+s+'上台速记.png');p.screenshot(path=str(path))
   from PIL import Image
   Image.open(path).resize((486,1012),Image.Resampling.LANCZOS).save(W/('ps'+str(j)+'.png'))
  b.close()
