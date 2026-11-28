from pathlib import Path
import bpy,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;s=bpy.context.scene;O=bpy.data.objects
def group(names):return [O[n] for n in names]
baby=[o for o in O['Chick travel and lift'].children_recursive if o.type=='MESH' and not o.name.startswith(('Down filaments','Golden catchlight'))]
groups=[('chick / shell',baby,group(['Hollow cracked shell'])),('chick / wooden wing',baby,group(['wing'])),('chick / cuckoo head',baby,group(['head']))]
allobs={o for _,a,b in groups for o in a+b}
geom={}
for o in allobs:
 data=o.data;data.calc_loop_triangles()
 vs=np.empty(len(data.vertices)*3,np.float32);data.vertices.foreach_get('co',vs)
 fs=np.empty(len(data.loop_triangles)*3,'i');data.loop_triangles.foreach_get('vertices',fs)
 geom[o]=(vs.reshape(-1,3),fs.reshape(-1,3).tolist())
def verts(o):
 v=geom[o][0];mx=np.array(o.matrix_world)
 return v@mx[:3,:3].T+mx[:3,3]
hits={};trajectory=[];land=[];exits=[];old=None;wing_gap={}
for ti in range(95):
 t=1+ti*.5;s.frame_set(int(t),subframe=t%1);v={o:verts(o) for o in allobs};bb={o:(a.min(0),a.max(0)) for o,a in v.items()};trees={}
 def tree(o):
  if o not in trees:trees[o]=BVHTree.FromPolygons(v[o].tolist(),geom[o][1],all_triangles=True)
  return trees[o]
 for name,aa,bb2 in groups:
  for a in aa:
   for b in bb2:
    amin,amax=bb[a];bmin,bmax=bb[b]
    if np.any(amax<bmin) or np.any(bmax<amin):continue
    pairs=tree(a).overlap(tree(b))
    if pairs and t==1:
     ids=[i for _,i in pairs];facev=v[b][np.asarray(geom[b][1])[ids]];print('INTERSECTION',a.name,b.name,facev.mean(axis=(0,1)))
    if pairs:hits.setdefault(name+' '+a.name,[]).append(t)
 toes=np.concatenate([v[o] for o in baby if o.name.startswith('Gripping toe')])
 ax=(toes[:,0]-998)/112;ay=(toes[:,1]-16)/92;az=np.arctan2(ay,ax)
 rim=.13+.52*np.cos(az)+.40*np.sin(az)+.043*np.sin(17*az)+.054*np.sin(31*az+.1)
 radius=np.hypot(ax,ay)-np.cos(rim);height=toes[:,2]-(706-452+94*np.sin(rim))
 if old is not None:
  prev,prev_h=old;cross=(prev<0)&(radius>=0)
  if np.any(cross):
   wt=-prev[cross]/(radius[cross]-prev[cross])
   exits.extend(zip((t-.5+.5*wt).tolist(),(prev_h[cross]+wt*(height[cross]-prev_h[cross])).tolist()))
 old=(radius,height)
 if t in (1,24,36,44,48):
  wing=tree(O['wing'])
  wing_gap[t]=min(wing.find_nearest(Vector(p))[3] for ob in [O['Chick breast'],O['face']]+[o for o in baby if o.name.startswith('Folded chick pinion')] for p in v[ob][::2])
 if t in [1,6,12,18,24,29,48]:trajectory.append([t,np.round(toes.mean(0),2).tolist(),float(toes[:,2].min())])
 if t>=29:land.append(float(toes[:,2].min()))
s.frame_set(48)
dial=O['Ivory dial'];fascia=O['Front fascia under dial'];cam=s.camera
out=Vector((0,-1,0));normal=(O['Numeral XII'].matrix_world.to_3x3()@Vector((0,0,1))).normalized()
def yrange(o):return sorted([(o.matrix_world@Vector(co)).y for co in o.bound_box])[::7]
s.render.resolution_x=670;s.render.resolution_y=625
card={k:list(world_to_camera_view(s,O['Exterior dial inspection'],O['Numeral '+k].matrix_world.translation))[:2] for k in ['XII','III','VI','IX']}
assert card['XII'][1]>card['VI'][1] and card['III'][0]>card['IX'][0]
assert abs(card['XII'][0]-card['VI'][0])<.001 and abs(card['III'][1]-card['IX'][1])<.001
assert all(0<value<1 for point in card.values() for value in point)
assert normal.dot(out)>.999 and yrange(O['Minute hand'])[1]<yrange(dial)[0]<yrange(dial)[1]<yrange(fascia)[0]<yrange(O['Great wheel'])[0]
clock={'room_direction_world':list(out),'numbered_face_world_normal':list(normal),'room_alignment':round(normal.dot(out),6),'depth_ranges_y':{o.name:yrange(o) for o in [O['Minute hand'],dial,fascia,O['Great wheel']]},'cardinal_screen_positions_bottom_left_origin':card}
record={'toe_vertices_crossing_rim':len(exits),'first_and_last_toe_clearance_frames':[min(z[0] for z in exits),max(z[0] for z in exits)],'least_vertical_clearance_over_rim_in_layout_pixels':min(z[1] for z in exits),'wing_to_visible_chick_sampled_distance_in_layout_pixels':wing_gap,'sample_count':95,'tested_pairs':[a for a,_,_ in groups],'overlaps':hits,'feet_sample_frame_centroid_minimum_z':trajectory,'minimum_toe_z_after_touchdown':min(land),'maximum_toe_z_after_touchdown':max(land),'clock':clock}
(D/'geometry.json').write_text(json.dumps(record,indent=2));print(json.dumps({k:[min(a),max(a)] for k,a in hits.items()}));print(json.dumps(clock))


assert not hits and min(z[1] for z in exits)>0 and wing_gap[48]<2
