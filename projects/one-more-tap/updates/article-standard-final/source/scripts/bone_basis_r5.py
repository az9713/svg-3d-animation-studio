from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text();a=s.index(' for f in range(1,385):');b=s.index(' # Remove original ovals',a)
s=s[:a]+''' previous_quaternions={}
 for f in range(1,385):
  S.frame_set(f);bpy.context.view_layer.update();desired={}
  for name,pb in rig.pose.bones.items():
   control=c['torso'] if name=='body' else controllers[name]
   if name=='body':desired[name]=control.matrix_local@rest[name].inverted()@data.bones[name].matrix_local
   else:
    side=-1 if name.endswith('-1') else 1;family=('upperarm','forearm') if 'arm' in name else ('thigh','shin');aa,bb=endpoints(controllers[family[0]+str(side)]);cc,dd=endpoints(controllers[family[1]+str(side)]);a,b=endpoints(control);x=(bb-aa).cross(dd-cc).normalized();y=(b-a).normalized();z=x.cross(y).normalized();M=Matrix((x,y,z)).transposed().to_4x4();M.translation=a;desired[name]=M@Matrix.Diagonal((1,(b-a).length/data.bones[name].length,1,1))
  for name,pb in rig.pose.bones.items():
   bone=data.bones[name];base=desired[bone.parent.name]@bone.parent.matrix_local.inverted()@bone.matrix_local if bone.parent else bone.matrix_local
   # Explicit local basis uses this frame's intended parent; no stale depsgraph parent pose enters the bake.
   pb.matrix_basis=base.inverted()@desired[name]
   if name in previous_quaternions and pb.rotation_quaternion.dot(previous_quaternions[name])<0:pb.rotation_quaternion.negate()
   previous_quaternions[name]=pb.rotation_quaternion.copy()
   for path in ['location','rotation_quaternion','scale']:pb.keyframe_insert(data_path=path,frame=f)
''' +s[b:];p.write_text(s)
