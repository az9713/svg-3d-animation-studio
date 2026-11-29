from pathlib import Path
import bpy, math, json, shutil, sys, os
from mathutils import Vector
R=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=1;S.cycles.use_denoising=False
S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.film_transparent=False;S.render.fps=24;S.frame_start=1;S.frame_end=384
S.world.color=(.02,.03,.05);S.view_settings.view_transform='Standard'
S.render.use_persistent_data=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
ref=R/'textures'/'reference-design-master.png';source_ref=R.parents[1]/'references'/'lantern-shoal.png'
if source_ref.exists():shutil.copy2(source_ref,ref)
imgs={};mats={}
def image_mat(p):
 k=str(p)
 if k in mats:return mats[k]
 im=bpy.data.images.load(k,check_existing=True);imgs[k]=im
 m=bpy.data.materials.new(p.stem);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
 tex=n.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Linear';em=n.new('ShaderNodeEmission');tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');out=n.new('ShaderNodeOutputMaterial')
 links=m.node_tree.links;links.new(tex.outputs['Color'],em.inputs[0]);links.new(tex.outputs['Alpha'],mix.inputs[0]);links.new(tr.outputs[0],mix.inputs[1]);links.new(em.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs[0]);mats[k]=m;return m
def solidmat(color):
 m=bpy.data.materials.new(color);m.diffuse_color=(*[int(color[i:i+2],16)/255 for i in (1,3,5)],1);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=m.diffuse_color;o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
def carp_mat():
 # Editable hue matte removes cold background between the paper fins.
 k='carp-hue-matte'
 if k in mats:return mats[k]
 m=image_mat(ref).copy();m.name=k;n=m.node_tree.nodes;lk=m.node_tree.links
 tex=next(x for x in n if x.type=='TEX_IMAGE');mix=next(x for x in n if x.type=='MIX_SHADER')
 sep=n.new('ShaderNodeSeparateColor');sep.mode='HSV';lk.new(tex.outputs['Color'],sep.inputs[0])
 lt=n.new('ShaderNodeMath');lt.operation='LESS_THAN';lt.inputs[1].default_value=.19;lk.new(sep.outputs[0],lt.inputs[0])
 sat=n.new('ShaderNodeMath');sat.operation='GREATER_THAN';sat.inputs[1].default_value=.22;lk.new(sep.outputs[1],sat.inputs[0])
 mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';lk.new(lt.outputs[0],mul.inputs[0]);lk.new(sat.outputs[0],mul.inputs[1]);lk.new(mul.outputs[0],mix.inputs[0]);mats[k]=m;return m
def shore_mat():
 if 'shoreline-feather' in mats:return mats['shoreline-feather']
 m=image_mat(ref).copy();m.name='shoreline-feather';n=m.node_tree.nodes;lk=m.node_tree.links
 tex=next(x for x in n if x.type=='TEX_IMAGE');mix=next(x for x in n if x.type=='MIX_SHADER')
 uv=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');lk.new(uv.outputs['UV'],sep.inputs[0])
 def op(kind,a,b):
  x=n.new('ShaderNodeMath');x.operation=kind
  for i,v in enumerate([a,b]):
   if isinstance(v,(float,int)):x.inputs[i].default_value=v
   else:lk.new(v,x.inputs[i])
  return x.outputs[0]
 fade=op('DIVIDE',op('SUBTRACT',.58,sep.outputs[0]),.28)
 clamp=n.new('ShaderNodeClamp');lk.new(fade,clamp.inputs[0])
 distance=op('ABSOLUTE',op('ADD',op('SUBTRACT',sep.outputs[1],op('MULTIPLY',sep.outputs[0],1.7355)),.00879),0)
 line_mask=op('GREATER_THAN',distance,.006)
 shifted=n.new('ShaderNodeVectorMath');shifted.operation='ADD';lk.new(uv.outputs['UV'],shifted.inputs[0]);shifted.inputs[1].default_value=(.012,0,0)
 neighbor=n.new('ShaderNodeTexImage');neighbor.image=tex.image;lk.new(shifted.outputs[0],neighbor.inputs[0])
 paint=n.new('ShaderNodeMixRGB');lk.new(op('SUBTRACT',1,line_mask),paint.inputs[0]);lk.new(tex.outputs['Color'],paint.inputs[1]);lk.new(neighbor.outputs['Color'],paint.inputs[2])
 em=next(x for x in n if x.type=='EMISSION');lk.new(paint.outputs[0],em.inputs[0])
 lk.new(clamp.outputs[0],mix.inputs[0]);mats['shoreline-feather']=m;return m
