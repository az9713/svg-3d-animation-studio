"""384-frame evaluated world-surface contacts. Read-only with respect to native scene."""
import bpy, json, math, hashlib, sys
from pathlib import Path
from mathutils import Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_solids_r4 import SurfaceTree as BVHTree
from collections import Counter
D=Path(__file__).resolve().parent; S=bpy.context.scene; O=bpy.data.objects
names=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner']
def descendants(root):
    return [root]+list(root.children_recursive)
sets={name:[o for o in descendants(O[name+' locomotion']) if o.type in {'MESH','CURVE','SURFACE','FONT'}] for name in names}
chair=[o for o in descendants(O['Wheelchair grounded chassis']) if o.type in {'MESH','CURVE','SURFACE','FONT'}]
# These actors use rigid parent transforms, not deforming meshes. Cache only local
# evaluated topology; each frame still applies every object's evaluated world matrix.
S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();cache={};closed={}
for o in sum(sets.values(),[])+chair:
    e=o.evaluated_get(dg);m=e.to_mesh()
    m.calc_loop_triangles();polys=[tuple(t.vertices)for t in m.loop_triangles];edges=Counter(tuple(sorted((a,b)))for poly in polys for a,b in zip(poly,poly[1:]+poly[:1]));closed[o.name]=all(v==2 for v in edges.values());cache[o.name]=([v.co.copy() for v in m.vertices],polys);e.to_mesh_clear()
def tree(objects,dg):
    vs=[]; fs=[]; owners=[]
    for o in objects:
        e=o.evaluated_get(dg); coords,polys=cache[o.name]
        off=len(vs); vs.extend(e.matrix_world@v for v in coords)
        fs.extend(tuple(off+i for i in p) for p in polys)
        owners.extend([o.name]*len(polys))
    bounds=([min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)])
    return BVHTree.FromPolygons(vs,fs,all_triangles=True),owners,vs,bounds
def bounds_overlap(a,b):
    return all(a[0][i]<=b[1][i] and b[0][i]<=a[1][i] for i in range(3))
local_boxes={}
for name,(coords,_) in cache.items():
 lo=[min(v[i] for v in coords) for i in range(3)];hi=[max(v[i] for v in coords) for i in range(3)]
 local_boxes[name]=[Vector((x,y,z)) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]]]
def broad_bounds(objects,dg):
 pts=[o.evaluated_get(dg).matrix_world@p for o in objects for p in local_boxes[o.name]]
 return ([min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)])
def inside(point,tr):
 return tr.contains(point)
part_bounds_cache={};part_tree_cache={}
def partbounds(o):
 if o.name not in part_bounds_cache:part_bounds_cache[o.name]=broad_bounds([o],dg)
 return part_bounds_cache[o.name]
def parttree(o):
 if o.name not in part_tree_cache:part_tree_cache[o.name]=tree([o],dg)[0]
 return part_tree_cache[o.name]
def containment(aa,bb):
 for a in aa:
  ba=partbounds(a)
  for b in bb:
   bc=partbounds(b)
   for src,dst,x,y in [(a,b,ba,bc),(b,a,bc,ba)]:
    if not closed[dst.name]or not all(y[0][i]<=x[0][i]and x[1][i]<=y[1][i]for i in range(3)):continue
    witness=src.evaluated_get(dg).matrix_world@cache[src.name][0][0]
    if inside(witness,parttree(dst)):return {'inside_part':src.name,'containing_part':dst.name,'actual_mesh_vertex_world_m':list(witness)}
 return None
class LazyTrees(dict):
 def __missing__(self,n):
  value=tree(sets[n],dg);self[n]=value;return value
