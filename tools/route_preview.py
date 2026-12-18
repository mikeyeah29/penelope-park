"""Replay the packaged three-rail renderer locally, using the same cache policy."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'review'
ROUTE=ROOT/'route'
DATA=json.loads((ROUTE/'route.json').read_text())
FPS=DATA['displayfps']
FRAMES=DATA['duration']*FPS//1000

def position(n,distance):
    return ((n%FRAMES)*distance+FRAMES//2)//FRAMES % distance

class Player:
    def __init__(self):
        self.loads=[]
        self.layers={name:self.load(name) for name in ['ridge']+sorted({p['name'] for p in DATA['plants']})}
        self.tiles={}
        self.first=None
    def load(self,name):
        self.loads.append(name)
        with Image.open(ROUTE/'images'/(name+'.png')) as asset:
            return asset.convert('RGBA')
    def refresh(self,first):
        ids=DATA['tiles']
        keep=[ids[(first+i)%len(ids)] for i in range(4)]
        for name in list(self.tiles):
            if name not in keep:del self.tiles[name]
        for name in keep:
            if name not in self.tiles:self.tiles[name]=self.load(name)
        self.first=first
    def draw(self,n,actors=None):
        c,d,f=[position(n,DATA[k]) for k in ('travel','far','near')]
        first,offset=divmod(c,DATA['tile'])
        if self.first!=first:self.refresh(first)
        frame=Image.new('RGB',(1280,720))
        frame.paste(self.layers['ridge'],(-d,0))
        if DATA['far']-d<1280:frame.paste(self.layers['ridge'],(DATA['far']-d,0))
        for i,dx in enumerate(range(-offset,1280,DATA['tile'])):
            tile=self.tiles[DATA['tiles'][(first+i)%len(DATA['tiles'])]]
            frame.paste(tile,(dx,0),tile)
        if actors is not None:actors(frame,n,c)
        for p in DATA['plants']:
            x=(p['x']-f)%DATA['near']
            if x+p['w']>DATA['near']:x-=DATA['near']
            if x<1280:
                plant=self.layers[p['name']]
                frame.paste(plant,(x,p['y']),plant)
        return frame

def video(path,indices):
    player=Player()
    command=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s','1280x720','-r',str(FPS),'-i','-','-an','-vf','scale=out_color_matrix=bt709',
             '-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709',
             '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(DEST/path)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as ff:
        for n in indices:ff.stdin.write(player.draw(n).tobytes())
        ff.stdin.close()
        if ff.wait():raise RuntimeError('FFmpeg encoding failed')

def boards():
    sheet=Image.new('RGB',(1536,432*3))
    player=Player()
    for i,t in enumerate((0,45,77,99,121,153)):
        frame=player.draw(t*FPS)
        sheet.paste(frame.resize((768,432),Image.Resampling.LANCZOS),((i%2)*768,(i//2)*432))
    sheet.save(DEST/'landscape.jpg',quality=96,subsampling=0)

if __name__=='__main__':
    boards()
    if '--stills' not in sys.argv:
        video('circuit-fast.mp4',range(-600,FRAMES+600,10))
        video('shoreline-loop.mp4',range(-FPS*10,FPS*10))
        video('circuit.mp4',range(FRAMES))
