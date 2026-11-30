from pathlib import Path
p=Path('scripts/contact_audit_r5.py');s=p.read_text();a=s.index('data={}');b=s.index('\ndef world',a)
s=s[:a]+'''data={};deformed={o.name for o in objects if o.type=='MESH' and (o.data.shape_keys or any(m.type=='ARMATURE' for m in o.modifiers))};sample_cache={}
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
'''+s[b:]
s=s.replace("data[o.name][0]","current_data(o)[0]").replace("data[o.name][1]","current_data(o)[1]")
s=s.replace("for p in o.bound_box","for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box")
s=s.replace("['Silver hammer head','Ash hammer handle']","['Silver hammer head','Ash hammer handle','Ash hammer seated tenon','Hammer retention wedge']")
p.write_text(s)
