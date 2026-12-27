from data import *
from pathlib import Path
import html,sys,os
from playwright.sync_api import sync_playwright
order=main+[g for g in groups if not g['main']]
pageof={g['code']:i for i,g in enumerate(order,9)}
numbers={g['code']:i for i,g in enumerate(groups)}
def pic(k,large=False):
 f=W/'poses'/f'{k}.jpg'
 src=f'poses/{k}.jpg' if large and f.exists() else f'pdfshots/{k}.jpg'
 assert (W/src).is_file(),src
 return f'<img src="{src}" alt="镜面舞姿">'
def jump(code,text):return f'<a href="#{code}">{text}</a>'
def join(a):return ''.join(a)
def head(heading,small=''):return f'<div class="titleline"><h1>{heading}</h1><small>{small}</small></div>'
def page(i,key,l,r,payload,foot='',tone=''):
 if not foot:foot=f'{jump("toc","有声段索引")}　　 {jump("toc2","后半段与补段")}　　 {jump("card","短版速记")}'
 return f'''<section id="{key}" class="page {tone}">
 <header class="top"><div class="tag">{l}</div><div class="series">{r}</div></header>
 <main>{payload}</main>
 <footer class="foot"><div>{foot}</div><strong>{i:02d}　/　62</strong></footer></section>'''
def strip(box,cls='filmstrip'):
 return f'<div class="{cls}">'+join(f'<figure>{pic(k,True)}<figcaption><b>{h}</b>{d}</figcaption></figure>' for k,h,d in box)+'</div>'