def poly(name,pts,y,mat,parent=None,uv=None):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,y,z) for x,z in pts],[],[list(range(len(pts)))]);me.materials.append(mat);ob=bpy.data.objects.new(name,me);S.collection.objects.link(ob)
 if parent:ob.parent=parent
 if uv:
  layer=me.uv_layers.new()
  for p in me.polygons:
   for li in p.loop_indices:layer.data[li].uv=uv[me.loops[li].vertex_index]
 return ob
def root(name,x=0,z=0,y=0,parent=None):
 o=bpy.data.objects.new(name,None);S.collection.objects.link(o);o.location=(x,y,z)
 if parent:o.parent=parent
 return o
def sprite(name,asset,x,z,w,h=None,y=0,parent=None,crop=None):
 h=h or w;p=ref if asset=='reference' else R/'textures'/(asset+'.png')
 uv=[(0,0),(1,0),(1,1),(0,1)]
 if crop:
  a,b,c,d=crop;uv=[(a,1-d),(c,1-d),(c,1-b),(a,1-b)]
 ob=poly(name,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],y,image_mat(p),parent,uv);ob.location=(x,0,z);return ob
def rect(name,x,z,w,h,col,y,parent=None):return poly(name,[(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)],y,solidmat(col),parent)
def cord(name,points,col='#edba5b',radius=.013,y=-3,parent=None):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for p,(x,z) in zip(sp.points,points):p.co=(x,y,z,1)
 ob=bpy.data.objects.new(name,cu);S.collection.objects.link(ob);ob.data.materials.append(solidmat(col));ob.parent=parent;return ob
def move_cord(ob,points):
 for p,(x,z) in zip(ob.data.splines[0].points,points):p.co.x=x;p.co.z=z
def person(name,who,x,z,scale=1,parent=None):
 r=root(name,x,z,-1,parent);r.scale=(scale,scale,scale)
 legs=[];arms=[]
 for side,xx in [('far',.19),('near',-.18)]:
  leg=root(name+' '+side+' hip',xx,1.1,.03 if side=='far' else -.02,r)
  sprite(name+' '+side+' boot & trouser',who+'-leg',0,-.54,1.38,1.38,0,leg);legs.append(leg)
 sprite(name+' coat',who+'-body',0,1.4,1.85,1.85,-.05,r)
 for side,xx in [('far',-.30),('near',.32)]:
  arm=root(name+' '+side+' shoulder',xx,1.88,-.01 if side=='far' else -.14,r)
  sprite(name+' '+side+' sleeve and hand',who+'-arm',0,-.48,1.35,1.35,0,arm);arms.append(arm)
 head=root(name+' head pivot',0,1.94,-.17,r);sprite(name+' face',who+'-head',0,.22,1.66,1.66,0,head)
 return dict(root=r,legs=legs,arms=arms,head=head)
def setpose(p,arms=(0,0),legs=(0,0),head=0):
 for o,a in zip(p['arms'],arms):o.rotation_euler.y=math.radians(a)
 for o,a in zip(p['legs'],legs):o.rotation_euler.y=math.radians(a)
 p['head'].rotation_euler.y=math.radians(head)
def key(o,f):
 o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f);o.keyframe_insert('scale',frame=f)
def pkey(p,f):
 for o in [p['root'],p['head'],*p['arms'],*p['legs']]:key(o,f)
def backdrop(off):
 # The original art supplies real mountains, watercolor sky and breaking sea.
 sprite('painted sky / mountains', 'reference',off,2.1,18.5,5.8,4,crop=(.57,0,1,.247))
 sprite('painted ocean','reference',off,-2.0,18.5,6.5,3.8,crop=(.365,.49,.705,.99))
 # Fixed distant shore; its piers and roofs never inherit the ferry transform.
 shore=[(0,411),(48,404),(78,382),(131,385),(164,419),(203,402),(228,427),(259,421),(278,392),(331,393),(367,420),(405,425),(442,408),(467,429),(513,432),(554,451),(606,447),(659,468),(720,467),(777,494),(826,507),(874,549),(925,572),(962,603),(1010,625),(0,700)]
 pts=[(off-8+a/1010*9.2,1.0-(b-380)/320*3.4) for a,b in shore];uv=[(a/1536,1-b/1024) for a,b in shore]
 poly('shaped painted shoreline',pts,3.3,shore_mat(),uv=uv)
 fog=sprite('low fog', 'fog',off,1.05,19,1.1,3.45)
 return fog
