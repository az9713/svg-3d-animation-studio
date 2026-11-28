"""Local Blender proof. Units are layout units, the width of one reference pixel."""
from pathlib import Path
import bpy, bmesh, math, os, random, sys, json
import numpy as np
from mathutils import Vector
from math import sin,cos,pi
D=Path(__file__).resolve().parent; A=D/'assets'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Rim and wing - two second proof'
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.cycles.max_bounces=3
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for device in p.devices:device.use=device.type=='OPTIX'
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except RuntimeError:pass
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1;s.frame_end=48;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='Standard'
world=bpy.data.worlds.new('Soft reflected workshop light');s.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.47,.39,.32,1);world.node_tree.nodes['Background'].inputs[1].default_value=.57
def V(x,y,v):return Vector((x,y,706-v))
def empty(n,pt):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.location=pt;return o
def mat(n,c,metal=0,rough=.53,photo=None,em=.0):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
 if photo:
  tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(A/photo),check_existing=True)
  m.node_tree.links.new(tex.outputs['Color'],b.inputs['Base Color'])
  if em:
   m.node_tree.links.new(tex.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
 return m
def meshes(n,vs,fs,m):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update()
 o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m);return o
def sm(o):
 for f in o.data.polygons:f.use_smooth=True
def bevel(o,r):
 b=o.modifiers.new('Rounded tool edges','BEVEL');b.width=r;b.segments=3
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
def box(n,x,y,v,sz,m,r=2):
 bpy.ops.mesh.primitive_cube_add(size=1,location=V(x,y,v));o=bpy.context.object;o.name=n
 for vert in o.data.vertices:
  for i in range(3):vert.co[i]*=sz[i]
 o.data.materials.append(m)
 if r:bevel(o,r)
 return o
def orb(n,x,y,v,sz,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=24,location=V(x,y,v))
 o=bpy.context.object;o.name=n;o.scale=sz;o.data.materials.append(m);sm(o);return o
def bar(n,a,b,r,m,r2=None):
 a,b=Vector(a),Vector(b);axis=b-a
 bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r if r2 is None else r2,depth=axis.length,location=(a+b)/2)
 o=bpy.context.object;o.name=n;o.rotation_euler=axis.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);sm(o);return o
def disk(n,x,y,v,r,h,m):
 return bar(n,V(x,y+h/2,v),V(x,y-h/2,v),r,m)
def parent(o,root):
 o.parent=root;o.location-=root.location
def rigmesh(name,y,pivot,m):
 dat=np.load(A/(name+'.npz'));vs=dat['vertices'].copy();vs[:,1]+=y;fs=dat['faces']
 o=meshes(name,vs.tolist(),fs.tolist(),m)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
 uv=o.data.uv_layers.new()
 for loop in o.data.loops:
  x,_,z=o.data.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(x/1254,z/706)
 for vv in o.data.vertices:
  if name=='wing':
   phase=max(0,min(1,(vv.co.x-833)/80))
   vv.co.y-=38*phase*phase*(3-2*phase)
  vv.co-=pivot
 o.location=pivot;sm(o);return o
