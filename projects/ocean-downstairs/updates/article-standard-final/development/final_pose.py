import bpy,math
from pathlib import Path
from mathutils import Vector,Euler,Matrix
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
import sys
sys.path.insert(0,str(D))
from arm_ik_r4 import guide_pose
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
for n,c in [('Ray velvet teal',(.007,.040,.055)),('Ray pearl underside',(.020,.080,.10))]:bpy.data.materials[n].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
tail=O['Ray slender trailing tail']
for sp in tail.data.splines:
 for p in sp.bezier_points:p.co.y*=.58
O['03 Girl leads the whole flock'].data.lens=27
flag=O['Guide pennant grip'];arm=O['Guide right arm bank'];arm.rotation_mode='QUATERNION'
# The film begins with a closed grasp. Its real hollow mitten is fixed to the
# wrist and the staff remains rigidly seated in that channel throughout.
wrist=O['Guide wrist right'];palm=next(o for o in wrist.children if o.name.startswith('Guide hand'))
flag.animation_data_clear();flag.parent=wrist;flag.rotation_mode='QUATERNION';flag.location=palm.location+Vector((0,0,.030));flag.rotation_quaternion=Euler((math.pi,0,0)).to_quaternion();flag.scale=(1,1,1)

for controller in [arm,O['Guide elbow right'],wrist]:controller.animation_data_clear()
frames=sorted(set(range(1,385))|{1+j*.125 for j in range(3065)}|{r['frame'] for r in __import__('json').loads((D/'checks/planted-gait-plan.json').read_text()) if r['actor']=='Guide'})
for f in frames:
 S.frame_set(int(f),subframe=f%1);t=(f-1)/24;u=sm(15.30,15.85,t)
 # A consistent reachable high carry keeps the real staff vertical in front
 # of the shoulder and below the upper gallery, while the free arm flies.
 virtual=O['Guide locomotion'].matrix_world@Matrix.LocRotScale(Vector((.30,-.28,1.18)),Euler((0,0,0)).to_quaternion(),Vector((1,1,1)))
 def key(ob,path,fr):ob.keyframe_insert(path,frame=fr)
 guide_pose(key,f,virtual)
for ob in O:
 if ob.animation_data and ob.animation_data.action:
  for layer in ob.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for point in fc.keyframe_points:point.interpolation='LINEAR'
S.frame_set(175);S.camera=O['02 Girl directs the mirror'];bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
print('FINAL_POSE_DONE',flush=True)
