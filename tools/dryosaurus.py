"""Run inside Blender. Anatomical section lofts and pose controls for cast 06.
One Blender unit projects to one HD pixel. +X is forward, +Y faces camera.
"""
import bpy, sys
from pathlib import Path
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

ROOT=Path(__file__).resolve().parents[1]
work=ROOT/'.work/frames'
work.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def ramp(f,a,b):
    t=min(1,max(0,(f-a)/(b-a)))
    return t*t*(3-2*t)
def pulse(f,a,b,c,d): return ramp(f,a,b)-ramp(f,c,d)
def unit(theta):return V((cos(theta),0,sin(theta)))
def yz(y,z):return V((0,y,z))
def lerp(a,b,k):return a+(b-a)*k
def tint(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(a,b))
olive=(.325,.346,.088)
bone=(.79,.625,.362)
umber=(.083,.055,.023)
black=(.009,.005,.004)
horn=(.098,.073,.036)
def pose(f):
    pts=[]; faces=[]; colours=[]; materials=[]
    def tube(rows,colour=olive,counter=0,n=16,mat=0):
        # Each station carries the centre, lateral width and sagittal depth.
        first=len(pts)
        for k,(p,w,h) in enumerate(rows):
            v=(rows[min(k+1,len(rows)-1)][0]-rows[max(0,k-1)][0]).normalized()
            up=v.cross(V((0,1,0))).normalized()
            side=up.cross(v)
            for i in range(n):
                a=i*2*pi/n
                point=p+side*(cos(a)*w)+up*(sin(a)*h)
                pts.append(point)
                paint=colour[k] if type(colour)==list else colour
                if counter:
                    paint=tint(paint,bone,counter*ramp(-sin(a),.25,.82))
                    paint=tint(paint,(.082,.10,.038),.74*ramp(sin(a),.45,1))
                colours.append((*paint,1))
                if k:
                    j=first+k*n+i; l=first+k*n+(i+1)%n
                    faces.append((j-n,l-n,l,j));materials.append(mat)
        end=len(pts)
        faces.extend([tuple(reversed(range(first,first+n))),tuple(range(end-n,end))])
        materials.extend([mat,mat])
    def oval(c,u,w,h,col,mat=0):
        tube([(c+V((u*cos(i*pi/8),0,0)),w*sin(i*pi/8),h*sin(i*pi/8)) for i in range(8,-1,-1)],col,0,12,mat)
    # The extra four seconds form a separate cyclic breathing and glance track.
    idle=f>=120
    breath=sin(4*pi*f/120)
    glance=pulse(f,127,142,151,176)
    if idle:f=0
    lean=pulse(f,8,49,77,106)
    drop=pulse(f,14,50,75,103)
    bow=pulse(f,16,51,74,101)
    sip=pulse(f,51,56,68,74)
    gulp=pulse(f,92,99,101,114)
    shift=pulse(f,1,14,20,39)
    hip=V((-2.6*shift+2.8*lean,-1.0*shift,51-8.3*lean-.9*shift+.34*breath*(1-lean)))
    angle=radians(3-36*lean+1.3*breath*(1-lean)+3*gulp)
    fw=unit(angle);up=unit(angle+pi/2)
    def spine(x,h):return hip+x*fw+h*up
    # Long counterbalance. Pelvis leads, the distal tail follows with delay.
    lag=pulse(f,14,58,84,118)
    rows=[]
    for x,z,w,h in [(-96,-7,.12,.15),(-88,-6,.86,.94),(-73,-5,1.5,1.7),(-55,-3,2.4,2.75),(-42,0,3.35,3.9),(-31,1,4.85,5.4),(-21,1,6.8,7.5),(-14,1,8.6,10.1)]:
        k=-x/96
        rows.append((hip+V((x,6*sin(k*3.8+breath*.36)*k,z+lean*(11-7*k)+lag*11*k+breath*k*2.2-6*sin(k*pi)+3*sin(k*pi*2))),w,h))
    for x,z,w,h in [(-7,1,10,12.6),(0,1,11.8,14.5),(8,0,11.9,14.1),(16,-1.6,10.8,13.1+.35*breath),(22,-1.3,8.9,10.7),(27,0,6.35,7.7)]:
        rows.append((spine(x,z),w,h))
    base=spine(27,0)
    breath*=1-bow
    neck1=radians(20+4*glance-78*drop+5*gulp+breath*2)
    neck2=radians(48-117*bow+10*gulp+2*breath)
    neck3=radians(23-85*bow+7*gulp-1.5*breath)
    p=base
    for k,(a,d,w,h) in enumerate([(neck1,6,5.5,6.6),(neck1,6,4.8,5.9),(neck2,6,4.2,5.1),(neck2,5,3.85,4.7),(neck3,5,3.65,4.32),(neck3,4,3.6,4.3)]):
        p=p+unit(a)*(d-.53*bow)+yz(bow*2.46+glance*.91,0)
        rows.append((p,w,h+1.4*pulse(f,94+k,98+k,100+k,105+k)))
    tube(rows,olive,.99,28)
    # Skull, distinct mandible, beak, eyelids and nares turn together.
    nod=radians(-6-46*bow+14*gulp+2*breath*(1-bow)+8*glance-1.2*sip)
    def head(x,y,z):return p+x*unit(nod)+yz(y,0)+z*unit(nod+pi/2)
    skull=[(-4,0,2.5,3),(-2,.65,4.7,5.5),(2,1.15,5.7,6.6),(6,1.22,5.6,6.38),(10,.42,4.97,5.5),(13,.05,4.2,4.1),(16,-.6,3.5,3.35),(18,-1.15,3.15,2.73),(19,-1.8,1.65,1.75),(19.25,-2,.15,.2)]
    tube([(head(x,0,z),w,h) for x,z,w,h in skull],[olive]*6+[tint(olive,horn,.47),horn,horn,horn],.68,24)
    jaw=.24+.34*sip*(1+sin(f*.7))
    tube([(head(x,0,z-jaw*x/16),w,h) for x,z,w,h in [(1,-2.3,2,.8),(5,-3.7,4.4,1.8),(10,-4,4.15,1.55),(15,-3.72,3.2,1.2),(18,-3.55,1.4,.45)]],[bone,bone,bone,horn,horn])
    blink=pulse(f,9,10,10,12)+pulse(f,80,81,81,83)
    for sign in [-1,1]:
        def side(x,y,z):return head(x,y*sign,z)
        oval(side(4.9,5.05,2.6),2.38,.84,1.88,umber)
        oval(side(4.98,5.53,2.58),1.7,.66,1.46*(1-.91*blink),black,1)
        oval(side(15.7,3.32,.24),.94,.31,.57,umber)
        tube([(side(x,y,z),.19,.19) for x,y,z in [(8,4.3,-2.86),(12,4.06,-3.11),(16,3,-3.14),(18,2,-3.28)]],black,0,8)
        # Pectoral girdle, folded elbows, wrists, individual fingers.
        shoulder=spine(22,-2)+yz(8*sign,0)
        elbow=shoulder+V((-3.2+lean*8,2.3*sign,-11.5+sign*1.15+1.4*lean))
        wrist=elbow+V((8.6-lean*2+sign*1.6,sign*.44,-5.8+lean*1.4+sign))
        tube([(shoulder+up*5,1.65,2.5),(shoulder,3,3.8),(lerp(shoulder,elbow,.45),2.8,3.5),(elbow,1.9,2.1),(lerp(elbow,wrist,.28),1.85,2.18),(wrist,1.17,1.45),(wrist+V((1.5,0,-1.7)),1.05,1.1)],olive,.25)
        for j in (-1,0,1):
            tube([(wrist+V((1,j*.66,-1)),.64,.72),(wrist+V((2.8,j,-3.6+abs(j))),.52,.54),(wrist+V((2.1,j*1.3,-5+abs(j))),.09,.09)],[olive,umber,horn],0,8)
        # Fixed metatarsal heads. Solve knee by intersecting femur and
        # tibia arcs in the sagittal plane above each staggered hock.
        toe=V((sign*8,sign*8.1,2.05))
        ankle=toe+V((-5-3*lean,0,15.4-1.27*lean))
        thigh=hip+yz(sign*7.2,1)
        vec=ankle-thigh; D=vec.length
        along=(22**2-23**2+D**2)/(2*D)
        knee=thigh+vec.normalized()*along+V((-vec.z,0,vec.x)).normalized()*sqrt(22**2-along**2)
        knee.y=sign*9.3
        tube([(thigh+yz(0,10),1.7,3.65),(thigh+yz(0,5),5.15,8.45),(thigh,6.25,10.3),(lerp(thigh,knee,.32),6,9.9),(lerp(thigh,knee,.7),5.1,7.15),(knee,3.75,4.1),(lerp(knee,ankle,.13),3.4,3.92),(lerp(knee,ankle,.37),3.55,4.8),(lerp(knee,ankle,.74),2,2.34),(ankle,1.82,2.06),(lerp(ankle,toe,.18),1.56,1.72),(lerp(ankle,toe,.8),1.31,1.48),(toe,2.44,1.86),(toe+V((2,0,-.34)),2.28,1.34)],[olive]*6+[tint(olive,umber,t) for t in [.16,.23,.4,.6,.55,.74,.9,.92]],.05,20)
        for j in [-1,0,1]:
            end=10.8-abs(j)*2.75
            tube([(toe+V((x,y*j,z)),w,h) for x,y,z,w,h in [(0,.88,0,1,1.3),(2,1.46,-.36,1.12,1.47),(end*.61,2.7,-.78,.96,1.09),(end,3.96,-.91,.85,.91),(end+1.34,4.4,-1.4,.12,.15)]],[umber,umber,umber,horn,black],0,10)
    return pts,faces,colours,materials,head(18.45,0,-3.74)

