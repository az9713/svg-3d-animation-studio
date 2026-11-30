"""Read-only exact native palm/prop surfaces; independent wrist and finger checks."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());times=sorted(set([1+j*.125 for j in range(3065)]+[r['frame'] for r in plan]));cache={};rows=[];bad=[];maxgap={};intersections=[];penetrations=[]
def data(ob):
 if ob.name not in cache:
  e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();cache[ob.name]=([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
 return cache[ob.name]
def tree(ob):
 vs,fs=data(ob);return BVHTree.FromPolygons([ob.matrix_world@v for v in vs],fs)
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();hi=O['Mirror tilt around real trunnion'];up=next(o for o in hi.children if o.name.startswith('Mirror bronze upright') and o.location.x>0)
 for actor,suffix,prop in [('Guide','right',O['Blue pennant staff']),('Cleaner','right',O['Positive mirror locking knob']),('Cleaner','left',up)]:
  wrist=O[actor+' wrist '+suffix];elbow=O[actor+' elbow '+suffix];palm=next(o for o in wrist.children if o.name.startswith(actor+' hand'));pt=palm.matrix_world@Vector((0,-1,0));gt=tree(prop);nearest=gt.find_nearest(pt);gap=(pt-nearest[0]).length;key=actor+' '+suffix
  fore=(wrist.matrix_world.translation-elbow.matrix_world.translation).normalized();hand=(palm.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();angle=math.degrees(math.acos(max(-1,min(1,fore.dot(hand)))))
  row={'actor':actor,'side':suffix,'frame':f,'prop':prop.name,'palm_surface_world_m':list(pt),'prop_nearest_surface_world_m':list(nearest[0]),'gap_m':gap,'wrist_longitudinal_deviation_deg':angle,'palm_prop_triangle_pairs':len(tree(palm).overlap(gt))}
  fingers=[o for o in wrist.children if o.name.startswith(actor+' finger')];row['finger_prop_triangle_pairs']=sum(len(tree(ob).overlap(gt)) for ob in fingers)
  if gap>maxgap.get(key,{}).get('gap_m',-1):maxgap[key]=row
  normal=nearest[1].normalized();plane=nearest[0]
  plane_min=min(((ob.matrix_world@v-plane).dot(normal) for ob in [palm]+fingers for v in data(ob)[0]))
  prop_max=max((prop.matrix_world@v-plane).dot(normal) for v in data(prop)[0]);row['minimum_hand_vertex_contact_halfspace_m']=plane_min;row['maximum_prop_vertex_contact_halfspace_m']=prop_max
  if row['palm_prop_triangle_pairs'] or row['finger_prop_triangle_pairs']:
   row['convex_contact_plane_separates_actual_meshes_within_10um']=plane_min>=-.00001 and prop_max<=.00001;intersections.append(row)
   if not row['convex_contact_plane_separates_actual_meshes_within_10um']:penetrations.append(row)
  if gap>.001:bad.append(row)
  if f%24==0:rows.append(row)
 if f%48==0:print('GRIP_SURFACE_FRAME',f,len(bad),len(intersections),flush=True)
r={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'maximum_gap':maxgap,'gap_failures':bad,'surface_intersections':intersections,'samples':rows,'penetration_failures':penetrations,'passed':not bad and not penetrations,'scope':'Actual evaluated palm ellipsoid surface point local-Y, exact evaluated prop nearest surface and palm/each finger versus prop BVH triangles. Every eighth frame plus authored support samples. No palm-center proxy; no intentional-grip penetration exemption. Hand longitudinal axis and visible forearm direction measured separately. Every raw triangle-overlap event is retained. A tangent event passes only when a separating actual prop contact-face plane puts every actual hand vertex outside and every actual convex prop vertex inside within10micrometres numerical precision. Nonseparated intersections remain failures; no grip-specific penetration exemption. Finger/hand joint-internal contacts not audited here.'}
(D/'checks/grip-surfaces-r4.json').write_text(json.dumps(r,indent=2));print('GRIP_SURFACES_DONE',len(bad),len(intersections),flush=True)
