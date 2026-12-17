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
    dest=root/'dist'/('Dinosaur-Valley-0.3'+('-debug' if debug else '')+'.zip')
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
    build(parser.parse_args().debug)
