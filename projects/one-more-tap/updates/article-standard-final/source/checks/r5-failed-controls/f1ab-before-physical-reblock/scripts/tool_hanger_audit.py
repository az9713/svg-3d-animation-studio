import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];tag=args[0] if args else 'current'
def geom(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];faces=[tuple(p.vertices) for p in m.polygons];t=BVHTree.FromPolygons(v,faces);e.to_mesh_clear();return v,t
required=['JO tool hanger bridge','JO tool hanger mounting link','JO hammer belt loop','JO waistband'];missing=[n for n in required if n not in bpy.data.objects];rows=[];contact=[];leg_errors=[]
if not missing:
 for f in [1,280,356]:
  S.frame_set(f);bpy.context.view_layer.update();ts={n:geom(bpy.data.objects[n])[1] for n in required};rows.append(dict(frame=f,bridge_to_belt_join=bool(ts[required[0]].overlap(ts['JO waistband'])),bridge_to_link_join=bool(ts[required[0]].overlap(ts[required[1]])),link_to_ring_join=bool(ts[required[1]].overlap(ts[required[2]]))))
 for half in range(2*258,2*330+1):
  f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();rv,rt=geom(bpy.data.objects['JO hammer belt loop']);hv,ht=geom(bpy.data.objects['Silver hammer head']);sv,st=geom(bpy.data.objects['Ash hammer handle']);gap=min(ht.find_nearest(p)[3] for p in rv);contact.append(dict(frame=f,hammer_head_to_ring_gap_m=gap,head_bottom_z_m=min(v.z for v in hv),ring_top_z_m=max(v.z for v in rv),shaft_ring_surface_intersection=bool(rt.overlap(st))))
 for half in range(2*258,2*384+1):
  f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();tools={n:geom(bpy.data.objects[n])[1] for n in ['Silver hammer head','Ash hammer handle']}
  for name in ['JO thigh-1','JO thigh1','JO shin-1','JO shin1']:
   lt=geom(bpy.data.objects[name])[1]
   for tool,t in tools.items():
    if t.overlap(lt):leg_errors.append(dict(frame=f,tool=tool,leg_part=name))
r=dict(missing_parts=missing,attachment_samples=rows,stowed_support_samples=contact,tool_leg_surface_intersections=leg_errors,maximum_stowed_head_ring_gap_m=max([x['hammer_head_to_ring_gap_m'] for x in contact]+[0]),scope='Physical belt bridge/link/ring joins, hanging head support and shaft aperture while stowed, plus tool/leg surfaces through curtain call. Hand/hammer volumetric fit remains separate visual review.')
r['passed']=not missing and all(all(x[k] for k in ['bridge_to_belt_join','bridge_to_link_join','link_to_ring_join']) for x in rows) and r['maximum_stowed_head_ring_gap_m']<.001 and not any(x['shaft_ring_surface_intersection'] for x in contact) and not leg_errors
(D/'checks'/('tool-hanger-r4-'+tag+'.json')).write_text(json.dumps(r,indent=2));print('TOOL_HANGER_AUDIT',tag,r['passed'],'missing',missing,'join',rows,'gap',r['maximum_stowed_head_ring_gap_m'],'tool_leg',len(leg_errors),flush=True)
if tag=='current':assert r['passed'],dict(missing=missing,joins=rows,gap=r['maximum_stowed_head_ring_gap_m'],tool_leg=leg_errors[:20])
