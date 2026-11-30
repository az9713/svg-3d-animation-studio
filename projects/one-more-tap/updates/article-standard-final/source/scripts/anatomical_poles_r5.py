from pathlib import Path
p=Path('scripts/build.py');s=p.read_text()
s=s.replace("   if crouch>0:knee=solve_joint(hip,foot,(side*.22,-.8,.7),.53)","   knee=solve_joint(hip,foot,(side*.17,-.80,(hip.z+foot.z)*.5),max(.535,(foot-hip).length*.505))")
s=s.replace("   for p,a,b,r in [('upperarm',shoulder,elbow,.062)","   elbow=solve_joint(shoulder,hand,shoulder+Vector((side*.25,-.60,-.22)),max(.34,(hand-shoulder).length*.54))\n   for p,a,b,r in [('upperarm',shoulder,elbow,.062)")
needle="pole=tolocal((polex,poley,max(.65,root.location.z+.65) if f>=308 else root.location.z+.65));natural=Vector((side*.19,-.30,.65));pole=pole.lerp(natural,track(f,[(1,0),(330,0),(340,1),(384,1)]));knee=solve_joint(hip,foot,pole,.54)"
replacement="yaw=track(f,[(1,0),(248 if side<0 else 256,0),(256 if side<0 else 264,pi),(318 if side>0 else 326,pi),(326 if side>0 else 344,0),(384,0)]);toe=Vector((sin(yaw-root.rotation_euler.z),-cos(yaw-root.rotation_euler.z),0));pole=(hip+foot)*.5+toe*.70;knee=solve_joint(hip,foot,pole,max(.54,(foot-hip).length*.505))"
assert needle in s;s=s.replace(needle,replacement)
s=s.replace("elbow=solve_joint(shoulder,wrist,tolocal((1.52-side*.65,.10,root.location.z+1.25)),.43)","elbow=solve_joint(shoulder,wrist,shoulder+Vector((side*.30,-.60,-.22)),max(.35,(wrist-shoulder).length*.54))")
p.write_text(s)
p=Path('scripts/reconstruct_r5.py');s=p.read_text()
s=s.replace("   bone=data.edit_bones.new(name);bone.head=a;bone.tail=b", "   bone=data.edit_bones.new(name);bone.head=a;bone.tail=b")
# Actual native bone X is the anatomical flexion axis, native Y is longitudinal.
s=s.replace("  bone=data.edit_bones.new(name);bone.head=a;bone.tail=b", """  bone=data.edit_bones.new(name);bone.head=a;bone.tail=b
  if name!='body':
   side=-1 if name.endswith('-1') else 1;family=('upperarm','forearm') if 'arm' in name else ('thigh','shin');aa,bb=end[family[0]+str(side)];cc,dd=end[family[1]+str(side)];hinge=(bb-aa).cross(dd-cc).normalized();bone.align_roll(hinge.cross((b-a).normalized()))""")
s=s.replace("   pb.matrix=control.matrix_local@rest[name].inverted()@data.bones[name].matrix_local", """   if name=='body':pb.matrix=control.matrix_local@rest[name].inverted()@data.bones[name].matrix_local
   else:
    side=-1 if name.endswith('-1') else 1;family=('upperarm','forearm') if 'arm' in name else ('thigh','shin');aa,bb=endpoints(controllers[family[0]+str(side)]);cc,dd=endpoints(controllers[family[1]+str(side)]);a,b=endpoints(control);x=(bb-aa).cross(dd-cc).normalized();y=(b-a).normalized();z=x.cross(y).normalized();M=Matrix((x,y,z)).transposed().to_4x4();M.translation=a;pb.matrix=M@Matrix.Diagonal((1,(b-a).length/data.bones[name].length,1,1))""")
p.write_text(s)
