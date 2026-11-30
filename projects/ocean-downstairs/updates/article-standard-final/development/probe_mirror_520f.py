import bpy,json
from mathutils import Vector
S=bpy.context.scene;O=bpy.data.objects
for f in [370.125,384]:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();hi=O['Mirror tilt around real trunnion'];inv=hi.matrix_world.inverted()
 print('POSE',f,'mirror',[list(x)for x in hi.matrix_world],'root',list(O['Child 3 locomotion'].matrix_world.translation))
 for o in O:
  if o.name in ['Child 3 knee right','Child 3 trouser thigh right','Child 3 forearm sleeve','Child 3 hand']or(o.name.startswith('Child 3 hand')or o.name.startswith('Child 3 forearm sleeve')):
   pts=[inv@(o.matrix_world@Vector(c))for c in o.bound_box];print(o.name,'mirror_center',list(inv@o.matrix_world.translation),'ranges',[[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)])