photo=mat('Approved marquetry carving',(.6,.2,.08),photo='approved-embrace.jpg',em=.48)
torso=mat('Cherrywood underneath the shoulder',(.3,.1,.04),photo='torso.jpg',em=.47)
facemat=mat('Approved golden down and eyelids',(.9,.5,.2),photo='chick-face.jpg',em=.48)
gold=mat('Dense golden down',(.78,.34,.065),photo='breast.jpg',em=.24)
timber=mat('Quarter sawn cherry',(.32,.12,.03),photo='wood.jpg',em=.10)
metal=mat('Antique brass',(.48,.215,.061),.68,.32);dark=mat('Blued hands and numerals',(.025,.017,.013),.30,.30)
ivory=mat('Antique ivory enamel',(.84,.65,.39),.04,.45)
bronze=mat('Wheel patina',(.24,.105,.039),.42,.55)
twig=[mat('Willow '+str(i),(.12+.036*i,.043+.016*i,.014+.007*i),.0,.7) for i in range(5)]
# Casing and an actual front-mounted dial. The room is along world -Y.
front=-180
box('Front fascia under dial',15,-150,350,(528,60,810),timber,12)
box('Right pilaster',1196,-110,347,(164,132,816),timber,10)
box('Right moulding',1124,-160,352,(26,37,786),timber,8)
box('Crown moulding',626,-125,-30,(1330,94,93),timber,18)
box('Front sill',635,-120,701,(1440,118,37),timber,9)
box('Nest stage',791,65,703,(985,227,26),timber,6)
box('Shadowed case back',622,380,330,(1860,45,1010),mat('Dark walnut inner lining',(.051,.021,.009)))
dialx=0; dialv=263;radius=248
disk('Outer bezel',dialx,front-7,dialv,radius,14,metal)
disk('Ivory dial',dialx,front-17,dialv,radius-8,7,ivory)
def dialring(r,width):
 cu=bpy.data.curves.new('Turned circle','CURVE');cu.dimensions='3D';cu.bevel_depth=width;cu.bevel_resolution=2
 sp=cu.splines.new('POLY');sp.points.add(96)
 for i,pt in enumerate(sp.points):
  a=i*2*pi/96;pt.co=(*V(dialx+r*sin(a),front-21.5,dialv-r*cos(a)),1)
 o=bpy.data.objects.new('Engraved chapter ring',cu);s.collection.objects.link(o);cu.materials.append(metal)
for r in (radius-11,radius-28):dialring(r,1.25)
for i in range(60):
 a=i*pi/30;rr=radius-11;dd=12 if i%5==0 else 6
 bar('Dial index',V(dialx+(rr-dd)*sin(a),front-23,dialv-(rr-dd)*cos(a)),V(dialx+rr*sin(a),front-23,dialv-rr*cos(a)),1.5 if i%5==0 else .85,dark)
font=next((p for p in [Path('C:/Windows/Fonts/timesbd.ttf'),Path('C:/Windows/Fonts/georgiab.ttf')] if p.exists()),None)
roman=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
for i,num in enumerate(roman):
 a=i*2*pi/12;c=bpy.data.curves.new(num,'FONT');c.body=num;c.size=52;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.7
 if font:c.font=bpy.data.fonts.load(str(font),check_existing=True)
 o=bpy.data.objects.new('Numeral '+num,c);s.collection.objects.link(o);o.location=V(dialx+193*sin(a),front-23,dialv-193*cos(a));o.rotation_euler.x=pi/2;c.materials.append(dark)
for j,(rr,y,ww) in enumerate([(146,front-32,10),(191,front-39,6)]):
 xy=[(0,10),(-ww,0),(-ww*.5,-rr*.4),(-ww,-rr*.62),(0,-rr),(ww,-rr*.62),(ww*.5,-rr*.4),(ww,0)]
 hand=meshes(('Hour hand','Minute hand')[j],[V(dialx+x,y,dialv+v) for x,v in xy],[tuple(range(len(xy)))],dark);hand.modifiers.new('Forged hand thickness','SOLIDIFY').thickness=2
disk('Hands arbor',dialx,front-45,dialv,14,7,metal)
def gear(cx,y,v,r):
 N=36;vs=[];faces=[]
 for j in range(4*N):
  a=2*pi*j/(4*N)
  for rr,dy in [(r*(1 if j%4 in [1,2] else .956),0),(r*.86,0),(r*.86,18),(r*(1 if j%4 in [1,2] else .956),18)]:
   vs.append(V(cx+rr*cos(a),y+dy,v+rr*sin(a)))
 for j in range(4*N):
  for k in range(4):faces.append((4*j+k,4*((j+1)%(4*N))+k,4*((j+1)%(4*N))+(k+1)%4,4*j+(k+1)%4))
 o=meshes('Great wheel',vs,faces,bronze)
 for j in range(7):
  a=j*2*pi/7+.2;bar('Wheel spoke',V(cx,y+5,v),V(cx+r*.89*cos(a),y+5,v+r*.89*sin(a)),8,bronze,10)
 disk('Turned hub',cx,y,v,23,25,bronze)
