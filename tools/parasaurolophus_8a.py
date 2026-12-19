"""Parasaurolophus. Run Blender with -P tools/parasaurolophus_8a.py -- study or -- bake."""
from pathlib import Path
from math import exp, pi, sin, cos
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from herd import Animal, vec, direction, mix, scale, ochre, cream, ink, window, smooth
from study_8a import export

# Ring positions measured along the face. The ridge over the top of the bill
# continues into the rearward crest. The jaw narrows before the bill flares.
SKULL=[(-11,.5,5.5,5.8),(-8,.8,7.4,8.5),(-4,1.1,9.6,12.5),(0,1.7,10.6,14),
       (5,1.8,11.25,14.4),(10,1.9,11.1,13.7),(15,1.4,10.6,12.5),
       (19,.5,9.6,10.8),(24,-.35,8.5,9.35),(29,-1.3,7.75,8.05),
       (33,-1.8,7.9,6.65),(36,-2.4,7.6,5.7),(38,-3.2,6,4),(39,-4,2,1)]
WINE=(.196,.049,.055)
BROWN=(.165,.061,.017)
GOLD=(.92,.57,.194)
HORN=(.058,.036,.036)

def width(x,z):
    for a,b in zip(SKULL,SKULL[1:]):
        if x<=b[0]:
            _,mid,w,h=mix(a,b,(x-a[0])/(b[0]-a[0]))
            return w*max(0,1-((z-mid)/h)**2)**.5
    return 0

