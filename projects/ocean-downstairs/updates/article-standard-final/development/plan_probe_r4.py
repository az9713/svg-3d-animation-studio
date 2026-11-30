import bpy,ast,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
D=Path(__file__).resolve().parent;O=bpy.data.objects;S=bpy.context.scene
source=ast.parse((D/'refine.py').read_text());env=dict(globals(),pi=math.pi)
for node in source.body:
 if isinstance(node,ast.FunctionDef) and node.name in ['sm','move_foot','feet_at']:exec(compile(ast.Module(body=[node],type_ignores=[]),'refine-functions','exec'),env)
loop=next(n for n in source.body if isinstance(n,ast.For) and isinstance(n.target,ast.Tuple) and any(isinstance(x,ast.Name) and x.id=='i' for x in n.target.elts))
cut=next(j for j,n in enumerate(loop.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='sample_frames' for t in n.targets))
loop.body=loop.body[:cut]+ast.parse('''
worst=(1,None)
for f in range(1,385):
 t=(f-1)/24;soles,plants,yaws=feet_at(t,initial,events)
 for ix,p in enumerate(soles):
  shoe=O[name+' shoe '+['left','right'][ix]];Q=Quaternion((0,0,1),yaws[ix])
  for v in shoe.data.vertices:
   point=p+Q@Vector((v.co.x*shoe.scale.x*size,v.co.y*shoe.scale.y*size,v.co.z*shoe.scale.z*size))+Vector((0,0,.065*size))
   terrain=0
   if -6.25<=point.x<=-3.75:
    for j in range(20):
     if -.739+.27*j<=point.y<=-.461+.27*j:terrain=max(terrain,.165*(j+1))
   gap=point.z-terrain
   if gap<worst[0]:worst=(gap,(name,f,ix,tuple(point),terrain))
print('PREDICTIVE_ONLY_TERRAIN',worst,flush=True)
''').body
ast.fix_missing_locations(loop);exec(compile(ast.Module(body=[loop],type_ignores=[]),'predictive-probe','exec'),env)
