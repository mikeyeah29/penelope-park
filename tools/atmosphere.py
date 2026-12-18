"""M6 effects. Generate an RGBA atlas, ground and foreground cues, and bite timing."""
import json
from math import sin, cos, tau, pi, sqrt
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'atmosphere'
ART = ROOT/'art/route/masks'
FPS = 15
L = Image.Resampling.LANCZOS

def ground():
    bank = Image.new('RGB',(6480,720))
    for i in range(9):
        bank.paste(Image.open(ROOT/f'route/images/ground{i}.png'),(720*i,0))
    water = Image.new('L',bank.size)
    for name,x in [('pond',0),('inlet',6160)]:
        mask = Image.open(ART/(name+'.png'))
        water.paste(mask.point(lambda v: 255-v),(x,436))
    # Exclude bank, reeds, the silhouettes of foreground bushes and dark soil.
    r,g,b = np.asarray(bank,dtype=float).transpose(2,0,1)
    wet = (np.asarray(water)>0) & (b>126) & (b>r-6) & (g>115)
    return bank,Image.fromarray(wet.astype('uint8')*255).filter(ImageFilter.MinFilter(3))

def water_light(bank,mask,x,y,w,h,seed):
    """Two trains of capillary waves interfere in a soft oval of reflected sky.
    Use the plate's actual highlights as the bright facets dim and reappear.
    """
    rng=np.random.default_rng(seed)
    box=(x,y,x+w,y+h)
    colour=np.asarray(bank.crop(box),dtype=float)
    glints=np.clip((colour.min(axis=2)-192)/48,0,1)
    rows,cols=np.mgrid[:h,:w]
    envelope=np.clip(1-((cols-w/2)/(w*.5))**2-((rows-h/2)/(h*.5))**2,0,1)
    envelope=np.minimum(1,envelope*2)*np.asarray(mask.crop(box))/255
    waves=[]
    for j in range(7):
        # Shorter waves travel faster, with a compressed axis in perspective.
        phase=cols*rng.uniform(-.54,.57)+rows*rng.uniform(.86,2.18)+rng.uniform(0,tau)
        waves.append((phase,[1,2,-1,2,-2,3,-1][j]))
    for i in range(18):
        slope=sum(np.sin(a+speed*tau*i/18) for a,speed in waves)/sqrt(3.5)
        bright=np.clip((slope-1.05)*.9,0,1)
        trough=np.clip((-slope-.36)*.72,0,1)
        alpha=(bright*.92+trough*(.08+.48*glints))*envelope
        rgba=np.empty((h,w,4),dtype='uint8')
        rgba[:,:,:3]=np.where((slope>0)[:,:,None],[255,253,240],[84,114,138])
        rgba[:,:,3]=np.rint(alpha*255)
        rgba[rgba[:,:,3]==0]=0
        yield Image.fromarray(rgba)

def rings():
    """A tiny disturbance. Two broken crests expand and lose contrast."""
    for tick in range(39):
        image=Image.new('RGBA',(112*4,26*4))
        draw=ImageDraw.Draw(image)
        for j in (0,6):
            age=(tick-j)/39
            if age<=0:continue
            radius=4*(3+49*age**.71)
            amplitude=sin(min(1,age*9)*pi/2)*(1-age)**1.45
            for dy,colour,a in [(3,(47,84,107),104),(0,(255,253,237),178)]:
                cy=52+dy+age*5
                rect=(224-radius,cy-radius*.178,224+radius,cy+radius*.178)
                for start,end in [(4,70),(79,151),(162,218),(236,352)]:
                    draw.arc(rect,start+j,end+j,fill=(*colour,round(a*amplitude)),width=4)
        yield image.resize((112,26),L)