def ferry(name,x,z,scale=1):
 r=root(name,x,z,0);r.scale=(scale,scale,scale)
 sprite(name+' hull and wheelhouse','boat',0,0,5.3,2.12,0,r)
 people=[]
 for j in range(6):
  p=person(name+f' passenger {j+1}','boy' if j%3==0 else 'dad',-1.82+j*.65,.10,.20,r);people.append(p)
 # White bulwark is in front of passenger feet, below the cabin windows.
 rect(name+' front bulwark',.03,-.12,4.02,.28,'#c5c8af',-1.24,r)
 return r,people
def fish(name,x,z,w):
 r=root(name,x,z,-2.2);h=w*1024/1536
 # A single UV mesh cut directly to the approved carp outline (not a dense trace).
 outline=[(0,0),(78,0),(147,39),(182,101),(291,81),(254,30),(238,0),(287,0),(339,54),(397,78),(427,68),(414,38),(466,20),(524,25),(556,17),(621,24),(662,36),(738,35),(796,44),(844,63),(869,88),(870,131),(850,173),(817,210),(775,232),(722,249),(650,276),(588,291),(543,307),(510,348),(466,374),(405,386),(361,380),(421,355),(454,313),(479,287),(411,302),(345,307),(287,304),(229,283),(189,294),(140,332),(91,355),(48,359),(0,391),(0,318),(63,276),(112,262),(164,270),(199,267),(164,235),(132,192),(111,150),(74,145),(44,127),(0,128)]
 pts=[((a/1536-.29)*w,(.2-b/1024)*h) for a,b in outline];uv=[(a/1536,1-b/1024) for a,b in outline]
 poly(name+' approved paper carp',pts,0,carp_mat(),r,uv)
 return r
def worldpoint(o,v=(0,0,0)):
 bpy.context.view_layer.update();p=o.matrix_world@Vector(v);return(p.x,p.z)
def text(name,body,x,z,size=.38,y=-6,parent=None):
 cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.align_x='CENTER';cu.size=size;cu.extrude=0;cu.space_character=1.1
 ob=bpy.data.objects.new(name,cu);S.collection.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler=(math.pi/2,0,0);ob.data.materials.append(solidmat('#fff1cd'));ob.parent=parent;return ob
def caption(off,body):
 r=root(body,off,-3.7,-5);sprite('caption panel','subtitle-bg',0,0,12.4,1.12,0,r);text('spoken dialogue',body,0,-.14,.40,-.1,r);return r

# SET A: cabin. Same boy and ferry design; an approaching rock fills right window.
fogA=backdrop(0);cab=root('cabin frame')
rect('cabin left',-6.9,.2,2.3,9,'#274752',-1.6);rect('cabin right',6.9,.2,2.3,9,'#274752',-1.6)
rect('cabin roof',0,3.8,16,1.8,'#233d49',-1.6);rect('cabin sill',0,-2.5,16,1.2,'#735f45',-1.6)
for xx in [-5.7,0,5.7]:rect('window brass mullion',xx,.7,.13,5.6,'#a58e5f',-1.5)
boyA=person('BOY / cabin','boy',-2.45,-2.01,1.12);drawA=sprite('boy drawing','drawing',-1.58,.43,1.1,1.1,-2)
wheel=cord('skipper wheel',[(3.4+math.sin(i/40*math.tau)*.77,-.35+math.cos(i/40*math.tau)*.77) for i in range(41)],'#b9955e',.065,-2.4)
skipper=person('skipper','dad',3.8,-2.05,.96);rockA=sprite('rock outside window','rock',8,-.6,3.9,3.5,.7)
capA=caption(0,"Dad’s on the pier!");capA2=caption(0,'Hold on!')

