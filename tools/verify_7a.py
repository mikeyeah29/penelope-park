"""Prove the 0.7 assets, streaming windows and timing match the 0.6 study."""
import io, json, zipfile
from functools import lru_cache
import numpy as np
from PIL import Image
from profile_7a import Replay, ROOT, FRAMES, position, rnd
from atmosphere_preview import Valley

def image(z,name):
    return Image.open(io.BytesIO(z.read('images/'+name+'.png'))).convert('RGBA')

def sprite_checks(old,new):
    @lru_cache(maxsize=12)
    def sheet(z,name):return image(z,name)
    def reconstruct(p,g,pose,size):
        im=Image.new('RGBA',(720,380))
        for k in g['poses'][pose]:
            s,u,v,w,h,x,y=g['cells'][k]
            piece=sheet(p.z,g['images'][s]).crop((u,v,u+w,v+h))
            if size!=1:piece=piece.resize((rnd(w*size),rnd(h*size)),Image.Resampling.BILINEAR)
            im.alpha_composite(piece,(340+rnd(x*size),330+rnd(y*size)))
        return im
    total=0
    for before,after in zip(old.cast['groups'],new.cast['groups'],strict=True):
        for key in ['name','bounds','actors','clips','anchor']:
            assert before[key]==after[key]
        for size in {a['size'] for a in before['actors']}:
            for i in range(len(before['poses'])):
                a=reconstruct(old,before,i,size)
                b=reconstruct(new,after,i,size)
                if a.tobytes()!=b.tobytes():
                    err=np.abs(np.asarray(a,dtype=int)-np.asarray(b,dtype=int))
                    raise AssertionError((before['name'],size,i,err.max(),np.sum(err>0)))
                total+=1
        # The branch, grass and tree masks must remain in world coordinates.
        for g in (before,after):
            ids=list(g['after'])+[k for event in g['events'] for k in event.get('cells',[])]
            overlays=[]
            for k in ids:
                s,x,y,w,h,dx,dy=g['cells'][k]
                overlays.append((dx,dy,sheet(old.z if g is before else new.z,g['images'][s]).crop((x,y,x+w,y+h)).tobytes()))
            if g is before:expected=overlays
            else:assert overlays==expected
    print(total,'exact RGBA pose/scale matches and identical foreground masks and branch cells.')

def residency(p):
    # Enumerate every integer camera location, including those skipped at 30 Hz.
    # Check the cached transition scheduler against a direct interval lookup.
    windows=p.windows
    cached=None
    points=list(range(6480))*2+[0,4153,6440,130,1930,5550,1210,3575,6040,0]
    for c in points:
        expected=p.needed(c)
        if cached is None or (c-last)%6480>=remaining:
            cached=p.fixed.copy()
            remaining=6480
            last=c
            for k,(x,length) in windows.items():
                age=(c-x)%6480
                if age<length:
                    cached.add(k)
                    remaining=min(remaining,length-age)
                else:remaining=min(remaining,6480-age)
        assert cached==expected,(c,cached^expected)
        tiles={k for k in cached if k.startswith('ground')}
        assert tiles=={'ground'+str((c//720+i)%9) for i in range(3)}
        for cue in p.fx['water']:
            if (cue['x']-c)%6480<1280 or (c-cue['x'])%6480<cue['width']:
                assert 'water' in cached
        for g in p.cast['groups']:
            left,right=g['bounds']
            if c>right and left+6480-c>=1280:continue
            if c<=right and left-c>=1280:continue
            if 'spans' not in g:
                assert set(g['images'])<=cached,(c,g['name'])
            else:
                for k,(start,end) in zip(g['images'],g['spans']):
                    if start<c+1280 and end>c:assert k in cached,(c,k)
    print('All 6,480 positions plus repeated wraps and skipped intervals passed.')

def archives(old,new):
    assert new.fx==old.fx
    assert new.scene==dict(old.scene,windows=new.windows)
    assert set(new.sizes)==new.fixed|set(new.windows)
    assert b'minor_version=7\n' in new.z.read('manifest')
    with zipfile.ZipFile(ROOT/'dist/Dinosaur-Valley-0.7-debug.zip') as debug:
        assert new.z.testzip() is None and debug.testzip() is None
        assert set(new.z.namelist())==set(debug.namelist())
        for name in new.z.namelist():
            if name=='route.json':assert json.loads(debug.read(name))==dict(new.scene,debug=True)
            else:assert new.z.read(name)==debug.read(name)
            if name.startswith('source/'):
                assert new.z.read(name)==(ROOT/'performance'/name).read_bytes()
            if name.startswith('images/') and name[7:-4] in new.fixed:
                assert new.z.read(name)==old.z.read(name)

def independent_samples(old,new):
    reference=Valley()
    for p in (old,new):p.start()
    checked=0
    for n in sorted(set(range(0,3*FRAMES+1,137))|
                    {j+k for j in range(600,3*FRAMES+1,600) for k in (-1,0,1)}|
                    {73,858,968,2979,8379,13779}):
        frame=reference.draw(n).tobytes()
        for p in (old,new):
            assert p.draw(n).tobytes()==frame,(n,p.path)
        checked+=1
    print(checked,'independent samples against the original M6 preview compositor.')

if __name__=='__main__':
    old=Replay('0.6');new=Replay('0.7')
    try:
        archives(old,new)
        sprite_checks(old,new)
        residency(new)
        independent_samples(old,new)
    finally:old.close();new.close()
