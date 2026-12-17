import json
from pathlib import Path
def save(cells,actors):
    images={'bank0','bank1','ridge','bracken'}
    for a in actors:images.update([a['shadow'],a['turf']])
    images.update(c['sheet'] for c in cells)
    data=dict(duration=25000,displayfps=30,travel=880,farRate=.2,nearRate=1.3,fps=15,bankY=88,tileWidth=1080,
              images=sorted(images),debug=False,cells=cells,actors=actors,
              ferns=[dict(x=-123,y=563),dict(x=1510,y=635)])
    Path('roku/shot.json').write_text(json.dumps(data,separators=(',',':')))

