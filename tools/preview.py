"""Offline 30 Hz review render using the same shot, PNGs and rounding as Roku."""
import json, math, subprocess, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
shot=json.loads((root/'roku/shot.json').read_text())
imgs={p:Image.open(root/'roku/images'/f'{p}.png').convert('RGBA') for p in shot['images']}
def rnd(v):return math.floor(v+.5)
@lru_cache(maxsize=700)
def region(index,size):
    r=shot['cells'][index]
    im=imgs[r['sheet']].crop((r['x'],r['y'],r['x']+r['w'],r['y']+r['h']))
    if size!=1:
        im=im.resize((rnd(im.width*size),rnd(im.height*size)),Image.Resampling.BILINEAR)
    return im,rnd(r['dx']*size),rnd(r['dy']*size)
def camera(n):
    count=shot['duration']*shot['displayfps']//1000
    return shot['travel']*(n%count)/(count-1)
def draw(n):
    c=camera(n)
    tick=n*shot['fps']//30%375
    pan=rnd(c)
    frame=Image.new('RGB',(1280,720))
    def place(im,x,y):
        frame.paste(im,(x,y),im)
    frame.paste(imgs['ridge'],(-rnd(c*shot['farRate']),0))
    for j in range(2):
        place(imgs[f'bank{j}'],j*shot['tileWidth']-pan,shot['bankY'])
    for a in shot['actors']:
        x=a['x']-pan;y=a['y']
        if x<=-120 or x>=1400:continue
        place(imgs[a['shadow']],x-68,y-18)
        im,dx,dy=region(a['frames'][tick],a['size'])
        place(im,x+dx,y+dy)
        place(imgs[a['turf']],x-32,y-7)
        k=a['rings'][tick]
        if k>=0:
            im,dx,dy=region(k,1)
            place(im,x+dx,y+dy)
    for fern in shot['ferns']:
        place(imgs['bracken'],fern['x']-rnd(c*shot['nearRate']),fern['y'])
    return frame
def render():
    dest=root/'review'
    assert draw(0).tobytes()==draw(750).tobytes()
    draw(0).save(dest/'opening.png')
    draw(749).save(dest/'end.png')
    a=shot['actors'][2]
    k=(a['starts'][0]+a['contact']['frame'])*2
    x=a['x']-rnd(camera(k))
    draw(k).crop((x-125,365,x+235,605)).resize((1080,720),Image.Resampling.LANCZOS).save(dest/'contact.png')
    if '--stills' in sys.argv:return
    encode(dest/'pond.mp4',1280,720,(draw(i) for i in range(750)))
    def detail():
        for n in range(a['starts'][0]*2,(a['starts'][0]+120)*2):
            x=a['x']-rnd(camera(n))
            yield draw(n).crop((x-149,370,x+171,550)).resize((960,540),Image.Resampling.LANCZOS)
    encode(dest/'drink.mp4',960,540,detail())

def encode(path,w,h,frames):
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-an',
         '-vf','scale=out_color_matrix=bt709','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for frame in frames:
            ff.stdin.write(frame.tobytes())
        ff.stdin.close()
        if ff.wait():raise RuntimeError('FFmpeg failed')
if __name__=='__main__':render()
