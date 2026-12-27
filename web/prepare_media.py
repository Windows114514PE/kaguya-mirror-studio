"""Make the compact distribution from the locally rendered lesson. Requires ffmpeg and Pillow."""
from pathlib import Path
import base64, concurrent.futures, io, json, os, subprocess, shutil, sys
from PIL import Image
R=Path(__file__).resolve().parent.parent
O=R/'outputs'
W=R/'work'
D=R/'docs'/'media'
D.mkdir(exist_ok=True,parents=True)
def run(name, args):
    dest=D/name
    tmp=dest.with_name(dest.stem+'.tmp'+dest.suffix)
    cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-threads','3',*map(str,args),'-map_metadata','-1','-movflags','+faststart',str(tmp)]
    subprocess.run(cmd,check=True)
    os.replace(tmp,dest)
    print(name,dest.stat().st_size,flush=True)
def video(name):
    # Leave a few frames beyond the final pose. Outtakes aren't part of the lesson.
    lead=name=='dance'
    source=(O/'练习室素材'/'mirror.mp4' if lead else next(O.glob({'short':'05-','long':'05B-','chorus':'06-','slow':'02-'}[name]+'*.mp4')))
    frame_rate=60 if lead else 30
    crf=21 if lead else 23
    rate=2650 if lead else 1580 if name in ('chorus','slow') else 1410
    args=['-i',source]
    if lead:args+=['-t','255.350']
    args+=['-map','0:v:0','-map','0:a','-map','0:s?','-vf',f'fps={frame_rate},scale=1280:720:flags=lanczos,setsar=1','-c:v','libx264','-threads','6',
      '-preset','medium','-crf',str(crf),'-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-g',str(frame_rate*2),
      '-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','144k' if lead else '112k','-c:s','mov_text']
    if name in ('long','slow'):
        for i,label in enumerate(['四拍预备后原声','动作口令','中文数拍'] if name=='long' else ['音乐与中文数拍','音乐与动作口令','仅原片声音']):
            args+=['-metadata:s:a:'+str(i),'handler_name='+label]
    run(name+'.mp4',args)
def voice():
    # AAC made from the non-lossy narration master, preserving all existing seek points.
    run('coach.m4a',['-i',W/'explain.wav','-c:a','aac','-ar','22050','-ac','1','-b:a','39k'])
def photos():
    pics=json.loads((W/'pics.json').read_text(encoding='utf8'))
    target=D/'p'
    target.mkdir(exist_ok=True)
    def process(pair):
        key,data=pair
        photo=Image.open(io.BytesIO(base64.b64decode(data)))
        dest=target/(key+'.webp')
        photo.save(dest,quality=82,method=5)
        return dest.stat().st_size
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        print('photos',len(pics),sum(pool.map(process,pics.items())),flush=True)
def extra():
    for code,key in [('04-','short.mp3'),('04B-','long.mp3'),('07-','prompt.mp3'),('03-','guide.pdf'),('03A-','short.png'),('03B-','long.png')]:
        shutil.copyfile(next(O.glob(code+'*')),D/key)
if __name__=='__main__':
    tasks=sys.argv[1:] or ['dance','short','long','chorus','voice','photos','extra']
    def task(key):
        if key in ('voice','photos','extra'):globals()[key]()
        else:video(key)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        list(pool.map(task,tasks))
