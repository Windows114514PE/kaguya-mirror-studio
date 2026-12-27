from data import *
from PIL import Image,ImageDraw,ImageFont
ks=[0,4,20,36,64,128,135,142,149,254,260,264,283,286,370,410,440,460,462,464,468,472,476,484,490,492,496,500,506,512,532,545,560,573,586,620,685,699,717,723,727,730,736,744,749,756,768,777,781,782,925,972,1031,1070,1082,1362,1600,1633,1640,1686,1747,1785,1786,1932,1950,1992,2070,2309,2412,2454,2638,2908]
def grid(ks,path,width=127,col=9):
 im=Image.new('RGB',(width*col,((len(ks)+col-1)//col)*(width+23)),'#1B283D')
 d=ImageDraw.Draw(im)
 for i,k in enumerate(ks):
  p=W/'pdfshots'/f'{k}.jpg';x=i%col*width;y=i//col*(width+23)
  if p.exists():im.paste(Image.open(p).resize((width-1,width-1)),(x,y))
  d.text((x+5,y+width),str(k),font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18),fill='white')
 im.save(W/path,quality=92)
grid(ks,'bookcheck.jpg')
