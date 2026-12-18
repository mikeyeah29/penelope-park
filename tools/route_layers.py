"""Near-field layers and world-space guides for future animal placement."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from route_art import ART, OUT, WORK, WIDTH, HEIGHT, TILE, RIDGE, NEAR, L, element, bitmap

def foreground():
    fern=Image.open('roku/images/bracken.png')
    tree=element('understory',[(0,0),(763,0),(761,265),(638,340),(630,724),(0,724)],(335,351),.61)
    cycad=element('understory',[(655,720),(655,355),(762,250),(780,0),(1455,0),(1455,720)],(303,222),.66)
    log=element('understory',[(1456,0),(2172,0),(2172,724),(1456,724)],(310,302),.64)
    images={'bracken':fern,'treefern':tree,'cycad':cycad,'log':log,
            'fronds':ImageOps.mirror(fern).resize((402,135),L),
            'palm':ImageOps.mirror(cycad).resize((205,151),L)}
    # A negative x here means a plant crosses the origin. Store one copy
    # and draw offsets modulo the rail length, never duplicate the pixels.
    layout=[('bracken',-123,563),('fronds',1390,641),('palm',2540,623),
            ('log',3630,568),('fronds',3860,627),('cycad',4610,601),
            ('treefern',5350,427),('bracken',5510,614),('palm',6460,643),
            ('log',7267,505),('fronds',7540,603)]
    plants=[]
    for key,x,y in layout:
        im=images[key]
        plants.append(dict(name=key,x=x%NEAR,y=y,w=im.width,h=im.height))
    for name,im in images.items():
        im.save(OUT/(name+'.png'))
    return plants

def guides(bank):
    masks=[]
    dest=ART/'masks'
    dest.mkdir(exist_ok=True)
    def mask(name,im,x,y):
        im.save(dest/(name+'.png'))
        masks.append(dict(name=name,x=x,y=y,w=im.width,h=im.height))
    # Alpha of actual tree layers, clipped to the source frame. Place an
    # actor behind these by redrawing the matching region of the ground.
    for name,x,y in [('twins',2943,79),('buttress',4898,-134)]:
        im=Image.open(WORK/f'tree{x}.png').getchannel('A')
        mask(name,im.crop((0,max(0,-y),im.width,im.height)),x,max(0,y))
    def trace(name,poly):
        x,y=np.min(poly,axis=0).tolist()
        w,h=np.max(poly,axis=0)-[x,y]+1
        a=Image.new('L',(int(w),int(h)))
        ImageDraw.Draw(a).polygon([(u-x,v-y) for u,v in poly],fill=255)
        mask(name,a.filter(ImageFilter.GaussianBlur(.65)),x,y)
    trace('araucaria',[(3592,215),(3677,215),(3682,366),(3692,451),(3708,483),(3750,504),
                       (3655,514),(3526,507),(3588,480),(3604,445),(3605,371),(3595,300)])
    trace('clearing',[(4913,330),(4920,330),(4924,483),(4932,511),(4912,511),(4916,468)])
    # Grass edge with individually varying blade height. Use the real
    # pasture colours in the underlying bank texture when compositing.
    rng=np.random.default_rng(619)
    for name,x,base in [('meadow',1750,543),('glade',4250,570)]:
        alpha=Image.new('L',(1200,42))
        pen=ImageDraw.Draw(alpha)
        for i in range(1200):
            v=21+int(6*np.sin(i/110)+2*np.sin(i/22))
            pen.line((i,v,i,41),fill=255)
            pen.line((i,v,i+int(rng.integers(-4,5)),v-int(rng.integers(1,10))),fill=int(rng.integers(118,256)))
        mask(name,alpha.filter(ImageFilter.GaussianBlur(.4)),x,base-21)
    # Trace the actual pond margin on either side of the world origin.
    for name,x,n in [('pond',0,1190),('inlet',6160,320)]:
        blue=np.asarray(bank.crop((x,436,x+n,655)))[:,:,2]
        y=np.arange(blue.shape[0])[:,None]
        water=blue>125
        top=water.argmax(axis=0)
        bottom=len(y)-water[::-1].argmax(axis=0)
        assert water.any(axis=0).all()
        mask(name,bitmap(((y<top)|(y>=bottom))*255),x,436)
    # Fern visible between the open meadow and the twin tree.
    patch=np.asarray(bank.crop((2855,460,3020,530)),dtype=float)
    yy,xx=np.mgrid[:70,:165]
    shape=(yy>2+.0028*(xx-78)**2)&(yy<62)
    mask('brake',bitmap(np.clip((151-patch[:,:,0])/60,0,1)*shape*255),2855,460)
    shot=json.loads(Path('roku/shot.json').read_text())
    data=dict(units='HD pixels from upper left, x wraps at 6480, y increases down',
              masks=masks,
              walks=[
                  dict(name='meadow',feet=[[1410,516],[1850,524],[2340,540],[2750,536],[2930,512],[3160,525]],behind=['meadow','brake']),
                  dict(name='woodland',feet=[[3370,560],[3700,570],[4110,535],[4570,559],[4790,565]],behind=['glade']),
                  dict(name='clearing',feet=[[4450,505],[4760,504],[4930,499],[5180,498],[5520,500],[5780,518]],behind=['clearing','buttress'])],
              browse=[dict(feet=[3460,552],leaves=[3502,287],reach=269),
                      dict(feet=[3888,552],leaves=[3942,303],reach=255)],
              drinks=[dict(feet=[a['x'],a['y']],muzzle=[a['contact']['x'],a['contact']['y']]) for a in shot['actors']])
    (ART/'staging.json').write_text(json.dumps(data,indent=2)+'\n')

def export(bank):
    guides(bank)
    data=dict(duration=180000,displayfps=30,travel=WIDTH,far=RIDGE,near=NEAR,
              tile=TILE,tiles=[f'ground{i}' for i in range(WIDTH//TILE)],
              plants=foreground(),debug=False)
    Path('route/route.json').write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    bank=Image.new('RGBA',(WIDTH,HEIGHT))
    for i in range(WIDTH//TILE):
        bank.paste(Image.open(OUT/f'ground{i}.png'),(i*TILE,0))
    export(bank)
