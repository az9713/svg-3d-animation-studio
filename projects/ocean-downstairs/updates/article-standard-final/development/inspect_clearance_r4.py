import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;O=bpy.data.objects;S=bpy.context.scene;S.frame_set(306,subframe=.5);bpy.context.view_layer.update()
shoe=O['Child 1 shoe right'];points=[shoe.matrix_world@v.co for v in shoe.data.vertices];print('SHOE',list(shoe.matrix_world.translation),'SCALE',list(shoe.matrix_world.to_scale()),'TOE',list((shoe.matrix_world.to_3x3()@Vector((0,-1,0))).normalized()),flush=True)
rows=[r for r in json.loads((D/'checks/planted-gait-plan.json').read_text()) if r['actor']=='Child 1' and r['frame']==306.5];print('PLAN',rows,flush=True)
worst=(99,None)
for ob in O:
 if ob.type!='MESH' or not (ob.name.startswith('Stair ') or ob.name in ['Upper gallery floor','Continuous museum floor']):continue
 tree=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
 for point in points:
  hit=tree.ray_cast(Vector((point.x,point.y,30)),Vector((0,0,-1)))
  if hit[0] is not None and point.z-hit[0].z<worst[0]:worst=(point.z-hit[0].z,{'ground':ob.name,'vertex':list(point),'hit':list(hit[0])})
print('ACTUAL_WORST',worst,flush=True)
