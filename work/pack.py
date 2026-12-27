from data import *
from pathlib import Path
import re,zipfile,os
readme='''辉夜《我喜欢我自己》　元旦镜面练舞
─────────────────────────────────────

第一次练，先打开 06
  半速只走脚，第二遍 0.75 倍加手，最后一遍跟原速。
  面对画面，左边跟自己的左边，右边跟右边。
  预副歌 B2 是先勾左、再勾右。副歌 C1 换成右、左。
  第一次斜踢完要抱肩下蹲，第二次只抱一下就递手捂嘴。

想拆到一拍，打开 01
  解压整个文件夹，保留“练习室素材”，用 Chrome 或 Edge 打开 01 的 HTML 文件。
  选“副歌一”，先试 0.5 倍。点上一句、下一句，或在下方搜 C1、捂嘴等关键词。
  “循环这句”重复当前小句。“更多”可以设 A、B 练两句的接缝，也可以放大脚步和手位。
  “听讲解”可单独听脚步、手位或神态。关掉“连到句尾”就只听这一拍。
  开启手腕或脚踝标记后，青色跟左，黄色跟右。转身和遮挡时，部分点会隐藏。
  空格播放暂停，左右箭头进退半拍，逗号和句号逐帧看，F 进入专注模式。
  怕忘动作时选“喊动作”。想练节奏选“数拍子”。口令会略提前，方便跟上。

整段练习
  02 是截段的 0.65 倍慢练，默认中文数拍。可以切换动作口令或仅原片声音。
  03 是可点击目录的 62 页舞谱。第 2 页短版速记，第 3 页副歌，第 4 页转身与连踢。
  第 5 页长版路线，第 6 页五天排练表，第 7、8 页按时间查动作。后面每句占一页。
  03A、03B 为手机竖屏速记图，分别对应短版和长版。
  07 可以锁屏听口令练短版。
  若要继续用原来的 08 视频，可在支持 ASS 的播放器里载入 08 同名的 .ass 字幕。
  这份外挂字幕只对齐 1920 × 1200 的原截段，不要套到加过预备拍的彩排视频上。

正式演出只选一份音乐
  短版 04　　01:02.30　　A0 到 C5，接 D1 第一拍后半定格
  长版 04B　 03:26.55　　A0 到 K4，接最后一拍的头顶框定格
  这两份 MP3 都不数拍。提前站好，给音控开播信号，听到音乐马上动。
  05、05B 是有四拍预备的原速彩排视频。05B 另可切换动作口令、数拍和中文字幕。
  起势时右腿站稳，左脚跟向前，右拳靠额，左肘弯。
  定格时右前臂斜过头顶，左手靠左额，两肘向外，两手指尖朝上。笑着看前面，停两拍。

时间与素材
  主要依据为 08 有声截段及同文件夹的单人全长画面。08 的 00:00 对应全长 00:25。
  音乐和原始现场声均来自 08。短版选第一遍副歌收尾，长版的最后一声用本段前面同一句的尾音收住。
  P0 至 P4、L1 至 L5 是开头和结尾的补段，只有画面和教学提示，拍点按画面估计。
  正舞约到全长 04:15，之后是花絮。原编结尾在 04:11 左右，双臂胸前交叉，手掌朝外。
  大拍约 0.622 秒。& 读作“和”，对应后半拍。分组和动作命名方便练习，不是官方拍谱。
  手脚标记经过本机姿态模型辅助与人工对照。袖子、头发、字幕和闪白处的重心含推断。
  参考视频 https://www.youtube.com/watch?v=aLafw8LK3ok
'''
def pack():
 name=O/'00-辉夜元旦练舞包.zip'
 doc=O/'00-练习与演出说明.txt';doc.write_text(readme.replace('分组和动作命名方便练习，不是官方拍谱。','拍号、分组和命名用于教学，按动作重新数拍。'),encoding='utf-8-sig')
 files=sorted(f for f in O.rglob('*') if f.is_file() and f.suffix.lower()!='.zip')
 assert len(files)==15,[str(f) for f in files]
 s=next(O.glob('01-*.html')).read_text(encoding='utf8')
 targets=set(re.findall(r'(?:src|href)="([^"]+)"',s.split('<script id="narrate"')[0]))
 for f in targets:
  if not f.startswith('https'):assert (O/f).is_file(),f
 print('links',len(targets),'payload',sum(f.stat().st_size for f in files),flush=True)
 temp=W/'studio-pack.zip'
 with zipfile.ZipFile(temp,'w',allowZip64=True) as pack:
  for f in files:
   mode=zipfile.ZIP_DEFLATED if f.suffix.lower() in ['.txt','.html','.ass'] else zipfile.ZIP_STORED
   pack.write(f,'辉夜-元旦练舞/'+f.relative_to(O).as_posix(),compress_type=mode,compresslevel=4 if mode==zipfile.ZIP_DEFLATED else None)
 with zipfile.ZipFile(temp) as verify:
  assert verify.testzip() is None
  for f in files:assert verify.getinfo('辉夜-元旦练舞/'+f.relative_to(O).as_posix()).file_size==f.stat().st_size
 print('checked files',len(files),temp.stat().st_size)
 os.replace(temp,name)
if __name__=='__main__':pack()
