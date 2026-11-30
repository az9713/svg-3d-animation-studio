from pathlib import Path
p=Path('scripts/build.py');s=p.read_text().replace('),.65*seated,-.68*crouch)', '),1.0*seated,-.68*crouch)');s=s.replace("foot=Vector((side*.19,-.05,.10+lift+seated*.99+.68*crouch))","foot=Vector((side*.19,-.05-.35*seated,.10+lift+seated*.99+.68*crouch))")
s=s.replace('(318 if side>0 else 326,pi),(326 if side>0 else 344,0)', '(312 if side>0 else 326,pi),(318 if side>0 else 344,0)')
s=s.replace("(312,-.915),(326,-.915),(344,0)","(312,-.915),(318,-.55),(326,-.45),(344,0)")
p.write_text(s)
p=Path('scripts/reconstruct_r5.py');s=p.read_text().replace(" bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)"," for side in [-1,1]:\n  for upper,lower in [('upperarm','forearm'),('thigh','shin')]:\n   child=data.edit_bones[lower+str(side)];child.parent=data.edit_bones[upper+str(side)];child.use_connect=True\n bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)")
p.write_text(s)
