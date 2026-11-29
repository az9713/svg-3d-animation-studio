import bpy,json
from mathutils import Vector
S=bpy.context.scene;S.frame_set(175);C=bpy.data.objects['02 Girl directs the mirror'];bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();vf=C.data.view_frame(scene=S)
for y in [270,310,350,390,430,470,510]:
 row=[]
 for x in [740,790,840,890,940,990]:
  v=Vector(((x/1280-.5)*2*vf[0].x,(.5-y/720)*2*vf[0].y,vf[0].z));d=(C.matrix_world.to_3x3()@v).normalized();hit,p,n,i,o,m=S.ray_cast(dg,C.location,d)
  if o and o.name=='True specular mirror surface':
   d=d-2*d.dot(n)*n;hit,p,n,i,o,m=S.ray_cast(dg,p+d*.002,d)
   row.append(o.name if o else 'sky or light')
  else:row.append('FIRST '+o.name if o else 'sky')
 print('ROW',y,row,flush=True)
