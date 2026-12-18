"""Check the exact exported shot rather than the Blender scene."""
import hashlib, zipfile, json
from pathlib import Path
import numpy as np
from preview import shot, imgs, draw, region, rnd, camera
from integration import shore
from build import build

def check_zip():
    path=Path('dist/Dinosaur-Valley-0.3.zip')
    before=hashlib.sha256(path.read_bytes()).digest()
    build()
    assert hashlib.sha256(path.read_bytes()).digest()==before
    with zipfile.ZipFile(path) as z:
        assert json.loads(z.read('shot.json'))==shot
        for name in z.namelist():
            if name!='shot.json':assert z.read(name)==(Path('roku')/name).read_bytes()
    print('Reproducible ZIP',before.hex())

def check_canopy():
    # A soft horizontal split makes the same trees move at both speeds.
    # Track opaque crowns and their lower branches in bank coordinates,
    # plus original distant forest landmarks in ridge coordinates.
    bank=np.concatenate([np.asarray(imgs[f'bank{i}']) for i in (0,1)],axis=1)
    mask=bank[:,:,3]
    assert np.median(((mask>10)&(mask<245)).sum(axis=0))<10
    assert mask[:150-shot['bankY']].max()==0
    crowns=[(249,170),(588,180),(802,165),(864,165),(1434,165),
            (1530,200),(1840,195),(1911,195),(2124,175)]
    points=[(x,y) for x,top in crowns for y in (top,230)]
    for x,y in points:
        assert bank[y-shot['bankY'],x,3]==255,(x,y)
    for n in range(750):
        frame=draw(n)
        dx=rnd(camera(n))
        for x,y in points:
            if 0<=x-dx<frame.width:
                assert frame.getpixel((x-dx,y))==tuple(bank[y-shot['bankY'],x,:3]),(n,x,y)
        far=rnd(camera(n)*shot['farRate'])
        for x,y in [(360,78),(752,110),(1120,145)]:
            assert frame.getpixel((x-far,y))==imgs['ridge'].getpixel((x,y))[:3],(n,x,y)
    print('Checked near crowns and lower branches plus far woodland over 750 frames.')

def check_frames():
    assert shot['duration']==25000 and shot['fps']==15
    assert draw(750).tobytes()==draw(0).tobytes()
    assert camera(0)==0 and camera(749)==880
    for n in range(750):
        c=camera(n)
        assert rnd(c*shot['farRate'])+1280<=imgs['ridge'].width
        assert rnd(c)+1280<=2*shot['tileWidth']
    for j in (0,1):
        a=np.array(imgs[f'bank{j}'])[:,:,3]
        assert a[imgs['ridge'].height-shot['bankY']:].min()==255
    for a in shot['actors']:
        contact=a['contact']
        cx=contact['x']
        edge=np.array(shore(cx))
        feet=[]
        for k in range(180):
            im,dx,dy=region(k,a['size'])
            alpha=np.array(im)[:,:,3]
            # Track each toe tip. Follow the far foot from its centre
            # towards the tip so the near ankle cannot enter the sample.
            near=rnd(-a['size'])-dy
            far=rnd(-4*a['size'])-dy
            feet.append([np.flatnonzero(alpha[near,-dx-28:-dx]>80)[0],
                         np.flatnonzero(alpha[far,-dx+2:-dx-10:-1]<=80)[0]])
            row,col=np.where(alpha>=128)
            index=col+a['x']+dx-cx+45
            wet=np.any((index>=0)&(index<91)&(row+dy+a['y']>=edge[index.clip(0,90)]))
            assert wet==(contact['frame']<=k<=contact['last']),(a['x'],k,wet)
        drift=np.ptp(feet,axis=0)
        assert max(drift)<=1,drift
        for k,(pose,r) in enumerate(zip(a['frames'],a['rings'])):
            assert (r>=0)==(contact['frame']<=pose<contact['frame']+44)
            if r<0:continue
            wave,dx,dy=region(r,1)
            row,col=np.where(np.array(wave)[:,:,3]>0)
            assert np.all(row+dy+a['y']>=edge[col])
            if pose==contact['frame']:assert len(row)>0
        print('Anchor',a['x'],a['y'],'toe spread',drift,'water',contact)
    print('Checked 750 display positions, 180 poses per size, clipped ripples and reset.')
if __name__=='__main__':
    check_zip()
    check_frames()
    check_canopy()
