"""Build cropped animal atlases and deterministic performance data for M5."""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'wildlife'
WORK=ROOT/'.work/m5'
ART=ROOT/'art/route'
L=Image.Resampling.LANCZOS
SEED=180126
NAMES=['parasaurolophus','ankylosaurus','apatosaurus','iguanodon']
LAP=2700
def read(path):return json.loads(path.read_text())
def save(path,data):path.write_text(json.dumps(data,separators=(',',':'))+'\n')

class Atlas:
    def __init__(self,name):
        self.name=name
        self.parts=[]
    def add(self,im,x,y):
        self.parts.append((im,[None,None,None,im.width,im.height,x,y]))
        return len(self.parts)-1
    def pack(self):
        sheets=[];rows=[];ends=[]
        for im,cell in sorted(self.parts,key=lambda p:-p[0].height):
            w,h=im.size
            for row in rows:
                if row[1]+w<=2048 and row[3]>=h:break
            else:
                if not ends or ends[-1]+h>2048:
                    sheets.append(Image.new('RGBA',(2048,2048)));ends.append(0)
                row=[len(sheets)-1,0,ends[-1],h]
                rows.append(row);ends[-1]+=h+2
            sheet,x,y,_=row
            sheets[sheet].paste(im,(x,y))
            cell[:3]=[sheet,x,y];row[1]+=w+2
        names=[]
        for j,im in enumerate(sheets):
            name=self.name+str(j)
            im.crop((0,0,2048,ends[j]-2)).save(OUT/'images'/(name+'.png'))
            names.append(name)
        return dict(images=names,cells=[c for _,c in self.parts])

def shade(im,name,anchor,feet):
    # Project broad body shade, then narrow and darken it beneath loaded feet.
    ax,ay=anchor
    span,offset,depth={'parasaurolophus':(102,17,10),'ankylosaurus':(125,30,14),
                       'apatosaurus':(176,33,16),'iguanodon':(114,22,11)}[name]
    layer=Image.new('RGBA',im.size)
    for radius,stretch,opacity,blur in [(span,depth,80,5),(span*.69,depth*.66,74,3)]:
        patch=Image.new('RGBA',im.size)
        x=ax+offset+13;y=ay+1
        ImageDraw.Draw(patch).ellipse((x-radius,y-stretch,x+radius,y+stretch),fill=(34,22,10,opacity))
        layer.alpha_composite(patch.filter(ImageFilter.GaussianBlur(blur)))
    patch=Image.new('RGBA',im.size)
    for x,y,loaded in feet:
        if not loaded:continue
        x+=ax+5;y+=ay
        ImageDraw.Draw(patch).ellipse((x-14,y-2,x+14,y+2),fill=(22,14,7,191))
    layer.alpha_composite(patch.filter(ImageFilter.GaussianBlur(1.4)))
    layer.alpha_composite(im)
    return layer

def cut(atlas,im,anchor,x0,x1,grid=1):
    ax,ay=anchor
    piece=im.crop((x0,0,x1,im.height))
    bounds=piece.getbbox()
    if not bounds:return []
    l,t,r,b=bounds
    l=(l+x0-ax)//grid*grid;t=(t-ay)//grid*grid
    r=math.ceil((r+x0-ax)/grid)*grid;b=math.ceil((b-ay)/grid)*grid
    return [atlas.add(im.crop((ax+l,ay+t,ax+r,ay+b)),l,t)]

def performance(rng,clips,begin=0,bursts=()):
    # Each segment ends on an exclusive tick. Walkers reset only while the
    # entire path is offscreen. Non-walkers have their own free-running clock.
    steps=[];tick=0;dx=0
    def append(index,length):
        nonlocal tick,dx
        tick+=length
        steps.append([tick,index,dx])
        dx+=clips[index]['stride']
    if bursts:
        for lap in range(3):
            dx=0
            start=lap*LAP+begin+rng.randrange(57)
            while tick+81<start:append(0,rng.randint(42,55))
            append(0,start-tick)
            for n in bursts:
                for _ in range(n):append(1,clips[1]['count'])
                for _ in range(rng.randint(1,2)):append(0,rng.randint(39,55))
            end=(lap+1)*LAP
            assert tick<end
            while tick+84<end:append(0,rng.randint(42,54))
            append(0,end-tick)
    else:
        for _ in range(7):
            append(1,clips[1]['count'])
            for _ in range(rng.randint(1,3)):
                append(0,rng.randint(39,63) if clips[0]['count']==24 else rng.randint(60,84))
    return dict(period=tick,steps=steps)