gear(911,249,195,219);gear(643,276,85,94)
# The mechanical perch, axle and nest carry load throughout the shot.
box('Brass carriage',692,54,646,(777,198,30),metal,6)
disk('Front wheel',396,-33,665,25,18,metal);disk('Rear wheel',968,-33,665,25,18,metal)
bar('Toe support',V(384,-17,625),V(384,-17,544),17,metal)
bar('Perch rod',V(330,-17,543),V(546,24,503),11,metal)
disk('Footrest rivet',387,-48,558,15,13,metal)
rng=random.Random(304)
def spline(n,pts,rads,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=1;cu.bevel_resolution=1
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,xyz,r in zip(sp.points,pts,rads):p.co=(*xyz,1);p.radius=r
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);cu.materials.append(m);return o
for k in range(137):
 z=k%9/8;r=104+60*z+rng.uniform(-18,19);start=rng.uniform(0,2*pi);arc=rng.uniform(1.6,4.1);pts=[];rads=[]
 for j in range(24):
  u=j/23;a=start+u*arc;rr=r+4*sin(a*6+k)
  pts.append(V(933+1.23*rr*cos(a),41+.76*rr*sin(a),596-66*z+10*sin(4*a+k)+5*sin(13*u+k)))
  rads.append((2+2.7*(1-z*.4))*(.33+.67*sin(pi*u)**.4))
 spline('Bent willow',pts,rads,twig[k%5])
