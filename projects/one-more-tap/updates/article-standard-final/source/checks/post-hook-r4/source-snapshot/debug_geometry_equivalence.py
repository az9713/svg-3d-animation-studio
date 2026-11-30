import bpy,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def get(p):
 bpy.ops.wm.open_mainfile(filepath=str(p));bpy.context.scene.frame_set(308);bpy.context.view_layer.update();out={}
 for name in ['Hatch ladder rail','ADA palm','JO face']:
  o=bpy.data.objects[name];e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();out[name]=dict(vertices=[tuple(v.co) for v in m.vertices],faces=[tuple(p.vertices) for p in m.polygons],smooth=[p.use_smooth for p in m.polygons]);e.to_mesh_clear()
 return out
old=get(D/'checks/snapshots/r4-frozen-interim/One More Tap.blend');new=get(D/'One More Tap.blend');r={}
for name in old:
 a,b=old[name],new[name];av,bv=sorted(a['vertices']),sorted(b['vertices']);diff=max(abs(x-y) for u,v in zip(av,bv) for x,y in zip(u,v)) if len(av)==len(bv) else None;r[name]=dict(old_count=len(av),new_count=len(bv),old_first=a['vertices'][:3],new_first=b['vertices'][:3],sorted_max_difference=diff,faces_equal=a['faces']==b['faces'],smooth_equal=a['smooth']==b['smooth'])
(D/'checks/debug-geometry-equivalence-r4.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