ct=tree(chair,dg)
closest_chair_distance=99.;closest_girl=[];overlaps=[]; chair_overlaps=[]; near_chair=[]; previous={}; max_step={n:0. for n in names}; max_rot={n:0. for n in names}
control='--control-r3' in sys.argv
plan=json.loads((D/'checks/planted-gait-plan.json').read_text())
times=list(range(1,385)) if control else sorted(set([1+j*.25 for j in range(1533)]+[r['frame']for r in plan]))
quick='--quick'in sys.argv
if quick:times=[1,138,149,154,160,165,169.75,175,179.75,180.625,185.5,190,192,200,220,245.25,254,272,273,288.75,290,323.5,350,362.25,370.125,384]
for f in times:
    S.frame_set(int(f),subframe=f%1); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    part_bounds_cache.clear();part_tree_cache.clear()
    bounds={n:broad_bounds(obs,dg) for n,obs in sets.items()};trees=LazyTrees()
    if f%1==0 and (O['Child 3 locomotion'].matrix_world.translation-O['Girl red coat locomotion'].matrix_world.translation).length<2.5:
        nearest=min((trees['Girl red coat'][0].find_nearest(v)[3] for v in trees['Child 3'][2]),default=99.)
        closest_girl.append({'frame':f,'distance_m':nearest})
    for i,n in enumerate(names):
        r=O[n+' locomotion']; p=r.matrix_world.translation.copy(); q=r.matrix_world.to_quaternion()
        if n in previous:
            pp,pq=previous[n]; max_step[n]=max(max_step[n],(p-pp).length)
            max_rot[n]=max(max_rot[n],math.degrees(min(pq.rotation_difference(q).angle,2*math.pi-pq.rotation_difference(q).angle)))
        previous[n]=(p,q)
        for nn in names[i+1:]:
            if not bounds_overlap(bounds[n],bounds[nn]):continue
            hits=trees[n][0].overlap(trees[nn][0])
            if hits:
                pairs=sorted(set((trees[n][1][a],trees[nn][1][b]) for a,b in hits))
                overlaps.append({'frame':f,'actors':[n,nn],'surface_pairs':pairs,'triangle_pairs':len(hits)})
            else:
                contained=containment(sets[n],sets[nn])
                if contained:overlaps.append({'frame':f,'actors':[n,nn],'solid_containment':contained})
        if n!='Girl red coat':
            if bounds_overlap(bounds[n],ct[3]):
                hits=trees[n][0].overlap(ct[0])
                if hits:chair_overlaps.append({'frame':f,'actor':n,'surface_pairs':sorted(set((trees[n][1][a],ct[1][b]) for a,b in hits))})
                else:
                    contained=containment(sets[n],chair)
                    if contained:chair_overlaps.append({'frame':f,'actor':n,'solid_containment':contained})
            lower=math.sqrt(sum(max(ct[3][0][i]-bounds[n][1][i],bounds[n][0][i]-ct[3][1][i],0)**2 for i in range(3)))
            if lower<closest_chair_distance:
                nearest=min((ct[0].find_nearest(v)[3] for v in trees[n][2]),default=99.)
                if nearest<closest_chair_distance:
                    closest_chair_distance=nearest;near_chair.append({'frame':f,'actor':n,'distance_m':nearest})
    if f%48==0:print('CONTACT_FRAME',f,'actor_events',len(overlaps),'chair_events',len(chair_overlaps),flush=True)
report={'frames':384,'evaluated_times':len(times),'mode':('targeted quick'if quick else 'negative control'if control else 'full'),'subframe_grid':('targeted prior failures'if quick else 'integer negative control' if control else 'quarter frames1-384 plus every authored support boundary'),'fps':S.render.fps,'duration_seconds':384/S.render.fps,'actors':names,
 'scope':'Evaluated Blender meshes and curves in world space, modifiers included; all descendants including hands, shoes and Guide pennant. Conservative evaluated-local-box-corner world AABB broadphase; lazy exact world BVH narrowphase, no root-distance exclusion for actor pairs. Local evaluated topology cached for rigid parent-animated objects; every frame applies current evaluated world matrices. Static wheelchair BVH. Global sampled actor-vertex/chair distance uses a conservative AABB distance lower bound to skip only samples that cannot improve the current minimum; it is not triangle-to-triangle or continuous clearance. Surface crossing plus individual closed-part solid containment by actual mesh vertex ray parity when no surfaces cross. Open target curves have no containment claim. Not dynamics or continuous swept geometry. Chair tested against four walking actors and Cleaner; seated girl-chair internal joins excluded and her arm/chair contacts tested separately by arm_self_contacts_r4.py.',
 'mesh_objects_per_actor':{n:len(v) for n,v in sets.items()},'wheelchair_objects':len(chair),
 'closest_child3_girl_sample':min(closest_girl,key=lambda x:x['distance_m']) if closest_girl else None,'overlaps':overlaps,'wheelchair_overlaps':chair_overlaps,'closest_wheelchair_sample':min(near_chair,key=lambda x:x['distance_m']) if near_chair else None,
 'maximum_root_displacement_per_evaluation_interval_m':max_step,'maximum_root_rotation_per_evaluation_interval_degrees':max_rot,
 'scene_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
 'passed':not overlaps and not chair_overlaps}
(D/('checks/actor-contact-control-r3-r4audit.json' if control else 'checks/actor-contact-quick-r4.json' if quick else 'checks/actor-contact-r4.json')).write_text(json.dumps(report,indent=2))
print('CONTACT_RESULT',len(overlaps),len(chair_overlaps),report['closest_wheelchair_sample'],flush=True)
