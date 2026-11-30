"""Inventory-complete modeled Forecaster surface/prop audit; finite sampled scope.
Construction unions remain explicit and separate from remote collision gates.
"""
import bpy,json,sys,hashlib,csv,math,gzip
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));from body_contact_instrument import geometry,pair,depth,EPS,vertex_surface_gap,sheet_closed_pair
O=bpy.data.objects;S=bpy.context.scene;D=Path(bpy.data.filepath).parent;Q=D/'complete-contacts';Q.mkdir(exist_ok=True);frames=[1+k*.5 for k in range(767)] if '--full' in sys.argv else json.loads((D/'candidate-manifest.json').read_text())['frames'];rows=[];fail=[];topology=[];attachments=[];grips=[];resolutions=[]
if '--one' in sys.argv:frames=[float(sys.argv[sys.argv.index('--one')+1])];Q=D/('complete-contacts-one-'+str(frames[0]));Q.mkdir(exist_ok=True)
full_mode='--full' in sys.argv;total_rows=0;stream_fields=['frame','a','b','class','gate','intersecting','inside_vertices','maximum_depth','aabb_separated'];csv_stream=None;json_stream=None
if full_mode:
 csv_stream=gzip.open(Q/'metrics.csv.gz','wt',newline='');json_stream=gzip.open(Q/'metrics-full.jsonl.gz','wt');stream_writer=csv.DictWriter(csv_stream,fieldnames=stream_fields,extrasaction='ignore');stream_writer.writeheader()
audit_source_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
head=[o.name for o in O['Head look pivot'].children_recursive if o.type in ['MESH','CURVE']]
coat=[o.name for o in O if o.parent==O['Pelvis pivot'] and o.type in ['MESH','CURVE'] and o.name!='BODY trouser pelvis seat']
def parts(base,suf):return [base+suf,base+' joint A'+suf,base+' joint B'+suf]
limbs={};legs={};hands={};uppers={};forearms={}
for side,suf in [(-1,''),(1,'.001')]:
 hands[side]='Wool mitten'+suf;uppers[side]=parts('Parka sleeve',suf);forearms[side]=parts('Forearm',suf);legs[side]=parts('Trouser thigh',suf)+parts('Wool shin',suf)+['Heavy black boot'+suf];limbs[side]=uppers[side]+forearms[side]+[hands[side]]+legs[side]
