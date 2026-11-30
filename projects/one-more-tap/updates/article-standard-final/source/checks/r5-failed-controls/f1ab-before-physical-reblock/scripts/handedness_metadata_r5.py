from pathlib import Path
p=Path('scripts/joint_orientation_audit_r5.py');s=p.read_text().replace("'side':side,'joint':", "'side':side,'anatomical_side':'RIGHT' if side<0 else 'LEFT','joint':")
s=s.replace("Actor-local X right, Y rear, Z up; actor front and shoe toe are -Y.","Actor-local +X is anatomical LEFT, -X anatomical RIGHT, +Y rear, +Z up; actual face front and shoe toe are -Y. RIGHT = forward cross up = -X. Raw source side signs and bone/object names are unchanged.")
p.write_text(s)
