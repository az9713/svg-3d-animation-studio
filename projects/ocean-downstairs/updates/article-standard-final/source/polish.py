"""Final optics-led seated camera, dark silhouette, group spacing and reveal timing."""
import bpy,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
import sys
sys.path.insert(0,str(D))
from arm_ik_r4 import cleaner_pose
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def k(o,a,f):o.keyframe_insert(a,frame=f)
cam=O['02 Girl directs the mirror'];cam.location=(-2.9,-3.2,1.70);aim(cam,(1.55,.30,1.94));cam.data.lens=24
cam=O['03 Girl leads the whole flock'];cam.location=(-5.8,-5.9,2.45);aim(cam,(.0,.15,2.05));cam.data.lens=28
belly=bpy.data.materials['Ray pearl underside'];belly.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.055,.16,.18,1)
for ob in O:
 if ob.type=='LIGHT':ob.visible_glossy=False
targets=[(-2.35,1.30,0),(-1.65,.52,0),(-.70,-.12,0),(.25,-.76,0)]
for f in [1+j*.125 for j in range(3065)]:
 S.frame_set(int(f),subframe=f%1);t=(f-1)/24
 hi=O['Mirror tilt around real trunnion'];hi.rotation_euler.x=.45*(1-sm(4.3,6.2,t));k(hi,'rotation_euler',f)
 # Re-evaluate hand rigs after the new physical panel angle.
 bpy.context.view_layer.update()
 for side in [-1,1]:
  a=O['Cleaner right arm bank' if side==1 else 'Cleaner left arm bank']
  tar=O['Positive mirror locking knob'].matrix_world.translation if side==-1 else hi.matrix_world@Vector((2.13,.04,.08))
  cleaner_pose(side,tar,k,f)
 # The complete planted gait is authored in refine.py; later optical passes keep it.
S.frame_set(175);S.camera=O['02 Girl directs the mirror'];bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
print('POLISH_DONE',flush=True)
