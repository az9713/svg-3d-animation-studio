"""Independent nonconvex grasp solid tests. No live Boolean, no marker shortcut."""
import bpy,json,hashlib,math,sys
from pathlib import Path
from collections import Counter
from mathutils import Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_solids_r4 import SurfaceTree as BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;cache={}
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());times=sorted(set([1+j*.125 for j in range(3065)]+[r['frame'] for r in plan]));times=[1,175,370.125,384] if '--quick'in args else times
def data(ob):
 if ob.name not in cache:
  e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();vs=[v.co.copy() for v in m.vertices];ts=[tuple(t.vertices) for t in m.loop_triangles];edges=Counter(tuple(sorted((a,b))) for t in ts for a,b in zip(t,t[1:]+t[:1]));cache[ob.name]=(vs,ts,all(v==2 for v in edges.values()));e.to_mesh_clear()
 return cache[ob.name]
def tree(ob):
 vs,ts,_=data(ob);return BVHTree.FromPolygons([ob.matrix_world@v for v in vs],ts,all_triangles=True)
def inside(point,tr):
 return tr.contains(point)
rows=[];fail=[];maxima={};topology={};prop_limb=[]
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for actor,propname in [('Guide','Blue pennant staff'),('Cleaner','Positive mirror locking knob')]:
  suffix='left' if actor=='Cleaner' else 'right';wrist=O[actor+' wrist '+suffix];arm=O[actor+' '+suffix+' arm bank'];palm=next(o for o in wrist.children if o.name.startswith(actor+' hand'));prop=O[propname];pt=tree(prop);ht=tree(palm);hv,_,closed=data(palm);pv,_,pclosed=data(prop);topology[palm.name]={'closed_two_manifold':closed,'grasp':palm.get('grasp_kind'),'vertices':len(hv)}
  hp=[palm.matrix_world@v for v in hv];pp=[prop.matrix_world@v for v in pv];pairs=ht.overlap(pt);contain_hand=inside(hp[0],pt);contain_prop=inside(pp[0],ht)
  gap=min((p-pt.find_nearest(p)[0]).length for p in hp);row={'actor':actor,'frame':f,'palm':palm.name,'prop':prop.name,'surface_gap_m':gap,'actual_triangle_pairs':len(pairs),'hand_vertex_inside_prop':contain_hand,'prop_vertex_inside_hand_solid':contain_prop,'closed':closed and pclosed};rows.append(row)
  if gap>maxima.get(actor,{}).get('surface_gap_m',-1):maxima[actor]=row
  if pairs or contain_hand or contain_prop or not row['closed'] or gap>.001:fail.append(row)
  # Intended contact belongs to the hollow hand only. A staff or knob crossing
  # a remote sleeve is always an independent failure.
  for ob in arm.children_recursive:
   if not ob.name.startswith(actor+' coat sleeve') and not ob.name.startswith(actor+' forearm sleeve'):continue
   ot=tree(ob);hits=ot.overlap(pt)
   if hits:prop_limb.append({'actor':actor,'frame':f,'limb':ob.name,'prop':prop.name,'triangle_pairs':len(hits)})
 if f%48==0:print('GRASP_SOLID_FRAME',f,len(fail),len(prop_limb),flush=True)
# Instrument controls use native meshes in an unsaved diagnostic copy.
S.frame_set(1);bpy.context.view_layer.update();hand=next(o for o in O['Guide wrist right'].children if o.name.startswith('Guide hand'));staff=O['Blue pennant staff'];ht=tree(hand);st=tree(staff);valid_no_cross=not ht.overlap(st) and not inside(staff.matrix_world@data(staff)[0][0],ht)
mat=staff.matrix_world.copy();m=mat.copy();m.translation+=hand.matrix_world.to_3x3()@Vector((.035,0,0));staff.matrix_world=m;bpy.context.view_layer.update();cross=bool(ht.overlap(tree(staff)));staff.matrix_world=mat;bpy.context.view_layer.update();assert cross,'Known actual channel wall crossing not detected'
release_controls={}
for actor,suffix,propname in [('Guide','right','Blue pennant staff'),('Cleaner','left','Positive mirror locking knob')]:
 wrist=O[actor+' wrist '+suffix];hand=next(o for o in wrist.children if o.name.startswith(actor+' hand'));prop=O[propname];original=prop.matrix_world.copy();shape=hand.data.shape_keys.key_blocks['Open grip'];control={}
 for opened in [False,True]:
  shape.value=1 if opened else 0;bpy.context.view_layer.update();cache.pop(hand.name,None);ht=tree(hand);hit_times=[]
  for j in range(13):
   delta=j*.010;m=original.copy();m.translation+=hand.matrix_world.to_3x3()@Vector((0,-delta,0));prop.matrix_world=m;bpy.context.view_layer.update();pt=tree(prop)
   if ht.overlap(pt):hit_times.append(delta)
  control['open_release_crossings_local_m'if opened else 'closed_release_crossings_local_m']=hit_times
  prop.matrix_world=original
 shape.value=0;bpy.context.view_layer.update();cache.pop(hand.name,None);control['passed']=bool(control['closed_release_crossings_local_m'])and not control['open_release_crossings_local_m'];release_controls[actor]=control
# Containment and edge crossing controls are exact cubes, independent of film.
verts=[Vector((x,y,z)) for x in [-1,1] for y in [-1,1] for z in [-1,1]];faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];ct=BVHTree.FromPolygons(verts,faces);assert inside(Vector((0,0,0)),ct) and not inside(Vector((2,0,0)),ct)
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'grasp_topology':topology,'worst_surface_gaps':maxima,'grasp_failures':fail,'prop_nonhand_limb_contacts':prop_limb,'instrument_controls':{'native_grasp_no_crossing':valid_no_cross,'deliberate_native_staff_channel_wall_crossing_detected':cross,'closed_cube_containment_detected':True,'exterior_point_correct':True,'explicit_closed_open_release_geometry':release_controls},'passed':not fail and not prop_limb and valid_no_cross and all(c['passed']for c in release_controls.values()),'scope':'Actual evaluated triangulated closed mitten skin with real nonconvex cavity. Every eighth frame plus authored support times. Exact hand/prop surface intersection, nearest actual hand vertex to actual prop surface, and closed-solid double-precision winding when surfaces do not intersect. Staff and knob vs upper/forearm sleeves independently tested. Initial closed holds are present from frame1; no approach, release, or handoff occurs in this story. Explicit Open grip pose asset tested in an unsaved native diagnostics copy: closed fingers block a13-position release path, open fingers clear it. These deliberate prop translations are instrument/asset controls, not events claimed to occur in the movie. Wipe contact remains separate. Finite temporal sampling is not a continuous swept-volume proof.'}
out=D/('checks/grasp-solids-quick-r4.json' if '--quick'in args else 'checks/grasp-solids-r4.json');out.write_text(json.dumps(report,indent=2));print('GRASP_SOLIDS_DONE',len(fail),len(prop_limb),flush=True)
