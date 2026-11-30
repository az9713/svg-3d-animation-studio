from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text()
s=s.replace("    points=[(x,-.004,z+.014),(x,-.024,z-.013),(x,-.052,z-.015),(x,-.065,z+.012),(x,-.057,z+.048)]", "    axis=Vector((.70710678,0,.70710678));perp=Vector((-.70710678,0,.70710678));center=Vector((0,-.062,-.015))+axis*x;points=[center+Vector((0,1,0))*(.043*cos(t))+perp*(.043*sin(t)) for t in [0,.72,1.55,2.35,3.3,4.1]]")
s=s.replace("[.015,.016,.0145,.013,.010]","[.015,.016,.015,.014,.012,.010]")
s=s.replace("  joined=join_sculpt(n+' continuous sculpted glove'+str(side),handparts,material,hand,.0032)","""  joined=join_sculpt(n+' continuous sculpted glove'+str(side),handparts,material,hand,.0032)
  if worker:
   joined.shape_key_add(name='Basis');rail=joined.shape_key_add(name='Fitted rail wrap');axis=Vector((.70710678,0,.70710678));center=Vector((0,-.062,-.015))
   for v in rail.data:
    delta=v.co-center;along=axis*delta.dot(axis);v.co=center+along+(delta-along)*1.37+Vector((0,-.017,0))
   for f,value in [(1,0),(258,0),(264,1),(296,1),(304,0),(384,0)]:rail.value=value;rail.keyframe_insert(data_path='value',frame=f)
""")
s=s.replace("elbow,wrist=endpoints(control);x=hammer.rotation_euler.to_matrix()@Vector((0,0,1));z=elbow-hand.location;z-=x*z.dot(x);z.normalize();y=z.cross(x).normalized();q=Matrix((x,y,z)).transposed().to_quaternion()", "elbow,wrist=endpoints(control);axis=hammer.rotation_euler.to_matrix()@Vector((0,0,1));toward=(elbow-hand.location).normalized();axis*=1 if toward.dot(axis)>=0 else -1;perp=toward-axis*toward.dot(axis);perp.normalize();z=(axis+perp).normalized();x=(axis-perp).normalized();y=z.cross(x).normalized();q=Matrix((x,y,z)).transposed().to_quaternion()")
s=s.replace("q@Vector((0,.038,.015))*amount","q@Vector((0,.062,.015))*amount")
a=s.index('# New fitted glove\'s actual union surface');b=s.index("(D/'checks'/'r5-construction.json')",a)
s=s[:a]+'''# Rail grip has its own native shape key and shaft-aligned palm, independent of elbow flexion.
for f in range(258,305):
 S.frame_set(f);bpy.context.view_layer.update();engage=max(0,min(1,(f-258)/6))*max(0,min(1,(304-f)/8))
 for side in [-1,1]:
  hand=worker['limbs']['hand',side];root=worker['root'];control=bpy.data.objects['JO forearm'+str(side)+' endpoint control'];elbow,wrist=endpoints(control);axis=root.rotation_euler.to_matrix().inverted()@Vector((0,0,1));toward=(elbow-hand.location).normalized();axis*=1 if toward.dot(axis)>=0 else -1;perp=toward-axis*toward.dot(axis);perp.normalize();z=(axis+perp).normalized();x=(axis-perp).normalized();y=z.cross(x).normalized();q=Matrix((x,y,z)).transposed().to_quaternion()
  worldcenter=Vector((1.88 if side<0 else 1.16,1.05,min(-.05,root.location.z+1.52)));center=root.matrix_world.inverted()@worldcenter;target=center-q@Vector((0,-.079,-.015));hand.location=hand.location.lerp(target,engage);hand.rotation_euler=hand.rotation_euler.to_quaternion().slerp(q,engage).to_euler();hand.keyframe_insert(data_path='location',frame=f);hand.keyframe_insert(data_path='rotation_euler',frame=f)
''' +s[b:]
p.write_text(s)
