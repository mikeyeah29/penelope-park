"""M4 desktop checks against the exact archive, including both sides of zero."""
import hashlib, json, time, zipfile
from pathlib import Path
from PIL import Image
import numpy as np
from build import build_route
from route_preview import Player, DATA, FRAMES, ROOT, ROUTE, position

def package():
    path=ROOT/'dist/Dinosaur-Valley-0.4.zip'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    build_route()
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    with zipfile.ZipFile(path) as z:
        assert json.loads(z.read('route.json'))==DATA
        for name in z.namelist():
            if name!='route.json':assert z.read(name)==(ROUTE/name).read_bytes()
    print('Identical release rebuild',digest)

def bitmap_checks():
    p=Player()
    total=sum(im.width*im.height*4 for im in p.layers.values())
    bank=Image.new('RGBA',(DATA['travel'],720))
    ridge=p.layers['ridge']
    assert ridge.getchannel('A').getextrema()==(255,255)
    for j,key in enumerate(DATA['tiles']):
        tile=p.load(key)
        # A zero in an uncovered row would leave stale pixels in a backbuffer.
        assert tile.getchannel('A').crop((0,ridge.height,tile.width,720)).getextrema()==(255,255),key
        bank.paste(tile,(j*tile.width,0))
    alpha=np.array(bank.getchannel('A'))
    assert np.median(((alpha>10)&(alpha<245)).sum(axis=0))<14
    # Check the original world against a single continuous, untiled rail.
    # Include one complete extra viewport for each independently wrapped layer.
    rails=[]
    for im in [ridge,bank]:
        rail=Image.new('RGBA',(im.width+1280,720))
        rail.paste(im)
        rail.paste(im,(im.width,0))
        rails.append(rail)
    plants=Image.new('RGBA',(DATA['near']+1280,720))
    for plant in DATA['plants']:
        for dx in (-DATA['near'],0,DATA['near']):
            plants.alpha_composite(p.layers[plant['name']],(plant['x']+dx,plant['y']))
    rails.append(plants)
    def reference(n):
        result=Image.new('RGB',(1280,720))
        for rail in rails:
            x=position(n,rail.width-1280)
            crop=rail.crop((x,0,x+1280,720))
            result.paste(crop,(0,0),crop)
        return result
    print('Decoded resident PNG bytes',total+4*DATA['tile']*720*4,'plus two HD buffers',1280*720*8)
    return reference

def playback(reference,step):
    p=Player()
    times=[]; events=[]; seen=set()
    for n in range(0,FRAMES+1,step):
        count=len(p.loads)
        start=time.perf_counter()
        frame=p.draw(n)
        ms=(time.perf_counter()-start)*1000
        times.append(ms)
        if len(p.loads)>count:
            assert len(p.loads)-count==(4 if n==0 else 1)
            events.append(ms)
        first=position(n,DATA['travel'])//DATA['tile']
        assert set(p.tiles)=={DATA['tiles'][(first+k)%9] for k in range(4)}
        seen.update(p.tiles)
        if n==0:opening=frame.tobytes()
        if n==FRAMES:assert frame.tobytes()==opening
        if n%600 in (0,step,600-step) or n%113==0:
            diff=np.abs(np.asarray(frame,dtype=int)-np.asarray(reference(n),dtype=int))
            # Integer rounding of two overlapping foreground alpha operations.
            assert diff.max()<=3,(n,diff.max())
        if n>0:
            for k in ('far','travel','near'):
                dist=DATA[k]
                move=(position(n,dist)-position(n-step,dist))%dist
                assert abs(move-dist*step/FRAMES)<1.00001
    assert len(seen)==9 and len(events)==10
    print(f'{step}x desktop: {len(times)} frames including wrap, {len(events)-1} replacements, '
          f'median {np.median(times):.2f} ms, p95 {np.percentile(times,95):.2f} ms, '
          f'longest replacement frame {max(events[1:]):.2f} ms')

def staging():
    folder=ROOT/'art/route'
    data=json.loads((folder/'staging.json').read_text())
    masks={}
    for a in data['masks']:
        im=Image.open(folder/'masks'/(a['name']+'.png'))
        assert im.size==(a['w'],a['h']) and im.mode=='L' and im.getextrema()==(0,255)
        masks[a['name']]=im
    for walk in data['walks']:
        assert set(walk['behind'])<=masks.keys()
    for b in data['browse']:
        assert np.linalg.norm(np.array(b['feet'])-b['leaves'])<=b['reach']
    for mark in data['drinks']:
        x,y=mark['muzzle']
        assert masks['pond'].getpixel((x,y-436))==0
    print('Staging:',len(masks),'masks, 3 paths, 2 browsable branches and 3 water contacts')

if __name__=='__main__':
    package()
    staging()
    reference=bitmap_checks()
    playback(reference,10)
    playback(reference,1)
