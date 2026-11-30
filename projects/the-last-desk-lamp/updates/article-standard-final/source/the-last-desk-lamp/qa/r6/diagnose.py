import bpy,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[2];O=D/'qa'/'r6';sc=bpy.context.scene
book=bpy.data.objects['Open field guide'];moth=bpy.data.objects['Atlas silkmoth'];story=sc.camera
def descendants(o):
    return {o}|{c for ch in o.children for c in descendants(ch)}
family=descendants(moth)
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def mesh_vertices(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();mat=book.matrix_world.inverted()@ev.matrix_world
    vs=[mat@v.co for v in mesh.vertices];ev.to_mesh_clear();return vs
# Actual rendered diagnostic clay, with the physical leaf retained beneath the feet.
sc.camera.data.dof.use_dof=False;sc.render.engine='CYCLES' if '--moth-diagnostic-cpu' in sys.argv else 'BLENDER_WORKBENCH';sc.cycles.device='CPU';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1100;sc.render.resolution_y=800;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
clay=bpy.data.materials.new('R6 neutral diagnostic clay');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.40,.40,.40,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.70;sc.view_layers[0].material_override=clay
sh=sc.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.57,.57,.57);sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.1;sh.show_specular_highlight=True;sh.background_type='WORLD';sc.world.color=(.12,.12,.12)
keep=family|{o for o in descendants(book) if o.name.startswith(('Top printed leaf','Leather binding','Gilt paper block','Bound spine'))}
for o in sc.objects:
    if o.type not in {'LIGHT','CAMERA','EMPTY'}:o.hide_render=o not in keep
bpy.ops.object.camera_add();camera=bpy.context.object;camera.name='R6 diagnostic clay camera';camera.data.type='ORTHO';sc.camera=camera
for name,pos,target,scale in [('root',(1.35,-1.3,.90),(0,-.09,.21),1.27),('front',(0,-2.45,1.3),(0,.01,.17),2.7),('oblique',(2,-2.0,1.55),(0,0,.18),2.55),('six-foot-low',(0,-2.30,.40),(0,-.02,.105),2.35),('rear',(0,2.4,.85),(0,.08,.20),2.7),('underside',(1.0,-1,-1.3),(0,0,.17),2.5)]:
    sc.frame_set(222);bpy.context.view_layer.update();
    for o in keep-family:o.hide_render=(name=='underside')
    camera.location=moth.matrix_world@Vector(pos);look(camera,moth.matrix_world@Vector(target));camera.data.ortho_scale=scale
    if name=='underside':
        data=bpy.data.lights.new('Neutral underside diagnostic fill','AREA');data.energy=42;data.shape='DISK';data.size=1.6
        fill=bpy.data.objects.new(data.name,data);sc.collection.objects.link(fill);fill.location=moth.matrix_world@Vector((.6,-1.0,-1.2));look(fill,moth.matrix_world@Vector((0,0,.15)))
    sc.render.filepath=str(O/(('clay-' if '--moth-diagnostic-cpu' in sys.argv else 'preview-')+name+'.png'));bpy.ops.render.render(write_still=True)
    if name=='underside':bpy.data.objects.remove(fill,do_unlink=True)


# Actual original story-camera source renders; native file stays unchanged.
sc.view_layers[0].material_override=None
for obj in sc.objects:obj.hide_render=False
camera.hide_render=True;sc.camera=story;story.data.dof.use_dof=True
sc.render.resolution_x=1280;sc.render.resolution_y=720
for f in ([1,55,100,130,141,164,188,201,222,288] if '--moth-diagnostic-cpu' in sys.argv else []):
    sc.frame_set(f);sc.render.filepath=str(O/('textured-%03d.png'%f));bpy.ops.render.render(write_still=True)

(O/('diagnostic-receipt.json' if '--moth-diagnostic-cpu' in sys.argv else 'preview-receipt.json')).write_text(json.dumps({'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'clay':'Cycles CPU6 neutral material override' if '--moth-diagnostic-cpu' in sys.argv else 'Workbench source diagnostic only, not acceptance','story':'Cycles CPU6 original camera/materials/lights' if '--moth-diagnostic-cpu' in sys.argv else 'PENDING: no story render executed by Workbench source inspection','threads':2,'frames':[1,55,100,130,141,164,188,201,222,288] if '--moth-diagnostic-cpu' in sys.argv else [],'native_unmodified':True},indent=2))
