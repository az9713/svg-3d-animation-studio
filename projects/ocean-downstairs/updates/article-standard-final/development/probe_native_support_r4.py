"""Unsaved native-IK feasibility probe on the exact preserved candidate."""
import bpy,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from native_support_r4 import install_native_support
S=bpy.context.scene;O=bpy.data.objects;plan=json.loads((D/'checks/planted-gait-plan.json').read_text());by={}
for row in plan:by.setdefault(row['frame'],[]).append(row)
cached=D/'checks/native-support-probe-plan.json';sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
if cached.exists()and json.loads(cached.read_text())['native_sha256']==sha:plan=json.loads(cached.read_text())['plan']
else:
 for f,rows in sorted(by.items()):
  S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
  for row in rows:
   row['foot_yaws']=[]
   for side in ['left','right']:
    toe=(O[row['actor']+' shoe '+side].matrix_world.to_3x3()@Vector((0,-1,0))).normalized();row['foot_yaws'].append(math.atan2(toe.x,-toe.y))
 cached.write_text(json.dumps({'native_sha256':sha,'plan':plan}))
cal=install_native_support(plan);times=[1,96,138,175,179.75,204.25,212.25,245.25,254,290,301.0625,326.8125,350.3125,352.5625,384];rows=[];worst=0;length_error=0
def caps(ob,near):
 vs=ob.data.vertices;lo=min(v.co.z for v in vs);hi=max(v.co.z for v in vs);pts=[ob.matrix_world@(sum((v.co for v in vs if abs(v.co.z-z)<1e-5),Vector())/sum(abs(v.co.z-z)<1e-5 for v in vs))for z in [lo,hi]];pts.sort(key=lambda p:(p-near).length);return pts
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for n in ['Guide','Child 1','Child 2','Child 3']:
  size=O[n+' locomotion'].scale.x
  for side in ['left','right']:
   h=O[n+' articulated leg '+side].matrix_world.translation;k=O[n+' knee '+side].matrix_world.translation;goal=O[n+' world ankle support '+side].matrix_world.translation;uc=caps(O[n+' trouser thigh '+side],h);lc=caps(O[n+' trouser shin '+side],k);res=max((uc[0]-h).length,(uc[1]-k).length,(lc[0]-k).length,(lc[1]-goal).length);length_error=max(length_error,abs((uc[1]-uc[0]).length-.34*size),abs((lc[1]-lc[0]).length-.375*size));worst=max(worst,res)
   rows.append({'actor':n,'side':side,'frame':f,'actual_skin_chain_goal_residual_m':res,'thigh_world_m':(uc[1]-uc[0]).length,'shin_world_m':(lc[1]-lc[0]).length})
r={'source_native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'calibration':cal,'actual_mesh_chain_max_residual_m':worst,'actual_mesh_length_max_error_m':length_error,'samples':rows,'passed':worst<.0001 and length_error<.00001,'scope':'Native no-stretch2bone IK installed only in an unsaved diagnostic process. Actual visible cone cap centers and lengths tested against world supports. No final source-reconstruction or full temporal acceptance claimed.'};(D/'checks/native-support-probe-r4.json').write_text(json.dumps(r,indent=2));print('NATIVE_SUPPORT_PROBE',r['passed'],worst,length_error,flush=True)
