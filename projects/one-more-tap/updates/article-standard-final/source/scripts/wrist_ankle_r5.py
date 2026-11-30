from pathlib import Path
p=Path('scripts/joint_orientation_audit_r5.py');s=p.read_text()
s=s.replace("  if f in [1,108", """  for side in [-1,1]:
   fore=rig.pose.bones['forearm'+str(side)];hand=bpy.data.objects[actor+' glove'+str(side)];prox=(fore.head-fore.tail).normalized();handup=(hand.matrix_local.to_3x3()@Vector((0,0,1))).normalized();wrist_angle=angle(prox,handup)
   shin=rig.pose.bones['shin'+str(side)];shoe=bpy.data.objects[actor+' tap shoe'+str(side)];up=(shoe.matrix_local.to_3x3()@Vector((0,0,1))).normalized();toe=(shoe.matrix_local.to_3x3()@Vector((0,-1,0))).normalized();right=(shoe.matrix_local.to_3x3()@Vector((1,0,0))).normalized();tibia=(shin.head-shin.tail).normalized();dorsi=math.degrees(math.atan2(tibia.dot(toe),tibia.dot(up)));inversion=math.degrees(math.atan2(tibia.dot(right),tibia.dot(up)))
   for joint,measurement,limit in [('wrist_alignment',wrist_angle,75),('ankle_dorsiflexion',dorsi,45),('ankle_inversion',abs(inversion),30)]:
    row={'frame':f,'actor':actor,'side':side,'joint':joint,'degrees':measurement,'declared_limit_degrees':limit};rows.append(row)
    if measurement>limit:failures.append(dict(**row,reasons=['local wrist/ankle alignment exceeds declared screening bound; requires pose review']))
  if f in [1,108""")
p.write_text(s)
