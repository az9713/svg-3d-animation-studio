"""Half-frame checks of the rigid story action; decorative down intentionally excluded."""
from pathlib import Path
import bpy,numpy as np,json,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;s=bpy.context.scene;O=bpy.data.objects
baby=[o for o in O['Chick travel and lift'].children_recursive if o.type=='MESH' and not o.hide_render]
adult=[O[n] for n in ('head','Articulated lower cuckoo bill','wing','body')]
shell=[O['Hollow cracked shell'],O['Matching upper eggshell']]
groups=[('chick and shell',baby,shell),('wood and chick',adult,baby),('wood and shell',adult,shell),('upper and lower shell',[shell[0]],[shell[1]])]
obs={o for _,a,b in groups for o in a+b}
geo={}
for o in obs:
    me=o.data;me.calc_loop_triangles()
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v)
    tri=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',tri)
    geo[o]=(v.reshape(-1,3),tri.reshape(-1,3).tolist())
def pos(o):
    m=np.asarray(o.matrix_world);return geo[o][0]@m[:3,:3].T+m[:3,3]
hits={};exit_samples=[];prev=None;spacing={};toe_count=0
step=float(os.getenv('CHECK_STEP','.5'))
times=np.arange(1.,360.001,step)
for t in times:
    s.frame_set(int(t),subframe=t%1);world={o:pos(o) for o in obs}
    bounds={o:(v.min(0),v.max(0)) for o,v in world.items()};trees={}
    def tree(o):
        if o not in trees:trees[o]=BVHTree.FromPolygons(world[o].tolist(),geo[o][1],all_triangles=True)
        return trees[o]
    for label,aa,bb in groups:
        if label=='upper and lower shell' and t<=77:continue
        for a in aa:
            lo,hi=bounds[a]
            for b in bb:
                l,h=bounds[b]
                if np.any(lo>h) or np.any(hi<l):continue
                if tree(a).overlap(tree(b)):
                    spans=hits.setdefault(a.name+' / '+b.name,[])
                    if spans and spans[-1][1]==t-step:spans[-1][1]=t
                    else:spans.append([t,t])
    if 234<=t<=282:
        toes=np.concatenate([world[o] for o in baby if o.name.startswith('Gripping toe')]);toe_count=len(toes)
        ax=(toes[:,0]-998)/112;ay=(toes[:,1]-16)/92;az=np.arctan2(ay,ax)
        rim=.13+.52*np.cos(az)+.40*np.sin(az)+.043*np.sin(17*az)+.054*np.sin(31*az+.1)
        radius=np.hypot(ax,ay)-np.cos(rim);height=toes[:,2]-(706-452+94*np.sin(rim))
        if prev is not None:
            old,oh=prev;cross=(old<0)&(radius>=0)
            if np.any(cross):
                w=-old[cross]/(radius[cross]-old[cross]);exit_samples.extend(zip((t-step+w*step).tolist(),(oh[cross]+w*(height[cross]-oh[cross])).tolist()))
        prev=(radius,height)
    if t in (235,252,277,279,282,360):
        wing=tree(O['wing']);spacing[t]=min(wing.find_nearest(Vector(p))[3] for o in baby if o.name in ('Chick breast','face') or o.name.startswith('Folded chick') for p in world[o][::2])
s.frame_set(360)
def yrange(o):
    depths=[(o.matrix_world@Vector(c)).y for c in o.bound_box];return [min(depths),max(depths)]
dial=O['Ivory dial'];panel=O['Front fascia under dial'];norm=(O['Numeral XII'].matrix_world.to_3x3()@Vector((0,0,1))).normalized()
s.render.resolution_x=670;s.render.resolution_y=625
card={k:list(world_to_camera_view(s,O['Exterior dial inspection'],O['Numeral '+k].matrix_world.translation))[:2] for k in ['XII','III','VI','IX']}
assert norm.y<-.999 and yrange(O['Minute hand'])[1]<yrange(dial)[0]<yrange(dial)[1]<yrange(panel)[0]<yrange(O['Great wheel'])[0]
assert card['XII'][1]>card['VI'][1] and card['III'][0]>card['IX'][0]
report=dict(sample_count=len(times),step=step,overlaps=hits,checked_pairs=[g[0] for g in groups],toe_vertices=toe_count,rim_crossings=len(exit_samples),least_clearance=min(h for _,h in exit_samples) if exit_samples else None,wing_gap_layout_units=spacing,clock_outward_normal=list(norm),exterior_numerals=card,geometry_scope='Rigid control meshes. Surface down and lip blend shapes excluded. Intentional shared shell seam before opening excluded.')
path=D/'checks'/('geometry.json' if step==.5 else 'blocking-geometry.json');path.write_text(json.dumps(report,indent=2))
print('CONTACTS',hits,flush=True)

