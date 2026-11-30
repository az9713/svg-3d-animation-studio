from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text().replace(" for o in parts:o.select_set(True)"," for o in parts:\n  bpy.context.view_layer.objects.active=o\n  for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)\n  o.select_set(True)")
p.write_text(s)
