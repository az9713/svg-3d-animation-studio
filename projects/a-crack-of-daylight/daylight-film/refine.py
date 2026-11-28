from common import *
def refine(scene,pivot,rig):
 # Match the practical macro lighting and air of the established photographic frames.
 bg=bpy.data.objects['Distant woodland'];bg.hide_render=True
 m=texmat('Sunrise forest photographic backing','forest.png',True)
 o=mesh('Autumn woodland backing',[(-4.65,4.8,-1.14),(4.95,4.8,-1.14),(4.95,4.8,4.26),(-4.65,4.8,4.26)],[(0,1,2,3)],m);uvset(o,[(0,0),(1,0),(1,1),(0,1)])
 next(nd for nd in m.node_tree.nodes if nd.type=='EMISSION').inputs['Strength'].default_value=1.42
 m=bpy.data.materials['Forest floor • photographic relief'];tex=node(m,'ShaderNodeNewGeometry');sep=node(m,'ShaderNodeSeparateXYZ');link(m,tex,'Position',sep,'Vector');r=node(m,'ShaderNodeMapRange');r.inputs['From Min'].default_value=.9;r.inputs['From Max'].default_value=3.5;link(m,sep,'Y',r,'Value');mix=node(m,'ShaderNodeMixShader');trans=node(m,'ShaderNodeBsdfTransparent');link(m,r,'Result',mix,0);link(m,bs(m),0,mix,1);link(m,trans,0,mix,2);link(m,mix,0,m.node_tree.nodes['Material Output'],'Surface')
 for matname,maxmix in [('Aqua glass • clear core and grazing highlights',.14),('Aqua glass • thick rolled lip',.38)]:
  m=bpy.data.materials[matname];mx=next(v for v in m.node_tree.nodes if v.type=='MIX_SHADER')
  geom=node(m,'ShaderNodeNewGeometry');dot=node(m,'ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';link(m,geom,'Incoming',dot,0);link(m,geom,'Normal',dot,1)
  ab=node(m,'ShaderNodeMath');ab.operation='ABSOLUTE';link(m,dot,'Value',ab,0)
  rate=ramp(m,ab,'Value',[(0,(maxmix,)*3),(.18,(maxmix*.32,)*3),(.55,(.025,)*3),(1,(.008,)*3)])
  link(m,rate,'Color',mx,0);bs(m).inputs['Metallic'].default_value=.48;bs(m).inputs['Roughness'].default_value=.16
  bs(m).inputs['Base Color'].default_value=(.16,.37,.30,1)
  m.surface_render_method='BLENDED'
 # Give the cuticle a dome and a warmer metal underside. Mesh coordinate changes preserve real hinges.
 for o in bpy.data.objects:
  if o.name.startswith(('Sculpted green elytron','Copper elytral margin','Engraved elytral stria')):
   for v in o.data.vertices:
    v.co.z+=.087*max(0,1-((v.co.x+.40)/.58)**2)-.078*(abs(v.co.y)/.28)**2
  if o.name.startswith('Ventral abdominal sternite'):o.hide_render=True
 m=bpy.data.materials['Elytra • iridescent emerald lacquer']
 for nd in m.node_tree.nodes:
  if nd.type=='BUMP':nd.inputs['Distance'].default_value=.00085;nd.inputs['Strength'].default_value=.12
 bs(m).inputs['Roughness'].default_value=.25
 # Fine copper speckles on emerald pigment appear only on a fraction of the shell.
 orig=next(k for k in m.node_tree.nodes if k.type=='VALTORGB');q=noise(m,165,2);speck=ramp(m,q,'Fac',[(.56,(0,0,0)),(.7,(.8,.8,.8))]);mx=node(m,'ShaderNodeMixRGB');link(m,speck,'Color',mx,0);link(m,orig,'Color',mx,1);mx.inputs[2].default_value=(.43,.22,.025,1);link(m,mx,'Color',bs(m),'Base Color')
 # Smaller, darker moss rosettes with secondary sporophytes and glassy dew.
 moss=bpy.data.objects['Moss rosettes']
 for v in moss.data.vertices:v.co.z*=.39
 for mat in moss.data.materials:
  b=bs(mat);col=b.inputs['Base Color'].default_value;b.inputs['Base Color'].default_value=tuple(c*.53 for c in col[:3])+(1,)
 rng=random.Random(23);green=material('Moss sporophyte stalk',(.18,.215,.025));seed=material('Amber sporophyte capsule',(.31,.245,.028),.1,.25)
 for i in range(95):
  x=rng.uniform(-3.6,4);y=rng.uniform(-2.8,2.8)
  if abs(y)<.85 or (y<0 and -.5<x<.5):continue
  h=rng.uniform(.065,.25);tube('Delicate moss stalk',[(x,y,0),(x+.018,y,.6*h),(x+.04,y,h)],[.005,.004,.003],green,n=4)
  uvball('Moss seed head',(x+.044,y,h),(.022,.012,.013),seed,seg=8,rings=5)
 # A denser render mesh preserves the SVG V notch. Add the photographic leaf's small veins.
 leaf=bpy.data.materials['Beech • SVG pigments and venation'];img=node(leaf,'ShaderNodeTexImage');img.image=bpy.data.images.load(str(D/'leaf-surface.jpg'))
 orig=next(v for v in leaf.node_tree.nodes if v.type=='MIX_RGB');blend=node(leaf,'ShaderNodeMixRGB');blend.inputs[0].default_value=.88;link(leaf,orig,'Color',blend,1);link(leaf,img,'Color',blend,2);link(leaf,blend,'Color',bs(leaf),'Base Color')
 for matname in ['Inkcap • warm ivory gills','Inkcap • pleated vellum','Stipe • satin ivory']:
  m=bpy.data.materials[matname];b=bs(m);b.inputs['Subsurface Weight'].default_value=.07;b.inputs['Subsurface Scale'].default_value=.09
  if matname.startswith('Inkcap • pleated'):
   tex=noise(m,12,3);rr=ramp(m,tex,'Fac',[(.1,(.37,.20,.092)),(.8,(.94,.78,.50))]);link(m,rr,'Color',b,'Base Color')
 scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True;scene.cycles.transparent_max_bounces=16;scene.cycles.max_bounces=5;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.068
 prefs=bpy.context.preferences.addons['cycles'].preferences
 try:
  prefs.compute_device_type='OPTIX';prefs.get_devices()
  for dev in prefs.devices:dev.use=dev.type=='OPTIX'
  if any(dev.use for dev in prefs.devices):scene.cycles.device='GPU'
 except Exception as ex:print('Cycles device fallback:',ex)

