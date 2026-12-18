"""Blender export for the four approved companions. One scene unit = one HD pixel.
The animal faces +X. The camera looks north from -Y, nine degrees above ground.
Run with -- 1 2 3 4 for pose tests or -- all to bake and render the complete set.
"""
import bpy, sys, json
from math import pi, sin, cos, tan, radians, exp
from mathutils import Vector as V
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
NAMES = ['','parasaurolophus','ankylosaurus','apatosaurus','iguanodon']
# Transparent canvas, anchor, action poses and distance travelled per action
SPECS = {1:(368,216,184,196,36,54), 2:(352,144,182,121,60,0),
         3:(640,336,310,303,72,0), 4:(376,192,188,170,36,45)}
IDLE=24
TAU=2*pi
def clamp(v):return min(1,max(0,v))
def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)
def window(t,a,b,c,d):return smooth((t-a)/(b-a))-smooth((t-c)/(d-c))
def mix(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b))
def scale(a,k):return tuple(x*k for x in a)
def vec(x=0,y=0,z=0):return V((x,y,z))
def direction(a):return vec(cos(a),0,sin(a))
ink=(.026,.018,.029)
claw=(.065,.043,.032)
eye=(.005,.003,.002)
wine=(.136,.036,.045)
cream=(.88,.72,.44)
slate=(.196,.214,.252)
stone=(.194,.211,.108)
ochre=(.69,.373,.102)
sand=(.602,.45,.171)
hides=[None,ochre,stone,slate,sand]

