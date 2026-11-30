"""575 native half-frame times. Actual evaluated surfaces, fixed lengths, finite supports."""
import bpy,json,math,hashlib,time
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent;O=Path(__file__).resolve().parent;s=bpy.context.scene
book=bpy.data.objects['Open field guide'];moth=bpy.data.objects['Atlas silkmoth']
def descendants(o):return {o}|{c for child in o.children for c in descendants(child)}
family=descendants(moth);renderables=[o for o in family if o.type in {'MESH','CURVE'}]
cache={}
for o in renderables+[bpy.data.objects['Bell shade with visible ivory lining']]:
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles()
    pts=np.array([v.co[:] for v in me.vertices]);tris=[tuple(t.vertices) for t in me.loop_triangles]
    cache[o.name]=(pts,tris);ev.to_mesh_clear()
def coords(o,inv):
    a=np.array(inv@o.matrix_world);return cache[o.name][0]@a[:3,:3].T+a[:3,3]
def tree(vs,tris):return BVHTree.FromPolygons([Vector(v) for v in vs],tris,all_triangles=True,epsilon=0)
# Instrument controls cover crossing, disjointness and full containment independently.
cube=[(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]
faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
c=BVHTree.FromPolygons(cube,faces);cross=BVHTree.FromPolygons([(0,-2,0),(0,2,0),(0,0,2)],[(0,1,2)])
assert c.overlap(cross)
assert not c.overlap(BVHTree.FromPolygons([(9,9,9),(10,9,9),(9,10,9)],[(0,1,2)]))
def contained(p,bvh):
    # Three nonparallel parity rays avoid edge degeneracy; majority vote.
    votes=[]
    for raw in [(1,.137,.219),(.173,1,.317),(.231,.157,1)]:
        direction=Vector(raw).normalized();q=Vector(p);count=0
        for _ in range(80):
            hit=bvh.ray_cast(q,direction,100)
            if hit[0] is None:break
            count+=1;q=hit[0]+direction*1e-6
        votes.append(count%2==1)
    return sum(votes)>=2
assert contained((0,0,0),c) and not contained((2,2,2),c)
feet=[o for o in renderables if o.name.startswith('Planted tarsus')]
wings=[o for o in renderables if o.name.startswith('Continuous cambered SVG')]
bodyparts=[o for o in renderables if o.name.startswith(('Continuous silk thorax','Tapered six-segment','Shaped shallow','Compound eye','Integrated tapered facial','Central swept','Swept pointed','Lateral long','Anterior collar','Single teal'))]
limbs=[o for o in renderables if o.name.startswith(('Articulated femur','Articulated tibia'))]
shade=bpy.data.objects['Bell shade with visible ivory lining']
rest={};length_err=0;plane=1e9;wingpage=1e9;footgap=0;winglamp=1e9;wingbody_events=[];maxdrift=0
first={};records=[];times=time.time()
for n in range(575):
    frame=1+n/2;s.frame_set(math.floor(frame),subframe=frame%1);bpy.context.view_layer.update();inv=book.matrix_world.inverted();bodyinv=bpy.data.objects['Living thorax weight shift'].matrix_world.inverted()
    for o in limbs:
        # Endpoint centers of the evaluated shaped segment; fixed rest length is
        # measured from the actual ring geometry, not an empty target.
        vs=coords(o,inv);L=float(np.linalg.norm(vs[:12].mean(0)-vs[-12:].mean(0)))
        if n==0:rest[o.name]=L
        length_err=max(length_err,abs(L-rest[o.name]))
    allpoints={o.name:coords(o,inv) for o in renderables}
    plane=min(plane,min(float(v[:,2].min())-.1475 for v in allpoints.values()))
    fs=[]
    for o in feet:
        vs=allpoints[o.name];gap=float(vs[:,2].min())-.1475;footgap=max(footgap,abs(gap))
        # Actual right upper leaf is finite, x=.025..1.855,y=.02..2.02.
        assert vs[:,0].min()>.025 and vs[:,0].max()<1.855 and vs[:,1].min()>.02 and vs[:,1].max()<2.02
        if n==0:first[o.name]=vs.copy()
        maxdrift=max(maxdrift,float(np.abs(vs-first[o.name]).max()))
        fs.append({'name':o.name,'mesh_min_page_gap':gap})
    wvs=[allpoints[o.name] for o in wings];wingpage=min(wingpage,min(float(v[:,2].min())-.1475 for v in wvs))
    # Conservative actual mesh vertical separation implies nonintersection.
    shadevs=coords(shade,inv);allworld=[coords(o,book.matrix_world.inverted())@np.array(book.matrix_world)[:3,:3].T+np.array(book.matrix_world)[:3,3] for o in wings]
    sv=cache[shade.name][0]@np.array(shade.matrix_world)[:3,:3].T+np.array(shade.matrix_world)[:3,3]
    winglamp=min(winglamp,float(sv[:,2].min())-max(float(v[:,2].max()) for v in allworld))
    # Surface intersections in body coordinates, including the entire membrane.
    # Only the small anatomically embedded root box is an intentional union.
    for wing in wings:
        w=coords(wing,bodyinv);wt=tree(w,cache[wing.name][1]);wtri=cache[wing.name][1]
        for part in bodyparts:
            b=coords(part,bodyinv);bt=tree(b,cache[part.name][1]);over=wt.overlap(bt)
            remote=[]
            for wi,bi in over:
                cc=w[list(wtri[wi])].mean(0)
                if not (abs(cc[0])<.205 and -.235<cc[1]<.175 and .13<cc[2]<.37):remote.append(wi)
            if remote:wingbody_events.append({'frame':frame,'wing':wing.name,'part':part.name,'remote_triangle_pairs':len(remote),'example':w[list(wtri[remote[0]])].mean(0).tolist()})
    if n%48==0 or n==574:
        records.append({'frame':frame,'feet':fs});print('PHYSICAL',n+1,'/575',round(time.time()-times,1),'s',flush=True)
report={'native_sha256':hashlib.sha256((D/'scene.blend').read_bytes()).hexdigest(),'times_checked':575,'sampling':'every integer and half-frame from1 through288; not continuous-time proof','rest_lengths_from_evaluated_segment_ring_centers':rest,'max_segment_length_variation':length_err,'min_all_anatomy_page_clearance':plane,'max_actual_tarsal_page_gap':footgap,'max_actual_tarsal_vertex_drift':maxdrift,'min_membrane_page_clearance':wingpage,'min_actual_shade_wing_vertical_clearance':winglamp,'remote_wing_body_surface_intersections':wingbody_events,'construction_union_scope':'Membrane root intersections allowed only |bodylocalX|<.205,-.235<Y<.175,.13<Z<.37. Mantle bases and anterior head/neck tissues overlap continuous thorax. Leg socket adjacent endpoint overlaps are intentional; remote limb self-collision is not yet exhaustively certified.','controls':{'crossing_triangle_detected':True,'disjoint_triangle_rejected':True,'full_containment_detected_by_three_ray_parity':True},'support_records':records,'limitations':['Rigid authored insect motion; no biomechanics.','Whole scene and every fine fiber self-collision are not exhaustively certified.','BVH mesh intersections and material lengths are scoped geometry checks and confer no artistic score.']}
(O/'physical-measurements.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in {'support_records','rest_lengths_from_evaluated_segment_ring_centers','remote_wing_body_surface_intersections'}},indent=2));print('REMOTE_EVENTS',len(wingbody_events))
assert length_err<1e-5 and footgap<.003 and maxdrift<1e-7
assert plane>-.003 and wingpage>0 and winglamp>0
assert not wingbody_events,'Remote wing/body mesh intersections need repair'
