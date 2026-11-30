import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;rows=[]
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False
for frame in [108,254,280,328]:
 S.frame_set(frame);bpy.context.view_layer.update()
 for ob in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('ADA continuous shoulder','ADA continuous pelvis','JO continuous shoulder','JO continuous pelvis'))]:
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();vs=[v.co.copy() for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];sets=[set(x) for x in fs];tree=BVHTree.FromPolygons(vs,fs);pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and not sets[a].intersection(sets[b])]
  if pairs:
   rig=bpy.data.objects[ob.name.split()[0]+' anatomical deformation'];details=[];adj={i:set() for i in range(len(vs))}
   for face in fs:
    for a,b in zip(face,face[1:]+face[:1]):adj[a].add(b);adj[b].add(a)
   for a,b in pairs[:40]:
    ca=sum((vs[i] for i in fs[a]),Vector())/len(fs[a]);cb=sum((vs[i] for i in fs[b]),Vector())/len(fs[b]);p=(ca+cb)*.5
    distances=[]
    for bone in rig.pose.bones:
     start,end=bone.head,bone.tail;axis=end-start;t=max(0,min(1,(p-start).dot(axis)/axis.length_squared));distances.append(((p-(start+axis*t)).length,bone.name))
    frontier=set(fs[a]);seen=set(frontier);ring=None
    for depth in range(1,5):
     frontier=set.union(*(adj[i] for i in frontier))-seen;seen|=frontier
     if frontier.intersection(sets[b]):ring=depth;break
    details.append({'polygon_pair':[a,b],'local_center':list(p),'world_center':list(ev.matrix_world@p),'centroid_separation_m':(ca-cb).length,'nearest_actual_native_bones':sorted(distances)[:3],'minimum_vertex_graph_edges_up_to_4':ring,'classification':'local surface fold' if ring is not None and ring<=2 else 'nonlocal overlap requires visible inspection'})
   rows.append({'frame':frame,'mesh':ob.name,'raw_nonadjacent_pairs':len(pairs),'located_pairs':details});print('LOCATED',frame,ob.name,len(pairs),details[0],flush=True)
  ev.to_mesh_clear()
(D/'checks/r5-located-body-self-contact.json').write_text(json.dumps(rows,indent=2));print('LOCATED_BODY_CONTACT_OK',len(rows),flush=True)