# SET B: fixed pier, father clips the lamp and pays out the kite line.
fogB=backdrop(30);sprite('launch pier','pier',30,-3.25,18,3.0,-.2)
dadB=person('DAD / launch','dad',27.2,-2.59,1.18);fishB=fish('CARP / launch',25.1,-1.2,13.6);fishB.location.y=.2
lampB=sprite('amber lamp in carp mouth','lamp',34.1,1.2,1.0,1.0,-2.5)
cordB=cord('unbroken kite cord / launch',[(28,0),(32,1)],parent=None)
clip=cord('carp bridle / launch',[(33,1),(34,1),(34.5,1)],radius=.012)
sprite('launch bollard','bollard',25.3,-2.70,1.6,1.6,-1.5)

# SET C: the designed hero shot, curved wake and physical rock clearance.
fogC=backdrop(60);sprite('hero stone pier','pier',54.4,-3.18,6.6,2.9,-.25)
dadC=person('DAD / hero','dad',54.2,-2.55,.75);fishC=fish('CARP / hero',55.8,2.4,16.5)
lampC=sprite('lamp glowing in mouth / hero','lamp',61.6,2.2,.85,.85,-2.5)
shipC,crowdC=ferry('FERRY / safe channel',66,-1.1,.91)
rockC=sprite('BLACK ROCK / fixed seabed','rock',64.75,-2.43,2.6,2.3,-.1)
cordC=cord('unbroken kite cord / hero',[(55,0),(59,2)])
bridleC=cord('carp bridle / hero',[(60,2),(61,2),(62,2)])
wake=cord('ferry curved wake',[(68,-1.8)]*50,'#d3e5db',.047,1.5)
boyC=person('BOY / pointing at carp','boy',-1.8,.1,.24,shipC)
capC=caption(60,'There!')

# SET D: actual moving mooring line drops over shore-fixed bollard.
fogD=backdrop(90);sprite('mooring pier','pier',90,-2.5,17,4,-.15)
boll=sprite('fixed bollard / rope contact','bollard',90,-.95,3.8,3.8,-1)
ropeD=cord('mooring rope loop',[(90,1)]*65,'#e5bd79',.045,-1.3)
ropeLead=cord('mooring line lead to ferry',[(90,0),(97,1)],'#e5bd79',.045,-1.3)

# SET E: stationary moored ferry, gangplank firmly landing on the pier, run and hug.
fogE=backdrop(120);shipE,crowdE=ferry('FERRY / moored',124,0,.90)
cord('upper deck front rail',[(-2.05,1.12),(1.94,1.12)],'#e3d1a7',.022,-1.4,shipE)
for xx in [-2.0,-1.35,-.7,-.05,.6,1.25,1.9]:cord('upper deck rail support',[(xx,.73),(xx,1.12)],'#9f8b65',.014,-1.4,shipE)
sprite('reunion pier','pier',120,-3.02,18,3.1,-.25)
plank=poly('gangplank supported at both ends',[(121.35,-1.84),(123.5,-.48),(123.75,-.62),(121.55,-2.00)],-1.4,solidmat('#b4925d'))
for dz in [0,.13]:cord('gangplank edge',[(121.4,-1.84+dz),(123.5,-.48+dz)],'#e1c18b',.022,-1.42)
dadE=person('DAD / reunion','dad',117.98,-1.84,.91);boyE=person('BOY / reunion','boy',123.4,-.52,.59)
sprite('reunion bollard','bollard',116.45,-2.0,1.4,1.4,-1.35)
cord('taut mooring line to ship',[(116.45,-1.80),(118,-1.35),(122,-.58)],'#d6b273',.022,.2)
fishE=fish('CARP / finale',119,3.0,6.2);cordE=cord('kite line / finale',[(118,-.3),(119,2.2)],radius=.010)
drawingE=sprite('drawing held in hug','drawing',119.0,-.35,.67,.67,-2.0)
capDad=caption(120,'You saw my fish?');capBoy=caption(120,'EVERYBODY saw it!')
capDad.location.z=-2.95;capBoy.location.z=-2.95

