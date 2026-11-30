"""Per-human actual supporting surfaces; includes the previously omitted Cleaner."""
import bpy,json,hashlib,bisect,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());names=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner'];walkers=names[:4];tables={n:[r for r in plan if r['actor']==n] for n in walkers};frames={n:[r['frame']for r in tables[n]]for n in walkers};times=sorted(set([1+j*.0625 for j in range(6129)]+[r['frame'] for r in plan]));times=[1,175,384] if '--control'in args else [1,138,175,301.0625,301.125,301.1875,323.5,326.8125,326.875,326.9375,350.3125,350.375,350.4375,352.5625,352.625,352.6875,370.125,384] if '--quick'in args else times
def tree(obs):
 vs=[];fs=[]
 for ob in obs:
  e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();off=len(vs);vs.extend(e.matrix_world@v.co for v in m.vertices);fs.extend(tuple(off+i for i in p.vertices)for p in m.polygons);e.to_mesh_clear()
 return BVHTree.FromPolygons(vs,fs)
S.frame_set(1);bpy.context.view_layer.update();floor=tree([o for o in O if o.type=='MESH' and ('grounded riser'in o.name or o.name in ['Continuous museum floor','Upper gallery floor'] or o.name.startswith(('Terracotta floor inlay','Crossing floor inlay')))]);plates=tree([o for o in O if o.name.startswith('Wheelchair foot plate')]);stats={n:{'planted_foot_samples':0,'maximum_support_gap_m':0.,'maximum_plant_vertex_slide_m':0.,'worst':None,'support':'wheelchair footplates' if n=='Girl red coat' else 'actual grounded risers/museum floor' if n in walkers else 'actual museum floor; static standing Cleaner, both feet planted'}for n in names};previous={};failure=[]
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for n in names:
  if n in walkers:
   j=bisect.bisect_right(frames[n],f);lo=tables[n][max(0,j-1)];hi=tables[n][min(len(tables[n])-1,j)];planted=[lo['planted'][ix] and (hi['planted'][ix] or lo['frame']==f) for ix in [0,1]];obs=[O[n+' shoe '+side]for side in ['left','right']]
  elif n=='Girl red coat':planted=[True,True];obs=[O['Girl polished shoe'],O['Girl polished shoe.001']]
  else:planted=[True,True];obs=[O[n+' shoe '+side]for side in ['left','right']]
  for ix,ob in enumerate(obs):
   e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();vs=[e.matrix_world@v.co for v in m.vertices];e.to_mesh_clear();low=min(vs,key=lambda p:p.z);gt=plates if n=='Girl red coat' else floor;hit=gt.ray_cast(Vector((low.x,low.y,30)),Vector((0,0,-1)));key=(n,ix);old=previous.get(key);target=Vector(lo['sole_targets'][ix]) if n in walkers else None
   if planted[ix]:
    gap=abs(low.z-hit[0].z) if hit[0] is not None else 99.;s=stats[n];s['planted_foot_samples']+=1
    if gap>s['maximum_support_gap_m']:s['maximum_support_gap_m']=gap;s['worst']={'frame':f,'foot':ob.name,'lowest_actual_vertex_world_m':list(low),'actual_support_hit_world_m':list(hit[0])if hit[0]is not None else None}
    # Sliding is tested while the actual foot remains at its prior support.
    # Moving walkers additionally use the plan-target equality check in physical.py.
    if old is not None and old[0] and (n not in walkers or (target-old[2]).length<.00001):s['maximum_plant_vertex_slide_m']=max(s['maximum_plant_vertex_slide_m'],max((a-b).length for a,b in zip(vs,old[1])))
   previous[key]=(planted[ix],vs,target)
 if f%48==0:print('ALL_SUPPORT_FRAME',f,flush=True)
for n,s in stats.items():s['passed']=s['maximum_support_gap_m']<.0001 and s['maximum_plant_vertex_slide_m']<.0001
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'mode':'negative control' if '--control'in args else 'targeted quick' if '--quick'in args else 'full sixteenth frames plus support events','per_actor':stats,'passed':all(s['passed']for s in stats.values()),'scope':'Actual evaluated shoe vertices and lowest contact point against evaluated native support surfaces. Every sixteenth frame plus authored support times. Girl supports are wheelchair footplates, not floor. Cleaner both soles must contact floor with no static planted surface sliding. Four walkers use native evaluated sole points and authored support-state intervals; planted displacement covers every evaluated shoe vertex at every shared sixteenth-frame/support time when the sole target remains unchanged. Complete all-vertex terrain clearance is additionally physical.py, bound to the same native SHA. This report does not conflate those coverages.'}
out=D/('checks/cleaner-float-control-r4.json'if '--control'in args else 'checks/all-human-support-quick-r4.json' if '--quick'in args else 'checks/all-human-support-r4.json');out.write_text(json.dumps(report,indent=2));print('ALL_HUMAN_SUPPORT_DONE',report['passed'],flush=True)
