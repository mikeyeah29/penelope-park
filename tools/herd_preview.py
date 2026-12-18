"""Render the M5 performance using packaged PNG regions and 15 Hz timelines."""
import sys, json, subprocess
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from route_preview import Player, ROOT, FRAMES, FPS, DEST, DATA, position

OUT=ROOT/'wildlife'
CAST=json.loads((OUT/'cast.json').read_text())
GROUPS=CAST['groups']
def rnd(x):return int(x+.5) if x>=0 else int((x+.5)//1)
def state(g,a,tick):
    t=(tick+a['phase'])%a['period']
    i=bisect_right(a['steps'],t,key=lambda step:step[0])
    start=a['steps'][i-1][0] if i else 0
    end,action,dx=a['steps'][i]
    clip=g['clips'][action]
    pose=clip['first']+(t-start)*clip['count']//(end-start)
    root=dx+(t-start)*clip['stride']/(end-start)
    return pose,a['x']+rnd(root*a['size']),a['y']

def loaded(g,c):
    left,right=g['bounds']
    distance=(c-left)%DATA['travel']
    return distance<=right-left or distance>=DATA['travel']-1430

def origin(g,c):return -c+(DATA['travel'] if c>g['bounds'][1] else 0)

class Wildlife:
    def __init__(self,groups=GROUPS,contacts=True):
        self.player=Player()
        self.art={}
        self.groups=groups
        self.contacts=contacts
    @lru_cache(maxsize=1024)
    def sprite(self,index,id,size):
        g=self.groups[index]
        k,left,top,w,h,dx,dy=g['cells'][id]
        name=g['images'][k]
        if name not in self.art:
            base=ROOT/'roku' if index==0 else OUT
            self.art[name]=Image.open(base/'images'/(name+'.png')).convert('RGBA')
        im=self.art[name].crop((left,top,left+w,top+h))
        if size!=1:im=im.resize((rnd(w*size),rnd(h*size)),Image.Resampling.BILINEAR)
        return im,rnd(dx*size),rnd(dy*size)
    def animals(self,frame,n,c):
        tick=n*CAST['fps']//FPS
        for i,g in enumerate(self.groups):
            if not loaded(g,c):continue
            o=origin(g,c)
            def draw(id,x,y,size=1):
                im,dx,dy=self.sprite(i,id,size)
                if -im.width<x+dx<1280:frame.paste(im,(x+dx,y+dy),im)
            for a in g['actors']:
                pose,x,y=state(g,a,tick)
                x+=o
                if 'shadow' in a:draw(a['shadow'],x,y)
                event=g['events'][0] if self.contacts and g['name']=='apatosaurus' else None
                leaf=None
                if event:
                    k=pose-event['pose']
                    if 0<=k<len(event['cells']):leaf=event['cells'][k]
                if leaf is not None and event.get('behind'):draw(leaf,o,0)
                for id in g['poses'][pose]:draw(id,x,y,a['size'])
                if 'turf' in a:
                    draw(a['turf'],x,y)
                    ring=a['rings'][pose]
                    if self.contacts and ring>=0:draw(ring,x,y)
                if leaf is not None and not event.get('behind'):draw(leaf,o,0)
            for id in g['after']:draw(id,o,0)
    def draw(self,n):return self.player.draw(n,self.animals)

def examples():
    # Centre each review on an actual action while the camera is passing.
    for i,centre in enumerate([0,40,56,73,122]):
        g=GROUPS[i];a=g['actors'][-1 if i==1 else 0]
        target=[112,35,54,60,38][i]
        candidates=[]
        for tick in range(max(0,(centre-18)*15),(centre+18)*15):
            pose,x,y=state(g,a,tick)
            if pose!=target:continue
            px=x-position(2*tick,DATA['travel'])
            candidates.append((abs(px-[610,680,610,485,930][i]),tick))
        yield min(candidates)[1]*2

def stills(player):
    frames=list(examples())
    sheet=Image.new('RGB',(1440,1215))
    for i,n in enumerate(frames+[4740]):
        frame=player.draw(n)
        sheet.paste(frame.resize((720,405),Image.Resampling.LANCZOS),(i%2*720,i//2*405))
        frame.save(ROOT/f'.work/m5/view{i}.png')
    sheet.save(DEST/'wildlife.jpg',quality=96,subsampling=0)
    board=Image.new('RGB',(1440,4*368+78),(16,32,39))
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',21)
    pen=ImageDraw.Draw(board)
    def label(x,y,s):pen.text((x,y),s,font=font,fill=(237,234,219))
    label(36,25,'SUPPLIED VIEW');label(498,25,'ANIMATED PROFILE');label(932,25,'IN THE LANDSCAPE')
    for i,n in enumerate(frames[1:],1):
        g=GROUPS[i]; a=g['actors'][-1 if i==1 else 0]
        pose,x,y=state(g,a,n//2)
        original=Image.open(next((ROOT/'references/dinosaurs').glob(f'0{i} -*'))).convert('RGB')
        original.thumbnail((420,304),Image.Resampling.LANCZOS)
        top=78+(i-1)*368
        board.paste(original,(245-original.width//2,top+(304-original.height)//2))
        label(36,top+310,f"0{i}   {g['name'].capitalize()}")
        profile=Image.new('RGB',(720,372),(65,78,74))
        for k in g['poses'][pose]:
            im,dx,dy=player.sprite(i,k,1)
            profile.paste(im,(340+dx,340+dy),im)
        width=680 if i==3 else 396
        profile=profile.crop((340-width//2,340-int(width*.48),340+width//2,360))
        profile.thumbnail((415,300),Image.Resampling.LANCZOS)
        board.paste(profile,(691-profile.width//2,top+(302-profile.height)//2))
        frame=player.draw(n)
        cx=x-position(n,DATA['travel'])+(25 if i==3 else 0)
        cx=min(1280-width//2,max(width//2,cx))
        crop=frame.crop((cx-width//2,y-int(width*.48),cx+width//2,y+20))
        crop=crop.resize((490,round(crop.height*490/crop.width)),Image.Resampling.LANCZOS)
        board.paste(crop,(932,top+(302-crop.height)//2))
    board.save(DEST/'companions.jpg',quality=96,subsampling=0)
    print('Action frames:',frames)

def video(name,images):
    command=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s','1280x720','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709',
             '-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709',
             '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(DEST/name)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for frame in images:process.stdin.write(frame.tobytes())
        process.stdin.close()
        if process.wait():raise RuntimeError(name)

def details(player):
    for i,middle in enumerate(list(examples())[1:],1):
        g=GROUPS[i];a=g['actors'][-1 if i==1 else 0]
        width=704 if i==3 else 512 if i in (1,4) else 480
        # Lock the crop to a patch of ground. A tracking crop tied to the
        # sprite would move the background in steps on the animal clock.
        first=state(g,a,(middle-105)//2)
        last=state(g,a,(middle+104)//2)
        world=(first[1]+last[1])//2+(20 if i==3 else 0)
        y=a['y']
        for n in range(middle-105,middle+105):
            centre=world-position(n,DATA['travel'])
            left=min(max(0,centre-width//2),1280-width)
            top=y-width*9//16+34
            yield player.draw(n).crop((left,top,left+width,top+width*9//16)).resize((1280,720),Image.Resampling.LANCZOS)

if __name__=='__main__':
    player=Wildlife()
    stills(player)
    if '--stills' not in sys.argv:
        video('companions.mp4',details(player))
        video('wildlife.mp4',(player.draw(n) for n in range(FRAMES)))
        video('wildlife-loop.mp4',(player.draw(n) for n in range(FRAMES-300,FRAMES+300)))

