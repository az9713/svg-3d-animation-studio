from common import *
def finish_art(scene,pivot,rig):
 root,covers,wings,ants,legs=rig
 jade=bpy.data.materials['Elytra • iridescent emerald lacquer']
 for o in root.children_recursive:
  if o.name.startswith('Sculpted green elytron'):
   m=jade.copy();m.name='Photographic shell lacquer';im=node(m,'ShaderNodeTexImage');im.image=bpy.data.images.load(str(D/'shell-lacquer.jpg'),check_existing=True)
   stem=next(l.from_node for l in m.node_tree.links if l.to_node==bs(m) and l.to_socket==bs(m).inputs['Base Color'])
   mx=node(m,'ShaderNodeMixRGB');mx.inputs[0].default_value=.68;link(m,stem,'Color',mx,1);link(m,im,'Color',mx,2);link(m,mx,'Color',bs(m),'Base Color')
   bs(m).inputs['Metallic'].default_value=.52;bs(m).inputs['Roughness'].default_value=.31
   uvset(o,[(1-(v.index//13)/30,1-(v.index%13)/12) for v in o.data.vertices]);o.data.materials[0]=m
 rib=material('Articulated bronze belly plates',(.093,.052,.016),.54,.36);bump(rib,66,.002)
 for j in range(7):
  u=j/7;x=-.745+j*.112;rr=sqrt(max(.08,1-((x+.18)/.67)**2))
  uvball('Overlapping ventral plate',(x,0,-.025),(.135,.26*rr,.175*rr),rib,root,24,14)
 knee=material('Dark petrol leg cuticle',(.044,.085,.046),.66,.31)
 for s,j,segs in legs:
  segs[0].data.materials[0]=knee;segs[1].data.materials[0]=knee
  for k in range(3):
   z=.43+.14*k;tube('Tibial spur',[(0,0,z),(.020,s*.021,z+.12)],[.008,.001],bpy.data.materials['Warm cuticle edge'],segs[1],4)
 # Apparent optical density builds up through the rolled lip.
 for name,color,factor in [('Aqua glass • thick rolled lip',(.088,.32,.237),.21),('Aqua glass • clear core and grazing highlights',(.24,.42,.39),.038)]:
  m=bpy.data.materials[name];mx=next(v for v in m.node_tree.nodes if v.type=='MIX_SHADER');orig=mx.inputs[0].links[0].from_node
  add=node(m,'ShaderNodeMath');add.operation='ADD';add.inputs[1].default_value=factor;link(m,orig,'Color',add,0);link(m,add,0,mx,0);bs(m).inputs['Base Color'].default_value=(*color,1)
  bs(m).inputs['Roughness'].default_value=.14
 # Fine optical highlights at the glass lip cut across both impact and escape shots.
 gl=material('Rolled lip • amber reflection',(.42,.60,.42),.65,.18)
 for rad,z,low,high in [(2.516,.081,-1.36,.15),(2.477,.195,-1.53,.16)]:
  pts=[(2.5+rad*cos(a),rad*sin(a),z) for a in [low+(high-low)*i/96 for i in range(97)]]
  tube('Rolled glass rim catchlight',pts,[.005+.002*sin(i*pi/96) for i in range(97)],gl,pivot,5)
 # Mushroom ribs are raised surfaces under the grazing morning light.
 for o in list(bpy.data.objects):
  if o.name.startswith('Radially folded cap'):
   m=o.data.materials[0]
   for v in o.data.vertices:
    j=v.index//120;k=v.index%120
    if 1<=j<=5:
     fac=1+.021*cos(40*2*pi*k/120);v.co.x*=fac;v.co.y*=fac
 # Keep surroundings below the value of the beetle. Groundcover is velvety and low.
 for o in bpy.data.objects:
  if o.name=='Moss rosettes':
   for v in o.data.vertices:v.co.z*=.69
 scene.cycles.samples=22;scene.cycles.adaptive_threshold=.055

