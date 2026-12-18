"""Build 0.7 from 0.6 without writing to the baseline. Needs Pillow."""
from pathlib import Path
from io import BytesIO
import sys, json, zipfile, struct
from PIL import Image
from build import write_zip, check

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'dist/Dinosaur-Valley-0.6.zip'
SOURCE=ROOT/'performance/source'

def encode(obj):
    return json.dumps(obj,separators=(',',':')).encode()

def trim(im,grid):
    # Grid-aligned empty gutters preserve the origin of scaled pixels.
    box=im.getbbox()
    if not box:return None
    x,y,r,b=box
    # Keep the bilinear kernel's transparent neighbours. Removing the last
    # clear row would change edge weights on the smaller meadow animal.
    pad=2 if grid>1 else 0
    return (max(0,(x-pad)//grid*grid),max(0,(y-pad)//grid*grid),
            min(im.width,(r+pad+grid-1)//grid*grid),
            min(im.height,(b+pad+grid-1)//grid*grid))

def pieces(im,scales):
    """Find a profitable transparent gap, or split off a tapered end at 1x."""
    grid=8 if scales else 1
    box=trim(im,grid)
    if box is None:return []
    x,y,r,b=box
    crop=im.crop(box)
    w,h=crop.size
    result=[(crop,x,y)]
    best=int(.8*w*h)
    for axis,length in [(0,w),(1,h)]:
        for i in range(16,length-15,8):
            if scales:
                # Never introduce a filtering boundary through visible pixels.
                gap=(i-2,0,i+2,h) if not axis else (0,i-2,w,i+2)
                if crop.crop(gap).getbbox():continue
            rects=[(0,0,i,h),(i,0,w,h)] if not axis else [(0,0,w,i),(0,i,w,h)]
            parts=[]
            for rect in rects:
                part=crop.crop(rect)
                bounds=trim(part,grid)
                if bounds:
                    parts.append((part.crop(bounds),x+rect[0]+bounds[0],y+rect[1]+bounds[1]))
            area=sum(p.width*p.height for p,_,_ in parts)
            if area+350<best:
                result=parts
                best=area
    # Resamplers can round weights differently on a narrower strip. Only
    # accept a split when every shipped scale reconstructs the same pixels.
    for scale in scales:
        def resize(src):
            return src.resize((round(src.width*scale),round(src.height*scale)),Image.Resampling.BILINEAR)
        expected=resize(im)
        test=Image.new('RGBA',expected.size)
        for piece,u,v in result:
            test.paste(resize(piece),(round(u*scale),round(v*scale)))
        if test.tobytes()!=expected.tobytes():return [(im,0,0)]
    return result

def pack(parts):
    """Choose a compact shelf width and keep a gap between neighbouring cells."""
    order=sorted(parts,key=lambda p:-p[0].height)
    best=None
    for width in range(768,2049,64):
        rows=[]
        places=[]
        end=0
        for im,cell in order:
            if im.width>width:break
            for row in rows:
                if row[0]+im.width<=width:break
            else:
                row=[0,end]
                rows.append(row)
                end+=im.height+2
            places.append((im,cell,row[0],row[1]))
            row[0]+=im.width+2
        else:
            height=end-2
            width=max(r[0] for r in rows)-2
            if height<=2048 and (not best or width*height<best[0]):
                best=(width*height,width,height,places)
    check(best is not None,'sheet exceeds 2048 pixels')
    _,w,h,places=best
    sheet=Image.new('RGBA',(w,h))
    for im,cell,x,y in places:
        sheet.paste(im,(x,y))
        cell[1:3]=[x,y]
    out=BytesIO()
    sheet.save(out,format='PNG')
    return out.getvalue()

def repack(group,files):
    # The pilot has different shadow, turf and ripple indices per individual.
    if group['name']=='dryosaurus':return
    old=[Image.open(BytesIO(files.pop('images/'+name+'.png'))) for name in group['images']]
    scales={a['size'] for a in group['actors'] if a['size']!=1}
    split=group['name']=='ankylosaurus'
    bins=[[],[],[]] if split else [[]]
    images=[group['name']+str(j) for j in range(len(bins))]
    cells=[];indices={}
    # Keep overlays intact and preserve their world-space offsets.
    pose_ids={i for pose in group['poses'] for i in pose}
    for i,(s,x,y,w,h,dx,dy) in enumerate(group['cells']):
        im=old[s].crop((x,y,x+w,y+h))
        parts=pieces(im,scales) if i in pose_ids else [(im,0,0)]
        indices[i]=[]
        for piece,u,v in parts:
            page=(0 if dx+u < -44 else 1 if dx+u < 94 else 2) if split and i in pose_ids else 0
            if split and i not in pose_ids:page=1
            cell=[page,0,0,piece.width,piece.height,dx+u,dy+v]
            indices[i].append(len(cells))
            cells.append(cell)
            bins[page].append((piece,cell))
    for name,parts in zip(images,bins):
        files['images/'+name+'.png']=pack(parts)
    for pose in group['poses']:
        pose[:]=[k for i in pose for k in indices[i]]
    group['after']=[indices[k][0] for k in group['after']]
    for e in group['events']:
        if 'cells' in e:e['cells']=[indices[k][0] for k in e['cells']]
    group.update(images=images,cells=cells)
    if split:
        # Tail, middle and head enter at different times. Derive each extent
        # from its complete set of poses and any foreground mask.
        x0=group['actors'][0]['x']
        spans=[[] for _ in bins]
        for i,(page,_,_,w,h,dx,dy) in enumerate(cells):
            left=dx+(0 if i in group['after'] else x0)
            spans[page].extend((left,left+w))
        group['spans']=[[min(v),max(v)] for v in spans]

def windows(scene,cast,fx):
    # A window is [first camera pixel, length] on the circular ground rail.
    # A species can draw at its inclusive end pixel. Individual page spans
    # are already exclusive, since they include the last region's width.
    result={}
    def window(name,l,r,lead=96):
        width=r-l+1280+lead
        check(0<width<scene['travel'],name)
        result[name]=[(l-1280-lead)%scene['travel'],width]
    # Three 720 px tiles always cover the viewport, with 160 px of lead.
    for j,name in enumerate(scene['tiles']):
        window(name,j*720,(j+1)*720,160)
    for g in cast['groups']:
        spans=g.get('spans',[[g['bounds'][0],g['bounds'][1]+1]]*len(g['images']))
        for name,(left,right) in zip(g['images'],spans):
            # Delay the first small tail sheet until the water sheet exits.
            # Leave at least a second to decode it before its first pixel.
            lead=96
            if name=='ankylosaurus0':
                shore=max(q['x']+q['width'] for q in fx['water'] if q['x']<scene['travel']//2)
                lead=max(36,min(lead,left-1280-shore))
            window(name,left,right,lead)
    # One water atlas shared by the return inlet and the opening shore.
    left=min(q['x']-scene['travel'] for q in fx['water'] if q['x']>scene['travel']//2)
    right=max(q['x']+q['width'] for q in fx['water'] if q['x']<scene['travel']//2)
    window('water',left,right,220)
    return result

def build(debug=False):
    with zipfile.ZipFile(BASE) as z:
        files={n:z.read(n) for n in z.namelist()}
    scene,cast,fx=[json.loads(files[n+'.json']) for n in ('route','cast','effects')]
    check(scene['travel']==6480 and scene['tile']==720 and scene['duration']==180000,'camera')
    check(b'minor_version=6\n' in files['manifest'],'base version')
    for g in cast['groups']:repack(g,files)
    scene['debug']=debug
    scene['windows']=windows(scene,cast,fx)
    files['route.json']=encode(scene)
    files['cast.json']=encode(cast)
    files['manifest']=files['manifest'].replace(b'minor_version=6',b'minor_version=7')
    for name in list(files):
        if name.startswith('source/'):del files[name]
    for f in sorted(SOURCE.glob('*.brs')):files['source/'+f.name]=f.read_bytes()
    check(b'RunScreenSaver()' in files['source/valley.brs'],'screensaver entry')
    dims={Path(n).stem:struct.unpack('>II',data[16:24]) for n,data in files.items() if n.startswith('images/')}
    for g in cast['groups']:
        for s,x,y,w,h,dx,dy in g['cells']:
            width,height=dims[g['images'][s]]
            check(0<=x<x+w<=width<=2048 and 0<=y<y+h<=height<=2048,g['name'])
    check(set(scene['windows'])<=dims.keys(),'missing streamed asset')
    return write_zip(files,dims,'0.7',debug)

if __name__=='__main__':build('--debug' in sys.argv)
