from data import *
def make():
 template=(W/'studio.template').read_text(encoding='utf8')
 files={'DATA':'data.json','THUMBS':'pics.json','VOICE':'voices.json','CALLS':'calls.json','POINTS':'points.json','STYLE':'studio.css','NARRATION':'narration.json'}
 for k,n in files.items():
  t=(W/n).read_text(encoding='utf8')
  template=template.replace('__'+k+'__',t)
 script='\n'.join((W/n).read_text(encoding='utf8') for n in ['studio.js','controls.js','narration.js'])
 template=template.replace('__SCRIPT__',script)
 out=O/'01-辉夜镜面练习室.html';out.write_text(template,encoding='utf8')
 print(out,out.stat().st_size)
if __name__=='__main__':make()