def parts():
 out=[]
 block='''<div class="masthead" style="margin-top:4.6mm">
 <div class="su"><span>辉夜　/　元旦演出练习</span><span>镜面 · 单人</span></div>
 <h1>我喜欢我自己</h1>
 <p class="note">逐拍舞谱　　脚步 · 手位 · 视线 · 转身 · 简化跳法</p>
 <div class="hero">'''
 for k,z,tag in [(468,'勾右脚','C1'),(532,'左脚踢，右手高','C2'),(781,'框头定格','D1')]:
  block+=f'<figure>{pic(k,True)}<figcaption><b>{tag}</b> {z}</figcaption></figure>'
 block+='''</div></div>
 <div class="stripe"><b>先站到第一拍。</b> 镜面朝向你，画面左边跟自己的左边，右边跟右边。右腿站稳，左脚跟送到前面，脚尖翘起。右拳靠额头，左肘弯，身体略偏左。音乐一响，左脚往回收，右拳冲高。</div>
 <h2 class="subtitle">按你今天要练的内容翻页</h2><div class="maplinks">'''
 for dest,h,d,pp in [
  ('card','短版上台速记','从 08 的起点跳到头顶框。把这一页放在音箱旁就够了。','02'),
  ('chorus','先练会副歌','辨清第一只勾起的脚，再配对角线和两种不同的收手。','03'),
  ('turns','转身与快脚','看清转身时往哪边走、回正后站哪条腿，练习连踢换脚。','04'),
  ('road','长版路线','把 44 句连起来，给每个容易跳错的入口找一个提示。','05'),
  ('plan','元旦前怎么排','每天练哪一段，怎么跟拍，演出用哪个音频文件。','06'),
  ('toc','查动作和时间','08 全段有 330 个大拍，开场与收尾另有 80 拍。点目录可跳页。','07')]:
  block+=jump(dest,f'<b>{h}</b><span>{d}</span><i>{pp} ↗</i>')
 block+='''</div><div class="covfoot"><b>怎么看这本舞谱</b>　每行从左到右读两张图。数字是主拍，&amp; 读“和”，表示后一半。照片选拍内较清楚的瞬间。每大拍约 0.622 秒，分组方便记动作，短句按实际长度数。<br>以你截下来的 08 有声片段和同目录的单人全长画面为准。分句、口令与遮挡处的重心是教学判断。<a href="https://www.youtube.com/watch?v=aLafw8LK3ok">原视频 ↗</a></div>'''
 out.append(page(1,'book','辉夜　/　我喜欢我自己','元旦排练手册　·　2027',block))
 block=head('短版上台速记','音乐 04　/　01:02.30<br>无预备拍，开播前先摆好起势')
 block+=strip([(0,'先站右腿','左脚跟向前，右拳靠额'),(135,'头顶画心','指尖相对，弧线撑开'),(468,'副歌先勾右','两臂举高，弯肘提脚'),(781,'笑着停两拍','右臂过顶，两手指尖朝上')],'poster')
 block+='<div class="cuecard hdr"><i>组别</i><i>08 时间</i><i>记动作</i><i>跟着念　｜ 代表前后两组</i></div>'
 words=['右拳配换脚','遮眼后开掌','抱胸画心','两边推掌','向右转一圈','两拳和俯身','左勾在先','只数五拍','右勾在先','斜踢后抱肩','再来一遍','短抱后捂嘴','低扫再拉高','小框亮相']
 for j,g in enumerate(main[:14]):
  c=g['code'];ph=g['phrase'] if c!='D1' else '右臂过顶，双手指尖朝上，停两拍'
  block+=f'''<a class="cuecard" href="#{c}"><b>{c}</b><span class="stamps">{g['clock']}</span><strong>{words[j]}</strong><span class="word">{ph}</span></a>'''
 block+='''<div class="howto"><div><h3>三个地方不能抢</h3><p>00:20.00 才向右转。00:32.44 开始单数五拍，第 4 拍双手低停，第 5 拍后半右手先起。白光过后才勾右脚。</p></div><div><h3>最后一拍怎么停</h3><p>01:00.41 右臂开始绕上，约 01:00.73 两掌框住头。脚收近，微偏左，看正前。等尾音消失再放手。</p></div></div>
 <div class="hotbox"><b>忘动作时先找下一句。</b> 原地轻弹两下。听见应援就看双拳，看到白光就举双臂，听到副歌收尾就做右手捂嘴、向左下扫。短版只跳到 D1 的第一拍后半。</div>'''
 out.append(page(2,'card','01　/　演出速记','短版　·　可单页打印',block))
 block=head('副歌先练这三件事','从 08 的 00:34.92 起练<br>单独放副歌时把这一拍当作“八”')
 block+='''<p class="subhead">从 06 的第一遍开始，只走脚。第二遍手腕跟上，最后一遍原速。每次勾脚时膝盖收向中线，鞋子从同侧露出来。手肘跟着弯，脚落地的瞬间手臂重新撑高。</p>
 <div class="case"><h2><span>01</span>进副歌前是左、右，进副歌后换成右、左</h2>'''
 block+=strip([(364,'B2 · 2 &　勾左','站右腿，右拳举高'),(372,'B2 · 3 &　勾右','换左腿，左臂举高'),(468,'C1 · 2 &　勾右','00:36.48　左腿接住'),(476,'C1 · 3 &　勾左','00:37.10　换右腿')])
 block+='''</div><div class="case"><h2><span>02</span>高的手和踢出的脚分居两边</h2><p>先把重量放到支撑腿，空着的脚再踢。第二次比第一次早一点，先看鞋底，别追着长袖跑。</p>'''
 block+=strip([(525,'C2 · 1 &　交叉','手从胸前划向左下'),(531,'C2 · 2　踢左','右臂斜上，左臂平伸'),(539,'C2 · 3　再交叉','收回左脚，重量落左'),(545,'C2 · 4　踢右','左手高，右脚伸出去')])
 block+='''</div><div class="case"><h2><span>03</span>同一串斜踢，记住第 5 拍的分岔</h2>'''
 block+=strip([(556,'C2 · 5　抱住','掌心贴到对侧肩'),(560,'C2 · 6　下沉','胳膊不解开，先蹲'),(684,'C4 · 5 &　举右','短抱一下，马上打开'),(696,'C4 · 7　捂嘴','左手落腰，右手回来')])
 block+='''</div><div class="stripe"><b>自测</b>　背对画面，听“举高、勾右、勾左、指肩、下蹲、勾右、勾左、指肩”。跳到最后一个指肩，能接下一句向右迈步，就把整段连起来。</div>'''
 out.append(page(3,'chorus','02　/　副歌精练','对照第 15、17、18、20 页',block,tone='pink'))
 block=head('转到哪里，哪只脚接住','盯住回正的瞬间<br>每组照片按时间从左往右读')
 block+='<p class="subhead">转身先记回正后要腾出的那只脚。遇到快踢，先把脚跟点到目标位置，脚下顺了再加高度。</p>'
 for c,a,ks,t,d in [
  ('A4','00:20.00',[256,260,268],'向右转，回正站左腿','第 5 拍手臂横展，经过右侧面转背。第 6 拍从左侧回来，左腿接住，第 7 拍右脚才能踢。'),
  ('E3','01:21.55',[1053,1068,1077],'背面停留比第一圈久','第 3 拍向右转，第 4 拍背对观众举臂。第 5 拍还在背面俯身，第 6 拍才从左边回正。'),
  ('F5','02:03.83',[1604,1612,1640],'第二遍副歌结尾要转圈','捂嘴后双拳交替举起。第 2 至 4 拍向右绕回，第 5 拍开脚。第 6 拍手叠胸前，第 7 拍降到膝间。'),
  ('G3','02:18.76',[1785,1795,1827],'先往左，再跨右，最后回中','先伸到左前，眼睛往右上找。走到右侧并脚压低，第 6 拍跳回中间。场地小时改为提跟。'),
  ('H1','02:31.19',[1950,1963,1971],'连踢时下一条腿提前提','先踢右，收住。左、右、左快踢，右脚小过步，左、右再踢，提左膝收住。先练第 40、41 页。')]:
  v=join(pic(k,True) for k in ks)
  block+=f'<a class="trio" href="#{c}">{v}<div><b>{c}　　 {a}</b><h3>{t}</h3><p>{d}</p></div></a>'
 block+='<div class="stripe"><b>空间不够就减步幅。</b>　转圈可以改成交替踏步，脚下不交叉。每一次回正时保持原先的举手方向，接下一拍前再把重量放到支撑腿。</div>'
 out.append(page(4,'turns','03　/　难点拆解','转身 · 横移 · 连踢',block))
 block=head('长版从哪儿接，在哪儿停','音乐 04B　/　03:26.55<br>彩排 05B 前面另有四拍')
 block+='''<div class="stripe"><b>全段顺序</b>　A → B → C → D → E → F → G → H → I → J → K。先把每段第一拍认出来。遇到忘拍，等最近的入口再跟。右侧数字是舞谱页码，点这一行可以直达。</div><div style="margin-top:3.6mm">'''
 for code,title,desc in [
 ('A0','起势与主歌','左跟前送，右拳冲高。接遮眼、抱胸画心、两次推掌和一圈右转。'),
 ('B1','预副歌','双拳左右冲，俯身，跳 V。先勾左脚，侧耳两拍，接五拍的小句。'),
 ('C1','第一次副歌','先勾右脚。第一轮斜踢后抱肩蹲，第二轮递手捂嘴，最后左低右高。'),
 ('D1','间奏','框头之后继续跳。右拳绕过头顶，再双拳跳。接右左大摆。'),
 ('E1','第二段主歌','绿光后翻掌，四次抬膝，转背停留。接左侧弯、左右拳、交替后勾。'),
 ('F1','第二次副歌','前四句沿用 C 的手脚。到 F5 换挥拳转圈和两次蹲，别接低扫。'),
 ('G1','桥段','右手托脸，向右低探。提膝右左右，张臂俯冲，横移后跳回中央。'),
 ('H1','连踢与鞠躬','先右膝、左膝、右膝转踢。手腕摆动后，两脚收近，鞠躬起身。'),
 ('I1','过门','两次举右拳，手回胸口，向前拥抱。高 V 后前倾停住。'),
 ('J1','轻唱','先合手，再把掌心递向观众。脚下保持小，等摆肘后才进高 V。'),
 ('K1','最后一遍','举臂换脚后直接短抱捂嘴。低扫、右手高左脚勾，最后头顶成框。')]:
  g=by[code]
  block+=f'<a class="route" href="#{code}"><b>{code}</b><strong class="mono">{g["clock"]}</strong><p><strong>{title}　</strong>{desc}</p><i>{pageof[code]:02d}</i></a>'
 block+='''</div><h2 class="subtitle">同一个起势，两种结尾</h2><div class="howto"><div><h3>用有声截段演出</h3><p>05B 彩排和 04B 音乐走到 K4 最后一拍。右前臂斜过头顶，左手靠额，双手指尖朝上。笑着停两拍再鞠躬。</p></div><div><h3>学原编的最后一段</h3><p>从全长 03:50.25 接 L1 到 L5。约 04:11.42 双前臂交在胸前，手掌朝观众，闪白时别动。后面的花絮不用跳。</p></div></div>
 <div class="covfoot"><b>时间对照</b>　“08 时间”从你截下来的有声片段开头算，加 25 秒就是全长画面的位置。04B 用同一份 08 较早一次副歌的尾音收住，保留原录音内的现场声。补段按画面延伸数拍，没有配原声。</div>'''
 out.append(page(5,'road','04　/　全段串联','44 句　·　330 个大拍',block))
 block=head('五天排练表','12 月 27 日至 31 日<br>先把短版跳稳，再连长版')
 for d,mins,t,body in [
 ('12 月 27 日','约 35 分钟','先把副歌变成肌肉记忆','用 06 走三遍。第一遍只看脚，第二遍加手，第三遍原速。把 C1 和 C2 分别循环，能连续三次做对勾脚方向再合起来。'),
 ('12 月 28 日','约 40 分钟','主歌从最后一拍往前接','分开练 A0 至 A4、B1 至 B3。难点只练前一句最后两拍和后一句头两拍。连到 C1，检查侧耳之后有没有留住那一下停顿。'),
 ('12 月 29 日','约 40 分钟','短版脱离屏幕，再补中段','先跟 07 听口令，背对屏幕跳。用 05 验一次。准备长版就分练 D、E、F，单独把 F4 到 F5 练三次。'),
 ('12 月 30 日','约 45 分钟','长版攻难点，确定演出长度','把 G3 的横移、H1 到 H2 的连踢单练。接 I、J、K，跟 02 走一次。若原速仍需一直看屏幕，就保留短版，把表情做完整。'),
 ('12 月 31 日','约 30 分钟','穿演出鞋彩排两遍','第一遍跟 05 或 05B，第二遍只放音乐，手机正面录一次。检查起势、转回正面时的脚、最后定格。把选定的音频单独交给音控。'),
 ('1 月 1 日','上场前','和音控约好一个开播信号','先试地面和可用宽度，走一遍最大横移。站稳右腿，左脚跟前送。摆好姿势再点头开播。定格后看观众两拍，再收手谢幕。')]:
  block+=f'<div class="day"><div>{d}<small>{mins}</small></div><div><b>{t}</b><p>{body}</p></div></div>'
 block+='''<h2 class="subtitle">电脑、手机和音控分别用什么</h2><div class="filegrid">
 <b>01</b><span>练习室点“听讲解”逐拍听脚步、手位和神态。“更多”里可放大、逐帧和标记手脚。</span>
 <b>02</b><span>全段 0.65 倍。默认中文数拍，可以切到动作口令或仅原片声音。</span>
 <b>03</b><span>这本舞谱。每句一页，点页脚回目录。原片字幕遮住鞋时，参考膝盖和腰带的移动。</span>
 <b>04 / 04B</b><span>短版和长版演出音乐，无口令、无预备拍。两份音频都已经做了收尾。</span>
 <b>05 / 05B</b><span>两种长度的原速彩排，先数五六七八。05B 可选动作口令、数拍和动作字幕。</span>
 <b>06 / 07</b><span>06 把副歌连练三遍。07 只听声音，按提示练短版。</span></div>
 <div class="stripe"><b>练习约定</b>　每次先小幅走步再加手臂。后勾是弯膝把鞋往身后收，斜踢是伸小腿亮出鞋底。两种动作都能先换成轻点地面，把左右顺序和手的位置练准。</div>
 <div class="stripe"><b>最后一次自测</b>　只放演出音频，确认起势能接上第一声、白光处能独立换脚、转圈能按时回正、最后能停两拍。录像时镜头放在正面，留出头顶和鞋底的位置。</div>'''
 out.append(page(6,'plan','05　/　排练安排','元旦前五天　·　按进度选练',block,tone='gold'))
 return out
