from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text().replace("bore.object=cutter", "bore.object=cutter;bore.show_viewport=False")
s += "\n# Construction bores are disabled only during pose baking; actual saved/evaluated geometry includes them.\nfor ob in bpy.data.objects:\n for modifier in ob.modifiers:\n  if modifier.name=='Fitted opposing grip aperture':modifier.show_viewport=True\n"
p.write_text(s)
p=Path('scripts/build.py');s=p.read_text().replace('(312,.56),(322,.85),(330,.85)','(312,.56),(318,.60),(322,.62),(326,.85),(330,.85)');p.write_text(s)
p=Path('scripts/joint_orientation_audit_r5.py');s=p.read_text().replace("if measurement>limit:failures.append", "if measurement>limit or joint=='ankle_dorsiflexion' and measurement < -55:failures.append");p.write_text(s)
