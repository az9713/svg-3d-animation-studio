from pathlib import Path
s=Path('scripts/contact_audit.py').read_text()
a=s.index('data={}');b=s.index('\ndef world',a)
s=s[:a]+'''data={}
def refresh_geometry():
 global data
 data={}
 for o in objects:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();data[o.name]=([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
refresh_geometry()
'''+s[b:]
s=s.replace("bpy.context.view_layer.update();hatch=", "bpy.context.view_layer.update();refresh_geometry();hatch=")
s=s.replace("bpy.context.view_layer.update();h=bpy", "bpy.context.view_layer.update();refresh_geometry();h=bpy")
s=s.replace("revision='r4'","revision='r5'")
s=s.replace("contact-audit-r4.json","contact-audit-r5.json")
Path('scripts/contact_audit_r5.py').write_text(s)
s=Path('scripts/grip_audit.py').read_text().replace('rail-grip-audit-r4','rail-grip-audit-r5');Path('scripts/grip_audit_r5.py').write_text(s)
s=Path('scripts/hem_audit.py').read_text().replace('hem-contact-r4','hem-contact-r5');Path('scripts/hem_audit_r5.py').write_text(s)
s=Path('scripts/final_proof_render.py').read_text().replace('exit-proof-r4','exit-proof-r5').replace('receipt-r4','receipt-r5');Path('scripts/final_proof_render_r5.py').write_text(s)
s=Path('scripts/encode_exit_proof_48.py').read_text().replace('exit-proof-r4','exit-proof-r5').replace('exit-native-cpu-r4','exit-native-cpu-r5').replace('receipt-r4','receipt-r5').replace('contact-sheet-r4','contact-sheet-r5');Path('scripts/encode_exit_proof_48_r5.py').write_text(s)
