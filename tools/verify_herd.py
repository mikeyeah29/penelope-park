"""Verify release/debug files, poses and staging. Run after herd_pack.py.
The optional Blender-export checks need .work/m5/<species>/poses.json.
"""
import io, sys, json, zipfile, math, hashlib, struct
from pathlib import Path
from PIL import Image
import numpy as np
from herd_preview import (Wildlife, CAST, GROUPS, ROOT, OUT, DATA, FRAMES,
                          position, loaded, state, rnd, origin)
from herd_pack import read, WORK, LAP, NAMES, shade, L

def archives():
    sizes={}
    for debug in [False,True]:
        path=ROOT/'dist'/('Dinosaur-Valley-0.5'+('-debug' if debug else '')+'.zip')
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            assert json.loads(z.read('cast.json'))==CAST
            assert json.loads(z.read('route.json'))==dict(DATA,debug=debug)
            assert z.read('manifest')==(OUT/'manifest').read_bytes()
            assert z.read('source/animals.brs')==(OUT/'source/animals.brs').read_bytes()
            source=z.read('source/valley.brs')
            assert b'RunScreenSaver()' in source and b'DrawHerd(' in source
            names={'manifest','source/valley.brs','source/animals.brs','route.json','cast.json'}
            for base,images in [(ROOT/'route',['ridge']+DATA['tiles']+[p['name'] for p in DATA['plants']])]+[
                    (OUT if i else ROOT/'roku',g['images']) for i,g in enumerate(GROUPS)]:
                for name in images:
                    asset=f'images/{name}.png'
                    names.add(asset)
                    raw=z.read(asset)
                    assert raw==(base/asset).read_bytes()
                    w,h=struct.unpack('>II',raw[16:24])
                    assert 0<w<=2048 and 0<h<=2048
                    sizes[name]=w*h*4
            assert names==set(z.namelist())
        print(path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
    return sizes

def check_clips():
    assert [g['name'] for g in GROUPS]==['dryosaurus',*NAMES]
    for g in GROUPS:
        for a in g['actors']:
            prev=a['steps'][-1][1]
            start=0
            for end,index,dx in a['steps']:
                clip=g['clips'][index]
                assert index in g['clips'][prev]['next']
                assert end-start>=clip['count']
                if index==1:assert end-start==clip['count']
                prev=index;start=end
            assert start==a['period']
            if 'rings' in a:
                event=g['events'][g['actors'].index(a)]
                assert a['rings'][event['pose']]>=0 and a['rings'][event['pose']-1]<0
                assert sum(r>=0 for r in a['rings'])==44
    print('All eight tracks use legal transitions and complete clips.')

def check_exports(player):
    for i,g in enumerate(GROUPS[1:],1):
        name=g['name']
        folder=WORK/name
        meta=read(folder/'poses.json')
        assert g['anchor']==meta['anchor']
        ax,ay=g['anchor']
        clip=g['clips'][1]
        assert len(g['poses'])==len(meta['samples'])
        maxerr=0
        for j,sample in enumerate(meta['samples']):
            raw=Image.open(folder/f'{j:03d}.png').convert('RGBA')
            im=raw.resize((raw.width//2,raw.height//2),L)
            expected=shade(im,name,g['anchor'],sample['feet'])
            assembled=Image.new('RGBA',im.size)
            for id in g['poses'][j]:
                piece,dx,dy=player.sprite(i,id,1)
                assembled.paste(piece,(ax+dx,ay+dy))
            error=np.abs(np.asarray(expected,dtype=int)-np.asarray(assembled,dtype=int))
            if name=='apatosaurus':
                # A static patch can differ slightly in indirect light/noise.
                assert np.mean(error)<1.5 and np.mean(error[:,:,3])<.05,(j,np.mean(error),np.mean(error[:,:,3]))
            else:assert not error.any(),(name,j,error.max())
            maxerr=max(maxerr,float(np.mean(error)))
        print(name,len(g['poses']),'reconstructed poses, worst mean channel delta',round(maxerr,4))
        samples=meta['samples'][clip['first']:]
        if clip['stride']:
            # Track each foot through two complete strides, including the
            # plant that straddles the last-to-first transition.
            for size in {a['size'] for a in g['actors']}:
                worst=0
                for k in range(len(samples[0]['feet'])):
                    marks=[]
                    for tick in range(2*len(samples)):
                        x,y,planted=samples[tick%len(samples)]['feet'][k]
                        if not planted:marks=[];continue
                        origin_x=rnd(size*tick*clip['stride']/len(samples))
                        marks.append((origin_x+x*size,y*size))
                        worst=max(worst,np.ptp(marks,axis=0).max())
                assert worst<=1.002,(name,size,worst)
                print(name,'scale',size,'stride',clip['stride']*size,'stance spread',round(worst,3),'px')
        else:
            assert all(p['feet']==samples[0]['feet'] for p in meta['samples'])
            e=g['events'][0];a=g['actors'][0]
            dist=[math.dist([a['x']+p['mouth'][0],a['y']+p['mouth'][1]],e['target']) for p in meta['samples']]
            assert min(dist)<1.1 and dist[e['pose']]<4.5
            if e['name']=='bite':
                assert dist[e['pose']-1]>4.5 and len(set(e['cells']))>=4
                assert all(v<4.5 for v in dist[e['pose']:e['pose']+len(e['cells'])])
            print(name,e['name'],'closest approach',round(min(dist),3),'px')

def circuits(player,sizes):
    base=sum(sizes[p] for p in {'ridge',*(p['name'] for p in DATA['plants'])})+4*sizes['ground0']
    peak=0;seen=set();varied=set();checks=0
    # Inspect each pose's alpha bounds, excluding faint shadow penumbrae.
    cache={}
    for i,g in enumerate(GROUPS):
        for j,parts in enumerate(g['poses']):
            for scale in {a['size'] for a in g['actors']}:
                visible=[]
                for cell in parts:
                    im,dx,dy=player.sprite(i,cell,scale)
                    rect=im.getchannel('A').point(lambda a:255 if a>=190 else 0).getbbox()
                    if rect:visible.append((rect[0]+dx,rect[2]+dx))
                cache[i,j,scale]=min(v[0] for v in visible),max(v[1] for v in visible)
    for tick in range(3*LAP):
        c=position(tick*2,DATA['travel'])
        footprint=base
        prev=0
        for i,g in enumerate(GROUPS):
            if loaded(g,c):footprint+=sum(sizes[n] for n in g['images'])
            for k,a in enumerate(g['actors']):
                pose,x,y=state(g,a,tick)
                l,r=cache[i,pose,a['size']]
                assert x+l>=prev,(tick,g['name'],x+l,prev)
                prev=x+r
                assert g['bounds'][0]<=x+l<x+r<=g['bounds'][1],(g['name'],x+l,x+r)
                px=(x-c+3240)%6480-3240
                if px+l<1280 and px+r>0:
                    assert loaded(g,c) and px==x+origin(g,c)
                    checks+=1
                    if pose>=g['clips'][1]['first']:seen.add((i,k))
                    if tick<LAP and state(g,a,tick+LAP)[0]!=pose:varied.add((i,k))
        peak=max(peak,footprint)
    assert len(seen)==len(varied)==8,(seen,varied)
    print(checks,'visible actor ticks across 3 laps, all eight act and vary on lap 2.')
    print('Peak estimated resident PNG bytes',peak,'plus buffers',1280*720*8)
    # Around zero, only free-running pond actors are visible. The camera
    # wraps, but poses should continue with no jump to the opening drink.
    for n in [FRAMES,2*FRAMES]:
        assert player.draw(n).tobytes()!=player.draw(0).tobytes()
        for a in GROUPS[0]['actors']:
            p=state(GROUPS[0],a,n//2-1)[0]
            q=state(GROUPS[0],a,n//2)[0]
            assert q-p in (0,1,2) or q in (0,60),(p,q)
        for f in range(n-30,n+30):
            frame=player.draw(f)
            if f>n-30:
                # Match the previous world pixel in the pond strip.
                dx=(position(f,6480)-position(f-1,6480))%6480
                before=np.asarray(prior)[420:550,340+dx:1190+dx].astype(int)
                after=np.asarray(frame)[420:550,340:1190].astype(int)
                assert np.abs(before-after).mean()<2
            prior=frame
    print('Both pond crossings preserve actor timing and ground registration.')

if __name__=='__main__':
    sizes=archives()
    player=Wildlife()
    check_clips()
    circuits(player,sizes)
    if '--exports' in sys.argv:check_exports(player)

