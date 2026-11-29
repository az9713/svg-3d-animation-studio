import bpy,math
from pathlib import Path
from mathutils import Vector,Euler
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
for n,c in [('Ray velvet teal',(.007,.040,.055)),('Ray pearl underside',(.020,.080,.10))]:bpy.data.materials[n].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
tail=O['Ray slender trailing tail']
for sp in tail.data.splines:
 for p in sp.bezier_points:p.co.y*=.58
O['03 Girl leads the whole flock'].data.lens=27
flag=O['Guide pennant grip'];arm=O['Guide right arm bank'];arm.rotation_mode='QUATERNION'
for f in range(1,385):
 S.frame_set(f);t=(f-1)/24;u=sm(11.6,12.4,t)
 flag.location=(.56-.18*u,-.1-.13*u,1.05+.42*u);flag.rotation_euler=(0,math.pi/2*u,math.pi*u)
 flag.keyframe_insert('location',frame=f);flag.keyframe_insert('rotation_euler',frame=f)
 bpy.context.view_layer.update()
 origin=arm.parent.matrix_world@arm.location;tar=flag.matrix_world.translation;delta=arm.parent.matrix_world.to_3x3().inverted()@(tar-origin);rest=Vector((.423,-.09,-.42))
 qhold=rest.rotation_difference(delta);bank=.18*math.sin((t-10.8)*2.1)*sm(9.2,10.2,t);qbank=Euler((-.126,-.9+bank,0)).to_quaternion()
 arm.rotation_quaternion=qhold.slerp(qbank,u);scale=delta.length/rest.length*(1-u)+u;arm.scale=(scale,)*3
 arm.keyframe_insert('rotation_quaternion',frame=f);arm.keyframe_insert('scale',frame=f)
S.frame_set(175);S.camera=O['02 Girl directs the mirror'];bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
print('FINAL_POSE_DONE',flush=True)
