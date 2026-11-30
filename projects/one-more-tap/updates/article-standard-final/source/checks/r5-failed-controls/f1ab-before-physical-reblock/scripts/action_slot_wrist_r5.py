from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text().replace("control.animation_data.action=old.animation_data.action", "control.animation_data.action=old.animation_data.action;control.animation_data.action_slot=old.animation_data.action_slot")
p.write_text(s)
p=Path('scripts/build.py');s=p.read_text().replace("   if orient_grip:q=q.slerp(normal.to_track_quat('Z','Y'),orient_grip)","   if orient_grip:\n    targetq=normal.to_track_quat('Z','Y');wrist_angle=q.to_matrix().col[2].angle(targetq.to_matrix().col[2]);q=q.slerp(targetq,orient_grip*min(1,math.radians(65)/max(.001,wrist_angle)))")
p.write_text(s)