orb('Soft nest bed',874,28,582,(138,89,41),twig[1])
bar('Landing twig',V(765,-13,549),V(880,-13,549),6.5,twig[3])
# Closed wood and down forms have camera-registered surface grain and real thickness.
body=rigmesh('body',46,V(498,46,295),torso)
leg=rigmesh('leg',7,V(334,7,433),photo)
head=rigmesh('head',6,V(541,6,230),photo)
wing=rigmesh('wing',-78,V(534,-78,262),photo)
trim=rigmesh('trim',-194,V(165,-194,607),photo)
pin=disk('Pinned shoulder axle',535,-101,262,13,14,metal)
# A hollow egg with a jagged, lower exit on its left side and a taller rear lip.
shellmat=mat('Speckled celadon shell',(.58,.66,.41),0,.5)
nt=shellmat.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=11;n.inputs['Detail'].default_value=3.2
ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.59;ramp.color_ramp.elements[0].color=(.70,.73,.49,1);ramp.color_ramp.elements[1].position=.62;ramp.color_ramp.elements[1].color=(.22,.103,.049,1);nt.links.new(n.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
inside=mat('Egg inner membrane',(.88,.71,.48),0,.63)
N,M=112,16;vs=[];fs=[]
for inner in [0,1]:
 for j in range(M+1):
  for k in range(N):
   a=k*2*pi/N;rim=.13+.52*cos(a)+.40*sin(a)+.043*sin(17*a)+.054*sin(31*a+.1)
   p=-pi*.496+j/M*(rim+pi*.496)
   vs.append(V(998+(112-inner*2)*cos(p)*cos(a),16+(92-inner*2)*cos(p)*sin(a),452-(94-inner*2)*sin(p)))
for skin in [0,1]:
 off=skin*(M+1)*N
 for j in range(M):
  for k in range(N):
   a=off+j*N+k; b=off+j*N+(k+1)%N;face=(a,b,b+N,a+N);fs.append(face if skin==0 else face[::-1])
for k in range(N):
 a=M*N+k;b=M*N+(k+1)%N;fs.append((a,b,b+(M+1)*N,a+(M+1)*N))
egg=meshes('Hollow cracked shell',vs,fs,shellmat);egg.data.materials.append(inside)
for f in egg.data.polygons:f.material_index=int(f.index>=M*N);f.use_smooth=True
baby=empty('Chick travel and lift',V(815,-6,545))
face=rigmesh('face',-6,V(811,-6,392),facemat)
belly=orb('Chick breast',819,-2,471,(53,44,61),gold)
parts=[face,belly]
eyemat=mat('Dark amber glass',(.012,.007,.003),.19,.15);eyes=[]
for x,y,v,rad in [(822,-64,384,11),(742,-47,392,7.2)]:
 o=orb('Awake eye',x,y,v,(rad,rad*.51,rad*.84),eyemat);eyes.append((o,o.scale.copy()));parts.append(o)
for i,(x,y) in enumerate([(801,-19),(828,3)]):
 knee=bar('Chick tarsus',V(x+3,y,516),V(x,y,539),3.7,metal,2.8);parts.append(knee)
 for j in (-1,0,1):parts.append(bar('Gripping toe',V(x,y,539),V(x-10+3*j,y+j*7,543),2.5,metal,.8))
for o in parts:parent(o,baby)
exec(compile((D/'details.py').read_text(),str(D/'details.py'),'exec'))
exec(compile((D/'fittings.py').read_text(),str(D/'fittings.py'),'exec'))
def ease(a,b,t):
 v=max(0,min(1,(t-a)/(b-a)));return v*v*(3-2*v)
def key(o,k,f):o.keyframe_insert(data_path=k,frame=f)
start=baby.location.copy()
baseface=face.location.copy();basebelly=belly.location.copy()
for f in range(1,49):
 u=ease(6,29,f);raw=max(0,min(1,(f-6)/23));arc=4*raw*(1-raw)
 dip=sin(pi*max(0,min(1,(f-1)/5)))**2;land=sin(pi*max(0,min(1,(f-29)/7)))**2
 baby.location=start+Vector((161*(1-u),14*(1-u),43*(1-u)+100*arc))
 baby.rotation_euler.y=math.radians(-5*arc+2*land)
 key(baby,'location',f);key(baby,'rotation_euler',f)
 # Compress and recover above stationary toes at takeoff and landing.
 drop=8*dip+9*land
 for o in [face]+[v for v,_ in eyes]:
  if f==1:o['rest_z']=o.location.z
  o.location.z=o['rest_z']-drop;key(o,'location',f)
 belly.location.z=basebelly.z-.40*drop;key(belly,'location',f)
 wrap=ease(23,43,f)
 wing.rotation_euler=(math.radians(-3*(1-wrap)),math.radians(-9*(1-wrap)),math.radians(-105*(1-wrap)+3.88*wrap))
 key(wing,'rotation_euler',f)
 head.location.y=49+62*(1-ease(29,42,f));key(head,'location',f)
 head.rotation_euler.y=math.radians(-7-14*(1-ease(22,43,f)));key(head,'rotation_euler',f)
 for o,base in eyes:
  o.scale=(base.x,base.y,base.z*(1-.998*ease(34,43,f)));key(o,'scale',f)
for f,n in [(1,'Chick inside shell'),(6,'Push'),(18,'Over rim'),(29,'Land'),(36,'Shelter'),(44,'Hold')]:s.timeline_markers.new(n,frame=f)
def cam(n,where,at,width):
 data=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,data);s.collection.objects.link(o);o.location=where;o.rotation_euler=(at-where).to_track_quat('-Z','Y').to_euler();data.type='ORTHO';data.ortho_scale=width;data.clip_end=6000;return o
s.camera=cam('Performance camera',V(604,-2450,353),V(604,0,353),1300)
audit=cam('Exterior dial inspection',V(29,-2140,263),V(29,0,263),670)
def area(n,x,y,v,p,size,col):
 data=bpy.data.lights.new(n,'AREA');data.energy=p;data.shape='DISK';data.size=size;data.color=col
 o=bpy.data.objects.new(n,data);s.collection.objects.link(o);o.location=V(x,y,v);o.rotation_euler=(V(710,0,390)-o.location).to_track_quat('-Z','Y').to_euler()
area('Ivory workshop window',170,-640,-435,1450000,650,(1,.85,.68));area('Soft front bounce',963,-665,135,905000,540,(1,.94,.85))
area('Warm high rim',866,185,-235,1550000,380,(1,.71,.43))
bar('Shoulder hinge shaft',V(535,-108,262),V(535,38,262),7.2,metal)
s.frame_set(48);s.render.filepath='//frames/proof-'
for screen in bpy.data.screens:
 for area_ in screen.areas:
  if area_.type=='VIEW_3D':
   space=area_.spaces.active;space.clip_end=7000;space.region_3d.view_perspective='CAMERA'
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Rim and wing.blend'))

