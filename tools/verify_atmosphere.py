"""Validate the M6 assets and rendered continuity. Run after both ZIP builds."""
import json, sys, zipfile, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from atmosphere_preview import Valley, ARCHIVE, WORK, DATA, ROOT, FRAMES, cue_frame, position
from herd_preview import Wildlife, CAST, loaded, state

def archive(player):
    with zipfile.ZipFile(ARCHIVE) as release, zipfile.ZipFile(
            ARCHIVE.with_name(ARCHIVE.stem+'-debug.zip')) as debug:
        assert release.testzip() is None and debug.testzip() is None
        assert set(release.namelist())==set(debug.namelist())
        sizes={}
        for name in release.namelist():
            raw=release.read(name)
            if name=='route.json':
                assert json.loads(raw)==DATA
                assert json.loads(debug.read(name))==dict(DATA,debug=True)
            else:
                assert raw==debug.read(name)
            if name.endswith('.png'):
                folder=next(d for d in ('atmosphere','wildlife','route','roku') if (ROOT/d/name).exists())
                assert raw==(ROOT/folder/name).read_bytes(),name
                w,h=Image.open(ROOT/folder/name).size
                sizes[Path(name).stem]=w*h*4
            else:assert name in {'manifest','route.json','cast.json','effects.json',
                                 'source/valley.brs','source/animals.brs','source/effects.brs'}
        assert release.read('effects.json')==(ROOT/'atmosphere/effects.json').read_bytes()
        main=release.read('source/valley.brs')
        assert main.index(b'DrawCues(screen, fx.water') < main.index(b'DrawHerd(') < main.index(b'DrawCues(screen, fx.leaves')
        actors=release.read('source/animals.brs')
        assert actors.index(b'bite.cells[offset]') < actors.index(b'group.poses[pose]')
        assert b'minor_version=6' in release.read('manifest')
        assert all(g['actors']==prior['actors'] and g['poses']==prior['poses']
                   for g,prior in zip(player.groups,CAST['groups']))
    return sizes

def environment(player,sizes):
    fx=player.fx
    for cue in fx['water']:
        x,y=cue['x'],cue['y']
        name='pond' if x<1190 else 'inlet'
        if name=='inlet':x-=6160
        mask=Image.open(ROOT/f'art/route/masks/{name}.png')
        ids=[cue_frame(cue,t) for t in range(cue['period'])]
        assert set(k for k in ids if k is not None)==set(range(cue['first'],cue['first']+cue['count']))
        for k in set(ids)-{None}:
            im=player.regions['water'][k]
            dry=np.array(mask.crop((x,y-436,x+im.width,y+im.height-436)))>0
            assert not np.any(np.asarray(im)[:,:,3][dry]),(name,x,k)
    for cue in fx['leaves']:
        crops=player.regions['leaves'][cue['first']:cue['first']+cue['count']]
        assert len(set(im.tobytes() for im in crops))==cue['count']
        assert all(im.getbbox()[1]>0 and im.getbbox()[2]<im.width for im in crops)
        # Each looping stem closes as smoothly as an ordinary frame.
        a=np.stack([np.array(im.getchannel('A'),dtype=float) for im in crops])
        delta=np.abs(a-np.roll(a,1,axis=0)).mean(axis=(1,2))
        assert delta[0]<max(delta[1:])*1.5
    baseline=sum(sizes[k] for k in {'ridge','leaves',*(p['name'] for p in DATA['plants'])})+4*sizes['ground0']
    peak=0
    for c in range(DATA['travel']):
        on=c<fx['shoreEnd'] or c>=fx['preload']
        current=baseline+sizes['water']*on
        for cue in fx['water']:
            if (cue['x']-c)%6480<1280 or (c-cue['x'])%6480<cue['width']:assert on
        for g in player.groups:
            if loaded(g,c):current+=sum(sizes[k] for k in g['images'])
        peak=max(peak,current)
    print(len(fx['water']),'water cues inside shoreline,',len(fx['leaves']),'fern placements. Peak resident PNG estimate',peak,'bytes.')

def pace(player):
    # Require at least one entire, uncut performance of both actions in each lap.
    for i,left,right in [(0,120,120),(3,285,327)]:
        group=player.groups[i]
        clip=group['clips'][1]
        for lap in range(2):
            starts=[]
            begin=lap*FRAMES//2
            for a in group['actors']:
                for tick in range(begin,begin+FRAMES//2-clip['count']+1):
                    pose,x,y=state(group,a,tick)
                    if pose!=clip['first']:continue
                    xscreen=(x-position(tick*2,6480))%6480
                    if left+clip['count']*2.4<=xscreen<1280-right:
                        starts.append(round(tick/15,2))
            assert starts
            print('Lap',lap+1,clip['name'],'complete starts (seconds)',sorted(starts))

def crossings(player):
    prior=Wildlife()
    largest=0
    masks=Image.open(ROOT/'art/route/masks/pond.png')
    dry=np.asarray(masks)
    checks=0
    for wrap in (FRAMES,2*FRAMES):
        for n in range(wrap-300,wrap+300):
            c=position(n,6480)
            frame=player.draw(n)
            old=prior.draw(n)
            current=np.asarray(frame)
            original=np.asarray(old)
            if n>wrap-300:
                step=(c-last)%6480
                assert step in (1,2)
                # The middle tree line lies entirely on the ground rail.
                assert np.array_equal(current[280:339,:1280-step],prev[280:339,step:])
                change=abs(float(current[200:560].mean())-float(prev[200:560].mean()))
                largest=max(largest,change)
                assert change<1.0,(n,change)
            last=c;prev=current
            # Ground and shadows up to the water line are unchanged from M5.
            for a in player.groups[0]['actors']:
                x=a['x'];u=(x-c)%6480
                if u>=1280+120:continue
                start=max(-120,-u)
                stop=min(110,1280-u)
                wet=dry[:112,x+start:x+stop]==0
                diff=current[436:548,u+start:u+stop]!=original[436:548,u+start:u+stop]
                assert not np.any(diff[~wet]),(n,x)
                checks+=1
            if n==wrap:
                assert 'ground0' in prior.player.tiles
                assert not np.array_equal(current,np.asarray(player.draw(0)))
            if n==wrap-1:assert 'ground0' in player.player.tiles
    print('1,200 crossing frames,',checks,'visible pond animal comparisons. Max mean level change',round(largest,3))

def video_check(player):
    for file,length in [('motion-comparison',840),('valley-loop',600),('valley',2*FRAMES)]:
        path=ROOT/'review'/(file+'.mp4')
        ff=['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path)]
        if file=='valley-loop':
            # Compare every decoded frame to its original 30 Hz timeline.
            with subprocess.Popen(ff+['-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE) as p:
                errors=[]
                for i in range(length):
                    ref=np.asarray(player.draw(FRAMES-300+i),dtype=np.int16)
                    decoded=np.frombuffer(p.stdout.read(ref.size),np.uint8).reshape(ref.shape)
                    errors.append(np.abs(decoded-ref).mean())
                assert not p.stdout.read(1) and p.wait()==0
                assert max(errors)<9,max(errors)
                print(file,'maximum mean RGB encoding difference',round(max(errors),2))
        else:
            out=subprocess.check_output(ff+['-progress','pipe:1','-f','null','-'],text=True)
            assert [v for v in out.splitlines() if v.startswith('frame=')][-1]==f'frame={length}'
        print(file,length,'decoded frames')

if __name__=='__main__':
    p=Valley()
    environment(p,archive(p))
    pace(p)
    crossings(p)
    if '--video' in sys.argv:video_check(p)

