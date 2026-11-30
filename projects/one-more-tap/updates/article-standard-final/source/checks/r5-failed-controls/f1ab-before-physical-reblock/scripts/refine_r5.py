from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text()
s=s.replace('def join_sculpt(name,parts,material,parent):','def join_sculpt(name,parts,material,parent,voxel=.012):').replace('r.voxel_size=.012','r.voxel_size=voxel')
s=s.replace("upperparts=[torso];lowerparts=[]", "upperparts=[torso];lowerparts=[]\n for side in [-1,1]:\n  bridge=tube(n+' deltoid clavicle bridge'+str(side),[(side*.10,0,1.675),(side*.21,0,1.655),(side*.29,0,1.64)],[.065,.075,.082],[.102,.115,.105],cloth if worker else white);upperparts.append(bridge)")
s=s.replace("# Offset metacarpal heads", "handparts=[palm]\n  # Offset metacarpal heads")
s=s.replace("sub=finger.modifiers.new", "handparts.append(finger)\n   sub=finger.modifiers.new")
s=s.replace("sub=thumb.modifiers.new", "handparts.append(thumb)\n  sub=thumb.modifiers.new")
s=s.replace("  cuff=shell(n+' fitted wrist cuff'", "  joined=join_sculpt(n+' continuous sculpted glove'+str(side),handparts,material,hand,.0032)\n  cuff=shell(n+' fitted wrist cuff'")
s=s.replace("records=[make_actor(dancer),make_actor(worker)]", """records=[make_actor(dancer),make_actor(worker)]
# Reorient the gripping hand around the existing shaft without moving the hammer or strike event.
hand=worker['limbs']['hand',-1];control=bpy.data.objects['JO forearm-1 endpoint control'];hammer=bpy.data.objects['HAMMER grip']
for f in range(1,385):
 S.frame_set(f);bpy.context.view_layer.update()
 amount=1 if f<=258 else max(0,1-(f-258)/6) if f<264 else 0 if f<=322 else min(1,(f-322)/8)
 if amount:
  elbow,wrist=endpoints(control);x=hammer.rotation_euler.to_matrix()@Vector((0,0,1));z=elbow-hand.location;z-=x*z.dot(x);z.normalize();y=z.cross(x).normalized();q=Matrix((x,y,z)).transposed().to_quaternion()
  hand.rotation_euler=hand.rotation_euler.to_quaternion().slerp(q,amount).to_euler();hand.location+=q@Vector((0,.038,.015))*amount
  hand.keyframe_insert(data_path='rotation_euler',frame=f);hand.keyframe_insert(data_path='location',frame=f)
""")
s=s.replace("bpy.data.objects.remove(socket,do_unlink=True)","bpy.data.objects.remove(socket,do_unlink=True)\nfor old in list(head.modifiers):head.modifiers.remove(old)\nbe=head.modifiers.new('Machined head arris','BEVEL');be.width=.014;be.segments=4;head.modifiers.new('Hammer face normals','WEIGHTED_NORMAL')")
s=s.replace("skirt=bpy.data.objects['ADA fluted silver skirt'];skirt.shape_key_add", "skirt=bpy.data.objects['ADA fluted silver skirt']\nimport bmesh\nbm=bmesh.new();bm.from_mesh(skirt.data);remove=[face for face in bm.faces if len(face.verts)>4 and max(v.co.z for v in face.verts)-min(v.co.z for v in face.verts)<.0001 and min(v.co.z for v in face.verts)<.8];bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(skirt.data);bm.free()\nskirt.shape_key_add")
p.write_text(s)
