"""Validate the shot and package only runtime files. Python standard library."""
import argparse, json, re, struct, zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
pkg=root/'roku'
def check(ok,desc):
    if not ok: raise ValueError(desc)
def build(debug=False):
    manifest=(pkg/'manifest').read_text()
    code=(pkg/'source/valley.brs').read_text()
    check('screensaver_title=' in manifest and not re.search(r'(?im)^title\s*=',manifest),'standalone manifest')
    check('RunScreenSaver()' in code and not re.search(r'(?i)\b(Main|RunUserInterface)\s*\(',code),'entry point')
    shot=json.loads((pkg/'shot.json').read_text())
    shot['debug']=debug
    files={'manifest':manifest.encode(),'source/valley.brs':code.encode(),'shot.json':json.dumps(shot,separators=(',',':')).encode()}
    dims={}
    for name in shot['images']:
        check(re.fullmatch('[a-z0-9]+',name),name)
        path=f'images/{name}.png'
        data=(pkg/path).read_bytes()
        check(data[:8]==b'\x89PNG\r\n\x1a\n',path)
        w,h=struct.unpack('>II',data[16:24])
        check(0<w<=2048 and 0<h<=2048,path)
        files[path]=data
        dims[name]=(w,h)
    check(dims['ridge'][0]>=1280+round(shot['travel']*shot['farRate']) and dims['ridge'][1]>=shot['bankY'],'ridge coverage')
    check('bracken' in dims and 2*shot['tileWidth']>=1280+shot['travel'],'layer coverage')
    for tile in ('bank0','bank1'):
        check(dims[tile]==(shot['tileWidth'],720-shot['bankY']),tile)
    for r in shot['cells']:
        w,h=dims[r['sheet']]
        check(0<=r['x']<r['x']+r['w']<=w and 0<=r['y']<r['y']+r['h']<=h,r)
    count=shot['duration']*shot['fps']//1000
    for a in shot['actors']:
        check(a['shadow'] in dims and a['turf'] in dims,'grounding')
        for field in ('frames','rings'):
            check(len(a[field])==count and all((0 if field=='frames' else -1)<=k<len(shot['cells']) for k in a[field]),field)
    return write_zip(files,dims,"0.3",debug)

def build_route(debug=False, wildlife=False):
    base=root/'route'
    source=(base/'source/valley.brs').read_text()
    manifest=(base/'manifest').read_text()
    check('screensaver_title=' in manifest and not re.search(r'(?im)^title\s*=',manifest),'standalone manifest')
    check('RunScreenSaver()' in source and not re.search(r'(?i)\b(Main|RunUserInterface)\s*\(',source),'entry point')
    d=json.loads((base/'route.json').read_text())
    d['debug']=debug
    check(d['duration']==180000 and d['displayfps']==30,'circuit clock')
    check(d['far']>=1280 and d['near']>=1280,'layer coverage')
    check(len(d['tiles'])>=4 and d['tile']>=640 and len(d['tiles'])*d['tile']==d['travel'],'tile window')
    files={'manifest':manifest.encode(),'source/valley.brs':source.encode(),
           'route.json':json.dumps(d,separators=(',',':')).encode()}
    dims={}
    for name in sorted({'ridge',*d['tiles'],*(p['name'] for p in d['plants'])}):
        check(re.fullmatch('[a-z0-9]+',name),name)
        path=f'images/{name}.png'
        data=(base/path).read_bytes()
        check(data[:8]==b'\x89PNG\r\n\x1a\n',path)
        w,h=struct.unpack('>II',data[16:24])
        check(0<w<=2048 and 0<h<=2048,path)
        if name in d['tiles']:check((w,h)==(d['tile'],720) and data[25]==6,path)
        dims[name]=(w,h)
        files[path]=data
    check(dims['ridge'][0]==d['far'],'ridge repeat')
    for p in d['plants']:
        check(dims[p['name']]==(p['w'],p['h']) and 0<=p['x']<d['near'] and 0<=p['y']<720,p)
    if wildlife:
        add_animals(files,dims,source)
    return write_zip(files,dims,"0.5" if wildlife else "0.4",debug)

def add_animals(files,dims,source):
    # Reuse the approved M4 renderer unchanged on disk and insert the cast
    # at its two depth boundaries. Refuse to build if the hooks move.
    base=root/'wildlife'
    files['manifest']=(base/'manifest').read_bytes()
    files['source/animals.brs']=(base/'source/animals.brs').read_bytes()
    hooks=[
        ('    clock = CreateObject', '    cast = ParseJson(ReadAsciiFile("pkg:/cast.json"))\n    if cast = invalid then return\n    if not PrepareHerd(cast, 0) then return\n'),
        ('        screen.SetAlphaEnable(false)', '        if not PrepareHerd(cast, ground) then return\n'),
        ('\n        for each plant in scene.plants', '\n        DrawHerd(screen, cast, ground, elapsed)')]
    for token,insert in hooks:
        check(source.count(token)==1,token)
        source=source.replace(token,insert+token)
    files['source/valley.brs']=source.replace('M4','M5').encode()
    files['cast.json']=(base/'cast.json').read_bytes()
    cast=json.loads(files['cast.json'])
    check(len(cast['groups'])==5 and cast['fps']==15,'cast')
    for group in cast['groups']:
        folder=pkg if group['name']=='dryosaurus' else base
        for name in group['images']:
            check(re.fullmatch('[a-z0-9]+',name) and name not in dims,name)
            path=f'images/{name}.png'
            data=(folder/path).read_bytes()
            check(data[:8]==b'\x89PNG\r\n\x1a\n',path)
            w,h=struct.unpack('>II',data[16:24])
            check(0<w<=2048 and 0<h<=2048,path)
            files[path]=data
            dims[name]=(w,h)
        for idx,x,y,w,h,dx,dy in group['cells']:
            width,height=dims[group['images'][idx]]
            check(0<=x<x+w<=width and 0<=y<y+h<=height,'animal region')
        for parts in group['poses']:
            check(parts and all(0<=i<len(group['cells']) for i in parts),'pose')
        for a in group['actors']:
            stop=0
            for end,clip,dx in a['steps']:
                check(end>stop and 0<=clip<len(group['clips']),'timeline')
                stop=end
            check(stop==a['period'],'period')

def write_zip(files,dims,version,debug):
    dest=root/'dist'/('Dinosaur-Valley-'+version+('-debug' if debug else '')+'.zip')
    dest.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(dest,'w') as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name)
            info.external_attr=0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(dest) as z:check(z.testzip() is None and set(z.namelist())==set(files),'zip')
    print(dest.name, dest.stat().st_size,'bytes,',sum(w*h*4 for w,h in dims.values()),'decoded bitmap bytes')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--debug',action='store_true')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--route',action='store_true',help='build the M4 landscape instead of the 0.3 study')
    mode.add_argument('--wildlife',action='store_true',help='build the M5 cast on the approved route')
    args=parser.parse_args()
    if args.route or args.wildlife:build_route(args.debug,args.wildlife)
    else:build(args.debug)
