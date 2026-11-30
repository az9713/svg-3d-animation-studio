import bpy,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];rows=[]
for ob in bpy.data.objects:
 if ob.type!='MESH' or not ob.name.endswith(('shoulder elbow anatomy','pelvis articulated legs')):continue
 me=ob.data;adj=[[] for _ in me.vertices]
 for edge in me.edges:a,b=edge.vertices;adj[a].append(b);adj[b].append(a)
 unseen=set(range(len(me.vertices)));components=[]
 while unseen:
  seed=next(iter(unseen));stack=[seed];unseen.remove(seed);part=[]
  while stack:
   a=stack.pop();part.append(a)
   for b in adj[a]:
    if b in unseen:unseen.remove(b);stack.append(b)
  components.append(part)
 rows.append({'mesh':ob.name,'component_count':len(components),'component_vertex_counts':sorted([len(x) for x in components],reverse=True),'base_vertices':len(me.vertices)})
(D/'checks/r5-skin-topology-components.json').write_text(json.dumps(rows,indent=2));print('SKIN_COMPONENTS',rows,flush=True)
