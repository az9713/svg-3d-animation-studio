import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;vs=[];fs=[]
for ob in O:
 if ob.type=='MESH' and (ob.name.startswith('Stair ') or ob.name=='Continuous museum floor'):
  off=len(vs);vs.extend(ob.matrix_world@v.co for v in ob.data.vertices);fs.extend(tuple(off+i for i in p.vertices) for p in ob.data.polygons)
ground=BVHTree.FromPolygons(vs,fs);samples=[]
for n,f in [('Guide',227),('Child 1',228),('Child 2',219),('Child 3',217)]:
 S.frame_set(f);bpy.context.view_layer.update();worst=99
 for side in ['left','right']:
  shoe=O[n+' shoe '+side]
  for v in shoe.data.vertices:
   p=shoe.matrix_world@v.co;hit=ground.ray_cast(Vector((p.x,p.y,30)),Vector((0,0,-1)))
   if hit[0] is not None:worst=min(worst,p.z-hit[0].z)
 samples.append({'actor':n,'frame':f,'actual_native_shoe_vertex_penetration_m':worst})
(D/'checks/native-failure-r4d.json').write_text(json.dumps({'native_sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'samples':samples,'passed':False,'scope':'Actual saved-native authored shoe vertices against modeled floor/tread BVH. Bounded negative control at predictive worst frames, not full pass test.'},indent=2));print(samples,flush=True)
