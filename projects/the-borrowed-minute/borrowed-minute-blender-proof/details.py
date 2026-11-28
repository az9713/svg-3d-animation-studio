# Shared scene namespace. All fittings and plumage are geometry in the proof.
woodside=mat('Burnished longgrain',(.26,.075,.019),.08,.42)
for x in (1132,1241):box('Door bead',x,-180,355,(13,12,795),woodside,5)
for v in (205,452):
 bar('Door hinge knuckle',V(1157,-191,v-45),V(1157,-191,v+45),9,metal)
 for dv in (-24,22):
  box('Hammered hinge leaf',1171,-185,v+dv,(27,7,20),metal,2)
  disk('Hinge screw',1176,-191,v+dv,2,3,dark)
# Solid curved light-catching limbs, downy wing and individual breast filaments.
apricot=mat('Chick toe amber',(.88,.305,.052),.02,.41)
for o in parts:
 if o.name.startswith(('Gripping toe','Chick tarsus')):o.data.materials[0]=apricot
for side in [-1,1]:
 o=orb('Folded chick pinion',817+side*41,-11,464,(20,24,45),gold)
 o.rotation_euler.y=side*.28;parent(o,baby)
vs=[];fs=[];rng2=random.Random(42)
pale=mat('Honey coloured down tips',(.84,.43,.10),0,.85)
for i in range(4700):
 zz=rng2.uniform(-1,1);a=rng2.uniform(0,2*pi);t=(1-zz*zz)**.5
 normal=Vector((t*cos(a),t*sin(a),zz))
 pt=V(819,-2,471)+Vector((53*normal.x,44*normal.y,61*normal.z))
 tangent=normal.cross(Vector((0,1,0))).normalized()
 length=rng2.uniform(1.8,4.6);taper=rng2.uniform(.11,.32)
 tip=pt+normal*length+Vector((.8,0,-1.4));k=len(vs);vs.extend([pt-tangent*taper,pt+tangent*taper,tip]);fs.append((k,k+1,k+2))
fuzz=meshes('Down filaments on breast',vs,fs,pale);parent(fuzz,baby)
# Blend the restored forehead into the approved closed eye as the eyelids close.
nt=facemat.node_tree;old=next(n for n in nt.nodes if n.type=='TEX_IMAGE');awake=nt.nodes.new('ShaderNodeTexImage');awake.image=bpy.data.images.load(str(A/'awake.jpg'),check_existing=True)
mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(awake.outputs['Color'],mix.inputs[1]);nt.links.new(old.outputs['Color'],mix.inputs[2])
b=nt.nodes.get('Principled BSDF')
for dest in ['Base Color','Emission Color']:nt.links.new(mix.outputs[0],b.inputs[dest])
for f,val in [(1,0),(34,0),(42,1),(48,1)]:
 mix.inputs[0].default_value=val;mix.inputs[0].keyframe_insert(data_path='default_value',frame=f)
# Many real front faces visible edge-on along the breast. Woven fibres catch the window.
for j in range(26):
 x=336+j*23;y=-55-3*(j%3)
 box('Carriage edge casting',x,y,630,(23.4,8,4),metal,1)


# The bearings continue into the clockworks behind the stage.
bar('Great wheel axle',V(911,244,195),V(911,380,195),15,metal)
disk('Fastener on great wheel',911,238,195,11,8,metal)
box('Backplate beam',912,332,265,(30,22,584),timber,5)
box('Rear crossmember',800,346,342,(1120,40,20),timber,5)
