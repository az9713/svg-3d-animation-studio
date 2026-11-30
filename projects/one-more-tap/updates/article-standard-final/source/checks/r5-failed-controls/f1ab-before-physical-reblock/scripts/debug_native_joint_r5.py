import bpy,math
from mathutils import Vector
S=bpy.context.scene
for f in [33,108,154,254,280,320,338,344]:
 S.frame_set(f);bpy.context.view_layer.update()
 for actor in ['ADA','JO']:
  r=bpy.data.objects[actor+' anatomical deformation'];h=bpy.data.objects[actor+' glove-1'];p=r.pose.bones['forearm-1'];v=(p.head-p.tail).normalized();u=(h.matrix_local.to_3x3()@Vector((0,0,1))).normalized();print('WRIST',f,actor,'head',tuple(p.head),'tail',tuple(p.tail),'wristUp',tuple(u),'angle',math.degrees(v.angle(u)),flush=True)
