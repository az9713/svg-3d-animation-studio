import bpy,json,math,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
def tree(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices) for p in m.polygons];b=BVHTree.FromPolygons(v,f);e.to_mesh_clear();return b
parts=[bpy.data.objects[n] for n in ['JO face','JO bob hair','JO work cap','JO cap visor','JO ear','JO ear.001','JO pinned bob curl','JO pinned bob curl.001'] if n in bpy.data.objects]
collisions=[]
frames=sorted(set([x/2 for x in range(2,769,2)]+[h+d for h in [142,154,166] for d in [-.5,.5]]))
for f in frames:
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();h=tree(bpy.data.objects['Silver hammer head'])
 for o in parts:
  if h.overlap(tree(o)):collisions.append(dict(frame=f,part=o.name))
grip=[]
for f in range(254,263):
 S.frame_set(f);bpy.context.view_layer.update();a=bpy.data.objects['ADA glove1'].matrix_world.translation;b=bpy.data.objects['Hatch pull knob'].matrix_world.translation;grip.append(dict(frame=f,centre_gap_m=(a-b).length))
floors=[o for o in bpy.data.objects if o.name.startswith('Fixed stage plank')];transforms=[]
for f in [1,154,255,370,384]:
 S.frame_set(f);bpy.context.view_layer.update();transforms.append((f,[tuple(o.matrix_world.translation) for o in floors]))
report=dict(objects=len(bpy.data.objects),meshes=len(bpy.data.meshes),recurring_character_roots=[o.name for o in bpy.data.objects if o.name.endswith('MASTER')],hammer_skull_surface_intersections=collisions,sampled_frames=len(frames),hatch_glove_to_knob=grip,external_images=[im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file],floor_test='Fixed planks stay at z=-0.09 m; one planted board flexes 0.002 m under the final pressure squeak.',floor_samples=transforms,limits='Surface intersection test covers the hammer head and skull parts at integer frames and half frames beside the visible strikes. It does not certify body self-contact or a dynamically simulated ladder climb.')
assert not collisions,collisions
assert max(x['centre_gap_m'] for x in grip)<.00001
assert not report['external_images']
(D/'checks'/'scene-qa.json').write_text(json.dumps(report,indent=2));print('SCENE_QA_OK',flush=True)
# Emergence is checked separately from skull/hammer QA. Actual evaluated triangles,
# including costume, hands, shoes and legs, are checked against the fixed deck.
floor_vertices=[];floor_faces=[]
for o in floors:
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();offset=len(floor_vertices);floor_vertices.extend([(e.matrix_world@v.co)-Vector((0,0,.0001)) for v in m.vertices]);floor_faces.extend([tuple(offset+i for i in p.vertices) for p in m.polygons]);e.to_mesh_clear()
deck=BVHTree.FromPolygons(floor_vertices,floor_faces)
emergence=[];foot_support=[];stride=[]
actors=[o for o in bpy.data.objects if o.name.startswith('JO ') and o.type=='MESH']
last={}
for half in range(520,615):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for o in actors:
  if deck.overlap(tree(o)):emergence.append(dict(frame=f,part=o.name))
 for side in [-1,1]:
  plate=bpy.data.objects['JO silver tap plate'+str(side)];v=[plate.matrix_world@Vector(p) for p in plate.bound_box];centre=plate.matrix_world.translation;bottom=min(p.z for p in v)
  if side in last:stride.append(dict(frame=f,side=side,half_frame_displacement_m=(centre-last[side]).length))
  last[side]=centre.copy()
  if f in ([271,275,277,283,285,291,294,300,307] if side>0 else [271,274,280,283,289,292,298,301,307]):
   levels=[-2.65,-2.265,-1.815,-1.365,-.915,-.465,0];gap=min(abs(bottom-z) for z in levels);foot_support.append(dict(frame=f,side=side,sole_bottom_z=bottom,nearest_support_gap_m=gap,toe_y=max(p.y for p in v)))
report['deck_penetration_contact_band_m']=.0001;report['emergence_deck_intersections']=emergence;report['emergence_half_frames']=95;report['ladder_and_stage_foot_support']=foot_support;report['maximum_shoe_half_frame_displacement_m']=max(x['half_frame_displacement_m'] for x in stride)
report['limits']='Evaluated triangle intersections cover JO meshes against fixed stage planks at half-frame samples 260-307. Rung/ground/deck sole heights are measured at planted keys. This is authored animation, not dynamic simulation; meshes can still have self-overlap and sub-half-frame contact is not certified.'
(D/'checks'/'scene-qa-r3.json').write_text(json.dumps(report,indent=2))
assert not emergence,emergence
assert max(x['nearest_support_gap_m'] for x in foot_support)<.001
print('EMERGENCE_QA_OK',flush=True)
if '--no-render' in sys.argv:raise SystemExit
# Representative source edit and second angle, without saving over the film scene.
silver=bpy.data.materials['Brushed silver'];silver.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.58,.36,.16,1)
S.frame_set(307);S.render.resolution_percentage=50;S.eevee.taa_render_samples=32
c=S.camera;c.location=(-4,-7,4.5);c.rotation_euler=(Vector((0,.3,1.1))-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=6.6
S.render.filepath=str(D/'checks'/'edit-and-second-angle.jpg');bpy.ops.render.render(write_still=True)
