"""Rebuild the plate from the supplied local panorama and export the camera layers."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageOps
import numpy as np
from canopy import canopy_alpha, distant_woodland

L = Image.Resampling.LANCZOS
src = Image.open('references/pond-opening-to-meadow.png').convert('RGB')
out = Path('roku/images')
def contact_sheet():
    m=Image.new('RGB',(1440,1140),'#10212a')
    d=ImageDraw.Draw(m)
    font='/System/Library/Fonts/Supplemental/Arial.ttf'
    f=lambda n: ImageFont.truetype(font,n)
    d.text((32,21),'DINOSAUR VALLEY     /     Reference study',font=f(28),fill='#f6efdc')
    m.paste(src.resize((1374,458),L),(33,78))
    for j,p in enumerate(sorted(Path('references/dinosaurs').glob('*.png'))):
        x=33+348*(j%4); y=564+282*(j//4)
        im=Image.open(p).convert('RGB')
        m.paste(ImageOps.pad(im,(330,222),method=L,color=im.getpixel((1,1))),(x,y))
        d.text((x,y+232),p.stem.replace(' - ','    ').upper(),font=f(17),fill='#e5e4cd')
    m.save('review/cast.jpg',quality=94)
contact_sheet()

# Clone overlapping stands of trees and their dark shoreline. Preserve the
# original sky, glints and near shore. Work at master resolution throughout.
plate=src.copy()
def patch(box, sample, blur, gain=1):
    x,y,u,v=box
    z=sample.resize((u-x,v-y),L)
    if gain!=1: z=z.point(lambda a:a*gain)
    mask=Image.new('L',src.size)
    ImageDraw.Draw(mask).rectangle((x+blur,y+blur,u-blur-1,v-blur-1),fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(blur*.48))
    plate.paste(z,(x,y),mask.crop(box))
def crop(*box): return src.crop(box)
patch((65,194,359,481),ImageOps.mirror(crop(538,183,843,430)),16,.94)
patch((269,149,571,476),crop(666,150,981,418),16,.94)
patch((153,336,506,473),crop(14,313,230,454),16)
patch((249,385,594,465),ImageOps.mirror(crop(530,365,799,434)),10,.91)
patch((65,446,381,488),ImageOps.mirror(crop(0,444,87,485)),5)
# Meadow and far-bank transition into the tree shade.
patch((436,425,1021,530),crop(1345,389,1942,490),18,.89)
patch((885,412,1212,534),ImageOps.mirror(crop(978,382,1303,478)),16,.98)
patch((318,430,764,499),crop(546,379,974,431),14,.94)
patch((836,416,981,490),crop(1030,386,1175,460),13,.94)
patch((660,425,875,490),crop(1622,387,1837,452),12,.89)
patch((61,318,327,437),ImageOps.mirror(crop(590,299,856,418)),15,.76)
patch((251,337,439,424),crop(1130,253,1318,340),16,.87)
patch((208,306,277,381),crop(96,311,165,386),9,.85)
patch((456,148,554,228),crop(1022,138,1120,218),12,.94)
patch((220,281,465,439),crop(1577,231,1822,389),17,.84)
patch((396,130,636,269),crop(1250,116,1490,255),20)
patch((635,454,833,514),crop(977,410,1175,470),9,.85)
patch((724,460,914,518),crop(974,396,1164,454),10,.9)
patch((750,466,864,523),crop(1375,390,1489,447),12,.82)
patch((507,433,740,496),crop(1394,394,1627,457),17,.79)
patch((470,427,643,474),crop(726,393,899,440),12,.87)
patch((274,143,428,262),crop(1814,126,1968,245),20,.94)
patch((609,455,911,503),crop(1051,388,1353,436),15,.9)
a=np.asarray(plate).copy()
ref=np.asarray(src)
rng=np.random.default_rng(314)
X=np.arange(src.width)
waterline=np.interp(X,[0,275,330,430,560,690,795,925,1060,1145,1180,1200,1215],
                   [481,481,487,500,516,527,531,539,540,539,542,546,555])
waterline+=np.interp(X,X[::11],rng.normal(0,.65,len(X[::11])))
# Build a gently eroded lip by sampling the clean right-hand bend at
# different widths and depths. Behind it, texture from unoccupied turf.
for x in range(255,1214):
    w=waterline[x]+rng.normal(0,.46)
    b=round(w)
    s=round(42+6*np.sin(x/52))
    fade=min(1,(x-255)/52,(1214-x)/32)
    for y in range(b-s,b+17):
        h=w-y
        mix=fade*min(1,max(0,(s-h)/9),max(0,(h+16)/8))
        if not mix:continue
        lip=10+2*np.sin(x*.037)+1.35*np.cos(x*.092)+rng.normal(0,.85)
        if h<0:
            col=ref[round(560-h+3*np.sin(x/18)),round(x*.92)+17]
            col=col*(.76+.24*min(1,-h/5))
        elif h<lip:
            col=ref[round(548+max(0,lip-h)*.68),1214+abs(x%30-15)]
            col=col*[.83,.77,.81]*(.75+.3*np.sin(h*.26)+.14*np.sin(x*.15)+rng.normal(0,.11))
        else:
            col=ref[round(445-h+5*np.sin(x/32)),1380+(x-255)%485]
            col=col*(.69+.24*min((h-lip)/8,1)+.06*np.sin(x/14))
        a[y,x]=np.clip(a[y,x]*(1-mix)+np.array(col)*mix,0,255)
plate=Image.fromarray(a)
band=Image.new('L',plate.size)
ImageDraw.Draw(band).line([(x,int(w)-5) for x,w in enumerate(waterline) if 259<x<1213],fill=218,width=18)
plate.paste(plate.filter(ImageFilter.GaussianBlur(.82)),mask=band.filter(ImageFilter.GaussianBlur(3)))
plate.save('art/pond-clean.png')
plate=plate.resize((2160,720),L)
reference=src.resize(plate.size,L)
reference.crop((0,0,1280,720)).save('review/reference.png')
# The camera moves these two planes independently. All distant forest is
# on the opaque backing, including the parts hidden in the first frame.
mask=Image.new('L',plate.size,255)
mask.paste(canopy_alpha(plate),(0,0))
bank=plate.convert('RGBA')
bank.putalpha(mask)
bank.paste((0,0,0,0),(0,0,*plate.size),mask.point(lambda a:255 if a==0 else 0))
hills=distant_woodland(reference,plate)
hills.save(out/'ridge.png')
for j in (0,1):
    bank.crop((1080*j,88,1080*(j+1),720)).save(out/f'bank{j}.png')
fern=Image.open('art/bracken.png').convert('RGBA')
fern=fern.point([int(i*.69) for i in range(256)]*3+list(range(256)))
fern.resize((569,190),L).save(out/'bracken.png')
