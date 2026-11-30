from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text()
s=s.replace("records=[make_actor(dancer),make_actor(worker)]", """records=[make_actor(dancer),make_actor(worker)]
# The contact fit is sampled against the same linear shape/cutter keys that are saved in the native.
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
""")
s=s.replace("for f in range(258,305):\n S.frame_set(f);", """from mathutils.bvhtree import BVHTree
ladder_vertices=[];ladder_faces=[]
for ob in bpy.data.objects:
 if ob.name.startswith('Hatch ladder') and ob.type=='MESH':
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();start=len(ladder_vertices);ladder_vertices.extend([ev.matrix_world@v.co for v in me.vertices]);ladder_faces.extend([tuple(start+i for i in face.vertices) for face in me.polygons]);ev.to_mesh_clear()
ladder_tree=BVHTree.FromPolygons(ladder_vertices,ladder_faces);brace_mesh_cache={}
for half in range(516,609):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));""")
needle="hand.keyframe_insert(data_path='location',frame=f);hand.keyframe_insert(data_path='rotation_euler',frame=f)"
replacement="""hand.keyframe_insert(data_path='location',frame=f);hand.keyframe_insert(data_path='rotation_euler',frame=f)
  # A ladder brace is fitted against the actual rail/rung surface, including the tapered rail ends.
  # This uses the current sculpted glove and cuff; no collision or gap exemption enters the fit.
  body=bpy.data.objects['JO continuous sculpted glove'+str(side)];mod=body.modifiers.get('Fitted opposing grip aperture');cutter=mod.object;cachekey=(side,round(body.data.shape_keys.key_blocks['Fitted rail wrap'].value,6),round(cutter.scale.x,6),round(cutter.location.y,6))
  if cachekey not in brace_mesh_cache:
   mod.show_viewport=True;bpy.context.view_layer.update();local=[]
   for ob in bpy.data.objects:
    if ob.parent==hand and ob.type=='MESH' and not ob.get('construction_helper',False):
     ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();inv=hand.matrix_world.inverted();local.extend([inv@ev.matrix_world@v.co for v in me.vertices]);ev.to_mesh_clear()
   brace_mesh_cache[cachekey]=local;mod.show_viewport=False;bpy.context.view_layer.update()
  world_matrix=root.matrix_world@hand.matrix_local;clearances=[]
  for vertex in brace_mesh_cache[cachekey]:
   point=world_matrix@vertex;hit,normal,index,distance=ladder_tree.ray_cast(Vector((point.x,-3,point.z)),Vector((0,1,0)),8)
   if hit is not None:clearances.append(hit.y-point.y-.001)
  if clearances:
   shift=min(clearances);shift=shift if 264<=f<=296 else min(0,shift);hand.location+=root.rotation_euler.to_matrix().inverted()@Vector((0,shift,0));hand.keyframe_insert(data_path='location',frame=f)
"""
# This exact pair is the rail placement loop only; the held tool loop keys paths on separate lines.
assert s.count(needle)==1;s=s.replace(needle,replacement)
p.write_text(s)