all_body=list(dict.fromkeys(coat+head+['BODY trouser pelvis seat']+limbs[-1]+limbs[1]));propnames=['Umbrella grip','Umbrella brass shaft','Placard wooden handle','dont-placard.svg board','Hammered brass sun disk','Sun suspension wire']+[o.name for o in O if o.name.startswith(('Sun ray','Chair front leg','Chair back leg','Chair back','Striped chair sling','Umbrella panel'))]
propnames=list(dict.fromkeys(propnames+[o.name for o in O['UMBRELLA common hinge'].children_recursive if o.type in ['MESH','CURVE']]))
propnames=list(dict.fromkeys(propnames+[o.name for o in O['dont-placard.svg EDITABLE SVG MASTER'].children_recursive if o.type in ['MESH','CURVE']]+[n for n in ['Sun support mast','Sun hanging arm'] if n in O]))
inventory={'body_meshes_and_curves':all_body,'independent_props_obstacles':propnames,'head_meshes':head,'coat_meshes':coat,'raw_to_anatomical':{'-1':'RIGHT','+1':'LEFT'},'construction_unions':['Capsule shaft and own caps','Upper sleeve through intended coat armhole; all proximal caps must remain attached','Local forearm/upper sleeve joint, tested separately beyond elbow sphere radius .075','Local forearm/cuff at actual wrist, wrist and MCP must lie inside actual mitten','Trouser pelvis/thigh and thigh/shin knee joins; pants waist lies beneath solid stylized coat','Boot/shin cuff at fixed planted ankle'],'not_claimed':['No raw internal garment disjointness certification.','No individual phalange/thumb-CMC clinical ROM or force simulation.','No all-time guarantee between half-frame samples.']}
for f in frames:
 frame_start=len(rows)
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();man=O['WEATHERMAN master root'];inv=man.matrix_world.inverted();dg=bpy.context.evaluated_depsgraph_get();cache={};tested=set()
 def geom(n):
  if n not in cache:cache[n]=geometry(O[n],inv,dg)
  return cache[n]
 def test(a,b,kind,gate=True):
  key=tuple(sorted((a,b)))
  if key in tested:return None
  tested.add(key)
  try:
   ga,gb=geom(a),geom(b)
   if a.startswith('Umbrella sewn panel'):r=sheet_closed_pair(ga,gb)
   elif b.startswith('Umbrella sewn panel'):r=sheet_closed_pair(gb,ga)
   else:r=pair(ga,gb)
  except Exception as exc:
   (Q/'invalid-pair.json').write_text(json.dumps({'frame':f,'a':a,'b':b,'error':str(exc),'a_polygon_boundary':geom(a)['nonmanifold_polygon_edges'],'b_polygon_boundary':geom(b)['nonmanifold_polygon_edges'],'prior_failures':fail},indent=2));raise
  hit=bool(r['inside_vertices'] or r['narrow_crossing']);row={'frame':f,'a':a,'b':b,'class':kind,'gate':gate,'intersecting':hit,**r};rows.append(row)
  if hit and gate:fail.append(row)
  return row
 for side,suf in [(-1,''),(1,'.001')]:
  hand=hands[side];g=geom(hand);W=inv@O['BODY authored wrist '+str(side)].matrix_world.translation;M=inv@O['BODY middle MCP '+str(side)].matrix_world.translation;E=inv@O['Elbow '+str(side)].matrix_world.translation;actual_wrist=inv@O['Forearm joint B'+suf].matrix_world.translation
  topology.append({'frame':f,'side':side,'nonmanifold_edges':g['nonmanifold_triangle_edges'],'polygon_nonmanifold_edges':g['nonmanifold_polygon_edges'],'zero_area_triangles':g['zero_area_loop_triangles'],'components':len(g['components']),'actual_wrist_gap':(actual_wrist-W).length,'wrist_inside_depth':depth(W,g),'MCP_inside_depth':depth(M,g),'hand_segment':(M-W).length,'boolean_modifiers':sum(m.type=='BOOLEAN' for m in O[hand].modifiers)})
  for target in coat+head+uppers[side]+uppers[-side]+forearms[-side]+[hands[-side]]+legs[-1]+legs[1]:test(hand,target,'remote human parts')
  for source in forearms[side]:
   for target in coat+head+uppers[-side]+forearms[-side]+[hands[-side]]+legs[-1]+legs[1]:test(source,target,'remote human parts')
  for a in uppers[side]+forearms[side]+[hand]:
   for b in legs[-1]+legs[1]:test(a,b,'arm versus leg/boot')
  # Every raw upper/forearm pair is measured; only the local authored elbow
  # construction region is classified as a join. Remote penetration fails.
  for a in forearms[side]:
   for b in uppers[side]:
    raw=test(a,b,'local elbow construction raw overlap',False)
    if raw and raw['intersecting']:
     far=[]
     for source,target in [(geom(a),geom(b)),(geom(b),geom(a))]:
      for i,p in enumerate(source['vs']):
       if (p-E).length>.075+EPS:
        d=depth(p,target)
        if d>EPS:far.append({'point':list(p),'distance_from_elbow':(p-E).length,'depth':d})
     raw['construction_radius']=.075;raw['remote_vertex_witnesses']=far
     raw['construction_scope']='One continuous ochre sleeve. Raw internal cap/cone overlap is not a skin-disjointness certificate; outer fold geometry needs matching front/side/rear and motion review.'
     if far:fail.append({'frame':f,'a':a,'b':b,'class':'forearm/upper sleeve beyond local elbow join','witnesses':far})
  cap=geom('Parka sleeve joint A'+suf);attach=pair(cap,geom('Ochre parka body'));attachments.append({'frame':f,'side':side,'attached':bool(attach['inside_vertices'] or attach['narrow_crossing']),'raw_overlap':attach})
 # Opposite legs and boots are independent away from the pelvis join.
 for a in legs[-1]:
  for b in legs[1]:test(a,b,'opposite legs/boots')
 for body in all_body:
  for prop in propnames:test(body,prop,'independent prop or chair obstacle')
 # Finite actual contact witnesses for all three grasp surfaces. A gap is a
 # measured vertex-to-surface witness upper bound, not the exact global minimum.
 for side,target,active in [(1,'Umbrella grip',True),(-1,'Sun ray.009',f<=30),(-1,'Placard wooden handle',f>=54)]:
  if not active:continue
  hg=geom(hands[side]);pg=geom(target);fr=O['BODY authored grip frame '+str(side)];local=fr.matrix_world.inverted()@man.matrix_world;patches={}
  for label,degrees in [('palm',90),('thumb',150),('four_finger',-50)]:
   index=round((170-degrees)*128/255)*24+12;p=hg['vs'][index];co,n,tri,gap=pg['tree'].find_nearest(p);patches[label]={'hand_vertex':index,'hand_point_actor':list(p),'prop_point_actor':list(co),'witness_gap':gap}
  grips.append({'frame':f,'side':side,'anatomical_side':'LEFT' if side==1 else 'RIGHT','target':target,'patches':patches,'contact_band_scene_units':.001,'within_contact_band':all(v['witness_gap']<=.001 for v in patches.values())})
 for name,g in cache.items():
  if g.get('parity_disagreements'):resolutions.append({'frame':f,'mesh':name,'resolutions':g['parity_disagreements']})
 print('COMPLETE_BODY_CONTACT',f,'fail_so_far',len(fail),flush=True)
 (Q/'partial-failures.json').write_text(json.dumps(fail,indent=2))
 total_rows+=len(rows)-frame_start
 if full_mode:
  for row in rows:stream_writer.writerow(row);json_stream.write(json.dumps(row,separators=(',',':'))+'\n')
  rows.clear();csv_stream.flush();json_stream.flush()
