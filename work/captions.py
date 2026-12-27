from data import *
intro="""[Script Info]
Title: 辉夜 · 我喜欢我自己 / 08 有声镜面原片逐拍提示
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1200
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cue,Microsoft YaHei,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,4,0,0,0,1
Style: Number,Arial,78,&H00D6F181,&H00D6F181,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Board,Arial,26,&H00291A11,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def time(s):return '0:'+stamp(s-25)
def line(start,end,s,mode='Cue',lay=2):
 return f'Dialogue: {lay},{time(start)},{time(end)},{mode},,0,0,0,,{s}\n'
def bar(start,end,x,y,w,h,c='291A11',lay=0):
 return line(start,end,r'{\pos('+f'{x},{y}'+r')\p1\1c&H'+c+'&}m 0 0 l '+f'{w} 0 {w} {h} 0 {h} 0 0'+r'{\p0}','Board',lay)
def label(start,end,x,y,content,size=38,col='FFFFFF',style='Cue'):
 return line(start,end,r'{\pos('+f'{x},{y}'+r')\fs'+str(size)+r'\1c&H'+col+'&}'+content,style)
a='D4F082';b='B2A2FF';pale='EEDCDC';white='FFFFFF';sl='DBC8B0'
z=intro+bar(25,230.25,0,1080,1920,120)
for x in [367,855]:z+=bar(25,230.25,x,1100,2,80,'624731',1)
for g in main:
 fg=b if g['code'][0] in 'CFK' else a
 st=g['start'];et=g['end'];N=len(g['rows'])
 z+=label(st,et,32,1117,g['code']+'   '+g['part'],38,fg)
 z+=label(st,et,32,1164,g['title'],31,sl)
 width=(294-5*(N-1))/N
 for j,r in enumerate(g['rows']):
  n=r['n'];ra=r['t'] if j else st;u=r['mid'];e=et if j==N-1 else r['end'];m=prime[n+1] if n<329 else None
  z+=bar(st,et,32+round(j*(width+5)),1083,round(width),6,'594637',1)
  z+=bar(ra,e,32+round(j*(width+5)),1083,round(width),6,fg,2)
  z+=label(ra,u,456,1142,str(j+1),78,fg,'Number')
  z+=label(u,e,456,1142,str(j+1)+' &',66,fg,'Number')
  z+=label(ra,u,549,1117,r['a'],50,white)
  z+=label(u,e,549,1117,r['b'],50,white)
  z+=label(ra,u,549,1167,'接   &   '+r['b'],30,b)
  z+=label(u,e,549,1167,'接   '+str(m['num'])+'   '+m['a'] if m else '完成   停两拍',30,b)
  z+=label(ra,e,895,1114,'脚步',37,a)
  z+=label(ra,e,1000,1114,r['feet'],37)
  z+=label(ra,e,895,1165,'手位',37,b)
  z+=label(ra,e,1000,1165,r['arms'],37)
out=O/'08-官方舞步完整主歌副歌镜面-有声.zh-CN.ass'
for fn in [out,W/'raw.ass']:fn.write_text(z,encoding='utf-8-sig')
print(len(z),len(z.splitlines()))
