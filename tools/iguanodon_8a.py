"""Iguanodon study. Run Blender with -P tools/iguanodon_8a.py -- study or -- bake."""
import sys
from pathlib import Path
from math import sin, cos, pi, exp, copysign

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from herd import Animal, vec, direction, mix, scale, sand, cream, window, smooth

from study_8a import export

# Station, crown, lower contour and half-width. Cross sections are deliberately
# fuller below the eye than at the bridge. The throat overlaps the neck root.
SKULL = [(-12, 8,-9,6), (-8,11,-11,8.7), (-5,13,-13,10.1),
         (-2,15.1,-14,11.7), (2,16.3,-14.3,13), (6,16.9,-14,13.8),
         (10,16.4,-13.4,13.6), (14,15,-12.7,12.8), (18,13.6,-12,11.9),
         (22,13.2,-11.7,10.4), (26,12.2,-11.4,9.3), (30,10.4,-10.6,9.1),
         (33,8.3,-9.8,8.1), (35,6,-8.2,6.3), (36.5,3,-7,4.7), (37,0,-6,2)]
HORN = (.057,.042,.040)
UMBER = (.18,.098,.035)
PALE = (.96,.785,.377)

def profile(x):
    for left, right in zip(SKULL, SKULL[1:]):
        if x <= right[0]:
            return mix(left[1:], right[1:], (x-left[0])/(right[0]-left[0]))
    return SKULL[-1][1:]

def relief(x,z):
    # A recessed orbit, rounded cheek muscle, jaw hinge and two neck folds.
    return (1.05*exp(-((x-9)/9)**2-((z+4)/6.2)**2)
            -1.15*exp(-((x-10.5)/4.2)**2-((z-7.3)/3.1)**2)
            -.67*exp(-((x+.85+.08*z)/.95)**2-((z+2)/9.6)**2)
            -.35*exp(-((x+4+.14*z)/.85)**2-((z+3)/8)**2))

def width(x,z):
    top,bottom,w = profile(x)
    k = abs((2*z-top-bottom)/(top-bottom))
    return (w+relief(x,z))*max(0,1-k**2.45)**(1/2.45)

