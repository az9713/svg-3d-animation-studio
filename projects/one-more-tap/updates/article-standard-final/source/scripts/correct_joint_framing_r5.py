from pathlib import Path
p=Path('scripts/joint_evidence_r5.py');s=p.read_text().replace("('side',(4,0,.08))","('side',(-4,0,.08))").replace('cam.data.ortho_scale=3.0','cam.data.ortho_scale=5.0');p.write_text(s)
p=Path('scripts/actor_evidence_r5.py');s=p.read_text().replace(',2.8)',',4.6)');s=s.replace("target=root+Vector((0,0,.70))","target=root+Vector((0,0,1.20))").replace("target+Vector((4,0,.1))","target+Vector((-4,0,.1))");p.write_text(s)
