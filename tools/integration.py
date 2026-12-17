"""Ground-space anchor and lighting. Coordinates are in 720p pixels."""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from pathlib import Path
L=Image.Resampling.LANCZOS
out=Path('roku/images')
# Each mark is the world-space position between the two planted toes.
# Starts are expressed on the 15 Hz animal clock.
marks=[(586,498,1.0,[-51,145]),(858,518,.875,[15,211]),(1080,522,1.125,[90,280])]
def shore(x):
    im=Image.open('art/pond-clean.png').resize((2160,720),L)
    return [next(j for j in range(474,565) if im.getpixel((i,j))[2]>125) for i in range(x-45,x+46)]
def grounding(i,x,y,s):
    rng=np.random.default_rng(i)
    im=Image.new('RGBA',(156,36))
    for w,h,dx,dy,alpha,blur in [(65,6,19,1,88,3.6),(43,4,16,1,69,2.1),(14,2,-11,0,165,1.15),(13,2,4,-3,142,1)]:
        m=Image.new('RGBA',im.size)
        a,b=68+dx*s,18+dy*s
        ImageDraw.Draw(m).ellipse((a-w*s,b-h*s,a+w*s,b+h*s),fill=(27,15,10,alpha))
        im.alpha_composite(m.filter(ImageFilter.GaussianBlur(blur)))
    im.save(out/f'shadow{i}.png')
    # Pick up the actual turf colours directly behind each foot.
    ground=Image.open('art/pond-clean.png').resize((2160,720),L)
    grass=Image.new('RGBA',(256,56))
    d=ImageDraw.Draw(grass)
    for _ in range(90):
        xx=rng.integers(9,247); yy=int(34+3*np.sin(xx*.13)+rng.normal(0,3))
        climb=rng.uniform(3,14)*(1+.36*np.sin(xx/17));bend=rng.uniform(-8,8)
        c=ground.getpixel((x+xx//4-32,y-6))
        c=tuple(int(k*rng.uniform(.41,.76)) for k in c)
        d.polygon([(xx-2,yy),(xx+bend,yy-climb),(xx+2,yy)],fill=(*c,161))
    grass.resize((64,14),L).save(out/f'turf{i}.png')

def setup():
    for i,(x,y,s,_) in enumerate(marks):
        grounding(i,x,y,s)
        u=x-round(47*s)
        print('Mark',i,'mouth',u,y+round(16*s),'water',shore(u)[45])
def scene():
    canvas=Image.new('RGB',(1280,720))
    def add(name,x,y):
        im=Image.open(out/(name+'.png')).convert('RGBA')
        canvas.paste(im,(x,y),im)
    add('ridge',0,0)
    for i in range(2):add(f'bank{i}',1080*i,88)
    for i,(x,y,s,_) in enumerate(marks):
        if i==1:continue
        add(f'shadow{i}',x-68,y-18)
        animal=Image.open(f'.work/frames/{51 if i==0 else 0:03d}.png').resize((round(200*s),round(120*s)),L)
        canvas.paste(animal,(x-round(90*s),y-round(96*s)),animal)
        add(f'turf{i}',x-32,y-7)
    add('bracken',-123,563)
    canvas.save('review/study.png')
    pair=Image.new('RGB',(2560,720))
    pair.paste(Image.open('review/reference.png'))
    pair.paste(canvas,(1280,0))
    pair.save('review/comparison.jpg',quality=96)
if __name__=='__main__':
    setup();scene()
