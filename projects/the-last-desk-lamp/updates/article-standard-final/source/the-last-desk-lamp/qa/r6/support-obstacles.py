"""Actual distal foot surfaces against every non-moth native stage/print object."""
import bpy,json,hashlib,math,sys
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent;Q=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def descendants(o):return {o}|{a for c in o.children for a in descendants(c)}
moth=bpy.data.objects['Atlas silkmoth'];family=descendants(moth);book=bpy.data.objects['Open field guide']
feet=[o for o in family if o.name.startswith(('Planted tarsus','Paired terminal tarsal grip','Flexed anatomical ankle'))]
obstacles=[o for o in s.objects if o not in family and o.type in {'MESH','CURVE','FONT'} and not o.hide_render]
supports=[o for o in obstacles if o.name.startswith('Top printed leaf') and o.location.x>0]
assert len(supports)==1
cache={}
for o in feet+obstacles:
    ev=o.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();cache[o.name]=(np.array([v.co[:] for v in me.vertices]),[tuple(t.vertices) for t in me.loop_triangles]);ev.to_mesh_clear()
def world(o):
    a=np.array(o.matrix_world);return cache[o.name][0]@a[:3,:3].T+a[:3,3]
def bvh(o,vs):return BVHTree.FromPolygons([Vector(v) for v in vs],cache[o.name][1],all_triangles=True,epsilon=0)
def bounds(v):return v.min(0),v.max(0)
def intersects(a,b):return bool(np.all(a[0]<=b[1]) and np.all(b[0]<=a[1]))
def moving(o):
    while o:
        if o.animation_data and o.animation_data.action:return True
        o=o.parent
    return False
def inside(p,tree):
    votes=[]
    for direction in [Vector((1,.137,.219)).normalized(),Vector((.173,1,.317)).normalized(),Vector((.231,.157,1)).normalized()]:
        q=Vector(p);count=0
        for k in range(80):
            hit=tree.ray_cast(q,direction,100)
            if hit[0] is None:break
            q=hit[0]+direction*1e-6;count+=1
        votes.append(bool(count%2))
    return sum(votes)>=2
footvs={o.name:world(o) for o in feet};footbounds={n:bounds(v) for n,v in footvs.items()};footbvhs={o.name:bvh(o,footvs[o.name]) for o in feet}
static=[o for o in obstacles if not moving(o) and o not in supports];dynamic=[o for o in obstacles if moving(o) and o not in supports]
collisions=[];broadpairs=0
def check(objs,time):
    global broadpairs
    for o in objs:
        vs=world(o)
        if not len(vs):continue
        bb=bounds(vs);tree=None
        for foot in feet:
            if not intersects(footbounds[foot.name],bb):continue
            broadpairs+=1
            if tree is None:tree=bvh(o,vs)
            pairs=footbvhs[foot.name].overlap(tree)
            containment=False
            if not pairs:
                fv=footvs[foot.name]
                # Full containment cannot hide behind a triangle-crossing test.
                containment=inside(fv.mean(0),tree)
            if pairs or containment:collisions.append({'time':time,'foot':foot.name,'obstacle':o.name,'triangle_pairs':len(pairs),'containment':containment})
check(static,1)
inv=np.array(book.matrix_world.inverted());leaf=world(supports[0])@inv[:3,:3].T+inv[:3,3];top=float(leaf[:,2].max());min_gap=1e9
for o in feet:
    points=footvs[o.name]@inv[:3,:3].T+inv[:3,3];min_gap=min(min_gap,float(points[:,2].min())-top)
    assert points[:,0].min()>.025 and points[:,0].max()<1.855 and points[:,1].min()>.02 and points[:,1].max()<2.02
for n in range(575):
    t=1+n/2;s.frame_set(math.floor(t),subframe=t%1);bpy.context.view_layer.update();check(dynamic,t)
control='--control' in sys.argv
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'known_bad_control':control,'distal_foot_objects':[o.name for o in feet],'actual_static_obstacles':[o.name for o in static],'actual_dynamic_obstacles':[o.name for o in dynamic],'dynamic_times':575,'static_reason':'Feet and every static obstacle inherit fixed book/world transforms; evaluated surfaces queried once. Dynamic native lamp/stage parts queried at every integer/half-frame.','support':{'object':supports[0].name,'actual_evaluated_top_booklocal_z':top,'min_foot_vertex_to_actual_leaf_top':min_gap,'finite_top_region_checked':True,'construction':'True flat ink is page pigment, adding no separate surface or collider.'},'actual_non_support_intersections':collisions,'broadphase_candidate_pairs':broadpairs,'test':'Actual evaluated triangle intersections, with containment fallback, epsilon0. Leaf sole contact is measured separately, numerical tolerance1e-7. No raised print/detail object is exempted.'}
out=Q/('known-bad-support-control.json' if control else 'support-obstacles.json');out.write_text(json.dumps(report,indent=2));print('NATIVE',report['native_sha256'],'STATIC',len(static),'DYNAMIC',len(dynamic),'COLLISIONS',collisions,'SUPPORT_GAP',min_gap)
if control:assert len([r for r in collisions if r['obstacle']=='Letterpress lines.006'])>=4
else:assert not collisions and min_gap>=-1e-7