def skin(eye):
    mat=bpy.data.materials.new('Cornea' if eye else 'Stippled hide')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.17 if eye else .61
    attr=nodes.new('ShaderNodeAttribute');attr.attribute_name='pigment'
    if eye:
        link(attr.outputs['Color'],bs.inputs['Base Color'])
        return mat
    coord=nodes.new('ShaderNodeAttribute');coord.attribute_name='rest'
    tex=nodes.new('ShaderNodeTexNoise')
    link(coord.outputs['Vector'],tex.inputs['Vector'])
    tex.inputs['Scale'].default_value=.46
    tex.inputs['Detail'].default_value=3.5
    stipple=nodes.new('ShaderNodeValToRGB')
    stipple.color_ramp.elements[0].position=.34
    stipple.color_ramp.elements[0].color=(.14,.16,.09,1)
    stipple.color_ramp.elements[1].position=.61
    link(tex.outputs['Fac'],stipple.inputs[0])
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value= .62
    link(attr.outputs['Color'],mix.inputs[1]);link(stipple.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    cells=nodes.new('ShaderNodeTexVoronoi');cells.feature='DISTANCE_TO_EDGE'
    cells.inputs['Scale'].default_value=1.61
    link(coord.outputs['Vector'],cells.inputs['Vector'])
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.25
    link(cells.outputs[0],bump.inputs['Height']);link(bump.outputs['Normal'],bs.inputs['Normal'])
    return mat

def obj(name,data):
    o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);return o
