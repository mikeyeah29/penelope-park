"""Review the 8A head studies without overwriting release artwork or timings."""
from functools import lru_cache
import json, sys
from PIL import Image, ImageFont, ImageDraw, ImageChops
from atmosphere_preview import Valley
from herd_pack import shade, Atlas, cut
from herd_preview import video, state, ROOT, FRAMES, position, rnd

MEADOW='--parasaurolophus' in sys.argv
SPECIES='parasaurolophus' if MEADOW else 'iguanodon'
LOCATION='meadow' if MEADOW else 'clearing'
GROUP=1 if MEADOW else 4
WORK=ROOT/'.work'/('m8p' if MEADOW else 'm8')
DEST=ROOT/'review/8a'
DEST.mkdir(exist_ok=True,parents=True)
META=json.loads((WORK/'poses.json').read_text())
START=936 if MEADOW else FRAMES+3190
COUNT=360
SAMPLE=1096 if MEADOW else FRAMES+3460
L=Image.Resampling.LANCZOS
INK=(17,34,35)
PAPER=(246,243,228)
SAGE=(179,207,182)
GOLD=(237,195,117)

class Study(Valley):
    def __init__(self):
        super().__init__()
        group=self.groups[GROUP]
        assert group['name']==SPECIES and group['anchor']==META['anchor']
        assert group['clips'][1]['stride']==META['stride']
        assert len(group['poses'])==len(META['samples'])==60
        self.regenerated={}
        ax,ay=META['anchor']
        w,h=(368,216) if MEADOW else (376,192)
        # The end of the new crest crosses the old +64 px sprite boundary.
        # Rebuild both affected regions on the same grid as the release.
        edges=[-48,64,w-ax] if MEADOW else [94,w-ax]
        for pose,ids in enumerate(group['poses']):
            with Image.open(WORK/f'poses/{pose:03d}.png') as source:
                assert source.size==(2*w,2*h)
                image=source.convert('RGBA').resize((w,h),L)
            left,top,right,bottom=image.getbbox()
            assert min(left,top,w-right,h-bottom)>0, pose
            image=shade(image,SPECIES,(ax,ay),META['samples'][pose]['feet'])
            atlas=Atlas(SPECIES)
            for x0,x1 in zip(edges,edges[1:]):
                cut(atlas,image,(ax,ay),ax+x0,ax+x1,8 if MEADOW else 1)
            for key,part in zip(ids[1:] if MEADOW else ids[-1:],atlas.parts,strict=True):
                self.regenerated[key]=part

    @lru_cache(maxsize=1024)
    def sprite(self,index,id,size):
        if index!=GROUP or id not in self.regenerated:
            return super().sprite(index,id,size)
        image,cell=self.regenerated[id]
        dx,dy=cell[-2:]
        if size!=1:
            image=image.resize((rnd(image.width*size),rnd(image.height*size)),Image.Resampling.BILINEAR)
        return image,rnd(dx*size),rnd(dy*size)

def font(name,size):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name+'.ttf',size)

def label(im,x,y,text,size,fill=PAPER,face='Arial Bold',anchor='lt'):
    ImageDraw.Draw(im).text((x,y),text,font=font(face,size),fill=fill,anchor=anchor)

