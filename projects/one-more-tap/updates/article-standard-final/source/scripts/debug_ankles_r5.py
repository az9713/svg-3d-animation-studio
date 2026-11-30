import bpy
from mathutils import Vector
for f in [318,322,324,328,330,334,338]:
 bpy.context.scene.frame_set(f);bpy.context.view_layer.update();r=bpy.data.objects['JO anatomical deformation'];root=bpy.data.objects['JO MASTER']
 for side in [-1,1]:
  th=r.pose.bones['thigh'+str(side)];sh=r.pose.bones['shin'+str(side)];shoe=bpy.data.objects['JO tap shoe'+str(side)];print(f,side,'WORLD',[tuple(root.matrix_world@p) for p in [th.head,sh.head,sh.tail]],'TOE',tuple(shoe.matrix_world.to_3x3()@Vector((0,-1,0))),flush=True)
