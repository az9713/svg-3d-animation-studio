from pathlib import Path
p=Path('scripts/build.py');s=p.read_text()
old="track(f,[(1,0),(248 if side<0 else 256,0),(256 if side<0 else 264,pi),(322 if side>0 else 326,pi),(330 if side>0 else 344,0),(384,0)])"
assert s.count(old)==2
s=s.replace(old,"worker_foot_yaw(f,side,root,hip,worldfoot)")
helper='''def worker_foot_yaw(f,side,root,hip,worldfoot):
 yaw=track(f,[(1,0),(248 if side<0 else 256,0),(256 if side<0 else 264,pi),(322 if side>0 else 326,pi),(326 if side>0 else 344,0),(384,0)])
 if side<0 and 316<=f<=344:
  wh=root.location+root.rotation_euler.to_matrix()@hip;delta=worldfoot-wh;heading=math.atan2(delta.x,-delta.y);turn=(heading-yaw+pi)%(2*pi)-pi;blend=track(f,[(316,0),(322,1),(338,1),(344,0)]);yaw+=turn*blend
 return yaw

'''
s=s.replace('def pose(c,f,who):',helper+'def pose(c,f,who):')
s=s.replace("  root.rotation_euler.z=track(f,[(1,0),(248,0),(264,pi),(312,pi),(344,0),(384,0)])", "  root.location.x+=track(f,[(1,0),(322,0),(328,-.20),(334,-.10),(340,0),(384,0)])\n  root.rotation_euler.z=track(f,[(1,0),(248,0),(264,pi),(312,pi),(344,0),(384,0)])")
s=s.replace("shoulder+Vector((side*.30,-.60,-.22))","shoulder+Vector((side*.30,-.60,.65 if side<0 else .25))")
p.write_text(s)
p=Path('scripts/joint_orientation_audit_r5.py');s=p.read_text();s=s.replace("-.60,-.22))-(a+c)*.5", "-.60,(-.22 if actor=='ADA' else (.65 if side<0 else .25))))-(a+c)*.5")
s=s.replace("(side*0.25 ADA or side*0.30 JO, -0.60, -0.22)","(side*0.25 ADA or side*0.30 JO, -0.60, -0.22 ADA / +0.65 JO hammer arm / +0.25 JO brace arm)")
p.write_text(s)
p=Path('scripts/reconstruct_r5.py');s=p.read_text()
s=s.replace("hand.rotation_euler=hand.rotation_euler.to_quaternion().slerp(q,engage).to_euler()", "hand.rotation_euler=hand.rotation_euler.to_quaternion().slerp(q,min(1,engage*3)).to_euler()")
needle="  cuff=shell(n+' fitted wrist cuff'"
insert="""  if worker:
   # A bored opposing grip is an actual fitted contact surface, not a collision exemption.
   bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.029,depth=.32);cutter=bpy.context.object;cutter.name='Construction grip aperture '+n+str(side);cutter.parent=hand;cutter.location=(0,-.062,-.015);cutter.rotation_euler=Vector((.70710678,0,.70710678)).to_track_quat('Z','Y').to_euler();cutter.hide_render=True;cutter.display_type='WIRE'
   for f,value in [(1,0),(258,0),(264,1),(296,1),(304,0),(384,0)]:
    cutter.location.y=-.062-.017*value;cutter.scale.x=cutter.scale.y=1+(.046/.029-1)*value;cutter.keyframe_insert(data_path='location',frame=f);cutter.keyframe_insert(data_path='scale',frame=f)
   bore=joined.modifiers.new('Fitted opposing grip aperture','BOOLEAN');bore.operation='DIFFERENCE';bore.solver='EXACT';bore.object=cutter
"""
assert needle in s;s=s.replace(needle,insert+needle)
p.write_text(s)
