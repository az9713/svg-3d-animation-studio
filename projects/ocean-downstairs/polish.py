"""Final optics-led seated camera, dark silhouette, group spacing and reveal timing."""
import bpy,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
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
for f in range(1,385):
 S.frame_set(f);t=(f-1)/24
 hi=O['Mirror tilt around real trunnion'];hi.rotation_euler.x=.45*(1-sm(4.3,6.2,t));k(hi,'rotation_euler',f)
 # Re-evaluate hand rigs after the new physical panel angle.
 bpy.context.view_layer.update()
 for side in [-1,1]:
  a=O['Cleaner right arm bank' if side==1 else 'Cleaner left arm bank']
  tar=O['Positive mirror locking knob'].matrix_world.translation if side==1 else hi.matrix_world@Vector((2.13,.04,.08))
  origin=a.parent.matrix_world@a.location;delta=a.parent.matrix_world.to_3x3().inverted()@(tar-origin);rest=Vector((side*.423,-.09,-.42));a.rotation_quaternion=rest.rotation_difference(delta);a.scale=(delta.length/rest.length,)*3;k(a,'rotation_quaternion',f);k(a,'scale',f)
 for i,n in enumerate(['Guide','Child 1','Child 2','Child 3']):
  p=O[n+' locomotion'];u=sm(11.55+i*.22,12.25+i*.22,t)
  if t>=11.55+i*.22:
   start=Vector((-4.5+(i%2)*.7,-1.1,0));p.location=start.lerp(Vector(targets[i]),u);k(p,'location',f)
S.frame_set(175);S.camera=O['02 Girl directs the mirror'];bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
print('POLISH_DONE',flush=True)
