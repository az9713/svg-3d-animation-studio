import bpy,json,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;P=D/'checks/rejected-r4e-turn-support';plan=json.loads((P/'planted-gait-plan.json').read_text());S=bpy.context.scene;O=bpy.data.objects;worst=(0,None)
for row in plan:
 f=row['frame'];S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();r=O[row['actor']+' locomotion']
 for ix,side in enumerate(['left','right']):
  shoe=O[row['actor']+' shoe '+side];actual=shoe.matrix_world.translation-Vector((0,0,.065*r.scale.x));delta=(actual-Vector(row['sole_targets'][ix])).length
  if delta>worst[0]:worst=(delta,(row['actor'],f,side,row['planted'][ix]))
print('WORST_ACTUAL_PLAN',worst,flush=True)
n,f,side,_=worst[1];o=O[n+' locomotion'];times=[]
for layer in o.animation_data.action.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   for fc in bag.fcurves:
    if fc.data_path=='location' and fc.array_index==0:times=[p.co.x for p in fc.keyframe_points if abs(p.co.x-f)<.3]
print('NEAREST_KEY_TIMES',f,times,flush=True)
