"""Final readable prop placement and uninterrupted grasp through the return to the table."""
import bpy,json,math
import sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;O=bpy.data.objects
sys.path.insert(0,str(D/'scripts'))
from sleeve import add_sleeve
from hand_r4 import key_pose
# Bring the already built first nail patch winding into the same outward-facing
# construction as current build_hand. With SOLIDIFY offset -1 its thickness then
# embeds into the finger instead of growing away from it. Subsequent builds set
# the flag natively and skip this idempotent compatibility correction.
import bmesh
for nail in [o for o in O if o.name.startswith('CHILD ') and 'thin seated nail' in o.name]:
    if not nail.get('r4_nail_outward_winding'):
        bm=bmesh.new();bm.from_mesh(nail.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(nail.data);bm.free();nail['r4_nail_outward_winding']=True
add_sleeve()
def ease(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)));return u*u*(3-2*u)
def graph(f,keys):
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if f<=b:return v+(w-v)*ease(f,a,b)
    return keys[-1][1]
C=Vector((0,0,2.95));normal=Vector((1,0,.12)).normalized() # R4 lateral approach clears rear/lower support pads throughout release
S.timeline_markers.clear()
if not O.get('Felt underside contact pad'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=1.75,depth=.03);pad=bpy.context.object;pad.name='Felt underside contact pad';pad.parent=O['MINIATURE fixed stage'];pad.location=(0,0,.285);pad.data.materials.append(bpy.data.materials['Graphite iron'])
bpy.data.materials['Thick optical glass IOR 1.46'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08
light=O['Narrow glass reflection'].data;light.shape='RECTANGLE';light.size=.25;light.size_y=4
mast=O['Sun support mast'];mast.location=(-.65,-.95,(1.12+3.08)/2);mast.scale.z=1.96/2.16
old=O['Sun hanging arm'];bpy.data.objects.remove(old,do_unlink=True)
a,b=Vector((-.65,-.95,3.08)),Vector((.12,-1.15,3.08));bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.022,depth=(b-a).length);arm=bpy.context.object;arm.name='Sun hanging arm';arm.parent=O['MINIATURE fixed stage'];arm.location=(a+b)/2;arm.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();arm.data.materials.append(bpy.data.materials['Satin brass'])
S.frame_set(1)
head=O['Head look pivot'];eyes=sorted([o for o in O if o.name.startswith('Black pupil')],key=lambda o:o.name)
brows=sorted([o for o in O if o.name.startswith('Expressive white brow') and 'joint' not in o.name],key=lambda o:o.name)
eye_rest={o.name:o.location.copy() for o in eyes}
brow_rest={o.name:o.rotation_euler.copy() for o in brows}
sign=O['dont-placard.svg EDITABLE SVG MASTER'];hips=O['Pelvis pivot'];man=O['WEATHERMAN master root']
from joint_orientation_fix import anatomical_arm
def solve_arm(side,target):
    return anatomical_arm(side,target,f)
