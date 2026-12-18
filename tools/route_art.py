"""Build M4's circular HD landscape from the local pond and three new plates."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ART=Path('art/route')
OUT=Path('route/images')
WORK=Path('.work/route')
WIDTH=6480
HEIGHT=720
TILE=720
RIDGE=1296
NEAR=8424
L=Image.Resampling.LANCZOS
def smooth(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)
def bitmap(a):
    return Image.fromarray(np.clip(a+.5,0,255).astype('uint8'))
def layer(name):
    return Image.open(ART/(name+'.png')).convert('RGB')
def curves(x,pts):
    return np.interp(x,*zip(*pts))

def extract(name, width):
    im=layer(name)
    p=np.asarray(im,dtype='float32')
    y,x=np.mgrid[:724,:2172]
    r,g,b=p.transpose(2,0,1)
    # Isolate foliage against the blue haze. The hand-drawn top and bottom
    # guides exclude the distant hillside and keep filtered sun in the trunks.
    if name=='meadow':
        key=np.minimum(b-100,b-.70*g-.22*r+5)
        top=[(0,75),(450,86),(500,80),(700,139),(765,144),(805,119),(900,100),
             (1040,135),(1180,147),(1350,95),(1420,119),(1490,93),(1590,103),(1740,0)]
        bottom=220
        gain=[.91,.982,.84]
    elif name=='grove':
        key=np.minimum(b-123,b-.69*g-.28*r-5)
        top=[(0,127),(155,146),(210,135),(266,126),(285,72),(315,42),(425,0),(675,0),(760,34),
             (769,73),(911,64),(1027,105),(1300,96),(1600,105),(1800,131),(2150,109)]
        bottom=246
        gain=[.88,1.03,.80]
    else:
        key=np.minimum(b-126,b-.66*g-.32*r-4)
        top=[(0,0),(1325,0),(1550,41),(1670,37),(1810,70),(1970,75),(2171,114)]
        bottom=204
        gain=[.96,1.02,.90]
    alpha=smooth(.5-key/20)*smooth((y-curves(x,top)+7)/8)
    alpha=np.maximum(alpha,smooth((y-bottom+36)/36))
    if name=='shore':alpha=np.maximum(alpha,smooth((1220-x)/130))
    if name=='meadow':
        # The right-hand tree in this plate extends beyond its top edge.
        # Follow the crown below it where the taller grove takes over.
        guide=curves(x,[(1600,0),(1620,80),(1647,100),(1665,114),(1695,134),(1770,165)])
        alpha*=smooth((y-guide+np.sin(x/4)*3+np.sin(x)*2+8)/13)
        # The opening crown overlaps a smaller sunlit tree in the pond
        # image. Taper its lower edge along the actual leaf clusters.
        edge=curves(y,[(0,295),(141,299),(160,317),(187,359),(215,402),(284,416)])
        alpha*=np.maximum(smooth((y-252)/35),smooth((x-edge+(g-85)*.52+np.sin(y*.37)*6)/22))
    mask=bitmap(alpha*255)
    # Only retain islands supported by the tree line below them.
    support=mask.filter(ImageFilter.MaxFilter(5)).point(lambda v:255 if v>=140 else 0)
    ImageDraw.floodfill(support,(1086,723),128)
    keep=support.point(lambda v:255 if v==128 else 0).filter(ImageFilter.MaxFilter(5))
    mask=bitmap(np.asarray(keep)*alpha).filter(ImageFilter.GaussianBlur(.44))
    ground=smooth((y-390)/130)
    grade=1+ground[:,:,None]*(np.array(gain)-1)
    if name=='shore':
        grade=1+(grade-1)*(1-smooth((x-740)/160))[:,:,None]
    if name=='meadow':
        # Subdue the amber flare along the left edge.
        p=(p-23*(1-smooth((x-360)/650))[:,:,None])*[1.01,1.045,.97]
    if name=='grove':
        p=p*[1.035,1,.95]+[3,0,0]
    im=bitmap(p*grade)
    im.putalpha(mask)
    # Match the ground plane at the overlaps. Keep the central subjects
    # undistorted and vary the banks only near the joins.
    if name=='meadow':
        v=y+(1-smooth((x-470)/1060))*65*np.minimum(y/380,(723-y)/343)
    elif name=='grove':
        v=y+40*(1-smooth((x-80)/420))*np.minimum(y/465,(723-y)/258)
    else:
        shift=52+smooth((x-650)/800)*5
        v=y-shift*np.minimum(y/475,(723-y)/248)
        v+=smooth((y-474)/142)*(1-smooth((y-616)/107))*14*smooth((x-1100)/285)
    row=np.clip(v,0,722.999).astype(int)
    frac=(v-row)[:,:,None]
    a=np.asarray(im)
    result=bitmap(a[row,x]*(1-frac)+a[row+1,x]*frac)
    return result.resize((width,HEIGHT),L)

def mix(left,right,centre,feather):
    """A winding join inside co-moving leaves, broadening over open turf."""
    w,h=left.size
    y,x=np.mgrid[:h,:w]
    boundary=curves(y,centre)+5*np.sin(y/13)+3*np.sin(y/4)+2*np.cos(y/2)
    soft=curves(y,feather)
    # Route the join around branches. Match premultiplied colour and
    # coverage so the path prefers gaps over cutting through tree tops.
    a=np.asarray(left.convert('RGBa'),dtype=float)
    b=np.asarray(right.convert('RGBa'),dtype=float)
    cost=np.abs(a-b).mean(axis=2)+.007*(x-boundary)**2
    cost[:, :10]=cost[:, -10:]=1e7
    prev=np.zeros_like(cost,dtype=int)
    for j in range(1,h):
        opts=np.stack([np.roll(cost[j-1],k)+abs(k)*1.4 for k in range(-3,4)])
        prev[j]=opts.argmin(axis=0)-3
        cost[j]+=opts.min(axis=0)
    seam=[int(cost[-1].argmin())]
    for j in range(h-1,0,-1):seam.append(seam[-1]-prev[j,seam[-1]])
    path=np.array(seam[::-1])[:,None]
    open_ground=smooth((soft-27)/70)
    boundary=path*(1-open_ground)+open_ground*boundary
    # Break up the edge with the actual high frequency leaf texture.
    detail=left.convert("L")
    delta=np.array(detail,dtype=float)-np.array(detail.filter(ImageFilter.GaussianBlur(3)))
    grain=np.random.default_rng(42).normal(0,1.1,(h,w))
    boundary+=(np.clip(delta*.26,-9,9)+grain)*(1-open_ground)
    soft=np.maximum(27,soft*open_ground)
    mask=bitmap(smooth((x-boundary)/soft+.5)*255)
    # Use premultiplied colour so empty pixels never darken fine crowns.
    return Image.composite(right.convert('RGBa'),left.convert('RGBa'),mask).convert('RGBA')

def patch(world,insert,start,end,centre,feather):
    old=world.crop((start,0,end,HEIGHT))
    new=insert.crop((0,0,end-start,HEIGHT))
    section=mix(old,new,centre,feather)
    if start==1430:
        # Keep the underlying small trees wherever the new crown ends.
        top=old.crop((0,0,end-start,275))
        top.alpha_composite(new.crop((0,0,end-start,275)))
        blend=bitmap(np.repeat(smooth((270-np.arange(275))/42)[:,None],end-start,axis=1)*255)
        section.paste(top,(0,0),blend)
    world.paste(section,(start,0))
    world.paste(insert.crop((end-start,0,insert.width,HEIGHT)),(end,0))

def hills():
    im=Image.open('roku/images/ridge.png').convert('RGB')
    # 160 extra source columns allow the ridge to continue across zero.
    # Align the silhouettes in the overlap before matching the colour.
    out=im.crop((0,0,RIDGE,im.height))
    a=im.crop((RIDGE,0,im.width,im.height))
    b=out.crop((0,0,a.width,a.height))
    y,x=np.mgrid[:im.height,:a.width]
    # Smoothly align the two skyline heights before blending. The
    # original columns on either side of zero remain exact neighbours.
    def skyline(p):
        # Ignore detached specks above the skyline when aligning the hills.
        dark=np.asarray(p)[:,:,0]<198
        return np.argmax(dark[:-7]&dark[3:-4]&dark[7:],axis=0)
    h1,h2=skyline(a),skyline(b)
    t=smooth((x-4)/152)
    def bend(p,offset):
        y2=np.clip(y+offset*np.clip((153-y)/65,0,1),0,p.height-1)
        j=y2.astype(int)
        z=np.asarray(p)
        return bitmap(z[j,x]*(1-(y2-j))[:,:,None]+z[np.minimum(j+1,p.height-1),x]*(y2-j)[:,:,None])
    a=bend(a,(h1-h2)*t)
    b=bend(b,(h2-h1)*(1-t))
    out.paste(Image.composite(b,a,bitmap(t*255)))
    return out

def element(name,region,size,gain):
    im=Image.open(ART/(name+'.png')).convert('RGBA')
    mask=Image.new('L',im.size)
    ImageDraw.Draw(mask).polygon(region,fill=255)
    im=Image.composite(im,Image.new('RGBA',im.size),mask)
    im=im.crop(im.getbbox()).resize(size,L)
    a=np.array(im,dtype=float)
    a[:,:,:3]=a[:,:,:3]*gain+[4,4,5]
    return bitmap(a)

def trees(world):
    tall=element('sentinels',[(0,0),(970,0),(970,420),(866,600),(845,887),(0,887)],(621,660),.79)
    twin=element('sentinels',[(970,0),(1774,0),(1774,887),(845,887),(866,600),(970,420)],(441,407),.79)
    for tree,x,y in [(twin,2943,79),(tall,4898,-134)]:
        # Project the silhouette over the turf and soften at ground level.
        # Fade the bottom fringe into contact shade using local coverage.
        cover=np.array(tree.getchannel("A"))
        bottom=tree.height-np.argmax(cover[::-1]>105,axis=0)
        base=int(np.percentile(bottom[bottom<tree.height],95))
        foot=y+base
        tree.putalpha(bitmap(cover*smooth((base+3-np.arange(tree.height)[:,None])/11)))
        shade=Image.new('RGBA',(tree.width+190,110))
        for span,depth,opacity in [(426,43,113),(336,19,165)]:
            cx=tree.width//2+10
            ImageDraw.Draw(shade).ellipse((cx-span//2,45-depth//2,cx+span//2,45+depth//2),fill=(22,22,8,opacity))
        world.alpha_composite(shade.filter(ImageFilter.GaussianBlur(7)),(x,foot-46))
        world.alpha_composite(tree,(x,y))
        if x>4000:
            tuft=element("understory",[(655,720),(655,355),(762,250),(780,0),(1455,0),(1455,720)],(126,93),.57)
            world.alpha_composite(tuft,(x+170,foot-86))
        tree.save(WORK/f'tree{x}.png')

def assemble():
    work=Image.new('RGBA',(7400,HEIGHT))
    for j in (0,1):work.paste(Image.open(f'roku/images/bank{j}.png'),(1080*j,88))
    meadow=extract('meadow',2172)
    grove=extract('grove',2350)
    shore=extract('shore',2172)
    patch(work,meadow,1430,2160,[(0,261),(125,274),(198,336),(255,488),(374,552),(501,525),(720,547)],
          [(0,16),(360,25),(410,155),(720,190)])
    patch(work,grove,3050,3602,[(0,177),(130,166),(210,124),(265,96),(449,134),(720,148)],
          [(0,18),(290,22),(440,50),(510,160),(720,170)])
    patch(work,shore,5100,5400,[(0,203),(155,138),(193,49),(261,21),(400,54),(500,59),(720,145)],
          [(0,20),(324,24),(465,40),(547,120),(720,160)])
    # Last plate runs right through frame zero. The opening is already well
    # inside the image when the return shoreline starts blending into it.
    wrap=mix(work.crop((WIDTH,0,WIDTH+450,HEIGHT)),work.crop((0,0,450,HEIGHT)),
             [(0,85),(102,87),(190,120),(230,145),(370,147),(480,148),(620,182),(720,205)],
             [(0,16),(300,21),(395,105),(480,145),(720,236)])
    work.paste(wrap,(0,0))
    trees(work)
    bank=work.crop((0,0,WIDTH,HEIGHT))
    ridge=hills()
    ridge.save(OUT/'ridge.png')
    for j in range(WIDTH//TILE):
        tile=bank.crop((j*TILE,0,(j+1)*TILE,HEIGHT))
        tile.paste((0,0,0,0),(0,0,TILE,HEIGHT),tile.getchannel('A').point(lambda a:255 if a==0 else 0))
        tile.save(OUT/f'ground{j}.png')
    full=Image.new('RGB',bank.size)
    for j in range(0,WIDTH,RIDGE):full.paste(ridge,(j,0))
    full.paste(bank,mask=bank)
    full.save(WORK/'flat.png')
    for i in range(3):full.crop((2160*i,0,2160*(i+1),720)).resize((1350,450),L).save(WORK/f'strip{i}.png')
    return bank

if __name__=='__main__':
    WORK.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    assemble()
