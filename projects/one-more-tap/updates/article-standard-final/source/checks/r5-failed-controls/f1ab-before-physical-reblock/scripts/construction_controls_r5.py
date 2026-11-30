from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text().replace("cutter.hide_render=True;cutter.display_type='WIRE'","cutter.hide_render=True;cutter.display_type='WIRE';cutter['construction_helper']=True");p.write_text(s)
p=Path('scripts/grip_audit_r5.py');s=p.read_text().replace("if o.type not in ['MESH','CURVE'] or not under(o,hand):continue", "if o.type not in ['MESH','CURVE'] or o.get('construction_helper',False) or not under(o,hand):continue");p.write_text(s)