class Parasaurolophus(Animal):
    def finish_materials(self,mesh):
        # Retain the original speckled neck, with finer contrast on the face.
        hide=mesh.materials[0].copy()
        hide.name='Facial scales'
        for node in hide.node_tree.nodes:
            if node.type=='MIX_RGB':node.inputs[0].default_value*=.57
            if node.type=='BUMP':node.inputs['Strength'].default_value=.39
        mesh.materials.append(hide)
        for i in range(*self.facial_faces):
            face=mesh.polygons[i]
            if face.material_index==0:face.material_index=len(mesh.materials)-1

    def head(self,nod):
        first_face=len(self.faces)
        forward=direction(nod)
        up=direction(nod+pi/2)
        def at(x,y,z):
            return self.root+x*forward+vec(y=y)+z*up
        def tube(rows,col,n=24):
            self.tube([(at(x,0,z),w,h) for x,z,w,h in rows],col,n)
        def shell(rows,paint):
            # Paint in local coordinates, before nodding. The colour field
            # remains attached to the skin as the absolute shape keys change.
            first=len(self.points)
            tube(rows,ochre,40)
            for j,(x,z,w,h) in enumerate(rows):
                for i in range(40):
                    a=i*pi/20
                    self.pigment[first+40*j+i]=(*paint(x,z+h*sin(a),sin(a),cos(a)),1)
        def hide(x,z,v,lateral):
            face=mix(ochre,GOLD,.57*smooth((x+2)/10))
            face=mix(face,cream,.58*smooth((1-z)/11))
            # Ochre cheek, dark orbital stripe and a fine pale line at the rim.
            mask=exp(-((z-6.9+.18*(x-12))/2.05)**2-((x-10)/13)**2)
            face=mix(face,(.089,.042,.029),mask*.89)
            edge=exp(-((x+.05*z+1.3)/1.18)**2-((z+.6)/10)**2)
            face=mix(face,BROWN,.74*edge)
            return mix(face,BROWN,.58*smooth((-v-.59)/.38))
        rings=[]
        for a,b in zip(SKULL,SKULL[1:]):
            rings.extend(mix(a,b,i/3) for i in range(3))
        shell(rings+[SKULL[-1]],hide)
        # Rounded trailing cap, hollow-looking lateral groove and two subtle
        # pale ridges. The nasal bridge and crest form a single swept mesh.
        crest=[(-37.4,11.6,.48,.47),(-37.2,12.7,2.1,2.08),(-36,15.6,2.95,3.01),
               (-32.1,21.3,3.3,3.63),(-25,25.65,3.95,4.28),(-19,27.1,4.37,4.89),
               (-13,27.15,4.91,5.41),(-6,25.9,5.35,6.32),(0,23.2,5.84,7.4),
               (6,20.6,6,7.72),(12,17.2,5.95,6.1),(18,14,5.5,5),
               (24,10.6,4.84,4.4),(29,7.8,4.34,3.82),(34,4.95,4.18,3.5),
               (37,2,4.5,3.6),(39,-1.6,5.23,3.5),(39.9,-3.6,4.2,2.1)]
        def crest_colour(x,z,v,lateral):
            c=mix(WINE,ink,.58*smooth((x-1)/34))
            c=mix(c,(.54,.26,.176),.67*exp(-((v-.61)/.15)**2))
            c=mix(c,(.036,.009,.019),.88*exp(-((v-.13)/.24)**2))
            return mix(c,(.058,.018,.022),.47*smooth((-v-.51)/.4))
        shell(crest,crest_colour)
        # Wide spatulate upper plate with a short, rounded downturn. The
        # lower edge tucks inside it at rest. Keep the corners of the gape fine.
        tube([(30,-4.5,6.8,.6),(32,-3.5,8.75,2.3),(34,-2.9,9.46,3.72),
              (37,-2.8,10.5,4.32),(40,-3.7,10.32,4),(42.35,-4.4,8.6,3.4),
              (43.42,-5.2,5.35,2.2),(43.68,-5.5,1,.62)],
             [BROWN,HORN,HORN,(.096,.055,.05),(.084,.049,.05),HORN,ink,ink],32)
        tube([(26,-7,5.1,1.8),(29,-7.5,6.7,2.4),(32,-8,7.5,2.49),
              (35,-8.7,8.7,2.36),(38,-8.9,8.9,2.02),(40.7,-8.38,7.3,1.27),
              (42,-7.1,4.4,.71)],[ochre,ochre,BROWN,HORN,ink,ink,ink])
        self.muzzle=at(43.1,0,-6.9)
        blink=window(self.idle,.455,.503,.545,.596)
        for sign in (-1,1):
            def on(x,z,d=0):
                return at(x,(width(x,z)+d)*sign,z)
            def ridge(rows,c):
                self.tube([(on(x,z,d),r,r*.78) for x,z,d,r in rows],c,12)
            ridge([(-4.7,7,-.4,.14),(-2.6,4,-.29,.84),(-2.7,-.2,-.2,.91),
                   (-2.7,-4,-.22,.84),(-1.25,-8,-.22,.78),(2,-10,-.23,.15)],ochre)
            ridge([(1.8,8.1,-.16,.1),(5.4,10.75,-.26,1.2),(9.2,11.86,-.18,1.36),
                   (13.8,11.2,-.12,1.45),(17.2,9.5,-.16,.92),(22,6,-.23,.09)],GOLD)
            ridge([(4,5.7,-.2,.16),(7.5,3.17,-.21,.67),(11,2.74,-.28,.77),
                   (14.5,3.65,-.18,.48),(16.4,4.7,-.1,.08)],mix(ochre,cream,.37))
            h=1-.96*blink
            mid=7-.49*blink
            self.oval(on(10.55,mid,.13),3.16,1.29,2.51*h,(.13,.052,.009),True,20)
            self.oval(on(11,mid,.92),2.22,1,1.88*h,(.011,.005,.004),True,20)
            self.oval(on(10.52,mid+.75*h,1.79),.44,.25,.38*h,(.98,.91,.69),True)
            for upper in (True,False):
                curve=[]
                for i in range(13):
                    t=i/12
                    arch=sin(pi*t)
                    z=mid+.48-.96*t+h*arch*(2.36 if upper else -2)
                    curve.append((6.32+t*8.64,z,(.71+.79*blink)*arch,.1+(.67 if upper else .4)*arch))
                ridge(curve,BROWN if upper else mix(BROWN,ochre,.34))
            ridge([(12,-4.55,0,.04),(17,-5.38,.06,.31),(23,-5.74,.0,.45),
                   (27,-5.94,.0,.51),(30,-6.7,.33,.51),(33,-7.18,1.68,.33)],ink)
            # Naris on the side of the dark nasal ridge, just above the bill.
            def nasal(x,y,z):
                return at(x,y*sign,z)
            for radius,offset,col in [(1.32,0,(.215,.104,.063)),(.86,.59,ink)]:
                self.tube([(nasal(x,y+offset,z),r*radius,r*radius) for x,y,z,r in
                           [(29.4,5.19,5.82,.12),(30.5,5.57,5.13,.95),(31.9,5.96,4.42,1),
                            (33,6.1,3.84,.76),(34.15,6.2,3.54,.12)]],col,12)
        self.facial_faces=(first_face,len(self.faces))

if __name__=='__main__':
    export(Parasaurolophus,1,'m8p',(102,68,103))