def compose(before,after):
    # The reference is supplied at a three-quarter angle. Both profile
    # portraits come from the same Blender camera, rest pose and lighting.
    board=Image.new('RGB',(2400,1584),INK)
    label(board,72,53,'DINOSAUR VALLEY     /     08 A',26,GOLD)
    label(board,68,109,SPECIES.capitalize(),82,PAPER,'Georgia')
    label(board,2328,164,'Head study     /     '+('Open meadow' if MEADOW else 'Woodland clearing'),33,SAGE,'Arial','rt')
    panels=[('Supplied artwork','Three-quarter view',None),
            ('Original profile','Version 0.7','original'),
            ('Revised profile','Milestone 8A','revised')]
    for i,(title,detail,key) in enumerate(panels):
        x=72+i*760
        if key:
            img=Image.new('RGB',(736,552),(59,77,73))
            pic=Image.open(WORK/(key+'.png')).convert('RGBA').resize(img.size,L)
            img.paste(pic,(0,0),pic)
        else:
            original=Image.open(next((ROOT/'references/dinosaurs').glob('01 -*' if MEADOW else '04 -*'))).convert('RGB')
            img=original.crop((347,41,599,230) if MEADOW else (413,69,641,240)).resize((736,552),L)
        board.paste(img,(x,224))
        label(board,x,803,title,35)
        label(board,x,857,detail,27,SAGE,'Arial')
    ImageDraw.Draw(board).line((72,928,2328,928),fill=(74,94,85),width=2)
    g=after.groups[GROUP]
    pose,x,y=state(g,g['actors'][-1],SAMPLE//2)
    x-=position(SAMPLE,6480)
    for i,(pl,title) in enumerate(((before,'Original'),(after,'Revised'))):
        left=72+1140*i
        label(board,left,966,title+' in the '+LOCATION,30,GOLD)
        patch=pl.draw(SAMPLE).crop((x-249,y-207,x+251,y+17) if MEADOW else (x-206,y-161,x+214,y+27))
        board.paste(patch.resize((1116,500),L),(left,1020))
    board.save(DEST/(SPECIES+'.png'))
    board.resize((1200,792),L).save(WORK/'board.jpg',quality=96)
    after.draw(SAMPLE).save(DEST/(LOCATION+'.png'))

def details(before,after):
    # Use a smooth ground-relative camera for the comparison. Follow the
    # nominal walk speed continuously, avoiding sub-frame pose judder.
    group=after.groups[GROUP]
    actor=group['actors'][-1]
    for n in range(START,START+COUNT):
        result=Image.new('RGB',(1280,720),INK)
        label(result,36,34,SPECIES.capitalize(),52,PAPER,'Georgia')
        label(result,1244,59,'DINOSAUR VALLEY     /     08 A',20,GOLD,'Arial Bold','rt')
        positions=[state(group,actor,i)[1] for i in range(n//2-6,n//2+7)]
        x=round(sum(positions)/len(positions))+(90 if MEADOW else 118)-position(n,6480)
        for i,(pl,title) in enumerate(((before,'Original  /  0.7'),(after,'Revised  /  8A'))):
            patch=pl.draw(n).crop((x-92,324,x+92,474) if MEADOW else (x-92,334,x+92,484))
            result.paste(patch.resize((632,515),L),(648*i,121))
            label(result,32+648*i,666,title,24,SAGE if not i else GOLD)
        yield result

def verify(before,after):
    group=after.groups[GROUP]
    sizes={a['size'] for a in group['actors']}
    for key in after.regenerated:
        for size in sizes:after.sprite(GROUP,key,size)
    seen=[set() for a in group['actors']]
    for n in range(START,START+COUNT):
        diff=ImageChops.difference(before.draw(n),after.draw(n))
        for actor,poses in zip(group['actors'],seen):
            pose,x,y=state(group,actor,n//2)
            poses.add(pose)
            x-=position(n,6480)
            size=actor['size']
            rect=(x-48*size,y-196*size,x+184*size,y+28*size) if MEADOW else (x+94,y-170,x+188,y+22)
            diff.paste((0,0,0),tuple(map(rnd,rect)))
        assert diff.getbbox() is None,n
    assert all(min(s)<24 and max(s)>=24 for s in seen)
    print('Checked',COUNT,'landscape frames. Distinct poses per actor:',[len(s) for s in seen])

if __name__=='__main__':
    before,after=Valley(),Study()
    compose(before,after)
    if '--stills' not in sys.argv:
        verify(before,after)
        video('8a/'+LOCATION+'.mp4',(after.draw(n) for n in range(START,START+COUNT)))
        video('8a/parasaurolophus-comparison.mp4' if MEADOW else '8a/comparison.mp4',details(before,after))