class Animal:
    def __init__(self,s,f):
        self.points=[];self.faces=[];self.pigment=[];self.indices=[]
        self.contacts=[]
        self.s=s
        self.col=hides[s]
        self.w,self.h,self.ax,self.ay,count,stride=SPECS[s]
        active=f>=IDLE
        self.t=(f-IDLE)/count if active else 0
        self.idle=f/IDLE if not active else 0
        self.stride=stride
        self.pace=self.t*TAU
        self.breath=sin(TAU*self.idle)+.47*sin(2*self.pace)
        self.look=window(self.idle,.08,.45,.54,.98)
        self.feed=window(self.t,.05,.45,.62,.99)
        self.chew=window(self.t,.45,.51,.8,.95)*(.5-.5*cos(10*self.pace))
        self.walk=s in (1,4)
        self.sway=sin(self.pace-.3) if self.walk else 0
        self.lift=1.65*(1-cos(self.pace*2)) if self.walk else 0
        self.body()
        self.legs()

    def tube(self,rows,colour=None,n=16,pattern=False,gloss=False):
        """Cross-sections perpendicular to the local spine, with a fixed lateral axis."""
        first=len(self.points)
        for j,(p,w,h) in enumerate(rows):
            tangent=(rows[min(j+1,len(rows)-1)][0]-rows[max(0,j-1)][0]).normalized()
            normal=tangent.cross(vec(y=1)).normalized()
            side=normal.cross(tangent)
            base=colour[j] if isinstance(colour,list) else (colour or self.col)
            for i in range(n):
                a=TAU*i/n
                v=sin(a)
                q=p+side*(cos(a)*w)+normal*(v*h)
                c=base
                if pattern:
                    c=mix(c,cream if self.s!=3 else (.59,.55,.48),.79*smooth((-v-.22)/.62))
                    c=scale(c,1-.29*smooth((v-.2)/.78))
                    if self.s==1:
                        # Two continuous ink bands follow the changing dorsal profile.
                        band=max(exp(-((v-.48)/.118)**4),exp(-((v-.84)/.09)**4))
                        c=mix(c,ink,.985*band*smooth((p.x+137)/62))
                    if self.s==4:
                        bar=(.5+.5*cos((p.x+9*v)*.41))**3
                        c=mix(c,(.99,.8,.47),.92*bar*smooth((-p.x+22)/50)*smooth((v+.28)/.58))
                        if p.x>61:c=mix(c,claw,.85*max(exp(-((v+.48)/.09)**2),exp(-((v+.77)/.066)**2)))
                    if self.s==3:c=mix(c,ink,.43*exp(-((v+.075)/.126)**2))
                self.points.append(q);self.pigment.append((*c,1))
                if j:
                    a0=first+j*n+i;b=first+j*n+(i+1)%n
                    self.faces.append((a0-n,b-n,b,a0));self.indices.append(int(gloss))
        end=len(self.points)
        self.faces.extend((tuple(reversed(range(first,first+n))),tuple(range(end-n,end))))
        self.indices.extend([int(gloss)]*2)

    def oval(self,p,x,y,z,c,gloss=False,n=12):
        self.tube([(p+vec(x*cos(pi*k/8)),y*sin(pi*k/8),z*sin(pi*k/8))
                   for k in range(8,-1,-1)],c,n,gloss=gloss)

    def body(self):
        s=self.s; b=self.breath
        # Tail, sacrum, ribs and shoulder, sampled longitudinally.
        profiles={
        1:[(-163,69,.3,.4),(-146,66,2,2),(-116,70,4,5),(-81,79,7,9),(-45,91,12,15),(-24,94,18,23),(-8,94,23,28),(8,92,25,31),(29,89,25,32),(44,89,22,28),(57,94,18,23),(64,100,15,19)],
        2:[(-147,49,3,3),(-127,46,5,6),(-107,46,7,8),(-82,49,11,11),(-55,54,16,15),(-35,57,26,22),(-17,58,35,29),(3,57,39,32),(26,55,42,34),(53,54,41,32),(75,53,36,28),(91,53,26,22),(104,51,20,17)],
        3:[(-284,59,.25,.38),(-251,49,2,2),(-218,51,4,4),(-171,64,6,7),(-128,83,11,12),(-80,105,16,20),(-47,118,22,29),(-28,119,31,40),(-10,116,40,50),(13,109,44,54),(40,100,45,51),(70,97,43,46),(94,101,36,39),(112,107,29,32)],
        4:[(-177,52,.25,.4),(-155,62,2,3),(-123,72,5,6),(-84,82,9,11),(-56,88,14,17),(-24,91,20,25),(-6,91,24,31),(13,86,26,32),(36,80,27,32),(59,76,24,29),(76,76,19,24),(88,78,15,18)]}
        rows=[]
        for x,z,w,h in profiles[s]:
            k=clamp(-x/155)
            sway=2.2*self.sway+12*k*sin(self.pace-2.7*k)+k*7*b
            if s==2:sway=24*k*k*sin(self.pace-.5)+k*4*b
            if s==3:sway=0
            height=z+self.lift*(1-k)+k*(1.7*b+2*sin(self.pace-1.2*k))+.64*b*clamp(x/48)
            if s==3:height=z
            rows.append((vec(x,sway,height),w,h+(.63*b if 4<x<80 and s!=3 else 0)))
        if s==2:self.armour(rows)
        self.root=rows[-1][0]
        # Head position is solved along a curved, multi-section neck.
        if s==1:
            angles=[31,51,72,88,82,61,34]
            for j,a in enumerate(angles):
                a+=4*self.look+3*b+3*sin(self.pace-.28*j)
                self.root=self.root+direction(radians(a))*8.8+vec(y=.97*self.look)
                rows.append((self.root,13.4-j*.87,16.4-j*1.04))
            nod=-13+7*self.look+3*sin(self.pace)
        elif s==2:
            for j,a in enumerate([-12,-16,-21]):
                self.root=self.root+direction(radians(a-33*self.feed))*8+vec(y=1.6*self.look)
                rows.append((self.root,18-j*1.5,16-j))
            nod=-16-25*self.feed-3*self.chew+3*b
        elif s==3:
            # The base lifts before the skull. The distal sections follow through.
            for j in range(13):
                k=j/12
                reach=window(self.t,.02+.115*k,.416+.066*k,.56+.052*k,.87+.12*k)
                a=10+24*sin(k*pi*.9)+reach*(23+5*sin(k*pi))+2.4*self.look+1.1*b
                if j>9:a-=5*(j-9)
                self.root=self.root+direction(radians(a))*15.25+vec(y=.52*self.look)
                rows.append((self.root,26.6-17.4*k,28.4-18.5*k+.85*self.chew*k))
            nod=-12+15*self.feed-3*self.chew+1.4*b
        else:
            for j,a in enumerate([4,12,23,28,25,16]):
                self.root=self.root+direction(radians(a+9*self.look+2*b+3*sin(self.pace-.28*j)))*9+vec(y=-1.3*self.look)
                rows.append((self.root,14-j*.96,16-j*.86))
            nod=-4+8*self.look+3*sin(self.pace+.5)
        if s==4:
            # Subdivide the taper so the transverse tail bars survive interpolation.
            dense=[]
            for j,((p,w,h),(q,u,v)) in enumerate(zip(rows,rows[1:])):
                # Keep vertex correspondence across all absolute shape keys.
                count=[9,13,16,11,13,7,8,9,9,7,5][j] if j<11 else 4
                for k in range(count):
                    t=k/count
                    dense.append((p.lerp(q,t),w+(u-w)*t,h+(v-h)*t))
            rows=dense+[rows[-1]]
        self.tube(rows,n=48,pattern=True)
        self.head(radians(nod))

    def head(self,nod):
        s=self.s
        def at(x,y,z):return self.root+direction(nod)*x+vec(y=y)+direction(nod+pi/2)*z
        length=[0,36,34,33,35][s]
        width=[0,10,16,10,11][s]
        beak=slate if s==3 else ink if s!=2 else (.142,.12,.065)
        skin=mix(self.col,cream,.45 if s==4 else .2 if s==1 else .02)
        skull=[(-7,1,.61,7),(-3,2,.95,11),(4,3,1.06,13),(11,2,1,12),
               (17,1,.9,10),(23,.3,.77,8.4),(length-5,-1,.74,7),(length-2,-2,.68,6),(length,-3,.43,4),(length+.3,-4,.1,1)]
        self.tube([(at(x,0,z),w*width,h*(1.15 if s==4 else 1)) for x,z,w,h in skull],
                  [self.col,self.col,skin,skin,skin,skin,skin if s==3 else mix(skin,beak,.6),beak,beak,beak],24)
        gape=.4+1.95*self.chew+window(self.t,.35,.45,.49,.535)*2.5*(s==3)
        self.tube([(at(x,0,z-gape*x/length),width*w,h) for x,z,w,h in
                   [(0,-3,.42,3),(6,-6,.88,5),(15,-7,.8,4.3),(24,-7,.68,3.3),(length-4,-7,.65,2.4),(length-1,-6,.3,1)]],
                  [self.col,skin,skin,skin,beak,beak],18)
        self.muzzle=at(length,0,-5)
        if s==1:
            crest=[(-34,17,.4,.55),(-32,21,2.3,2.9),(-26,26,3.2,3.6),(-17,28,4.1,4.6),(-8,26,4.8,5.3),(1,21,5.6,6),(9,16,5.6,5.4),(17,11,4,4),(25,6,3.4,3.5),(31,1,3,2.9),(33,-2,2,2)]
            self.tube([(at(x,0,z),w,h) for x,z,w,h in crest],[wine]*6+[mix(wine,ink,k/5) for k in range(5)],20)
        for sign in [-1,1]:
            def side(x,y,z):return at(x,y*sign,z)
            if s==2:
                for z in (7,-5):
                    self.tube([(side(7,11,z),5,5),(side(0,16,z),4,4),(side(-9,21,z+3),.1,.1)],stone)
            blink=1-.91*window(self.idle,.49,.53,.54,.59)
            self.oval(side(10,width*.945,5),3.35,1.6,2.84*blink,claw)
            self.oval(side(10.4,width*1.036,5.05),2.19,1.42,1.91*blink,eye,True)
            self.oval(side(11.1,width*1.15,5.74),.56,.39,.51*blink,cream)
            self.oval(side(length-8,width*.735,2.2),1.85,.72,1.04,ink)
            self.tube([(side(x,y*width,z),.39,.45) for x,y,z in
                       [(10,.91,-4),(17,.81,-5),(24,.74,-5.6),(length-4,.67,-5.8),(length-.9,.43,-5.7)]],ink,8)
            self.tube([(side(x,y*width,z),1.7,1.4) for x,y,z in [(3,.84,7),(8,.96,9),(13,.9,8),(17,.78,6)]],scale(self.col,.72),10)

    def armour(self,rows):
        # Curved transverse ranks of scutes. Lateral spikes sweep backwards.
        for j in range(2,len(rows)-1):
            p,w,h=rows[j]
            for t in (0,.5):
                q,w1,h1=rows[j+1]
                c=p.lerp(q,t);u=(w+w1)*.5 if t else w;v=(h+h1)*.5 if t else h
                k=clamp(u/32)
                for i in range(-3,4):
                    a=i*.46
                    base=c+vec(0,sin(a)*u,cos(a)*v)*.94
                    delta=vec(-1.1,1.3*sin(a),cos(a))
                    d=(6+4*k+11*(abs(i)==3))*k*(1+.18*sin(j*2.4+3*t))
                    r=3.3+4.5*k
                    col=mix(stone,(.125,.136,.054),.35+.23*cos(i*14+j*31+t))
                    self.oval(base,r,r*.88,r*.73,col,n=8)
                    self.tube([(base,r*.87,r*.8),(base+delta*d*.38,r*.56,r*.55),
                               (base+delta*d,.22,.25)],[col,scale(stone,1.26),(.52,.435,.305)],8)
        p=rows[0][0]
        for i in [-1,1]:self.oval(p+vec(-5+4*i,6*i,1+3*i),14,10,10,stone)

    def legs(self):
        s=self.s
        for side in [-1,1]:
            for front in (False, True):
                if front and s==1:
                    shoulder=vec(50,side*15+2*self.sway,88+self.lift)
                    elbow=shoulder+vec(-8+side*5+3*side*sin(self.pace),side*4,-23)
                    wrist=elbow+vec(20,side,-13-5*side)
                    self.tube([(shoulder+vec(z=9),4,5),(shoulder,8,10),(elbow,6,6),
                               (wrist,3.4,4),(wrist+vec(x=1,z=-5),3,3)],ochre)
                    for j in [-1,0,1]:
                        self.tube([(wrist+vec(0,j*1.4,-3),1.8,1.9),(wrist+vec(0,j*2,-10),1.55,1.8),
                                   (wrist+vec(-2,j*2,-13+abs(j)),.5,.7)],[ochre,ochre,claw],8)
                    continue
                x,z,girth,spread={
                    1:(0,94,1,16),2:((73,52,.83,29) if front else (-5,55,.91,28)),
                    3:((86,95,1.24,29) if front else (-3,112,1.38,30)),
                    4:((66,74,.85,17) if front else (0,88,1.03,17))}[s]
                offset=(.06 if side==-1 else .56)
                if front:offset=(offset+.59)%1
                phase=(self.t+offset)%1
                # Root translates at constant speed. Subtract that exact distance
                # in stance, then ease the foot forward over its swing interval.
                stance=.68
                swing=clamp((phase-stance)/(1-stance)) if self.walk else 0
                shift=self.stride*(stance/2-phase+smooth(swing))
                raise_by=10.7*sin(pi*swing)**2
                toe=vec(x+shift+(6 if front else 0)+(0 if self.walk else side*(14 if front else -14)),
                        side*spread,4.6*girth+raise_by)
                self.contacts.append([round(toe.x,3),round(-toe.y*.1564-raise_by,3),swing==0])
                top=vec(x+(-2 if front else 0),side*spread*.78+self.sway*2,z+self.lift)
                ankle=toe+vec((-2 if front else -8) if s in (1,4) else -2,
                              0,(17 if front else 24) if s in (1,4) else 9)
                mid=top.lerp(ankle,.52)
                # Front elbows fold caudally. Hind knees track forwards.
                bend={1:19,2:7,3:6,4:16}[s]*(.68 if front else 1)
                mid+=vec((-1 if front else 1)*(bend+.4*raise_by),side*3,0)
                r=girth
                upper=1 if front else 1.26
                stock=1.43 if s in (2,3) else 1
                limb=[(top+vec(z=16*r),4,6),(top+vec(z=7*r),9*upper,13*upper),
                      (top,12*upper,16*upper),(top.lerp(mid,.48),11*upper,15*upper),
                      (mid,8*stock,9*stock),(mid.lerp(ankle,.3),8.6*stock,10*stock),
                      (mid.lerp(ankle,.76),5.4*stock,6.5*stock),(ankle,5.25*stock,6*stock),
                      (ankle.lerp(toe,.56),4*stock,4.6*stock),(toe,7*stock,6*stock),
                      (toe+vec(4*r,0,-r),6*stock,3.4)]
                self.tube([(p,w*r,h*r) for p,w,h in limb],
                          [scale(self.col,.94-.36*(j/10)**2) for j in range(11)],20)
                for j in (-1,0,1):
                    end=(15-abs(j)*4 if s in (1,4) else 10-abs(j))*r
                    pad=(3.74 if s==3 else 3.1)*r*stock
                    self.tube([(toe+vec(-3*r,j*pad,0),pad,pad),
                               (toe+vec(5*r,j*pad*1.4,-r),pad*1.18,3.8*r),
                               (toe+vec(end,j*pad*1.94,-2*r),pad*.86,2.85*r),
                               (toe+vec(end+3*r,j*pad*2,-3*r),pad*.22,.63*r)],
                              [self.col,scale(self.col,.66),claw,ink],10)
                if front and s==4:
                    self.tube([(toe+vec(1,side*3,5),2.9,3),(toe+vec(3,side*6,8),2,2),
                               (toe+vec(6,side*9,14),.22,.22)],[sand,claw,ink],10)