camdata=bpy.data.cameras.new('Cinema Camera');cam=bpy.data.objects.new('Cinema Camera',camdata);S.collection.objects.link(cam);S.camera=cam;cam.location=(0,-40,0);cam.rotation_euler=(math.pi/2,0,0);camdata.type='ORTHO';camdata.ortho_scale=16
def ease(a):return max(0,min(1,a))**2*(3-2*max(0,min(1,a)))
samples=[]
for f in range(1,385):
 t=(f-1)/24
 # Camera cuts; a slight move accompanies each dramatic beat.
 off=0 if t<3 else 30 if t<6 else 60 if t<10.5 else 90 if t<11.75 else 120
 cam.location.x=off;cam.location.z=0;camdata.ortho_scale=16
 if t>=11.75:cam.location.x=120.5;cam.location.z=-.1;camdata.ortho_scale=12.2
 key(cam,f);camdata.keyframe_insert('ortho_scale',frame=f)
 for c,visible in [(capA,t<1.52),(capA2,1.62<t<2.78),(capC,6.02<t<6.85),(capDad,13.05<t<14.22),(capBoy,14.23<t<15.98)]:
  c.scale=(1,1,1) if visible else (0,0,0);key(c,f)
 # Cabin pointing, tilt toward the danger; drawing remains held at raised hand.
 setpose(boyA,arms=(-114,25),legs=(0,0),head=-8 if t<1.5 else 9);pkey(boyA,f)
 setpose(skipper,arms=(-54,64),head=8*math.sin(t*3));pkey(skipper,f)
 rockA.location.x=max(-.7,8-3.0*t);key(rockA,f)
 # Lamp starts in Dad's hand, reaches the kite mouth and ascends together.
 q=ease((t-3.0)/1.1);rise=ease((t-4.12)/1.5)
 setpose(dadB,arms=(-100+39*rise,-75+15*rise),legs=(-7,6),head=-7);pkey(dadB,f)
 anchor=worldpoint(dadB['arms'][1],(0,0,-.94))
 fishB.location.z=anchor[1]-.55+3.5*rise;fishB.location.x=anchor[0]-3.55+.8*rise+.10*math.sin(t*2)*rise;fishB.rotation_euler.y=.025*math.sin(t*3)*rise;key(fishB,f)
 mouth=worldpoint(fishB,(3.55,0,.55));knot=worldpoint(fishB,(1.6,0,-.7))
 lampB.location.x=anchor[0]+(mouth[0]-anchor[0])*q;lampB.location.z=anchor[1]+(mouth[1]-anchor[1])*q;key(lampB,f)
 move_cord(cordB,[anchor,knot]);move_cord(clip,[worldpoint(fishB,(1.7,0,.70)),knot,mouth])
 for ob in [cordB,clip]:
  for p in ob.data.splines[0].points:p.keyframe_insert('co',frame=f)
 # Vessel steers above the fixed rock. Wake records the curved trajectory.
 u=max(0,min(1,(t-6)/4.5));shipC.location.x=66.3-3.5*u;shipC.location.z=-.45+1.05*math.sin(u*math.pi*.62);shipC.rotation_euler.y=.015*math.sin(t*3);key(shipC,f)
 fishC.location.z=2.25+.08*math.sin(t*3);fishC.rotation_euler.y=.015*math.sin(t*3+.4);key(fishC,f)
 setpose(dadC,arms=(-95,-67),legs=(-8,9),head=-9);pkey(dadC,f)
 anchorC=worldpoint(dadC['arms'][1],(0,0,-.94));knotC=worldpoint(fishC,(2.0,0,-1.03));mouthC=worldpoint(fishC,(4.34,0,.70))
 move_cord(cordC,[anchorC,knotC]);move_cord(bridleC,[worldpoint(fishC,(2.13,0,.59)),knotC,mouthC]);lampC.location.x=mouthC[0];lampC.location.z=mouthC[1];key(lampC,f)
 for ob in [cordC,bridleC]:
  for p in ob.data.splines[0].points:p.keyframe_insert('co',frame=f)
 trail=[]
 for j in range(50):
  v=u-(j/49)*.70;trail.append((66.3-3.5*v+2.25,-.45+1.05*math.sin(v*math.pi*.62)-.64+.035*math.sin(j*.9+t*5)))
 move_cord(wake,trail)
 for p in wake.data.splines[0].points:p.keyframe_insert('co',frame=f)
 setpose(boyC,arms=(120,-145),head=-16);pkey(boyC,f)
 for p in crowdC:setpose(p,arms=(0,0),head=-5);pkey(p,f)
 # Mooring: loop clears the head of the bollard then settles around the neck.
 drop=ease((t-10.5)/.95);rx=.98-.35*drop;zz=2.5-3.25*drop
 loop=[(90+rx*math.cos(j/64*math.tau),zz+.22*math.sin(j/64*math.tau)) for j in range(65)]
 move_cord(ropeD,loop);move_cord(ropeLead,[loop[0],(96.6,.5)])
 for ob in [ropeD,ropeLead]:
  for p in ob.data.splines[0].points:p.keyframe_insert('co',frame=f)
 # Exact gangplank slope; planted run ends at Dad's embracing arms.
 run=ease((t-11.75)/1.47);bx=123.4-4.75*run;bz=-.52 if bx>123.4 else (-.52-(123.4-bx)*1.32/2.05 if bx>121.35 else -1.84)
 boyE['root'].location.x=bx;boyE['root'].location.z=bz
 swing=23*math.sin(t*22)*(1-ease((t-12.95)/.22));hug=ease((t-13.03)/.32)
 boyE['root'].rotation_euler.y=math.radians(-12*hug)
 setpose(boyE,arms=(swing*(1-hug)+70*hug,-swing*(1-hug)+90*hug),legs=(swing,-swing),head=-11*hug);pkey(boyE,f)
 dadE['root'].rotation_euler.y=math.radians(5*hug)
 setpose(dadE,arms=(-68-12*hug,-95+70*hug),legs=(0,0),head=13*hug);pkey(dadE,f)
 drawingE.location.x=bx-.14;drawingE.location.z=bz+.66;drawingE.rotation_euler.y=.12*hug;key(drawingE,f)
 fishE.location.z=3+.065*math.sin(t*3);key(fishE,f)
 move_cord(cordE,[worldpoint(dadE['arms'][0],(0,0,-.94)),worldpoint(fishE,(.9,0,-.32))])
 for p in cordE.data.splines[0].points:p.keyframe_insert('co',frame=f)
 for j,p in enumerate(crowdE):
  # Crowd stands on the open upper deck to make the last-line wave readable.
  p['root'].scale=(.27,.27,.27);p['root'].location.z=.75
  a=128+24*math.sin(t*7+j*.6) if t>13.6 else 10
  setpose(p,arms=(-a,a),head=5*math.sin(t*3+j));pkey(p,f)
 if 6<=t<=10.5:
  # Axis-aligned hull/rock envelope is deliberately conservative.
  hull_bottom=shipC.location.z-.69*.91;rock_top=-2.43+(.5-85/400)*2.3
  samples.append(dict(frame=f,hull_bottom=round(hull_bottom,4),rock_top=round(rock_top,4),vertical_clearance=round(hull_bottom-rock_top,4),ship_x=round(shipC.location.x,4)))
