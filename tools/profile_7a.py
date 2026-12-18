"""Compare packaged PNGs with cold cache transitions. No network or device access.
Time local ZIP reads, PNG decode, state selection and Pillow composition. The
0.7 model uses one decode worker. The harness measures desktop CPU time per
rendered frame in wall milliseconds, excluding playback waits, hashing and I/O
for the report. Texture memory is a separate calculation using RGBA extents.
"""
import argparse, hashlib, io, json, platform, struct, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, __version__ as pillow
from atmosphere_preview import cue_frame
from herd_preview import loaded, state, origin, rnd
from route_preview import FRAMES, position, ROOT

BUDGET=1000/30
WORK=ROOT/'.work/m7'
def ms(start):return (time.perf_counter()-start)*1000

class Replay:
    def __init__(self,version):
        self.path=ROOT/f'dist/Dinosaur-Valley-{version}.zip'
        self.z=zipfile.ZipFile(self.path)
        self.scene,self.cast,self.fx=[json.loads(self.z.read(name+'.json')) for name in ('route','cast','effects')]
        self.windows=self.scene.get('windows')
        self.sizes={}
        for name in self.z.namelist():
            if name.startswith('images/'):
                with self.z.open(name) as f:
                    w,h=struct.unpack('>II',f.read(24)[16:24])
                self.sizes[Path(name).stem]=w*h*4
        self.fixed={'ridge','leaves',*(p['name'] for p in self.scene['plants'])}
        self.worker=ThreadPoolExecutor(max_workers=1) if self.windows else None
        self.live={};self.requests={};self.last=0;self.remaining=0
        self.loads=[];self.waits=[];self.stages=[]
        self.peak=0;self.peak_at=0;self.peak_names=[]
        self.n=0
    def close(self):
        if self.worker:self.worker.shutdown()
        self.z.close()
    def needed(self,c):
        if self.windows:
            return self.fixed|{name for name,(x,length) in self.windows.items() if (c-x)%6480<length}
        wanted=self.fixed|{'ground'+str((c//720+j)%9) for j in range(4)}
        for g in self.cast['groups']:
            if loaded(g,c):wanted.update(g['images'])
        if c<self.fx['shoreEnd'] or c>=self.fx['preload']:wanted.add('water')
        return wanted
    def decode(self,name,n):
        start=time.perf_counter()
        with Image.open(io.BytesIO(self.z.read('images/'+name+'.png'))) as raw:
            im=raw.convert('RGBA')
        self.loads.append((n,name,ms(start)))
        return im
    def update(self,c):
        self.added=[]
        if self.windows:
            if (c-self.last)%6480<self.remaining:return
            self.last=c
            self.remaining=min((edge-c-1)%6480+1 for x,length in self.windows.values() for edge in (x,x+length))
        wanted=self.needed(c)
        for name in list(self.live):
            if name not in wanted:del self.live[name]
        for name in sorted(wanted-self.live.keys()):
            self.added.append(name)
            if not self.worker or name in self.fixed:
                self.live[name]=self.decode(name,self.n)
            else:
                self.live[name]=None
                self.requests[name]=self.worker.submit(self.decode,name,self.n)
        total=sum(self.sizes[k] for k in wanted)
        if total>self.peak:
            self.peak=total;self.peak_at=c;self.peak_names=sorted(wanted)
    def get(self,name):
        if self.live[name] is None:
            future=self.requests.pop(name)
            waiting=not future.done()
            start=time.perf_counter()
            self.live[name]=future.result()
            if waiting and self.n:self.waits.append((self.n,name,ms(start)))
        return self.live[name]
    def start(self):
        start=time.perf_counter()
        self.update(0)
        for k in list(self.requests):self.get(k)
        return ms(start)
    def paste(self,im,x,y):
        self.frame.paste(im,(x,y),im)
        self.calls+=1
    def effects(self,key,c,length):
        for cue in self.fx[key]:
            x=(cue['x']-c)%length
            if x+cue['width']>length:x-=length
            if x>=1280:continue
            k=cue_frame(cue,self.n//2)
            if k is not None:
                u,v,w,h=self.fx[key+'Cells'][k]
                self.paste(self.get(key).crop((u,v,u+w,v+h)),x,cue['y'])
    def herd(self,c):
        for g in self.cast['groups']:
            o=origin(g,c)
            if self.windows:
                if o+g['bounds'][0]>=1280 or o+g['bounds'][1]<0:continue
            elif not loaded(g,c):continue
            def part(k,x,y,f=1):
                sheet,u,v,w,h,dx,dy=g['cells'][k]
                px=x+rnd(f*dx)
                if px>=1280 or px+rnd(w*f)<=0:return False
                im=self.get(g['images'][sheet]).crop((u,v,u+w,v+h))
                if f!=1:im=im.resize((rnd(w*f),rnd(h*f)),Image.Resampling.BILINEAR)
                self.paste(im,px,y+rnd(f*dy))
                return True
            for actor in g['actors']:
                pose,x,y=state(g,actor,self.n//2)
                x+=o
                if 'shadow' in actor:part(actor['shadow'],x,y)
                if g['name']=='apatosaurus':
                    e=g['events'][0]
                    age=pose-e['pose']
                    if 0<=age<len(e['cells']):part(e['cells'][age],o,0)
                drawn=False
                for k in g['poses'][pose]:
                    if part(k,x,y,actor['size']):drawn=True
                if drawn:self.visible.append(g['name'])
                if 'turf' in actor:
                    part(actor['turf'],x,y)
                    if actor['rings'][pose]>=0:part(actor['rings'][pose],x,y)
            for k in g['after']:part(k,o,0)
    def draw(self,n):
        self.n=n
        c,d,f=[position(n,length) for length in (6480,1296,8424)]
        self.update(c)
        self.visible=[];self.calls=0
        self.frame=Image.new('RGB',(1280,720))
        self.frame.paste(self.get('ridge'),(-d,0))
        if 1296-d<1280:self.frame.paste(self.get('ridge'),(1296-d,0))
        for j,x in enumerate(range(-(c%720),1280,720)):
            self.paste(self.get('ground'+str((c//720+j)%9)),x,0)
        if 'water' in self.live:self.effects('water',c,6480)
        self.herd(c)
        for p in self.scene['plants']:
            x=(p['x']-f)%8424
            if x+p['w']>8424:x-=8424
            if x<1280:self.paste(self.get(p['name']),x,p['y'])
        self.effects('leaves',f,8424)
        return self.frame

def stats(samples):
    a=np.asarray(samples)
    return dict(samples=len(a),median_ms=round(float(np.median(a)),3),
        p95_ms=round(float(np.percentile(a,95)),3),max_ms=round(float(a.max()),3),
        over_budget=int(np.sum(a>BUDGET)))

def run(version,laps):
    p=Replay(version)
    timings=[]; digests=[];counts=[];blits=[];events=[];categories={}
    try:
        initial=p.start()
        for n in range(FRAMES*laps):
            start=time.perf_counter()
            im=p.draw(n)
            elapsed=ms(start)
            timings.append(elapsed)
            counts.append(len(p.visible));blits.append(p.calls)
            if p.added:events.append(dict(frame=n,names=p.added,ms=round(elapsed,3)))
            # Identical world ranges for both builds, even when loading moves.
            c=position(n,6480)
            for tag,test in [('pond',c<460),('large_browser',2700<=c<3340),
                             ('tile_boundary',min(c%720,720-c%720)<=3),
                             ('wrap',min(c,6480-c)<72),('load_frame',bool(p.added))]:
                if test:categories.setdefault(tag,[]).append(elapsed)
            digests.append(hashlib.sha256(im.tobytes()).digest())
        categories['busiest_herd']=[v for v,k in zip(timings,counts) if k==max(counts)]
        worst=int(np.argmax(timings))
        result=dict(package_bytes=p.path.stat().st_size,sha256=hashlib.sha256(p.path.read_bytes()).hexdigest(),
            initial_load_ms=round(initial,3),peak_png_bytes=p.peak,with_buffers=p.peak+1280*720*8,
            peak_ground=p.peak_at,peak_names=p.peak_names,all_frames=stats(timings),
            segments={k:stats(v) for k,v in categories.items()},max_actors=max(counts),
            max_alpha_draws=max(blits),worst_frame=worst,waits=p.waits,loads=events,
            slow_decodes=[(n,k,round(t,3)) for n,k,t in sorted(p.loads,key=lambda item:-item[2])[:10]])
        print(version,'peak with buffers',result['with_buffers'],'startup',result['initial_load_ms'],
              result['all_frames'],'slowest',worst,'waits',p.waits,flush=True)
        return result,digests
    finally:p.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--laps',type=int,default=2,choices=[1,2,3])
    args=parser.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    summary=dict(laps=args.laps,platform=platform.system()+' '+platform.machine(),
                 python=platform.python_version(),pillow=pillow)
    before,reference=run('0.6',args.laps)
    after,new=run('0.7',args.laps)
    mismatch=[i for i,(a,b) in enumerate(zip(reference,new)) if a!=b]
    summary.update(baseline=before,candidate=after,differing_frames=len(mismatch))
    (WORK/'profile.json').write_text(json.dumps(summary,indent=2)+'\n')
    if mismatch:raise AssertionError((len(mismatch),mismatch[:20]))
    print('All',len(new),'RGB frames match exactly.')

