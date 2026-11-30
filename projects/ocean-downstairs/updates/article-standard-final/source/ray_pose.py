"""Give the manta an actual banked swimming pose readable through the real mirror."""
import bpy,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
S.frame_set(175);bpy.context.view_layer.update()
cam=O['02 Girl directs the mirror'];mi=O['True specular mirror surface'];N=(mi.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
right=cam.matrix_world.to_3x3()@Vector((1,0,0));up=cam.matrix_world.to_3x3()@Vector((0,1,0))
reflect=lambda v:v-2*v.dot(N)*N
X=-reflect(right);Y=reflect(up);Z=X.cross(Y).normalized();Y=Z.cross(X).normalized();X.normalize();Q=Matrix((X,Y,Z)).transposed().to_quaternion()
ray=O['Ray path master'];ray.animation_data.action=None;ray.rotation_mode='QUATERNION'
R=Vector((1.50,5.50,5.55))
for f in range(1,385):
 t=(f-1)/24;ray.location=R+Vector((.19*math.sin(t*.65),.07*math.cos(t*.8),.07*math.sin(t*.8)))
 bank=.14*math.sin((t-10.8)*2.1)
 ray.rotation_quaternion=Q@Quaternion((0,0,1),bank+.045*math.sin(t*.8))
 ray.keyframe_insert('location',frame=f);ray.keyframe_insert('rotation_quaternion',frame=f)
# The upper floor ends at the parapet's true end, keeping its support and clearing the mirror aperture.
floor=O['Upper gallery floor'];floor.scale.x=4.0/8.5;floor.location.x=-1.65
S.frame_set(175);S.camera=cam;bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
print('RAY_PRESENTATION_DONE',flush=True)