def skin(gloss,s):
    mat=bpy.data.materials.new('Eye' if gloss else 'Scaled hide')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.15 if gloss else .66
    attr=nodes.new('ShaderNodeAttribute');attr.attribute_name='pigment'
    if gloss:
        link(attr.outputs['Color'],bs.inputs['Base Color'])
        return mat
    rest=nodes.new('ShaderNodeAttribute');rest.attribute_name='rest'
    source=attr.outputs['Color']
    for freq,amount in [(.144,.34 if s in (1,2) else .21),(.77,.65 if s in (1,2) else .35)]:
        noise=nodes.new('ShaderNodeTexNoise')
        link(rest.outputs['Vector'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=freq
        noise.inputs['Detail'].default_value=3.2
        ramp=nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.37
        ramp.color_ramp.elements[0].color=(.075,.05,.035,1)
        ramp.color_ramp.elements[1].position=.57
        link(noise.outputs['Fac'],ramp.inputs[0])
        blend=nodes.new('ShaderNodeMixRGB');blend.blend_type='MULTIPLY'
        blend.inputs[0].default_value=amount
        link(source,blend.inputs[1]);link(ramp.outputs[0],blend.inputs[2])
        source=blend.outputs[0]
    link(source,bs.inputs['Base Color'])
    cells=nodes.new('ShaderNodeTexVoronoi');cells.feature='DISTANCE_TO_EDGE'
    cells.inputs['Scale'].default_value=.79
    link(rest.outputs['Vector'],cells.inputs['Vector'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.54;bump.inputs['Distance'].default_value=.68
    link(cells.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
    return mat

def render(s,full):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    def obj(name,data):
        o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);return o
    w,h,ax,ay,count,stride=SPECS[s]
    work=ROOT/'.work/m5'/NAMES[s]
    work.mkdir(parents=True,exist_ok=True)
    cam=obj('Far shore',bpy.data.cameras.new('Telephoto'))
    cam.data.type='ORTHO';cam.data.ortho_scale=w
    cam.location=(w/2-ax,-540,(ay-h/2)/cos(radians(9))+540*tan(radians(9)))
    cam.rotation_euler=(radians(81),0,0);cam.data.clip_end=1200
    sc.camera=cam
    for name,energy,angle,col,d in [('Late morning',8.35,.14,(1,.89,.68),(.9,-.67,-1.06)),
                                    ('Grass bounce',.32,1.4,(1,.86,.46),(-.4,1,.48))]:
        sun=obj(name,bpy.data.lights.new(name,'SUN'))
        sun.data.energy=energy;sun.data.angle=angle;sun.data.color=col
        sun.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
    sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.84,.83,.94,1);bg.inputs[1].default_value=.46
    sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.max_bounces=2
    sc.cycles.use_denoising=False;sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=w*2;sc.render.resolution_y=h*2;sc.render.resolution_percentage=100
    sc.render.fps=15;sc.frame_start=0;sc.frame_end=IDLE+count-1
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.use_persistent_data=True
    bpy.context.view_layer.update()
    frames=list(range(IDLE+count)) if full else [0,IDLE+count//2,IDLE+count*3//4]
    samples=[]
    for f in frames:
        a=Animal(s,f)
        if f==0:
            mesh=bpy.data.meshes.new(NAMES[s])
            mesh.from_pydata(a.points,[],a.faces);mesh.update()
            model=obj(NAMES[s],mesh)
            mesh.materials.append(skin(False,s));mesh.materials.append(skin(True,s))
            for face,idx in zip(mesh.polygons,a.indices):
                face.use_smooth=True;face.material_index=idx
            col=mesh.color_attributes.new(name='pigment',type='FLOAT_COLOR',domain='POINT')
            for c,v in zip(col.data,a.pigment):c.color=v
            rest=mesh.attributes.new('rest','FLOAT_VECTOR','POINT')
            for c,v in zip(rest.data,a.points):c.vector=v
            mod=model.modifiers.new('Surface','SUBSURF');mod.render_levels=1;mod.levels=1
            model.shape_key_add(name='Rest')
            keys=mesh.shape_keys;keys.use_relative=False
        else:
            key=model.shape_key_add(name=f'Pose {f:03d}',from_mix=False)
            assert len(key.data)==len(a.points)
            for c,v in zip(key.data,a.points):c.co=v
        uv=world_to_camera_view(sc,cam,a.muzzle)
        samples.append(dict(feet=a.contacts,mouth=[round(uv.x*w-ax,2),round((1-uv.y)*h-ay,2)]))
        if not full:print(NAMES[s],f,samples[-1])
    if full:
        for i in [0,len(frames)-1]:
            keys.eval_time=10*i;keys.keyframe_insert(data_path='eval_time',frame=i)
        for curve in keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for k in curve.keyframe_points:k.interpolation='LINEAR'
        sc.timeline_markers.new('Idle',frame=0)
        sc.timeline_markers.new(['','Walk','Crop','Browse','Walk'][s],frame=IDLE)
        sc.frame_set(0);sc.render.filepath='//../../.work/m5/'+NAMES[s]+'/'
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'art/animals'/(NAMES[s]+'.blend')),compress=True)
        (work/'poses.json').write_text(json.dumps(dict(anchor=[ax,ay],stride=stride,idle=IDLE,samples=samples)))
    for i,f in enumerate(frames):
        sc.frame_set(f)
        if not full:keys.eval_time=i*10
        sc.render.filepath=str(work/f'{f:03d}.png')
        bpy.ops.render.render(write_still=True)

args=sys.argv[sys.argv.index('--')+1:]
for species in range(1,5):
    if str(species) in args or 'all' in args:
        render(species,'all' in args or 'bake' in args)