def actor(rng,clips,x,y,phase=0,size=1,begin=0,bursts=()):
    return dict(x=x,y=y,phase=phase,size=size,**performance(rng,clips,begin,bursts))

def clips(idle,action,count,stride):
    return [dict(name='idle',first=0,count=idle,stride=0,next=[0,1]),
            dict(name=action,first=idle,count=count,stride=stride,next=[0,1] if stride else [0])]

def environment():
    bank=Image.new('RGBA',(6480,720))
    for i in range(9):
        bank.paste(Image.open(ROOT/f'route/images/ground{i}.png'),(720*i,0))
    return bank

def overlay(atlas,bank,mask,box):
    x,y,w,h=box
    im=bank.crop((x,y,x+w,y+h))
    im.putalpha(mask)
    return atlas.add(im,x,y)

def grass(atlas,bank,x,y,w,height,seed):
    rng=random.Random(seed)
    mask=Image.new('L',(w,16))
    pen=ImageDraw.Draw(mask)
    for i in range(w):
        edge=9+rng.randrange(3)
        pen.line((i,edge,i,15),fill=255)
        pen.line((i,edge,i+rng.randint(-3,3),edge-rng.randint(1,height)),fill=rng.randint(105,238))
    blades=np.asarray(mask.filter(ImageFilter.GaussianBlur(.35)),dtype=float)
    # Feather the grass back into the long cast shadow below the toes.
    blades*=np.clip((15-np.arange(16)[:,None])/4,0,1)
    return overlay(atlas,bank,Image.fromarray(blades.astype('uint8')),(x,y-6,w,16))

def branch(atlas,bank):
    # Re-sample the actual canopy around the bite. The ends stay attached.
    x,y,w,h=3485,263,93,48
    im=bank.crop((x,y,x+w,y+h))
    yy,xx=np.mgrid[:h,:w]
    falloff=np.clip((xx-8)/10,0,1)*np.clip((w-xx)/60,0,1)*np.sin(np.pi*yy/h)**2
    frames=[]
    for amount in (1,2,3,4,5):
        src=yy-amount*falloff
        a=np.floor(src).astype(int)
        k=(src-a)[:,:,None]
        rgb=np.asarray(im)
        bent=Image.fromarray(np.uint8(rgb[a,xx]*(1-k)+rgb[np.minimum(a+1,h-1),xx]*k))
        bent.putalpha(Image.fromarray(np.uint8(255*np.clip(falloff*6,0,1))))
        frames.append(atlas.add(bent,x,y))
    return frames

