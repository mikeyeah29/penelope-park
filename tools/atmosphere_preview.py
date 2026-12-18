"""M6 preview. Read the exact release timings and environment regions."""
import io, json, sys, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from herd_preview import Wildlife, video, ROOT, DATA, FPS, FRAMES, position

ARCHIVE=ROOT/'dist/Dinosaur-Valley-0.6.zip'
WORK=ROOT/'.work/m6'
WORK.mkdir(exist_ok=True,parents=True)

def cue_frame(cue,tick):
    age=(tick+cue['phase'])%cue['period']
    index=age if cue['pulse'] else age*cue['count']//cue['period']
    return cue['first']+index if index<cue['count'] else None

class Valley(Wildlife):
    def __init__(self,enabled=True):
        self.enabled=enabled
        self.regions={}
        with zipfile.ZipFile(ARCHIVE) as z:
            self.fx=json.loads(z.read('effects.json'))
            super().__init__(json.loads(z.read('cast.json'))['groups'],enabled)
            for key in ('leaves','water'):
                sheet=Image.open(io.BytesIO(z.read('images/'+key+'.png')))
                self.regions[key]=[sheet.crop((x,y,x+w,y+h)) for x,y,w,h in self.fx[key+'Cells']]
    def draw_layer(self,frame,n,key,c,rail):
        tick=n*self.fx['fps']//FPS
        for cue in self.fx[key]:
            x=(cue['x']-c)%rail
            if x+cue['width']>rail:x-=rail
            if x>=1280:continue
            k=cue_frame(cue,tick) if self.enabled else cue['first']
            if k is None:continue
            im=self.regions[key][k]
            frame.paste(im,(x,cue['y']),im)
    def animals(self,frame,n,c):
        if self.enabled and (c<self.fx['shoreEnd'] or c>=self.fx['preload']):
            self.draw_layer(frame,n,'water',c,DATA['travel'])
        super().animals(frame,n,c)
    def draw(self,n):
        frame=super().draw(n)
        self.draw_layer(frame,n,'leaves',position(n,DATA['near']),DATA['near'])
        return frame

def foliage(player):
    sheet=Image.new('RGB',(3*448,3*224))
    for i,cue in enumerate(player.fx['leaves']):
        n=round(((cue['x']-525)%DATA['near'])*FRAMES/DATA['near'])
        x=(cue['x']-position(n,DATA['near']))%DATA['near']
        y=min(cue['y']-52,496)
        sheet.paste(player.draw(n).crop((x-130,y,x+318,y+224)),(i%3*448,i//3*224))
    sheet.save(WORK/'foliage.png')

def compare(player):
    still=Valley(False)
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',19)
    for title,first,centre,y,rail in [
            ('Pond light',0,419,548,'travel'),
            ('Drinking',42,813,501,'travel'),
            ('Branch contact',2075,3496,298,'travel'),
            ('Fern tips',2520,4800,608,'near')]:
        for n in range(first,first+210):
            dx=(centre-position(n,DATA[rail]))%DATA[rail]
            x=min(max(0,dx-224),1280-448)
            result=Image.new('RGB',(1280,720),(13,26,28))
            for j,renderer in enumerate((still,player)):
                patch=renderer.draw(n).crop((x,y-63,x+448,y+63))
                result.paste(patch.resize((1280,360),Image.Resampling.LANCZOS),(0,j*360))
            pen=ImageDraw.Draw(result,'RGBA')
            pen.line((0,359,1280,359),fill=(245,248,233,255),width=2)
            for j,label in enumerate(('Effects off','Effects on')):
                text=title+'    /    '+label
                top=15+j*360
                pen.rounded_rectangle((16,top,42+pen.textlength(text,font=font),top+36),radius=7,fill=(11,24,27,214))
                pen.text((29,top+6),text,font=font,fill=(247,248,236,255))
            yield result

if __name__=='__main__':
    player=Valley()
    foliage(player)
    if '--stills' not in sys.argv:
        video('motion-comparison.mp4',compare(player))
        video('valley-loop.mp4',(player.draw(n) for n in range(FRAMES-300,FRAMES+300)))
        if '--details' not in sys.argv:
            video('valley.mp4',(player.draw(n) for n in range(2*FRAMES)))