for action in bpy.data.actions:
 try:
  for fc in action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 except:pass
# All objects are genuine editable meshes/curves, materials and baked transform rigs.
S['film']='Lantern Shoal';S['design']='Approved lantern-shoal.png, watercolor cut-paper staging';S['physical_units']='Illustrative world units; not a fluid or cloth simulation';S['SVG_edit']='Run make_assets.py after vector edits, then build_scene.py'
bpy.ops.file.pack_all();S.frame_set(198);bpy.ops.wm.save_as_mainfile(filepath=str(R/'lantern-shoal.blend'))
(R/'physical-samples.json').write_text(json.dumps(samples,indent=2))
print('SCENE_READY',len(bpy.data.objects),'objects',flush=True)
mode=os.getenv('LANTERN_PASS','samples')
if mode=='samples':frames=[1,40,77,110,145,175,198,230,260,280,290,309,326,345,378]
elif mode=='proof':frames=range(169,217)
elif mode=='final':frames=range(int(os.getenv('LANTERN_FIRST','1')),int(os.getenv('LANTERN_LAST','384'))+1)
else:frames=[]
for f in frames:
 S.frame_set(f);S.render.filepath=str(R/('frames' if mode=='final' else 'checks')/f'{f:04}.png');bpy.ops.render.render(write_still=True)