def frond(f,mirror=False):
    """Project a tapered 3-D stem and paired leaflets from above the forest floor.
    Integrate fixed-length segments. The anchored rachis bends progressively,
    with a tip lag and a smaller, faster torsion across the leaf blades.
    """
    t=tau*f/28
    s=4
    im=Image.new('RGBA',(188*s,106*s))
    pen=ImageDraw.Draw(im)
    rng=np.random.default_rng(901 if mirror else 236)
    def project(p):
        x,y,z=p
        return (round((188-x if mirror else x)*s),round((103-z*.982-y*.187)*s))
    def wind(u):
        return .051*sin(t-.93*u)+.017*sin(2*t-1.32*u+.23)+.008*cos(3*t-1.85*u)
    p=np.array([7.,0.,0.])
    stem=[p]
    facets=[]
    for j in range(1,43):
        u=j/42
        pitch=1.02-1.54*u+wind(u)*u*1.8
        yaw=.12*cos(u*3)+.37*wind(u)
        tangent=np.array([cos(pitch)*cos(yaw),cos(pitch)*sin(yaw),sin(pitch)])
        p=p+4.32*tangent
        stem.append(p)
        lateral=np.array([-sin(yaw),cos(yaw),0.])
        normal=np.cross(tangent,lateral)
        if j<3:continue
        for side in (-1,1):
            length=(8+29*sin(u*pi)**.67)*(1-u**3)**.48*rng.uniform(.81,1.11)
            if length<1:continue
            twist=.43+.24*sin(u*4)+wind(u)*u*1.7
            axis=lateral*cos(twist)+normal*sin(twist)
            blade=side*axis*.79+tangent*(.43+.32*u)
            width=(1.23+1.33*sin(u*pi))*(1-u**3)**.5
            colour=np.array([103,117,31] if side>0 else [66,80,18])*rng.uniform(.72,1.26)
            colour*=.78+.28*u+.45*wind(u)
            mid=p+side*tangent*.86
            strips=[]
            for k in range(9):
                q=k/8
                spread=width*sin(pi*q)**.71*(.75 if k%2 else 1)
                c=mid+blade*length*q
                c[2]+=length*(.11*sin(q*pi)-(.28+.22*u)*q*q)
                strips.append((c-tangent*spread,c+normal*spread*.24,c+tangent*spread))
            for k,(a,b) in enumerate(zip(strips,strips[1:])):
                for e,shade in [(0,.69),(1,1.17)]:
                    patch=[a[e],a[e+1],b[e+1],b[e]]
                    pigment=tuple(np.uint8(np.clip(colour*shade*(1-.018*k+.13*sin(j*25+k*19)),0,255)))
                    facets.append((mid[1]+side*k*1.1,patch,pigment))
    for _,poly,col in sorted(facets,key=lambda el:-el[0]):
        pen.polygon([project(v) for v in poly],fill=(*col,252))
    for i,(a,b) in enumerate(zip(stem,stem[1:])):
        width=round(9-6*i/42)
        pen.line([project(a),project(b)],(47,53,9,235),width=width)
        pen.line([project(a),project(b)],(139,139,48,185),width=max(1,width//3))
    im=im.resize((188,106),L)
    # Bury the base in the existing crown and feather the last few pixels.
    a=np.array(im)
    a[:,:,3]=np.rint(a[:,:,3]*np.clip((105-np.arange(106)[:,None])/21,0,1))
    return Image.fromarray(a).filter(ImageFilter.GaussianBlur(.5))

def pack(frames):
    cells=[None]*len(frames)
    atlas=Image.new('RGBA',(2048,2048))
    x=y=row=0
    for index in sorted(range(len(frames)),key=lambda k:-frames[k].height):
        im=frames[index]
        if x+im.width>atlas.width:
            x=0;y+=row+1;row=0
        assert y+im.height<=atlas.height
        atlas.paste(im,(x,y))
        cells[index]=[x,y,im.width,im.height]
        x+=im.width+1
        row=max(row,im.height)
    return atlas.crop((0,0,2048,y+row)),cells

def export():
    bank,mask=ground()
    frames=[]
    data=dict(fps=FPS,water=[],leaves=[],shoreEnd=1210,preload=4690)
    (OUT/"images").mkdir(exist_ok=True,parents=True)
    def finish(layer):
        atlas,data[layer+"Cells"]=pack(frames)
        for cue in data[layer]:
            cue['width']=frames[cue['first']].width
            cue.setdefault('pulse',False)
        atlas.save(OUT/"images"/(layer+".png"))
        print(layer,len(frames),"cells,",atlas.size,atlas.width*atlas.height*4,"decoded bytes")
        frames.clear()
    def add(images):
        index=len(frames)
        frames.extend(images)
        return index
    for j,(x,y,w,h) in enumerate([
        (6204,501,148,32),(6342,517,138,41),(65,506,155,44),
        (162,478,157,54),(254,528,176,32),(360,555,162,51),
        (446,511,155,42),(559,552,155,43),(687,526,150,41),
        (782,563,105,36),(916,539,136,33),(1053,542,109,28)]):
        start=add(water_light(bank,mask,x,y,w,h,1107+j))
        data['water'].append(dict(x=x,y=y,first=start,count=18,period=22+j%5*2,phase=j*7))
    start=add(rings())
    for x,y,period,phase in [(6380,524,271,103),(86,546,349,190),(410,560,241,203),
                             (628,567,377,29),(914,555,319,245)]:
        data['water'].append(dict(x=x-56,y=y-13,first=start,count=39,period=period,phase=phase,pulse=True))
    finish("water")
    for mirrored in [False,True]:
        start=add(frond(i,mirrored).crop((16 if mirrored else 2,26,186 if mirrored else 172,105)) for i in range(28))
        sites=([(8354,536),(2607,605),(4750,573),(5560,590),(7392,611)] if not mirrored
               else [(1554,602),(4030,587),(5309,406),(7709,564)])
        for j,(x,y) in enumerate(sites):
            data['leaves'].append(dict(x=x+(16 if mirrored else 2),y=y+26,first=start,count=28,
                period=79+7*j+int(mirrored)*5,phase=13+21*j+int(mirrored)*11))
    # Indices address the five existing contact poses. A small recovery
    # after the strongest deflection damps out as the mouth leaves the twig.
    data['bite']=[0,1,2,3,4,4,3,3,2,2,2,1,1,0,0]
    finish("leaves")
    (OUT/'effects.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__':export()
