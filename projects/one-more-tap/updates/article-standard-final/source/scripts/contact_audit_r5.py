import bpy,json,sys,math,runpy,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;TOL=.0001

def under(o,parent):
 while o:
  if o==parent:return True
  o=o.parent
 return False

objects=[o for o in bpy.data.objects if o.type in ['MESH','CURVE','FONT']]
data={};deformed={o.name for o in objects if o.type=='MESH' and (o.data.shape_keys or any(m.type=='ARMATURE' for m in o.modifiers))};sample_cache={}
def refresh_geometry():
 sample_cache.clear()
 for o in objects:
  if o.name not in data and o.name not in deformed:
   e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();data[o.name]=([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
def current_data(o):
 if o.name not in deformed:return data[o.name]
 if o.name not in sample_cache:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();sample_cache[o.name]=([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
 return sample_cache[o.name]
refresh_geometry()

def world(o,shift=0):return [o.matrix_world@v-Vector((0,0,shift)) for v in current_data(o)[0]]
def tree(o,shift=0):return BVHTree.FromPolygons(world(o,shift),current_data(o)[1])
def limits(o):
 v=[o.matrix_world@Vector(p) for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box];return tuple(min(p[i] for p in v) for i in range(3)),tuple(max(p[i] for p in v) for i in range(3))
def overlap_bounds(a,b):return all(a[1][i]>b[0][i] and b[1][i]>a[0][i] for i in range(3))
def combine(obs,shift=0):
 verts=[];faces=[]
 for o in obs:
  k=len(verts);verts.extend(world(o,shift));faces.extend([tuple(k+i for i in f) for f in current_data(o)[1]])
 return BVHTree.FromPolygons(verts,faces)

floors=[o for o in objects if o.name.startswith('Fixed stage plank')]
ladder=[o for o in objects if o.name.startswith('Hatch ladder')]
rungs=[o for o in ladder if 'rung' in o.name];rails=[o for o in ladder if 'rail' in o.name]
head=bpy.data.objects['JO expressive head'];headparts=[o for o in objects if under(o,head)]
actors=[o for o in objects if o.name.startswith(('JO ','ADA ')) or o.name in ['Silver hammer head','Ash hammer handle','Ash hammer seated tenon','Hammer retention wedge']]
hands=[bpy.data.objects[a+' glove'+str(s)] for a in ['ADA','JO'] for s in [-1,1]]
handparts={o.name:next((h for h in hands if under(o,h)),None) for o in actors}
S.frame_set(248);bpy.context.view_layer.update();deck=combine(floors,TOL);laddertrees={o.name:tree(o,TOL if 'rung' in o.name else 0) for o in ladder}
static_bounds={o.name:limits(o) for o in floors+ladder}
errors=[];allowed=[];support=[];grip=[];hammer=[];last={};motion=[]
for half in range(2*248,2*345):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();refresh_geometry();hatch=bpy.data.objects['Hatch lid'];ht=tree(hatch);hb=limits(hatch)
 for o in actors:
  ob=limits(o);ot=None
  if any(overlap_bounds(ob,static_bounds[x.name]) for x in floors):
   ot=tree(o)
   if deck.overlap(ot):errors.append(dict(frame=f,actor_part=o.name,obstacle='fixed deck'))
  if overlap_bounds(ob,hb):
   ot=ot or tree(o)
   if ht.overlap(ot):errors.append(dict(frame=f,actor_part=o.name,obstacle='hatch lid'))
  if o.name.startswith('JO ') or o.name in ['Silver hammer head','Ash hammer handle','Ash hammer seated tenon','Hammer retention wedge']:
   for lo in ladder:
    if not overlap_bounds(ob,static_bounds[lo.name]):continue
    ot=ot or tree(o)
    if not laddertrees[lo.name].overlap(ot):continue
    errors.append(dict(frame=f,actor_part=o.name,obstacle=lo.name))
 # At least one JO sole must have a real horizontal contact patch on the lower floor, a rung or deck.
 frame_support=[]
 for side in [-1,1]:
  plate=bpy.data.objects['JO silver tap plate'+str(side)];p=plate.matrix_world.translation.copy();bottom=limits(plate)[0][2];hits=[]
  if abs(bottom+2.65)<.001:hits.append('understage floor')
  for rung in rungs:
   top=static_bounds[rung.name][1][2];pt=Vector((p.x,1.05,top));local=plate.matrix_world.inverted()@pt
   if abs(bottom-top)<.001 and abs(local.x)<.12 and abs(local.y)<.20:hits.append(rung.name)
  for floor in floors:
   low,high=static_bounds[floor.name]
   if abs(bottom)<.001 and low[0]<=p.x<=high[0] and low[1]<=p.y<=high[1]:hits.append('fixed deck')
  if side in last:
   prev,q=last[side];dist=(p-q).length;motion.append(dict(from_frame=prev,to_frame=f,side=side,distance_m=dist,elapsed_s=1/48,speed_m_per_s=dist*48,contact=hits))
  last[side]=(f,p)
  if hits:frame_support.append(dict(side=side,surfaces=hits,sole_bottom_z=bottom))
 support.append(dict(frame=f,planted=frame_support))
 if not frame_support:errors.append(dict(frame=f,actor_part='JO both soles',obstacle='no supporting surface'))
 if 254<=f<=258:
  knob=bpy.data.objects['Hatch pull knob'];kt=tree(knob);distances=[]
  for o in actors:
   if handparts[o.name]!=bpy.data.objects['ADA glove1']:continue
   for v in world(o):
    near=kt.find_nearest(v)
    if near:distances.append(near[3])
  grip.append(dict(frame=f,minimum_glove_vertex_to_knob_surface_m=min(distances)))
 if half%8==0:print('CONTACT_PROGRESS',f,flush=True)
# Hammer/head-only loop does not query hands; skip unrelated hand construction evaluation.
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False
# Hammer checks include every actual mesh/curve beneath the same head control, not a name whitelist.
for half in range(2,2*384+1):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();refresh_geometry();h=bpy.data.objects['Silver hammer head'];hb=limits(h);ht=None
 for o in headparts:
  if overlap_bounds(hb,limits(o)):
   ht=ht or tree(h)
   if ht.overlap(tree(o)):hammer.append(dict(frame=f,part=o.name))
report=dict(native_sha256=hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),build_source_sha256=hashlib.sha256((D/'scripts'/'build.py').read_bytes()).hexdigest(),recurring_character_roots=[o.name for o in bpy.data.objects if o.name.endswith('MASTER')],external_images=[im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file],revision='r5',fps=24,duration_s=16,frames=384,contact_tolerance_m=TOL,transition_samples=len(support),transition_range_frames=[248,344.5],actor_part_count=len(actors),head_collision_part_names=[o.name for o in headparts],errors=errors,rail_contact_exemptions=[],planted_support=support,glove_knob_contact=grip,hammer_head_intersections=hammer,maximum_shoe_motion=max(motion,key=lambda x:x['speed_m_per_s']),shoe_motion_limit_m_per_s=5.0,limits='Half-frame authored geometry audit. No hand/rail penetration exemption is permitted. This is not dynamic simulation or continuous collision proof, and whole-body self-contact is not certified.')
assert set(report['recurring_character_roots'])=={'ADA MASTER','JO MASTER'}
assert not report['external_images']
report['passed']=not errors and not hammer and max(x['minimum_glove_vertex_to_knob_surface_m'] for x in grip)<.02 and report['maximum_shoe_motion']['speed_m_per_s']<=5.0
(D/'checks'/'contact-audit-r5.json').write_text(json.dumps(report,indent=2));print('CONTACT_AUDIT',json.dumps(dict(passed=report['passed'],errors=len(errors),hammer=len(hammer),worst=report['maximum_shoe_motion'])),flush=True)
assert report['passed'],report['errors'][:30]
