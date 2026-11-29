"""Match the ray's *reflected* bank to the girl's actual screen bank."""
import bpy,math,json
from pathlib import Path
from mathutils import Quaternion,Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
S.frame_set(175);ray=O['Ray path master'];t=174/24
old=.14*math.sin((t-10.8)*2.1)+.045*math.sin(t*.8)
Q=ray.rotation_quaternion@Quaternion((0,0,1),-old)
def slopes(f):
 S.frame_set(f);bpy.context.view_layer.update();cam=O['03 Girl leads the whole flock'];mi=O['True specular mirror surface'];C=mi.matrix_world.translation;N=(mi.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
 mirror=lambda p:p-2*(p-C).dot(N)*N
 tips=[]
 for side,name in [(-1,'Ray left wing'),(1,'Ray right wing')]:
  p=O[name].matrix_world@Vector((side*2.3,.2,.15));tips.append(world_to_camera_view(S,cam,mirror(p)))
 hands=[]
 for side,name in [(-1,'Girl red coat left arm bank'),(1,'Girl red coat right arm bank')]:hands.append(world_to_camera_view(S,cam,O[name].matrix_world@Vector((side*.423,-.09,-.42))))
 tips.sort(key=lambda p:p.x);hands.sort(key=lambda p:p.x)
 return {'frame':f,'ray_left_minus_right_height':tips[0].y-tips[1].y,'girl_left_minus_right_height':hands[0].y-hands[1].y}
before=[slopes(f) for f in [315,345]]
for f in range(1,385):
 t=(f-1)/24;bank=.14*math.sin((t-10.8)*2.1);angle=bank*(1-2*sm(10,11.5,t))+.045*math.sin(t*.8)
 ray.rotation_quaternion=Q@Quaternion((0,0,1),angle);ray.keyframe_insert('rotation_quaternion',frame=f)
after=[slopes(f) for f in [315,345]]
assert all(p['ray_left_minus_right_height']*p['girl_left_minus_right_height']>0 for p in after),after
(D/'checks/bank-direction.json').write_text(json.dumps({'before':before,'after':after,'principle':'A mirror reverses the apparent handedness of the bank; match projected screen heights, not raw Euler signs.'},indent=2))
S.frame_set(175);bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
print('BANK_DIRECTION_FIXED',after,flush=True)