if full_mode:csv_stream.close();json_stream.close()
summary={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'instrument_sha256':hashlib.sha256((Path(__file__).parent/'body_contact_instrument.py').read_bytes()).hexdigest(),'frames':frames,'rows':len(rows),'remote_or_prop_failures':len(fail),'topology_or_landmark_failures':[r for r in topology if r['nonmanifold_edges'] or r['polygon_nonmanifold_edges'] or r['components']!=1 or r['boolean_modifiers'] or r['actual_wrist_gap']>EPS or r['wrist_inside_depth']<=EPS or r['MCP_inside_depth']<=EPS],'shoulder_detachments':[r for r in attachments if not r['attached']],'grip_contact_band_failures':[r for r in grips if not r['within_contact_band']],'epsilon':EPS,'inventory':inventory,'scope':'Actual evaluated modeled outer meshes at listed poses; construction unions reported separately. No unmodeled anatomy certification.'}
summary['rows']=total_rows;summary['audit_source_sha256']=audit_source_hash;summary['metrics_schema']=2;summary['construction_union_scope']='Only explicitly authored continuous garment joins; nonadjacent body parts and independent props remain hard gates. No all-skin/disjoint internal triangle claim.'
metrics=rows if not full_mode else {'format':'gzip JSON Lines','path':str(Q/'metrics-full.jsonl.gz'),'rows':total_rows,'sha256':hashlib.sha256((Q/'metrics-full.jsonl.gz').read_bytes()).hexdigest(),'csv_path':str(Q/'metrics.csv.gz'),'csv_sha256':hashlib.sha256((Q/'metrics.csv.gz').read_bytes()).hexdigest()}
for name,data in [('summary',summary),('failures',fail),('metrics-full',metrics),('topology-landmarks',topology),('shoulder-attachments',attachments),('actual-grasp-patches',grips),('parity-winding-resolutions',resolutions),('inventory',inventory)]: (Q/(name+'.json')).write_text(json.dumps(data,indent=2))
if not full_mode:
 with (Q/'metrics.csv').open('w',newline='') as out:
  writer=csv.DictWriter(out,fieldnames=stream_fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
print('COMPLETE_BODY_DONE',len(fail),len(summary['topology_or_landmark_failures']),len(summary['grip_contact_band_failures']),flush=True)
