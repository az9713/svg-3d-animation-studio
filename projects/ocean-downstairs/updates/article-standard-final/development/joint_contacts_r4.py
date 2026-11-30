"""Exact evaluated triangle checks for contralateral legs and non-shoe leg/stair contacts."""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];plan_path=Path(args[args.index('--plan')+1]) if '--plan'in args else D/'checks/planted-gait-plan.json';out_path=Path(args[args.index('--out')+1]) if '--out'in args else D/'checks/joint-contacts-r4.json'
names=['Guide','Child 1','Child 2','Child 3','Cleaner'];plan=json.loads(plan_path.read_text());times=sorted(set([1+j*.25 for j in range(1533)]+[r['frame'] for r in plan]));cache={};boxes={}
if '--quick'in args:times=[1,138,145.75,179.75,180.625,204.25,212.25,223.25,226,228.5,251,272,273,283.75,289.25,293.75,300.25,318.890625,319.171875,321.5,323.5,336,340.25,350,362.25,370.125,384];out_path=D/'checks/joint-contacts-quick-r4.json'
parts={n:{s:[O[n+' trouser thigh '+s],O[n+' trouser shin '+s],O[n+' tailored knee '+s],O[n+' shoe '+s]] for s in ['left','right']} for n in names}
parts['Girl red coat']={'left':[O['Girl red coat trouser thigh left'],O['Girl red coat tailored knee left'],O['Girl lower leg'],O['Girl ivory stocking'],O['Girl polished shoe']],'right':[O['Girl red coat trouser thigh right'],O['Girl red coat tailored knee right'],O['Girl lower leg.001'],O['Girl ivory stocking.001'],O['Girl polished shoe.001']]};names.append('Girl red coat')
terrain=[o for o in O if o.type=='MESH' and (o.name.startswith('Stair ') or o.name.startswith('Sloping bronze stair handrail') or o.name in ['Continuous museum floor','Upper gallery floor'])]
S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for ob in terrain+[o for n in names for ss in parts[n].values() for o in ss]:
 e=ob.evaluated_get(dg);m=e.to_mesh();vs=[v.co.copy() for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();cache[ob.name]=(vs,fs)
 lo=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)];boxes[ob.name]=[Vector((x,y,z)) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]]]
def bounds(ob):
 pts=[ob.matrix_world@p for p in boxes[ob.name]];return ([min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)])
def overlap(a,b):return all(a[0][i]<=b[1][i] and b[0][i]<=a[1][i] for i in range(3))
def tree(ob):
 vs,fs=cache[ob.name];return BVHTree.FromPolygons([ob.matrix_world@v for v in vs],fs)
terr={o.name:(bounds(o),tree(o)) for o in terrain};self_events=[];terrain_events=[]
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();tb={};bb={}
 def gettree(ob):
  if ob.name not in tb:tb[ob.name]=tree(ob)
  return tb[ob.name]
 for n in names:
  for ob in parts[n]['left']+parts[n]['right']:bb[ob.name]=bounds(ob)
  for left in parts[n]['left']:
   for right in parts[n]['right']:
    if overlap(bb[left.name],bb[right.name]):
     hits=gettree(left).overlap(gettree(right))
     if hits:self_events.append({'frame':f,'actor':n,'parts':[left.name,right.name],'triangle_pairs':len(hits)})
  for side in ['left','right']:
   for ob in parts[n][side]:
    for ground in terrain:
     if 'shoe' in ob.name.lower() and ('grounded riser' in ground.name or ground.name in ['Continuous museum floor','Upper gallery floor']):continue
     bound,gt=terr[ground.name]
     if overlap(bb[ob.name],bound):
      hits=gettree(ob).overlap(gt)
      if hits:terrain_events.append({'frame':f,'actor':n,'parts':[ob.name,ground.name],'triangle_pairs':len(hits)})
 if f%48==0:print('JOINT_CONTACT_FRAME',f,len(self_events),len(terrain_events),flush=True)
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'actors':names,'scope':'Evaluated actual mesh triangles including modifiers. All left-leg vs right-leg part pairs: thigh/shin/kneecap/shoe; no contralateral exclusions. Thigh/shin/kneecap vs each actual stair, floor and upper-gallery mesh. Shoes additionally test exact triangles against every actual rail post and sloping handrail. Shoe-ground uses the separate all-vertex planted/contact clearance audit to distinguish intended floor support. Intentional same-leg cap/kneecap/ankle/boot joins not tested against themselves. Seated girl actual lower-leg/stocking/shoe contralateral meshes are included; her actual modeled static hip/thigh/knee chain is included. Not all-body self-collision or continuous swept volume.','contralateral_contacts':self_events,'leg_terrain_contacts':terrain_events,'passed':not self_events and not terrain_events}
out_path.write_text(json.dumps(report,indent=2));print('JOINT_CONTACT_DONE',len(self_events),len(terrain_events),flush=True)
