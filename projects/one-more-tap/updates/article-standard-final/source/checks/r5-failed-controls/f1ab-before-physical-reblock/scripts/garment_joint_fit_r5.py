from pathlib import Path
p=Path('scripts/build.py');s=p.read_text().replace('),1.0*seated,-.68*crouch)', '),1.0*seated+.28*crouch,-.68*crouch)');s=s.replace("-.05-.35*seated,.10+lift", "-.05-.35*seated-.28*crouch,.10+lift");p.write_text(s)
p=Path('scripts/reconstruct_r5.py');s=p.read_text()
s=s.replace("v.co.z+=.09*t", "v.co.z+=t*(.09+.55*max(0,-v.co.y/(.27+.49*t)))")
s=s.replace("for f,value in [(1,0),(91,0),(101,1),(140,1),(180,0),(243,0),(255,1),(262,1),(282,0),(384,0)]:crouch.value=value;crouch.keyframe_insert(data_path='value',frame=f)","for f,value in [(1,0),(243,0),(255,1),(262,1),(282,0),(384,0)]:crouch.value=value;crouch.keyframe_insert(data_path='value',frame=f)\nseated=skirt.shape_key_add(name='Perched knee and seat drape')\nfor v in seated.data:\n z=v.co.z;t=max(0,min(1,(1.18-z)/.39));front=max(0,-v.co.y/.27);v.co.y-=.49*t;v.co.x*=1+.20*t;v.co.z+=t*(.27+.68*front)\nfor f,value in [(1,0),(91,0),(101,1),(140,1),(180,0),(384,0)]:seated.value=value;seated.keyframe_insert(data_path='value',frame=f)")
a=s.index('# Beads and seam cords');b=s.index("(D/'checks'/'r5-construction.json')",a)
s=s[:a]+'''# Each sewn hem bead follows the actual folded panel. Flutes are in the garment mesh itself.
for o in list(bpy.data.objects):
 if o.name.startswith('ADA skirt stitched flute'):bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith('ADA sewn pearl hem'):
  base=o.location.copy();front=max(0,-base.y/.27)
  for f,seat,floor in [(1,0,0),(91,0,0),(101,1,0),(140,1,0),(180,0,0),(243,0,0),(255,0,1),(262,0,1),(282,0,0),(384,0,0)]:
   amount=seat+floor;o.location=(base.x*(1+.20*amount),base.y-.49*amount,base.z+seat*(.27+.68*front)+floor*(.09+.55*front));o.keyframe_insert(data_path='location',frame=f)
# New fitted glove's actual union surface is 6.6 mm shorter than the old r4 fingers.
# Move the active brace toward the measured rail; do not exempt the gap or relax the 2mm contact band.
for f in range(258,305):
 S.frame_set(f);bpy.context.view_layer.update();engage=max(0,min(1,(f-258)/6))*max(0,min(1,(304-f)/8))
 for side in [-1,1]:
  hand=worker['limbs']['hand',side];delta=worker['root'].rotation_euler.to_matrix().inverted()@Vector((0,.0066*engage,0));hand.location+=delta;hand.keyframe_insert(data_path='location',frame=f)
''' +s[b:]
p.write_text(s)
