"""Cheap diagnostic views of each real small foot and both root regions.

Default Workbench is source inspection, not independent acceptance. --moth-diagnostic-cpu
switches to the same neutral material override for parent evidence collection.
"""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector

Q=Path(__file__).resolve().parent
s=bpy.context.scene;s.frame_set(222);bpy.context.view_layer.update()
moth=bpy.data.objects['Atlas silkmoth']
def descendants(o):return {o}|{a for c in o.children for a in descendants(c)}
family=descendants(moth)
def look(o,p):o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler()
for o in s.objects:
    if o.type not in {'LIGHT','CAMERA','EMPTY'}:o.hide_render=o not in family
s.render.engine='CYCLES' if '--moth-diagnostic-cpu' in sys.argv else 'BLENDER_WORKBENCH'
s.cycles.device='CPU';s.cycles.samples=6;s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=1000;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
clay=bpy.data.materials.new('R6 neutral macro clay');clay.use_nodes=True
clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.4,.4,.4,1)
clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7
s.view_layers[0].material_override=clay
sh=s.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.57,.57,.57)
sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD'
s.world.color=(.10,.10,.10)
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='R6 macro diagnostic';cam.data.type='ORTHO';s.camera=cam
views=[]
for side in [-1,1]:
    for k in range(3):
        foot=bpy.data.objects['Planted tarsus '+str((side,k))]
        points=[foot.matrix_world@v.co for v in foot.data.vertices]
        target=sum(points,Vector())/len(points)
        cam.location=target+(moth.matrix_world.to_3x3()@Vector((side*.16,-.18,.14)))
        look(cam,target);cam.data.ortho_scale=.145
        name=f'foot-{side}-{k}'
        s.render.filepath=str(Q/(('clay-macro-' if '--moth-diagnostic-cpu' in sys.argv else 'macro-')+name+'.png'));bpy.ops.render.render(write_still=True);views.append(name)
for name,pos,target,scale in [('thorax-dorsal',(.60,.75,1.4),(0,.03,.24),.72),('face',(.37,-.85,.55),(0,-.29,.25),.47),('root-left',(-.50,-.60,.75),(-.15,-.04,.26),.55),('root-right',(.50,-.60,.75),(.15,-.04,.26),.55)]:
    cam.location=moth.matrix_world@Vector(pos);look(cam,moth.matrix_world@Vector(target));cam.data.ortho_scale=scale
    s.render.filepath=str(Q/(('clay-macro-' if '--moth-diagnostic-cpu' in sys.argv else 'macro-')+name+'.png'));bpy.ops.render.render(write_still=True);views.append(name)
(Q/'macro-view-receipt.json').write_text(json.dumps({'views':views,'engine':s.render.engine,'scope':'Small native form locating views. Workbench previews do not approve art.'},indent=2))