reach_errors=[]
for f in range(1,385):
    S.frame_set(f)
    sun=O['SUN pendulum pivot'];sun.location=(graph(f,[(1,.22),(27,.12),(384,.12)]),graph(f,[(1,-1.17),(27,-1.15),(384,-1.15)]),graph(f,[(1,2.80),(27,3.07),(384,3.07)]));sun.keyframe_insert(data_path='location',frame=f)
    if f<=60:
        hang=graph(f,[(1,0),(12,1),(30,1),(50,0),(60,0)])
        shoulder=O['Shoulder -1'];elbow=O['Elbow -1'];shoulder.rotation_euler.x=-2.9*hang;shoulder.rotation_euler.y=-.45*hang;elbow.rotation_euler.x=.20*hang;shoulder.keyframe_insert(data_path='rotation_euler',frame=f);elbow.keyframe_insert(data_path='rotation_euler',frame=f)
    approach=graph(f,[(1,6),(106,6),(130,0),(234,0),(254,6),(258,6),(280,.02),(301,.02),(324,6),(384,6)])
    h=O['CHILD hand contact rig'];h.location=-C+normal*approach;h.keyframe_insert(data_path='location',frame=f)
    key_pose(f)
    umbrella=O['UMBRELLA common hinge'];umbrella.rotation_euler.y=graph(f,[(1,-.15),(50,-.15),(70,1.05),(333,1.05),(361,-.10),(384,-.10)]);umbrella.keyframe_insert(data_path='rotation_euler',frame=f)
    umbrella.location=(.40,-.02,.73);umbrella.keyframe_insert(data_path='location',frame=f)
    # The board is carried flat beside the coat, then raised in front of the chest.
    # It never travels through the floor, and the eyes and mouth remain above its top edge.
    lift=ease(f,267,285)-ease(f,323,340)
    sign.location=(-.29+.23*lift,-.50+.03*lift,.50+.35*lift)
    sign.rotation_euler=((1-lift)*math.pi/2,0,.38)
    sign.keyframe_insert(data_path='location',frame=f);sign.keyframe_insert(data_path='rotation_euler',frame=f)
    # Look at the intruder, brace through the shake, check again, then reject it.
    head.rotation_euler=(graph(f,[(1,0),(110,0),(132,-.52),(148,-.43),(169,-.36),(181,-.57),(212,-.35),(241,-.08),(260,-.08),(278,-.42),(307,-.42),(327,-.12),(384,-.12)]),
                         graph(f,[(1,0),(112,0),(134,-.28),(231,-.28),(247,.08),(263,.08),(278,-.32),(311,-.32),(335,0),(384,0)]),
                         graph(f,[(1,0),(249,0),(258,.10),(268,-.10),(278,.08),(289,0),(384,0)]))
    head.keyframe_insert(data_path='rotation_euler',frame=f)
    glance=ease(f,113,132)*(1-ease(f,232,248))+ease(f,263,278)*(1-ease(f,315,335))
    blink=max(0,1-abs(f-246)/3)+max(0,1-abs(f-319)/3)
    for pupil in eyes:
        pupil.location=eye_rest[pupil.name]+Vector((.012*glance,0,.009*glance));pupil.keyframe_insert(data_path='location',frame=f)
        pupil.scale.z=.026*(1-.80*blink);pupil.keyframe_insert(data_path='scale',frame=f)
    for i,brow in enumerate(brows):
        brow.rotation_euler=brow_rest[brow.name];brow.rotation_euler.y+=(-1 if i==0 else 1)*(.15*glance+.24*lift);brow.keyframe_insert(data_path='rotation_euler',frame=f)
    bpy.context.view_layer.update()
    # Two coat cords support the board before the sun-holding hand takes its grip.
    inv=man.matrix_world.inverted()
    for side in [-1,1]:
        cord=O['Placard linen safety lanyard '+str(side)]
        start=inv@(hips.matrix_world@Vector((side*.15,-.18,.95)))
        end=inv@(sign.matrix_world@Vector((side*.51,-.04,.1)))
        middle=(start+end)/2;middle.y-=.06;middle.z-=.035+.08*lift
        for point,co in zip(cord.data.splines[0].bezier_points,[start,middle,end]):
            point.co=co;point.keyframe_insert(data_path='co',frame=f)
    # Exact two-bone reaches use the actual saved umbrella and placard transforms.
    right_target=umbrella.matrix_world@Vector((0,0,-.11))
    left_target=sign.matrix_world@Vector((-.19,.18,-.27))
    hang=1-ease(f,30,50)
    left_target=left_target.lerp(sun.matrix_world@Vector((0,-.05,-.81)),hang)
    reach_errors.extend([solve_arm(1,right_target),solve_arm(-1,left_target)])
    bpy.context.view_layer.update()
    # Final focal hierarchy: warm timber/glass, a readable face and an unobscured sign.
    if f==1:
        for name in ['Warm large softbox','Cool glass rim','Front portrait fill']:
            O[name].data.shape='RECTANGLE';O[name].data.size=5;O[name].data.size_y=2
for name,f in [('HANG THE SUN',27),('FOLD UMBRELLA',50),('SETTLE',88),('GIANT FINGER',130),('GRASP',151),('ONE SHAKE',181),('GLOBE STOPS',231),('DONT',290),('FINGER WITHDRAWS',324),('UMBRELLA OPENS',359)]:S.timeline_markers.new(name,frame=f)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
from joint_orientation_fix import install as connect_anatomical_legs
connect_anatomical_legs() # Refresh half-frame arm keys after final prop placement.
from body_grips_surface import install as install_final_body
body_rows, body_support_rows, body_path_rows = install_final_body()
(D/'qa'/'final-body-source-bake.json').write_text(json.dumps({'revision':'frozen-v9-final-iteration','scope':'Authoring solve trace; actual reopened-native audits are separate','rows':body_rows,'support_rows':body_support_rows,'path_rows':body_path_rows},indent=2))
S.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'));print('POLISHED',flush=True)
(D/'qa'/'acting-reach.json').write_text(json.dumps({'frames':384,'maximum_unreachable_distance_scene_units':max(reach_errors),'sign_storage':'carried flat, above the deck','sun_release_frame':30,'prop_grips':'two-bone arm reaches to saved world-space anchors'},indent=2))