cam=obj('Far shore • 9 degrees',bpy.data.cameras.new('Telephoto'))
cam.data.type='ORTHO';cam.data.ortho_scale=200
cam.location=(-10,360,36+360*.1584)
cam.rotation_euler=(radians(81),0,pi);cam.data.clip_end=700
sc.camera=cam
sun=obj('Warm edge',bpy.data.lights.new('Late morning','SUN'))
sun.data.energy=8.35;sun.data.angle=.14;sun.data.color=(1,.89,.68)
sun.rotation_euler=V((-.9,.67,-1.06)).to_track_quat('-Z','Y').to_euler()
sc.world=bpy.data.worlds.new('Sky fill')
sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.84,.83,.94,1)
sky.inputs[1].default_value=.34
bounce=obj('Ground bounce',bpy.data.lights.new('Grass','SUN'))
bounce.data.energy=.27;bounce.data.angle=1.4;bounce.data.color=(1,.86,.46)
bounce.rotation_euler=V((.4,-1,.48)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=2
sc.cycles.use_denoising=False
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x=600;sc.render.resolution_y=360;sc.render.resolution_percentage=100
sc.render.fps=15;sc.frame_start=0;sc.frame_end=179
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.use_persistent_data=True
bpy.context.view_layer.update()
all_frames='--all' in sys.argv
frames=range(180) if all_frames else [0,51,62,99,32]
for f in frames:
    verts,faces,cols,mats,mouth=pose(f)
    if f==0:
        mesh=bpy.data.meshes.new('Dryosaurus • 06')
        mesh.from_pydata(verts,[],faces);mesh.update()
        dino=obj('06 • Dryosaurus',mesh)
        mesh.materials.append(skin(False));mesh.materials.append(skin(True))
        for face,idx in zip(mesh.polygons,mats):
            face.use_smooth=True;face.material_index=idx
        col=mesh.color_attributes.new(name='pigment',type='FLOAT_COLOR',domain='POINT')
        for c,v in zip(col.data,cols):c.color=v
        rest=mesh.attributes.new('rest','FLOAT_VECTOR','POINT')
        for c,v in zip(rest.data,verts):c.vector=v
        mod=dino.modifiers.new('Muscle smoothing','SUBSURF');mod.render_levels=2;mod.levels=1
        dino.shape_key_add(name='Standing')
        keys=dino.data.shape_keys
        keys.use_relative=False
    else:
        key=dino.shape_key_add(name=f'Pose {f:03d}',from_mix=False)
        for a,v in zip(key.data,verts):a.co=v
    uv=world_to_camera_view(sc,cam,mouth)
    print('Muzzle',f,round(uv.x*200,2),round(120-uv.y*120,2))
if all_frames:
    for f in [0,179]:
        keys.eval_time=10*f;keys.keyframe_insert(data_path='eval_time',frame=f)
    for curve in keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in curve.keyframe_points:k.interpolation='LINEAR'
    for i,label in [(0,'Rest'),(10,'Transfer'),(47,'First contact at 1x'),(51,'Sip depth'),(62,'Sip'),(75,'Lift'),(99,'Swallow'),(120,'Watch')]:
        sc.timeline_markers.new(label,frame=i)
    sc.frame_set(0)
    sc.render.filepath='//../.work/frames/'
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'art/dryosaurus.blend'),compress=True)
for i,f in enumerate(frames):
    sc.frame_set(f)
    if not all_frames:keys.eval_time=i*10
    sc.render.filepath=str(work/f'{f:03d}.png')
    bpy.ops.render.render(write_still=True)
