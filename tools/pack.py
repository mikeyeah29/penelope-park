"""Pack cropped Cycles renders. Derive contact from the projected muzzle
and clip the entire wave field against each animal's actual shoreline."""
import math
import numpy as np
from PIL import Image, ImageDraw
from integration import L, marks, out, setup, shore, scene
from shot import save

class Sheet:
    def __init__(self,name):
        self.name=name
        self.image=Image.new('RGBA',(2048,2048))
        self.x=self.y=self.height=0
    def put(self,im,dx,dy):
        if self.x+im.width>2048:
            self.x=0
            self.y+=self.height+2
            self.height=0
        assert self.y+im.height<=2048
        self.image.paste(im,(self.x,self.y))
        cells.append(dict(sheet=self.name,x=self.x,y=self.y,w=im.width,h=im.height,
                          dx=dx,dy=dy,ticks=1))
        self.x+=im.width+2
        self.height=max(im.height,self.height)
        return len(cells)-1
    def finish(self):
        self.image.crop((0,0,2048,self.y+self.height)).save(out/(self.name+'.png'))

def animal(f):
    frame=Image.open(f'.work/frames/{f:03d}.png').resize((200,120),L)
    # Crop on an eighth grid relative to the feet. Both scaled sizes then
    # have integer origins in every pose, including at crop changes.
    a,b,c,d=frame.getbbox()
    left=(a-91)//8*8
    top=(b-97)//8*8
    right=math.ceil((c-89)/8)*8
    bottom=math.ceil((d-95)/8)*8
    im=frame.crop((90+left,96+top,90+right,96+bottom))
    poses.put(im,left,top)
    return im

def at_water(x,y,s):
    centre=x-round(48*s)
    edge=shore(centre)
    hits=[]
    for f in range(40,90):
        c=cells[f]
        im=frames[f].resize((round(c['w']*s),round(c['h']*s)),Image.Resampling.BILINEAR)
        row,col=np.where(np.array(im)[:,:,3]>=128)
        xx=x+col+round(c['dx']*s)
        yy=y+row+round(c['dy']*s)
        index=xx-centre+45
        wet=(index>=0)&(index<91)&(yy>=np.array(edge)[index.clip(0,90)])
        if wet.any():
            hits.append((f,int(np.median(xx[wet])),int(np.max(yy[wet]))))
    assert hits and all(b[0]==a[0]+1 for a,b in zip(hits,hits[1:])),hits
    return hits

def ripple(x,y,cx,cy,age,edge,pose,s):
    # Two low, broken, foreshortened wavelets. Bright leading edge and
    # a dark trough. Sample coverage at 4x before clipping to the bank.
    im=Image.new('RGBA',(364,84))
    d=ImageDraw.Draw(im)
    for lag in [0,7]:
        p=(age-lag)/44
        if p<0:continue
        r=2+36*(1-(1-p)**1.7)
        alpha=round(176*(1-p)**1.6)
        for shift,col in [(0,(42,66,75,alpha)),(3,(255,254,250,alpha))]:
            rect=(180-4*r,40-.89*r+shift,180+4*r,40+.89*r+shift)
            for begin,end in [(5,64),(69,161),(169,246),(257,355)]:
                d.arc(rect,begin,end,fill=col,width=3)
    # Reflect only the final few centimetres of snout, broken by the
    # glitter path. The upright body has no dark mirror in this light.
    mirror=Image.new("RGBA",(91,21))
    c=cells[pose]
    muzzle=frames[pose].resize((round(c['w']*s),round(c['h']*s)),Image.Resampling.BILINEAR)
    source=np.asarray(muzzle)
    ox=x+round(c['dx']*s)
    oy=y+round(c['dy']*s)
    for j in range(10):
        sy=cy-oy-1-round(1.32*j)
        if not 0<=sy<muzzle.height:continue
        row=source[sy:sy+1].copy()
        row[:,:,3]=np.uint8(row[:,:,3]*.41*(1-j/10)**1.4)
        jitter=round(1.5*math.sin(j*5+age*.54)+math.sin(j*2-age*.32))
        mirror.paste(Image.fromarray(row),(ox-cx+45+jitter,10+j))
    mirror.alpha_composite(im.resize((91,21),L))
    a=np.array(mirror)
    a[np.arange(21)[:,None]+cy-10<np.array(edge)[None,:]]=0
    return waves.put(Image.fromarray(a),cx-45-x,cy-10-y)

def track(i,x,y,s,starts):
    hits=at_water(x,y,s)
    start,cx,cy=hits[0]
    print('Actor',i,'wet frames',start,hits[-1][0],'at',cx,cy)
    edge=shore(cx)
    rings=[ripple(x,y,cx,cy,j,edge,start+j,s) for j in range(44)]
    ids=[]; waveids=[]
    for tick in range(375):
        phase=next((tick-v for v in starts if 0<=tick-v<120),None)
        if phase is None:
            # Map whole idle cycles to the available pause. Start and end
            # in the neutral pose so the next weight transfer has no pop.
            prev=max([v+120 for v in starts if v+120<=tick],default=0)
            nxt=min([v for v in starts if v>tick],default=375)
            cycles=max(1,round((nxt-prev)/60))
            if prev==0:
                pose=120+(tick-nxt)%60
            elif nxt==375:
                pose=120+(tick-prev)%60
            else:
                pose=120+int((tick-prev)*cycles*60/(nxt-prev))%60
        else:pose=phase
        ids.append(pose)
        waveids.append(rings[pose-start] if start<=pose<start+len(rings) else -1)
    return dict(x=x,y=y,size=s,starts=starts,frames=ids,rings=waveids,
                contact=dict(frame=start,x=cx,y=cy,last=hits[-1][0]),
                shadow=f'shadow{i}',turf=f'turf{i}')

if __name__=='__main__':
    setup();scene()
    cells=[]
    poses=Sheet('dryosaurus')
    waves=Sheet('ripples')
    frames=[animal(f) for f in range(180)]
    actors=[track(i,*m) for i,m in enumerate(marks)]
    poses.finish();waves.finish()
    save(cells,actors)