class Iguanodon(Animal):
    def head(self, nod):
        forward, up = direction(nod), direction(nod+pi/2)
        def at(x,y,z):
            return self.root + x*forward + vec(y=y) + z*up
        self.muzzle = at(41,0,-6.8)
        # Fixed topology on every key. Colour stays in rest space through the nod.
        def loft(rows,colour,n=40,main=False):
            base = len(self.points)
            for j,(x,top,bottom,w) in enumerate(rows):
                for i in range(n):
                    angle = 2*pi*i/n
                    def curve(u):return copysign(abs(u)**(2/2.45),u)
                    z = (top+bottom+(top-bottom)*curve(sin(angle)))/2
                    y = (w+(relief(x,z) if main else 0))*curve(cos(angle))
                    self.points.append(at(x,y,z))
                    self.pigment.append((*colour(x,z,y),1))
                    if j:
                        a = base+j*n+i
                        b = base+j*n+(i+1)%n
                        self.faces.append((a-n,b-n,b,a))
                        self.indices.append(0)
            end = len(self.points)
            self.faces.extend([tuple(reversed(range(base,base+n))),tuple(range(end-n,end))])
            self.indices.extend([0,0])
        def pigment(x,z,y):
            c=mix(sand,PALE,.93*smooth((x+3)/10)*smooth((10-z)/9))
            c=mix(c,UMBER,.63*exp(-((x-10.5)/5.4)**2-((z-7)/4.4)**2))
            c=mix(c,UMBER,.56*exp(-((x+.85+.08*z)/1.1)**2-((z+2)/10)**2))
            c=mix(c,UMBER,.63*exp(-((z+5.3+.016*(x-24)**2)/.7)**2)*smooth((x-18)/10))
            c=mix(c,UMBER,.36*smooth((-z-9)/4))
            return mix(c,HORN,smooth((x-29-.47*(z+5))/2.8)*smooth((x-27)/5))
        stations = []
        for a,b in zip(SKULL,SKULL[1:]):
            for i in range(4):stations.append(mix(a,b,i/4))
        loft(stations+[SKULL[-1]],pigment,52,True)
        # Separate upper and lower keratin plates, with a hooked cutting edge.
        def horn(x,z,y):
            base=mix((.031,.024,.028),(.157,.134,.139),smooth((z+7)/11)*.84)
            return scale(base,1+.14*cos(3*x+.85*z))
        loft([(28,-3.6,-5,6.9),(30,-.8,-5.95,9.48),(32,2.9,-6.1,10),
              (34,6.2,-6.15,9.8),(35.4,6.4,-6.2,9.53),(37,4.8,-6.35,9),
              (39,2.4,-6.6,7.5),(40.5,-.5,-7,5.8),(41.4,-3.5,-7.35,3.1),
              (41.5,-6.3,-7.3,.85)],horn)
        loft([(27,-6,-9,5),(29,-5.7,-10.6,8.35),(31,-5.55,-11.3,9.08),
              (33,-5.74,-11.8,9.15),(35,-5.97,-11.8,8.7),(37.4,-6.1,-10.6,7.55),
              (39,-6.35,-8.9,5.9),(40,-6.55,-7.35,2)],lambda x,z,y:scale(horn(x,z,y),.84))
        # Lid margins follow the globe as the blink closes. The iris stays in
        # the same socket throughout the stride, including the far side.
        blink=window(self.idle,.47,.515,.545,.59)
        for sign in (-1,1):
            def on(x,z,offset=0):
                return at(x,sign*(width(x,z)+offset),z)
            def ridge(samples,col):
                self.tube([(on(x,z,d),r,r*.78) for x,z,d,r in samples],col,12)
            ridge([(3,7.2,-.2,.15),(5,10,-.2,1.25),(8,12,-.22,1.52),
                   (11,12.25,-.13,1.5),(14.5,10.8,-.1,1.17),(18,8.7,-.2,.13)],
                  mix(sand,UMBER,.25))
            ridge([(4,5.7,-.2,.12),(8,3.5,-.22,.69),(11,3.25,-.19,.65),
                   (14,4.25,-.15,.44),(17,6,.0,.07)],mix(PALE,sand,.5))
            h=1-.955*blink
            center=7.35-.52*blink
            self.oval(on(10.6,center,.34),3.14,1.34,2.56*h,(.068,.033,.013),True,20)
            self.oval(on(10.98,center,.99),2.06,1.04,2.02*h,(.012,.006,.004),True,20)
            self.oval(on(10.41,center+.87*h,1.91),.44,.27,.39*h,(.92,.87,.73),True)
            for upper in (True,False):
                path=[]
                for i in range(13):
                    t=i/12
                    x=6.5+8.2*t
                    arch=sin(pi*t)
                    z=center+.42-.84*t+(2.42 if upper else -2.03)*arch*h
                    path.append((x,z,.02+(.94+.8*blink)*arch,.11+(.79 if upper else .56)*arch))
                ridge(path,UMBER if upper else mix(UMBER,sand,.39))
            ridge([(25.3,5.5,-.25,.14),(26.7,7.25,.0,.87),(29.5,7.25,-.08,.86),
                   (31.5,5.8,-.09,.61),(32,4.4,-.21,.13)],mix(sand,UMBER,.21))
            ridge([(26.7,6,.04,.08),(27.2,5.9,.17,.88),(28.4,5.35,.18,1.12),
                   (29.7,4.95,.11,.92),(30.7,4.8,.04,.09)],HORN)
            ridge([(17,-5.6,.0,.04),(21,-5.3,.01,.23),(25,-5.3,.04,.36),
                   (28,-5.55,.12,.42),(31,-5.8,.37,.4),(33,-6,.71,.12)],UMBER)
            ridge([(-5.8,3.4,-.25,.14),(-4,1,-.2,.62),(-3.9,-3,-.22,.79),
                   (-3.2,-7,-.2,.88),(-1,-10,-.22,.67),(3,-12,-.24,.12)],sand)

if __name__=='__main__':
    export(Iguanodon,4,'m8',(152,22.3,77))
