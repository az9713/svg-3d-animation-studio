import bpy,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S=bpy.context.scene;S.frame_set(264);bpy.context.view_layer.update();verts=[];faces=[]
for o in bpy.data.objects:
 if o.name.startswith('Hatch ladder'):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();k=len(verts);verts.extend([e.matrix_world@v.co for v in m.vertices]);faces.extend([tuple(k+i for i in p.vertices) for p in m.polygons]);e.to_mesh_clear()
t=BVHTree.FromPolygons(verts,faces)
def under(o,h):
 while o:
  if o==h:return True
  o=o.parent
 return False
for side in [-1,1]:
 h=bpy.data.objects['JO glove'+str(side)];railx=1.88 if side<0 else 1.16;hz=h.matrix_world.translation.z;inv=h.matrix_world.inverted();constraints=[];gaps=[]
 for o in bpy.data.objects:
  if o.type not in ['MESH','CURVE'] or not under(o,h):continue
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
  for vertex in m.vertices:
   wp=e.matrix_world@vertex.co;v=inv@wp;hit,normal,index,distance=t.ray_cast(Vector((railx-v.x,-3,hz+v.z)),Vector((0,1,0)),8)
   if hit:constraints.append((hit.y+v.y-.001,o.name,tuple(v),tuple(hit)))
   gaps.append((t.find_nearest(wp)[3],o.name))
  e.to_mesh_clear()
 print('HAND',side,tuple(h.matrix_world.translation),'rot',tuple(h.rotation_euler),'constraint',min(constraints),'gap',min(gaps))
