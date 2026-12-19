"""Shared Blender export for the 8A profile and motion studies."""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
from herd import ROOT, SPECS, NAMES, IDLE

def build(scene,full,animal,species,work,new):
    w,h,ax,ay,count,stride=SPECS[species]
    name=NAMES[species]

    obj = scene.objects[name]
    base = obj.data
    mesh = bpy.data.meshes.new(name.capitalize()+' • 8A')
    poses=[]
    obj.data=mesh
    for f in range(count+IDLE if full else 1):
        a=animal(species,f)
        if f==0:
            mesh.from_pydata(a.points,[],a.faces)
            mesh.update()
            for mat in base.materials:mesh.materials.append(mat)
            for face,index in zip(mesh.polygons,a.indices):
                face.use_smooth=True
                face.material_index=index
            if hasattr(a,'finish_materials'):
                a.finish_materials(mesh)
            pigment=mesh.color_attributes.new(name='pigment',type='FLOAT_COLOR',domain='POINT')
            for c,rgb in zip(pigment.data,a.pigment):c.color=rgb
            rest=mesh.attributes.new('rest','FLOAT_VECTOR','POINT')
            for c,p in zip(rest.data,a.points):c.vector=p
            obj.shape_key_add(name='Rest')
            keys=mesh.shape_keys
            keys.use_relative=False
        else:
            key=obj.shape_key_add(name=f'Pose {f:03d}',from_mix=False)
            assert len(a.points)==len(key.data)
            for v,p in zip(key.data,a.points):v.co=p
        uv=world_to_camera_view(scene,scene.camera,a.muzzle)
        poses.append(dict(feet=a.contacts,mouth=[round(uv.x*w-ax,2),round((1-uv.y)*h-ay,2)]))
    if full:
        for f in (0,IDLE+count-1):
            keys.eval_time=10*f
            keys.keyframe_insert(data_path='eval_time',frame=f)
        for curve in keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for k in curve.keyframe_points:k.interpolation='LINEAR'
        scene.frame_set(0)
        scene.render.filepath='//../../.work/'+work.name+'/poses/'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(new),compress=True)
        (work/'poses.json').write_text(json.dumps(dict(anchor=[ax,ay],stride=stride,idle=IDLE,samples=poses)))

def render(scene,path):
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

def portrait(scene,path,quality,framing):
    camera=scene.camera
    location=camera.location.copy()
    lens=camera.data.ortho_scale
    render_settings=scene.render
    saved=(render_settings.resolution_x,render_settings.resolution_y,scene.cycles.samples)
    x,dz,span=framing
    camera.location.x=x
    camera.location.z+=dz
    camera.data.ortho_scale=span
    render_settings.resolution_x=1056 if quality else 616
    render_settings.resolution_y=792 if quality else 462
    scene.cycles.samples=48 if quality else 8
    render(scene,path)
    camera.location=location
    camera.data.ortho_scale=lens
    render_settings.resolution_x,render_settings.resolution_y,scene.cycles.samples=saved
    bpy.context.view_layer.update()

def export(animal,species,folder,framing):
    mode=sys.argv[sys.argv.index('--')+1]
    assert mode in ('study','bake')
    full=mode=='bake'
    name=NAMES[species]
    work=ROOT/'.work'/folder
    work.mkdir(parents=True,exist_ok=True)
    old=ROOT/'art/animals'/(name+'.blend')
    new=old.with_name(name+'-8a.blend')
    bpy.ops.wm.open_mainfile(filepath=str(old))
    scene=bpy.context.scene
    scene.frame_set(0)
    if full:portrait(scene,work/'original.png',True,framing)
    build(scene,full,animal,species,work,new)
    portrait(scene,work/('revised.png' if full else 'draft.png'),full,framing)
    if full:
        (work/'poses').mkdir(exist_ok=True)
        for f in range(IDLE+SPECS[species][4]):
            scene.frame_set(f)
            render(scene,work/'poses'/f'{f:03d}.png')
