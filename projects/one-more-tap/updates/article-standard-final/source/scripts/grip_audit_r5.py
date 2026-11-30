import bpy,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];tag=args[0] if args else 'current'

def under(o,parent):
 while o:
  if o==parent:return True
  o=o.parent
 return False

def geom(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];faces=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return v,BVHTree.FromPolygons(v,faces)

def inside(p,tree,bounds):
 if any(p[i]<bounds[0][i] or p[i]>bounds[1][i] for i in range(3)):return False
 direction=Vector((1,.037,.019)).normalized();point=p.copy();hits=0
 for i in range(16):
  hit,normal,index,distance=tree.ray_cast(point,direction,100)
  if hit is None:break
  hits+=1;point=hit+direction*.000001
 return hits%2==1
rows=[];proximity=[]
for half in range(2*258,2*305):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for side in [-1,1]:
  hand=bpy.data.objects['JO glove'+str(side)];rail=bpy.data.objects['Hatch ladder rail.001' if side<0 else 'Hatch ladder rail'];rv,rt=geom(rail);rail_bounds=([min(p[i] for p in rv) for i in range(3)],[max(p[i] for p in rv) for i in range(3)])
  hand_gaps=[]
  for o in bpy.data.objects:
   if o.type not in ['MESH','CURVE'] or o.get('construction_helper',False) or not under(o,hand):continue
   vertices,t=geom(o);pair=bool(rt.overlap(t));depths=[];gaps=[]
   for p in vertices:
    near=rt.find_nearest(p)
    if not near:continue
    gaps.append(near[3])
    if inside(p,rt,rail_bounds):depths.append(near[3])
   hand_gaps.extend(gaps)
   if pair or depths:rows.append(dict(frame=f,hand_part=o.name,rail=rail.name,mesh_surface_intersection=pair,embedded_vertices=len(depths),maximum_penetration_m=max(depths,default=0),minimum_surface_gap_m=min(gaps,default=None)))
  proximity.append(dict(frame=f,side=side,minimum_assigned_rail_gap_m=min(hand_gaps)))
report=dict(native_sha256=hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),contact_band_m=.002,penetration_tolerance_m=.0001,proximity=proximity,method='Evaluated mesh/curve vertices; closed-rail BVH ray parity with exact AABB exterior rejection for interior vertices and nearest-surface distances; explicit hand/assigned-rail surface intersections. This replaces the broad center-distance exemption for judging rail grips.',sample_range_frames=[258,304.5],rows=rows,maximum_penetration_m=max([r['maximum_penetration_m'] for r in rows]+[0]),surface_intersection_pairs=sum(r['mesh_surface_intersection'] for r in rows))
active=[p['minimum_assigned_rail_gap_m'] for p in proximity if 264<=p['frame']<=296];report['active_brace_range_frames']=[264,296];report['minimum_active_contact_gap_m']=min(active);report['maximum_active_contact_gap_m']=max(active)
report['passed']=max(active)<=.002 and not any(r['maximum_penetration_m']>.0001 for r in rows) and not any(r['mesh_surface_intersection'] for r in rows)
(D/'checks'/('rail-grip-audit-r5.json' if tag=='current' else 'rail-grip-audit-r5-'+tag+'.json')).write_text(json.dumps(report,indent=2));print('RAIL_GRIP_AUDIT',json.dumps({k:v for k,v in report.items() if k not in ['rows','proximity']}),flush=True)

if tag=='current':assert report['passed'],report
