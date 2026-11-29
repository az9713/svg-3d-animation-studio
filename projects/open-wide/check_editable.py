"""Reopen the saved scene and verify projected rig contacts and a reversible edit."""
from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from motion import pose,rot,add
s=bpy.data.scenes['Open Wide • editable manuscript stage'];bpy.context.window.scene=s
err=[]
for frame in [139,181,204,212,215,220,248]:
 s.frame_set(frame);bpy.context.view_layer.update()
 expected=pose(frame)
 for name in ['knight.hand.far','knight.hand.near','knight.boot.near','lance']:
  actual=bpy.data.objects[name].matrix_world.translation
  err.append(math.hypot(actual.x-expected[name][0],actual.y+expected[name][1]))
assert max(err)<.001
visible={}
for frame,part in [(24,'sword'),(278,'smoke')]:
 s.frame_set(frame);bpy.context.view_layer.update()
 control=bpy.data.objects[part]
 corners=[o.matrix_world@Vector(c) for o in control.children for c in o.bound_box]
 box=[min(v.x for v in corners),min(-v.y for v in corners),max(v.x for v in corners),max(-v.y for v in corners)]
 assert 78<box[0]<box[2]<1202 and 126<box[1]<box[3]<596,(part,box)
 visible[part]=dict(frame=frame,projected_bounds=box)
s.frame_set(181);bpy.context.view_layer.update()
obj=bpy.data.objects['lance'];old=obj.location.copy();obj.location.x+=12
bpy.context.view_layer.update();assert abs(obj.location.x-old.x-12)<.001
mat=bpy.data.materials['Pigment #bc302e'];previous=mat.diffuse_color[:];mat.diffuse_color=(.04,.5,.5,1)
s.render.resolution_percentage=50;s.render.filepath=str(D/'qa/representative-edit.png');bpy.ops.render.render(write_still=True)
obj.location=old;mat.diffuse_color=previous;s.render.resolution_percentage=100
report=dict(reopened_actual_blend=True,projected_keyed_control_max_error_px=max(err),frames_checked=[139,181,204,212,215,220,248],sword_and_smoke_visibility=visible,representative_edit='Moved the lance rig 12px and recolored its dedicated shaft pigment; rendered qa/representative-edit.png; restored values, did not save the diagnostic edit.',rig_groups=sum(o.type=='EMPTY' for o in bpy.data.objects),packed_sounds=[x.name for x in bpy.data.sounds if x.packed_file],packed_fonts=[x.name for x in bpy.data.fonts if x.packed_file],geometry='Editable filled SVG meshes and ink curves, with original SVG path strings stored on objects. Orthographic layered illustration, intentionally not a volumetric character sculpture.')
assert report['packed_sounds'];assert report['packed_fonts']
(D/'qa/editability.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
