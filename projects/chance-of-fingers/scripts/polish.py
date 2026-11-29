"""Final readable prop placement and uninterrupted grasp through the return to the table."""
import bpy,json,math
import sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;O=bpy.data.objects
sys.path.insert(0,str(D/'scripts'))
from sleeve import add_sleeve
add_sleeve()
def ease(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)));return u*u*(3-2*u)
def graph(f,keys):
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if f<=b:return v+(w-v)*ease(f,a,b)
    return keys[-1][1]
C=Vector((0,0,2.95));normal=Vector((1.50,-.76,4.987))-C;normal.normalize()
S.timeline_markers.clear()
if not O.get('Felt underside contact pad'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=1.75,depth=.03);pad=bpy.context.object;pad.name='Felt underside contact pad';pad.parent=O['MINIATURE fixed stage'];pad.location=(0,0,.285);pad.data.materials.append(bpy.data.materials['Graphite iron'])
bpy.data.materials['Thick optical glass IOR 1.46'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08
light=O['Narrow glass reflection'].data;light.shape='RECTANGLE';light.size=.25;light.size_y=4
mast=O['Sun support mast'];mast.location=(-.65,-.95,(1.12+3.31)/2);mast.scale.z=2.19/2.16
old=O['Sun hanging arm'];bpy.data.objects.remove(old,do_unlink=True)
a,b=Vector((-.65,-.95,3.31)),Vector((-.15,-1.15,3.31));bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.022,depth=(b-a).length);arm=bpy.context.object;arm.name='Sun hanging arm';arm.parent=O['MINIATURE fixed stage'];arm.location=(a+b)/2;arm.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();arm.data.materials.append(bpy.data.materials['Satin brass'])
for f in range(1,385):
    S.frame_set(f)
    sun=O['SUN pendulum pivot'];sun.location=(graph(f,[(1,.25),(27,-.15),(384,-.15)]),graph(f,[(1,-1.1),(27,-1.15),(384,-1.15)]),graph(f,[(1,2.25),(27,3.30),(384,3.30)]));sun.keyframe_insert(data_path='location',frame=f)
    if f<=60:
        hang=graph(f,[(1,0),(12,1),(30,1),(50,0),(60,0)])
        shoulder=O['Shoulder -1'];elbow=O['Elbow -1'];shoulder.rotation_euler.x=-2.9*hang;shoulder.rotation_euler.y=-.45*hang;elbow.rotation_euler.x=.20*hang;shoulder.keyframe_insert(data_path='rotation_euler',frame=f);elbow.keyframe_insert(data_path='rotation_euler',frame=f)
    approach=graph(f,[(1,5),(106,5),(130,0),(231,0),(251,5),(258,5),(280,.02),(301,.02),(324,5),(384,5)])
    h=O['CHILD hand contact rig'];h.location=-C+normal*approach;h.keyframe_insert(data_path='location',frame=f)
    thumb=O['Thumb gripping hinge'];thumb.rotation_euler.y=graph(f,[(1,.55),(132,.55),(151,0),(231,0),(248,.55),(384,.55)]);thumb.keyframe_insert(data_path='rotation_euler',frame=f)
    umbrella=O['UMBRELLA common hinge'];umbrella.rotation_euler.y=graph(f,[(1,-.15),(50,-.15),(70,1.05),(333,1.05),(361,-.10),(384,-.10)]);umbrella.keyframe_insert(data_path='rotation_euler',frame=f)
for name,f in [('HANG THE SUN',27),('FOLD UMBRELLA',50),('SETTLE',88),('GIANT FINGER',130),('GRASP',151),('ONE SHAKE',181),('GLOBE STOPS',231),('DONT',290),('FINGER WITHDRAWS',324),('UMBRELLA OPENS',359)]:S.timeline_markers.new(name,frame=f)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
S.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'));print('POLISHED',flush=True)
