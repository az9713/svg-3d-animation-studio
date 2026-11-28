# Walnut front joinery with the finish sampled from the approved casing.
pilaster=bpy.data.objects['Right pilaster']
case_mat=mat('Carved jamb photograph on solid walnut',(.36,.10,.03),photo='case-jamb.jpg',em=.34)
pilaster.data.materials.append(case_mat)
def front_uv(obj,material):
 me=obj.data; uv=me.uv_layers.active or me.uv_layers.new()
 xx=[v.co.x for v in me.vertices];zz=[v.co.z for v in me.vertices]
 for poly in me.polygons:
  if poly.normal.y>-.9:continue
  poly.material_index=material
  for i in poly.loop_indices:
   v=me.vertices[me.loops[i].vertex_index].co;uv.data[i].uv=((v.x-min(xx))/(max(xx)-min(xx)),(v.z-min(zz))/(max(zz)-min(zz)))
front_uv(pilaster,1)
carriage=bpy.data.objects['Brass carriage']
burnished=mat('Rolled brass with cast highlights',(.8,.35,.08),.23,.36,photo='cast-brass.jpg',em=.36)
carriage.data.materials.append(burnished);front_uv(carriage,1)
for ob in ['Front wheel','Rear wheel','Pinned shoulder axle','Footrest rivet']:
 bpy.data.objects[ob].data.materials[0]=mat('Polished fitting '+ob,(.82,.46,.139),.37,.28)
bed=orb('Inner shell nest lining',980,9,513,(67,51,14),twig[3])
for x,y in [(962,2),(987,23)]:
 bar('Inner nest foothold',V(x-22,y,505.8),V(x+21,y,505.8),5.5,twig[4])
box('Slate shadow under the nest',919,109,615,(406,146,14),timber,5)
box('Nest shelf front edge',907,54,624,(431,85,15),metal,4)