def new_group(name,bank,rng):
    folder=WORK/name
    meta=read(folder/'poses.json')
    ax,ay=meta['anchor'];idle=meta['idle']
    atlas=Atlas(name)
    poses=[];fixed=[];before=[];after=[];events=[]
    for j,sample in enumerate(meta['samples']):
        im=Image.open(folder/f'{j:03d}.png').convert('RGBA')
        im=im.resize((im.width//2,im.height//2),L)
        l,t,r,b=im.getbbox()
        assert min(l,t,im.width-r,im.height-b)>0,(name,j,im.getbbox())
        im=shade(im,name,(ax,ay),sample['feet'])
        if name=='apatosaurus':
            # Pelvis, planted limbs and tail are stationary throughout this take.
            if j==0:
                fixed=cut(atlas,im,(ax,ay),0,ax+79)
                feet=im.crop((0,ay-56,im.width,im.height))
                fixed+=cut(atlas,feet,(ax,56),ax+79,im.width)
            im=im.crop((0,0,im.width,ay-56))
            edges=[ax+79,ax+144,ax+200,ax+250,ax+290,im.width]
        elif name=='parasaurolophus':edges=[0,ax-48,ax+64,im.width]
        else:edges=[0,ax-44,ax+94,im.width]
        parts=fixed.copy()
        for left,right in zip(edges,edges[1:]):
            parts+=cut(atlas,im,(ax,ay),left,right,8 if name=='parasaurolophus' else 1)
        poses.append(parts)
    action={'ankylosaurus':'crop','apatosaurus':'browse'}.get(name,'walk')
    seq=clips(idle,action,len(poses)-idle,meta['stride'])
    if name=='parasaurolophus':
        bounds=(1310,2460)
        actors=[actor(rng,seq,1500,506,size=.875,begin=335,bursts=[2,2,2]),
                actor(rng,seq,1950,538,begin=440,bursts=[3,1,2])]
        after=[grass(atlas,bank,1440,506,435,5,12),grass(atlas,bank,1880,538,489,6,13)]
    elif name=='ankylosaurus':
        bounds=(2460,2860)
        actors=[actor(rng,seq,2653,519,29)]
        after=[grass(atlas,bank,2595,519,237,8,14)]
        events=[dict(name='crop',pose=idle+30,target=[2795,513])]
    elif name=='apatosaurus':
        bounds=(2920,3575)
        actors=[actor(rng,seq,3230,535,54)]
        after=[grass(atlas,bank,3170,535,221,7,15)]
        contact=[i for i,p in enumerate(meta['samples']) if math.dist(p['mouth'],[272,-248])<=4.5]
        assert contact
        cells=branch(atlas,bank)
        pull=[1,2,3,4,5,5,4,4,4,3,3,2,1,1]
        events=[dict(name='bite',pose=contact[0],target=[3502,287],cells=[cells[i-1] for i in pull])]
    else:
        bounds=(4420,5660)
        actors=[actor(rng,seq,4650,501,begin=1450,bursts=[3,3,3,3,3,2])]
        after=[grass(atlas,bank,4590,501,990,6,16)]
        for m in read(ART/'staging.json')['masks']:
            if m['name'] not in ('buttress','clearing'):continue
            mask=Image.open(ART/'masks'/(m['name']+'.png'))
            x,y=m['x'],m['y']
            top=330-y
            mask=mask.crop((0,top,mask.width,mask.height))
            after.append(overlay(atlas,bank,mask,(x,330,*mask.size)))
    if meta['stride']:
        events=[dict(name='stance',pose=j,feet=[i for i,p in enumerate(sample['feet']) if p[2]])
                for j,sample in enumerate(meta['samples']) if j>=idle]
    return dict(name=name,bounds=bounds,clips=seq,anchor=[ax,ay],poses=poses,events=events,
                before=before,after=after,actors=actors,**atlas.pack())

def pond(rng):
    data=read(ROOT/'roku/shot.json')
    images=[n for n in data['images'] if n not in ('bank0','bank1','ridge','bracken')]
    cells=[[images.index(c['sheet']),*[c[k] for k in ('x','y','w','h','dx','dy')]] for c in data['cells']]
    poses=[[k] for k in list(range(120,180))+list(range(120))]
    seq=clips(60,'drink',120,0)
    actors=[];events=[]
    def sprite(name,x,y):
        w,h=Image.open(ROOT/'roku/images'/(name+'.png')).size
        cells.append([images.index(name),0,0,w,h,x,y])
        return len(cells)-1
    for i,a in enumerate(data['actors']):
        p=actor(rng,seq,a['x'],a['y'],[51,0,0][i],a['size'])
        if i:p['phase']=p['period']-[0,16,108][i]
        p['shadow']=sprite(a['shadow'],-68,-18)
        p['turf']=sprite(a['turf'],-32,-7)
        p['rings']=[-1]*180
        for f,r in zip(a['frames'],a['rings']):
            if r>=0:p['rings'][60+f]=r
        events.append(dict(name='drink',actor=i,pose=60+a['contact']['frame'],
                           target=[a['contact']['x'],a['contact']['y']]))
        actors.append(p)
    return dict(name='dryosaurus',bounds=[460,1210],images=images,cells=cells,clips=seq,
                anchor=[90,96],poses=poses,events=events,before=[],after=[],actors=actors)

if __name__=='__main__':
    (OUT/'images').mkdir(parents=True,exist_ok=True)
    bank=environment();rng=random.Random(SEED)
    groups=[pond(rng)]
    for name in NAMES:
        group=new_group(name,bank,rng)
        groups.append(group)
        print(name,len(group['poses']),'poses',len(group['images']),'sheets',flush=True)
    save(OUT/'cast.json',dict(seed=SEED,fps=15,groups=groups))

