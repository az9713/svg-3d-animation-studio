"""Actual evaluated mesh-length invariance and independent authored-goal reach audit."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
walkers=['Guide','Child 1','Child 2','Child 3'];legs=walkers+['Cleaner'];humans=legs+['Girl red coat']
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());goals={(r['actor'],r['frame']):r for r in plan};times=sorted(set([1+j*.125 for j in range(3065)]+[r['frame'] for r in plan]));stats={};root_scales={};leg_scale_baselines={};max_leg_scale_change=0.;max_root_scale_change=0.;reach={};arm_scales={}
S.frame_set(1);bpy.context.view_layer.update();sizes={n:O[n+' locomotion'].scale.x for n in humans};base_root={n:O[n+' locomotion'].scale.copy() for n in humans}
objects=[]
for n in legs:
 for side in ['left','right']:
  for kind in ['trouser thigh','trouser shin']:objects.append((n,side,kind,O[n+' '+kind+' '+side],'leg'))
  for prefix in ['articulated leg','knee','level ankle']:
   ob=O[n+' '+prefix+' '+side];leg_scale_baselines[ob.name]=ob.scale.copy()
for n in humans:
 for side in ['left','right']:
  arm=O[n+(' left arm bank' if side=='left' else ' right arm bank')]
  for kind in ['coat sleeve','forearm sleeve']:
   ob=next(o for o in arm.children_recursive if o.name.startswith(n+' '+kind));objects.append((n,side,kind,ob,'arm'))
for side,suffix in [('left',''),('right','.001')]:
 objects.append(('Girl red coat',side,'seated thigh',O['Girl red coat trouser thigh '+side],'leg'));objects.append(('Girl red coat',side,'seated calf',O['Girl lower leg'+suffix],'leg'))
 for prefix in ['articulated leg','knee','level ankle']:
  ob=O['Girl red coat '+prefix+' '+side];leg_scale_baselines[ob.name]=ob.scale.copy()
def actual_caps(ob,dg):
 e=ob.evaluated_get(dg);m=e.to_mesh();vs=[v.co.copy() for v in m.vertices];lo=min(v.z for v in vs);hi=max(v.z for v in vs)
 caps=[sum((v for v in vs if abs(v.z-z)<1e-5),Vector())/sum(abs(v.z-z)<1e-5 for v in vs) for z in [lo,hi]];world=[e.matrix_world@p for p in caps];local=(caps[1]-caps[0]).length;e.to_mesh_clear();return world,local
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();caps_now={}
 for n in humans:
  root=O[n+' locomotion'];max_root_scale_change=max(max_root_scale_change,max(abs(a-b) for a,b in zip(root.scale,base_root[n])));root_scales.setdefault(n,[]).append(list(root.scale))
 for obname,base in leg_scale_baselines.items():max_leg_scale_change=max(max_leg_scale_change,max(abs(a-b) for a,b in zip(O[obname].scale,base)))
 for n,side,kind,ob,group in objects:
  points,local_length=actual_caps(ob,dg);length=(points[1]-points[0]).length;key=ob.name;expected=(.34 if kind=='trouser thigh' else .375 if kind=='trouser shin' else local_length)*sizes[n]
  if key not in stats:stats[key]={'actor':n,'rig_side':side,'anatomical_side':'right' if side=='left' else 'left','part':kind,'group':group,'expected_world_m':expected,'minimum_world_m':length,'maximum_world_m':length,'maximum_template_residual_m':0.,'maximum_template_residual_frame':f,'mesh_modifiers':[x.type for x in ob.modifiers]}
  rec=stats[key];rec['minimum_world_m']=min(rec['minimum_world_m'],length);rec['maximum_world_m']=max(rec['maximum_world_m'],length)
  if abs(length-expected)>rec['maximum_template_residual_m']:rec['maximum_template_residual_m']=abs(length-expected);rec['maximum_template_residual_frame']=f
  caps_now[ob.name]=points
  if group=='arm':
   arm=ob.parent;arm_scales.setdefault(arm.name,[]).append(arm.scale.x)
 for n in walkers:
  row=goals.get((n,f))
  if row is None:continue
  size=sizes[n]
  for ix,side in enumerate(['left','right']):
   thigh=caps_now[n+' trouser thigh '+side];hip=O[n+' articulated leg '+side].matrix_world.translation;thigh.sort(key=lambda p:(p-hip).length);h=thigh[0]
   shin=caps_now[n+' trouser shin '+side];k=thigh[1];shin.sort(key=lambda p:(p-k).length);a=shin[1]
   toe=(O[n+' shoe '+side].matrix_world.to_3x3()@Vector((0,-1,0))).normalized();target=Vector(row['sole_targets'][ix])-toe*(.065*size)+Vector((0,0,.100*size))
   total=(.34+.375)*size;distance=(target-h).length;res=(a-target).length;key=n+' '+side
   rr=reach.setdefault(key,{'actor':n,'rig_side':side,'anatomical_side':'right' if side=='left' else 'left','authored_goal_samples':0,'nominal_total_m':total,'maximum_desired_hip_ankle_chord_m':0.,'maximum_reach_excess_m':0.,'maximum_endpoint_residual_m':0.,'endpoint_residual_frame':f})
   rr['authored_goal_samples']+=1;rr['maximum_desired_hip_ankle_chord_m']=max(rr['maximum_desired_hip_ankle_chord_m'],distance);rr['maximum_reach_excess_m']=max(rr['maximum_reach_excess_m'],max(0,distance-total))
   if res>rr['maximum_endpoint_residual_m']:rr['maximum_endpoint_residual_m']=res;rr['endpoint_residual_frame']=f
 if f%48==0:print('LENGTH_FRAME',f,flush=True)
for rec in stats.values():rec['world_length_range_m']=rec['maximum_world_m']-rec['minimum_world_m']
leg_pass=all(x['maximum_template_residual_m']<.00001 and x['world_length_range_m']<.00001 for x in stats.values() if x['group']=='leg') and max_leg_scale_change<.000001 and max_root_scale_change<.000001 and all(x['maximum_reach_excess_m']<.00001 and x['maximum_endpoint_residual_m']<.0001 for x in reach.values())
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'grid':'Every eighth frame plus all authored quantized support samples; world evaluated mesh cap centers re-read at every time.','leg_gate_passed':leg_pass,'leg_object_scale_baselines':{n:list(v) for n,v in leg_scale_baselines.items()},'human_root_scale_baselines':{n:list(v) for n,v in base_root.items()},'leg_local_object_scale_max_change':max_leg_scale_change,'human_root_scale_max_change':max_root_scale_change,'mesh_lengths':list(stats.values()),'authored_goal_reach':list(reach.values()),'arm_uniform_scale_ranges':{n:[min(v),max(v)] for n,v in arm_scales.items()},'arm_length_preservation_passed':all(x['maximum_template_residual_m']<.00001 and x['world_length_range_m']<.00001 for x in stats.values() if x['group']=='arm'),'scope':'Actual evaluated cone-mesh cap separations in WORLD metres, not normalized bone endpoints alone. Template residual and across-pose range both checked. Authored ankle goal from planned sole anchor, measured shoe heading, and anatomical ankle offset; independent of FK endpoint. Goal residual evaluated at each actor authored samples; mesh length/scale invariance at every shared eighth-frame/support time. Existing grip-arm scaling is reported separately and is not normalized away. Seated girl actual modeled femur and calf lengths and static control scales included; film-camera occlusion does not remove them from evaluated-mesh measurements.'}
(D/'checks/bone-lengths-r4.json').write_text(json.dumps(report,indent=2));print('LENGTH_DONE',leg_pass,report['arm_length_preservation_passed'],flush=True)
