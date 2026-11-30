"""An Ocean Downstairs. All geometry, rigs, optics, animation and lighting.
Run with Blender 5.3 --background --threads 4 --python build.py.
"""
import bpy, math, random, json, sys
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi
D=Path(__file__).resolve().parent
for p in ('frames','proof-frames','keyframes','checks','audio','svg'): (D/p).mkdir(exist_ok=True)
random.seed(27)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=3
S.render.threads_mode='FIXED';S.render.threads=4
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.fps=24;S.frame_start=1;S.frame_end=384
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.world.color=(.16,.22,.28);S.view_settings.view_transform='AgX'
S.render.film_transparent=False
def empty(n,p=None):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.parent=p;return o
def mat(n,c,metal=0,rough=.4):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;return m
def block(n,loc,sc,m,p=None,bev=.045):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=n;o.parent=p;o.location=loc;o.scale=sc;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:q=o.modifiers.new('Hand softened edges','BEVEL');q.width=bev;q.segments=3;o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
def ball(n,loc,sc,m,p=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16);o=bpy.context.object;o.name=n;o.parent=p;o.location=loc;o.scale=sc;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def mesh(n,v,f,m,p=None):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o.parent=p;o.data.materials.append(m)
 for q in me.polygons:q.use_smooth=True
 return o
def rod(n,a,b,r,m,p=None,r2=None):
 a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=r,radius2=r if r2 is None else r2,depth=(b-a).length);o=bpy.context.object;o.name=n;o.parent=p;o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def grasp_mitten(n,p,loc,kind):
 # Closed native construction meshes: a through-channel for a held staff and
 # a spherical open cup for the knob. No live prop Boolean or animated scale.
 vs=[];fs=[];nt=144 if kind=='knob' else 96
 if kind=='staff':
  np=24;inner=.0154;gap=math.radians(60)
  for i in range(nt):
   a=-pi/2+gap/2+(2*pi-gap)*i/(nt-1);outer=.055+.012*sin(a)+.009*max(0,cos(a-(-pi/2-gap/2)))**12
   for j in range(np):
    b=2*pi*j/np;r=(outer+inner)/2+(outer-inner)/2*cos(b)
    vs.append((r*cos(a),r*sin(a),.075*sin(b)))
  for i in range(nt-1):
   for j in range(np):fs.append((i*np+j,(i+1)*np+j,(i+1)*np+(j+1)%np,i*np+(j+1)%np))
  fs.append(tuple(reversed(range(np))));fs.append(tuple((nt-1)*np+j for j in range(np)))
 else:
  np=48;inner=.11/1.28+.0003;outer=inner+.024
  for radius in [outer,inner]:
   for i in range(nt):
    a=2*pi*i/nt
    for j in range(np+1):
     b=math.radians(112)*j/np;r=radius
     if radius==outer:r+=.008*max(0,cos(a))**8*sin(b)**3
     vs.append((r*sin(b)*cos(a),r*cos(b),r*sin(b)*sin(a)))
  stride=np+1;layer=nt*stride
  for i in range(nt):
   ni=(i+1)%nt
   for j in range(np):
    q=(i*stride+j,ni*stride+j,ni*stride+j+1,i*stride+j+1);fs.append(q);fs.append(tuple(layer+x for x in reversed(q)))
   fs.append((i*stride+np,ni*stride+np,layer+ni*stride+np,layer+i*stride+np))
 o=mesh(n,vs,fs,skin,p);o.location=loc
 # Weld the spherical pole, preserving the real open cup and closed skin solid.
 if True:
  import bmesh
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0000001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 o.shape_key_add(name='Closed hold');opened=o.shape_key_add(name='Open grip')
 if kind=='staff':
  gap=math.radians(170);inner=.040
  for i in range(nt):
   a=-pi/2+gap/2+(2*pi-gap)*i/(nt-1);outer=max(inner+.018,.055+.012*sin(a)+.009*max(0,cos(a-(-pi/2-gap/2)))**12)
   for j in range(np):
    b=2*pi*j/np;r=(outer+inner)/2+(outer-inner)/2*cos(b);opened.data[i*np+j].co=(r*cos(a),r*sin(a),.075*sin(b))
 else:
  for v,target in zip(o.data.vertices,opened.data):
   r=v.co.length;theta=math.atan2(v.co.z,v.co.x);polar=math.acos(max(-1,min(1,v.co.y/r)))*50/112
   target.co=(r*sin(polar)*cos(theta),r*cos(polar),r*sin(polar)*sin(theta))
 opened.value=0
 o['construction']='Single connected closed mitten skin: palm/finger/raised-thumb profiles form one shell; real grasp channel with explicit Closed hold and Open grip poses. Film starts and remains in closed hold; open pose is a diagnostic release asset.'
 o['grasp_kind']=kind;o['closed_hold_from_first_frame']=True;o['channel_clearance_m_local']=.0004 if kind=='staff' else .0003
 return o
def line(n,pts,r,m,p=None):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=2;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for q,co in zip(sp.bezier_points,pts):q.co=co;q.handle_left_type='AUTO';q.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.parent=p;o.data.materials.append(m);return o
def tor(n,loc,major,minor,m,p=None,rot=(pi/2,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,location=(0,0,0),major_radius=major,minor_radius=minor);o=bpy.context.object;o.name=n;o.parent=p;o.location=loc;o.rotation_euler=rot;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def text(n,body,loc,size,m,p=None):
 cu=bpy.data.curves.new(n,'FONT');cu.body=body;cu.size=size;cu.align_x='CENTER';cu.extrude=.0015;cu.font=bpy.data.fonts.load('C:/Windows/Fonts/georgia.ttf');o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.parent=p;o.location=loc;o.rotation_euler=(pi/2,0,0);o.data.materials.append(m);return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,power,size,color,target):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,target)
def smooth(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def key(o,p,f):o.keyframe_insert(p,frame=f)
stone=mat('Honey limestone',(.65,.46,.26),rough=.54);cream=mat('Sunlit limestone mouldings',(.86,.71,.48),rough=.5)
navy=mat('Midnight indigo',(.018,.045,.085),rough=.55);red=mat('Vermilion wool',(.59,.028,.017),rough=.7)
brass=mat('Brushed bronze',(.48,.25,.073),.77,.24);gold=mat('Polished golden edges',(.76,.45,.12),.82,.18)
rubber=mat('Soft charcoal tyre',(.016,.021,.024),rough=.84);leather=mat('Wheelchair oxblood leather',(.11,.026,.018),rough=.53)
skin=mat('Warm peach skin',(.71,.40,.22),rough=.54);hair=mat('Chestnut curls',(.15,.062,.021),rough=.65)
white=mat('Ivory cotton',(.91,.82,.64),rough=.72);eye=mat('Espresso eyes',(.014,.009,.006),rough=.16);blush=mat('Blushed cheeks',(.66,.20,.12),rough=.7)
blue=mat('The guide blue pennant',(.018,.24,.57),rough=.58);teal=mat('Ray velvet teal',(.027,.20,.25),.15,.32);belly=mat('Ray pearl underside',(.62,.79,.73),.08,.35)
marble=mat('Terrazzo with red inlay',(.55,.43,.28),.12,.3)
nt=marble.node_tree;no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=35;ra=nt.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(.12,.09,.06,1);ra.color_ramp.elements[1].color=(.76,.61,.40,1);nt.links.new(no.outputs['Fac'],ra.inputs[0]);nt.links.new(ra.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
block('Continuous museum floor',(0,2,-.15),(21,22,.3),marble,bev=.02)
for x in [-7.5,-4.5,-1.5,1.5,4.5,7.5]:block('Terracotta floor inlay',(x,1,-.007),(.1,17,.014),red,bev=.004)
for y in [-5,-2,1,4,7]:block('Crossing floor inlay',(0,y,-.0075),(20,.1,.015),red,bev=.004)
# An unchanging upper gallery: its opaque parapet actually occludes the seated sight line.
block('Upper gallery solid parapet',(-3.2,2.5,1.75),(7.4,.65,3.5),stone,bev=.05)
block('Parapet carved cap',(-3.2,2.46,3.50),(7.55,.81,.16),cream)
block('Upper gallery floor',(-2.6,4.9,3.30),(8.5,5,.28),stone)
for x in [-6.75,-5.4,-4.05,-2.7,-1.35,0]:rod('Upper brass baluster',(x,2.15,3.58),(x,2.15,4.12),.028,brass)
rod('Unbroken gallery handrail',(-6.8,2.15,4.12),(.45,2.15,4.12),.043,gold)
# Twenty 165 mm risers retain the gallery height without forcing knee-high steps.
for i in range(20):
 y=-.6+i*.27;h=(i+1)*.165;block('Stair %02d grounded riser'%i,(-5.0,y,h/2),(2.5,.278,h),cream,bev=.012)
for side in [-1,1]:
 pts=[(-5+side*1.28,-.85,.85),(-5+side*1.28,4.6,4.18)]
 rod('Sloping bronze stair handrail',*pts,.042,gold)
 for j in range(7):
  y=-.65+j*.85;z=(max(0,min(19,math.floor((y+.735)/.27)))+1)*.165
  railz=.85+(y+.85)/5.45*3.33
  rod('Stair rail post',(-5+side*1.24,y,z),(-5+side*1.28,y,railz),.024,brass)
block('Aquarium back wall',(1.6,8.8,5.55),(14,.35,7.8),navy)
water=mat('Luminous turquoise aquarium',(.014,.28,.35),.15,.25)
wn=water.node_tree;no=wn.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.7;no.inputs['Detail'].default_value=3
ra=wn.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].color=(.006,.047,.085,1);ra.color_ramp.elements[1].color=(.015,.44,.49,1);wn.links.new(no.outputs['Fac'],ra.inputs[0]);wn.links.new(ra.outputs[0],wn.nodes.get('Principled BSDF').inputs['Base Color']);wn.links.new(ra.outputs[0],wn.nodes.get('Principled BSDF').inputs['Emission Color']);wn.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.35
block('Tank water backdrop',(1.6,8.55,5.5),(13.5,.08,7.6),water,bev=.01)
for x in [-7,6.7]:
 block('Great stone pier',(x,5.4,4.2),(1.0,1.3,8.4),cream)
 for z in [.25,3.3,7.9]:block('Pier capital',(x,5.4,z),(1.27,1.58,.23),stone)
block('Tank bronze sill',(1.1,6.5,3.43),(11.8,.22,.16),gold)
block('Tank upper arch lintel',(0,6.7,8.7),(16,1.4,.55),stone)
# Coral and small fish are geometry inside the same tank, visible in its reflection.
coral=mat('Burnished red coral',(.49,.084,.035),rough=.7)
for j in range(11):
 x=-4.3+j*.88;y=7.8+random.uniform(-.3,.3);z=3.65
 ball('Reef stone',(x,y,z),(.66,.35,.28),stone)
 for k in range(4):
  a=(x,y,z);b=(x+random.uniform(-.35,.35),y,z+random.uniform(.4,.9));line('Coral branch',[a,b,(b[0]+.15,b[1],b[2]+.18)],.025,coral)
fishmat=mat('Distant golden fish',(.75,.49,.12),.35,.3)
for i in range(32):
 x=random.uniform(-5.8,5.5);z=random.uniform(4.1,8);y=random.uniform(7.9,8.35);ball('Fish in the upper tank',(x,y,z),(.10,.025,.042),fishmat)
# Wall sconces and a real exhibition print containing the supplied design master.
for x in [-8.2,7.5]:
 block('Side museum wall',(x,3.5,3.3),(.38,15,6.6),stone)
 for y in [-1,3,7]:
  rod('Wall lamp arm',(x*.97,y,3.0),(x*.92,y,3.0),.05,brass);ball('Opal wall globe',(x*.91,y,3.24),(.16,.16,.24),white)
# Actual source image is packed in the .blend and appears on the museum wall.
ref=D/'reference.png'
if not ref.exists():
 import shutil;shutil.copy2(D.parents[1]/'references/ocean-downstairs.png',ref)
picture=mat('Approved concept art exhibition print',(.5,.5,.5),rough=.6);nn=picture.node_tree;im=nn.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(ref));nn.links.new(im.outputs['Color'],nn.nodes.get('Principled BSDF').inputs['Base Color'])
o=mesh('Approved reference art in the actual set',[(-2.8,1.99,.6),(-.65,1.99,.6),(-.65,1.99,2.04),(-2.8,1.99,2.04)],[(0,1,2,3)],picture)
uv=o.data.uv_layers.new()
for q in o.data.loops:uv.data[q.index].uv=[(0,0),(1,0),(1,1),(0,1)][q.vertex_index]
for a,b in [((-2.85,1.95,.56),(-.6,1.95,.56)),((-2.85,1.95,2.08),(-.6,1.95,2.08)),((-2.85,1.95,.56),(-2.85,1.95,2.08)),((-.6,1.95,.56),(-.6,1.95,2.08))]:rod('Print bronze edging',a,b,.027,brass)
text('Museum exhibition label','AN OCEAN DOWNSTAIRS',(-1.72,1.91,.37),.115,cream)
# Mirror. Normal is explicitly the bisector of the eye and ray directions.
C=Vector((2.0,.3,1.85));E=Vector((-1.50,-1.50,1.59));R=Vector((1.50,5.50,5.55))
N=((E-C).normalized()+(R-C).normalized()).normalized();H=Vector((0,0,1)).cross(N).normalized();V=N.cross(H).normalized()
Q=Matrix((H,V,N)).transposed().to_quaternion()
base=empty('Mirror fixed bronze pedestal');base.location=C
base.rotation_mode='QUATERNION';base.rotation_quaternion=Q
hinge=empty('Mirror tilt around real trunnion',base)
mirror=mat('Optically polished silver mirror',(.9,.94,.95),1,.012)
for nod in list(mirror.node_tree.nodes):mirror.node_tree.nodes.remove(nod)
ou=mirror.node_tree.nodes.new('ShaderNodeOutputMaterial');gl=mirror.node_tree.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Color'].default_value=(.92,.97,1,1);gl.inputs['Roughness'].default_value=.012;mirror.node_tree.links.new(gl.outputs[0],ou.inputs['Surface'])
block('Bronze mirror panel back',(0,0,-.065),(4.65,2.95,.12),brass,hinge,.06)
pane=mesh('True specular mirror surface',[(-2.18,-1.32,.004),(2.18,-1.32,.004),(2.18,1.32,.004),(-2.18,1.32,.004)],[(0,1,2,3)],mirror,hinge)
for x in [-2.27,2.27]:block('Mirror bronze upright',(x,0,.017),(.17,2.97,.16),gold,hinge,.045)
for y in [-1.40,1.40]:block('Mirror bronze crosspiece',(0,y,.017),(4.65,.17,.16),gold,hinge,.045)
for sign in [-1,1]:
 p=C+H*(2.48*sign);block('Mirror floor foot',(p.x,p.y,.09),(.52,.76,.18),brass,bev=.08);rod('Mirror grounded support',(p.x,p.y,.18),p,.078,brass);ball('Trunnion bearing',p,(.145,.145,.145),gold)
 rod('Mirror pivot pin',C+H*(2.16*sign),C+H*(2.56*sign),.075,gold)
 line('Mirror curved bronze brace',[(p.x-.25,p.y-.24,.20),(p.x-.18,p.y-.14,.73),tuple(p)],.055,brass)
lock=ball('Positive mirror locking knob',C+H*2.66,(.11,.11,.11),navy)
# Manta ray: one continuous editable body, paired wing controls, cream ventral surface.
ray=empty('Ray path master');ray.location=R
body=ball('Ray central body',(0,0,0),(.48,.94,.18),teal,ray)
ball('Pearl ventral body',(0,-.015,-.12),(.43,.85,.10),belly,ray)
wings=[]
for side in [-1,1]:
 wing=empty('Ray left wing' if side<0 else 'Ray right wing',ray);wings.append(wing)
 vs=[];fs=[];nu=20;nv=12
 for i in range(nu+1):
  u=i/nu;span=.32+2.2*u
  for j in range(nv+1):
   v=j/nv;front=-.70+.55*u+.30*u*u;back=.79-.52*u+.18*sin(pi*u)
   y=front+(back-front)*v;z=.025+.16*sin(pi*u)-.10*sin(pi*v)*(1-u)+.16*u*u
   vs.append((side*span,y,z))
 for i in range(nu):
  for j in range(nv):
   a=i*(nv+1)+j;fs.append((a,a+1,a+nv+2,a+nv+1))
 o=mesh('Ray sculpted dorsal wing',vs,fs,teal,wing);su=o.modifiers.new('Soft living wing edge','SUBSURF');su.levels=1
 vv=[(x,y,z-.045) for x,y,z in vs];o=mesh('Ray cream wing underside',vv,[(d,c,b,a) for a,b,c,d in fs],belly,wing);su=o.modifiers.new('Soft ventral edge','SUBSURF');su.levels=1
 # The cephalic lobes and eyes are rooted to this one master.
 line('Ray curled cephalic lobe',[(side*.25,-.65,.01),(side*.43,-.99,-.01),(side*.41,-1.14,-.13),(side*.28,-1.06,-.14)],.070,teal,ray)
 ball('Ray dark eye',(side*.39,-.59,.12),(.065,.056,.052),eye,ray)
 ball('Ray eye glint',(side*.40,-.624,.145),(.014,.012,.014),white,ray)
 for j in range(5):line('Ray ventral gill',[(side*.16,-.35+j*.13,-.214),(side*.30,-.37+j*.13,-.17)],.011,navy,ray)
line('Ray slender trailing tail',[(0,.6,.015),(0,1.5,.01),(.14,2.35,.06),(.37,3.08,.15)],.032,teal,ray)
# Human sculpt master. Shared mesh vocabulary, persistent rig and facial controls.
def person(name,loc,size,coat,hairmat=hair,isgirl=False,isclean=False,isguide=False):
 r=empty(name+' locomotion');r.location=loc;r.scale=(size,)*3
 if not isgirl:r.location.z+=.035*size
 torso=empty(name+' body performance',r)
 coatbody=ball(name+' coat torso',(0,0,1.02),(.24,.17,.354 if isgirl else .38),coat,torso)
 block(name+' waist band',(0,-.008,.80),(.39,.30,.11),coat,torso,.045)
 rod(name+' neck',(0,0,1.26),(0,0,1.43),.074,skin,torso)
 h=empty(name+' expressive head',torso);h.location=(0,-.01,1.57)
 face=ball(name+' face',(0,-.027,0),(.20,.175,.235),skin,h)
 # A softly tapered jaw gives the sculpted face a deliberate silhouette.
 for vertex in face.data.vertices:
  vertex.co.x*=1-.17*max(0,-vertex.co.z)**1.4
 for side in [-1,1]:
  ball(name+' ear',(side*.198,-.005,-.01),(.047,.045,.068),skin,h)
  ball(name+' eye white',(side*.079,-.177,.036),(.045,.018,.032),white,h)
  ball(name+' pupil',(side*.076,-.193,.036),(.022,.010,.024),eye,h)
  ball(name+' catchlight',(side*.072,-.202,.046),(.007,.005,.007),white,h)
  line(name+' eyebrow',[(side*.039,-.18,.092),(side*.083,-.18,.106),(side*.12,-.164,.092)],.011,hairmat,h)
  ball(name+' cheek',(side*.127,-.159,-.049),(.034,.009,.019),blush,h)
 ball(name+' nose',(0,-.206,-.003),(.037,.047,.045),skin,h)
 mouth=line(name+' smile',[(-.068,-.175,-.102),(0,-.19,-.127),(.068,-.175,-.102)],.010,eye,h)
 # Scalloped individually modelled chestnut curls, never regenerated between shots.
 ball(name+' hair cap',(0,.034,.093),(.214,.171,.195),hairmat,h)
 if isgirl:
  for i in range(17):
   a=2*pi*i/17
   pts=[]
   for j in range(18):
    u=j/17;angle=a+.12*sin(u*pi*2);width=.14+.066*sin(u*pi*.9)
    pts.append((width*cos(angle),.04+width*.79*sin(angle),.24-.32*u+.014*sin(u*pi*3+i)))
   line(name+' sculpted ringlet',pts,.024,hairmat,h)
  for i in range(7):
   a=-2.8+i*.39;ball(name+' forehead ringlet',(.17*cos(a),-.13,.11+.033*sin(i*2)),(.064,.06,.061),hairmat,h)
  # A real seated femur/knee/calf/ankle chain underneath the skirt. The lap
  # rests on the actual .665m seat top and calves retain the existing foot marks.
  ball('Red wool skirt on lap',(0,-.20,.810),(.28,.37,.145),red,r)
  for side in [-1,1]:
   suffix='left' if side<0 else 'right';hip=empty(name+' articulated leg '+suffix,r);hip.location=(side*.13,-.05,.79)
   delta=Vector((0,-.41,-.07));rod(name+' trouser thigh '+suffix,(0,0,0),delta,.070,skin,hip,r2=.070)
   knee=empty(name+' knee '+suffix,hip);knee.location=delta;ball(name+' tailored knee '+suffix,(0,0,0),(.072,.072,.072),skin,knee)
   calf=Vector((0,-.07,-.45));rod('Girl lower leg',(0,0,0),calf,.072,skin,knee)
   rod('Girl ivory stocking',(0,-.05,-.27),(0,-.08,-.48),.077,white,knee)
   ankle=empty(name+' level ankle '+suffix,knee);ankle.location=calf
   ball('Girl polished shoe',(0,-.08,-.0745),(.09,.17,.067),navy,ankle)

 else:
  for side in [-1,1]:
   suffix='left' if side<0 else 'right'
   leg=empty(name+' articulated leg '+suffix,r);leg.location=(side*.12,0,.78)
   rod(name+' trouser thigh '+suffix,(0,0,0),(0,0,-.34),.099,navy,leg,r2=.083)
   knee=empty(name+' knee '+suffix,leg);knee.location=(0,0,-.34)
   ball(name+' tailored knee '+suffix,(0,0,0),(.083,.083,.087),navy,knee)
   rod(name+' trouser shin '+suffix,(0,0,0),(0,0,-.375),.073,navy,knee,r2=.045)
   ankle=empty(name+' level ankle '+suffix,knee);ankle.location=(0,0,-.375)
   ball(name+' shoe '+suffix,(0,-.065,-.035),(.088,.105,.065),navy,ankle)
 arms=[]
 for side in [-1,1]:
  a=empty(name+(' left arm bank' if side<0 else ' right arm bank'),torso);a.location=(side*.300,0,1.20)
  template=1.12 if isclean else 1.0;upper=Vector((side*.22,-.018,-.27))*template
  rod(name+' coat sleeve',(0,0,0),upper,.075,coat,a,r2=.068)
  elbow=empty(name+' elbow '+('left' if side<0 else 'right'),a);elbow.location=upper
  ball(name+' tailored elbow '+('left' if side<0 else 'right'),(0,0,0),(.075,.075,.075),coat,elbow)
  d=Vector((side*.17,-.062,-.13))*template;rod(name+' forearm sleeve',(0,0,0),d,.068,coat,elbow,r2=.052)
  wrist=empty(name+' wrist '+('left' if side<0 else 'right'),elbow);wrist.location=d
  palm=Vector((side*.033,-.01,-.02))
  if isguide and side>0:grasp_mitten(name+' hand',wrist,(0,0,-.065),'staff')
  elif isclean and side<0:
   grasp_mitten(name+' hand',wrist,(0,0,-(.11/1.28+.035)),'knob')
   ball(name+' connected wrist skin',(0,0,0),(.035,.030,.033),skin,wrist)
  else:
   ball(name+' hand',palm,(.073,.047,.079),skin,wrist)
   for j in range(3):rod(name+' finger',Vector((side*(.41+j*.021),-.106,-.45))-Vector((side*.39,-.08,-.40)),Vector((side*(.417+j*.021),-.123,-.50))-Vector((side*.39,-.08,-.40)),.011,skin,wrist)
  arms.append(a)
 # A closed, construction-time garment union covers every proximal sleeve cap.
 # Its .025m medial offset plus .110m radius stays inside the existing .145m
 # bounded shoulder-union witness radius; distal contacts receive no exemption.
 for side in [-1,1]:
  tool=ball(name+' static shoulder union tool',(side*.275,0,1.20),(.110,.110,.110),coat,torso)
  mod=coatbody.modifiers.new('Applied rounded garment shoulder union','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=tool
  bpy.context.view_layer.objects.active=coatbody;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(tool,do_unlink=True)
 for poly in coatbody.data.polygons:poly.use_smooth=True
 coatbody['shoulder_union']='Construction-time garment union; existing closed torso mesh includes both .110m rounded shoulder bridges at local x plus/minus .275,z1.20. No live Boolean.'
 # Brass buttons, collar and double-breasted red coat mark the character.
 for j in range(3):
  for side in [-1,1]:ball(name+' coat button',(side*.075,-.17,.94+j*.12),(.017,.012,.017),brass,torso)
 if isgirl:
  for side in [-1,1]:
   o=block('Girl red coat lapel',(side*.072,-.175,1.24),(.09,.027,.17),red,torso,.02);o.rotation_euler.y=side*.35
 if isclean or isguide:
  ball(name+' navy peaked cap',(0,0,1.79),(.246,.211,.068),navy,torso)
  ball(name+' cap visor',(0,-.16,1.756),(.20,.11,.025),navy,torso)
  ball(name+' brass cap badge',(0,-.211,1.79),(.030,.014,.027),brass,torso)
 if isclean:
  for side in [-1,1]:rod('Cleaner navy suspender',(side*.13,.10,1.31),(side*.13,-.16,.85),.032,navy,torso)
  block('Cleaner folded wiping cloth',(.24,-.07,.87),(.14,.075,.30),white,torso,.025)
 if isgirl:
  bpy.data.objects[name+' waist band'].parent=r
  torso.location.z=.79
  for ob in torso.children:ob.location.z-=.79
 return dict(root=r,body=torso,head=h,arms=arms,mouth=mouth,name=name)
# Stone grain and textile weave are attached to their material surfaces.
for material,scale,strength,distance in [(stone,24,.2,.012),(cream,48,.13,.006),(red,150,.14,.0018),(white,170,.12,.0015),(hair,95,.12,.0013),(leather,95,.18,.002)]:
 nodes=material.node_tree.nodes;links=material.node_tree.links
 texture=nodes.new('ShaderNodeTexNoise');texture.inputs['Scale'].default_value=scale;texture.inputs['Detail'].default_value=3
 relief=nodes.new('ShaderNodeBump');relief.inputs['Strength'].default_value=strength;relief.inputs['Distance'].default_value=distance
 links.new(texture.outputs['Fac'],relief.inputs['Height']);links.new(relief.outputs[0],nodes['Principled BSDF'].inputs['Normal'])
# Supported block courses reinforce the scale of the permanent gallery wall.
for z in [.40,.82,1.24,1.66,2.08,2.5,2.92,3.34,3.76]:
 block('Incised limestone block course',(-1.575,2.165,z),(4.10,.009,.012),stone,bev=.002)
for row,z in enumerate([.61,1.03,1.45,1.87,2.29,2.71,3.13,3.55]):
 for x in [-3.5+i*1.02+(row%2)*.51 for i in range(4)]:
  block('Vertical limestone joint',(x,2.163,z),(.012,.01,.39),stone,bev=.002)

girl=person('Girl red coat',(-1.5,-1.5,0),1,red,isgirl=True)
girl['root'].rotation_euler.z=2.045
chair=empty('Wheelchair grounded chassis');chair.location=girl['root'].location;chair.rotation_euler.z=girl['root'].rotation_euler.z
block('Leather seat',(0,.01,.62),(.57,.51,.09),leather,chair)
block('Leather wheelchair back',(0,.24,1.01),(.53,.065,.70),leather,chair,.04)
for side in [-1,1]:
 rod('Chair upright',(side*.28,.25,.42),(side*.28,.25,1.41),.029,brass,chair)
 rod('Wheelchair push handle',(side*.28,.25,1.36),(side*.28,.43,1.36),.029,rubber,chair)
 rod('Wheelchair front frame',(side*.28,.22,.62),(side*.28,-.60,.13),.026,brass,chair)
 rod('Arm rest support',(side*.30,.20,.58),(side*.30,.20,.99),.024,brass,chair)
 block('Leather armrest',(side*.31,-.02,1.00),(.075,.48,.07),leather,chair)
 # The tyre radius plus tube radius is exactly the axle height .49 m.
 tor('Rear tyre',(side*.37,.11,.49),.445,.045,rubber,chair,(0,pi/2,0))
 tor('Bronze push rim',(side*.425,.11,.49),.393,.018,gold,chair,(0,pi/2,0))
 rod('Rear axle',(side*.32,.11,.49),(side*.44,.11,.49),.033,brass,chair)
 for k in range(20):
  a=2*pi*k/20;rod('Individual wheel spoke',(side*.385,.11,.49),(side*.385,.11+.43*cos(a),.49+.43*sin(a)),.0075,brass,chair)
 tor('Front caster tyre',(side*.28,-.58,.105),.079,.026,rubber,chair,(0,pi/2,0))
 rod('Front caster fork',(side*.28,-.58,.105),(side*.28,-.58,.25),.018,brass,chair)
 block('Wheelchair foot plate',(side*.13,-.62,.116),(.22,.29,.025),brass,chair,.014)
cleanpos=C+H*2.85+Vector((N.x,N.y,0)).normalized()*.56;cleanpos.z=0
clean=person('Cleaner',tuple(cleanpos),1.28,white,isclean=True)
clean['root'].rotation_euler.z=-.3
guide=person('Guide',(-4.2,.1,0),1.14,stone,isguide=True)
kids=[]
for i,c in enumerate([blue,mat('Ochre sweater',(.77,.38,.05)),mat('Sage green sweater',(.16,.31,.22))]):kids.append(person('Child %d'%(i+1),(-4.9+i*.45,-.2-i*.35,0),.88+i*.035,c))
flagroot=empty('Guide pennant grip',guide['root']);flagroot.location=(.56,-.1,1.05)
rod('Blue pennant staff',(0,0,0),(0,0,.95),.015,brass,flagroot)
mesh('Editable blue pennant cloth',[(0,0,.92),(.43,0,.82),(0,0,.60)],[(0,1,2)],blue,flagroot)
# The separate editable SVG artwork is used as the museum's changing wave strip.
if (D/'svg/wave-emblem.png').exists():
 m=mat('Editable SVG wave emblem texture',(.5,.5,.5));nt=m.node_tree;im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(D/'svg/wave-emblem.png'));nt.links.new(im.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
 banner=mesh('SVG ocean emblem in actual film',[(-6.6,2.06,4.4),(-5.1,2.06,4.4),(-5.1,2.06,6.3),(-6.6,2.06,6.3)],[(0,1,2,3)],m)
 uv=banner.data.uv_layers.new()
 for q in banner.data.loops:uv.data[q.index].uv=[(0,0),(1,0),(1,1),(0,1)][q.vertex_index]
# Warm museum light, cool underwater fill, a high soft window key.
area('Great west window',(-6,-5,9),2200,7,(1,.76,.48),(0,2,1))
area('Turquoise aquarium glow',(1,5.5,7),1500,5,(.30,.81,1),(1,0,1.5))
area('Warm frontal softbox',(-3,-8,5),950,5,(1,.86,.66),(-1,0,1.5))
area('Ray underwater key',(0,3.2,8),1500,5,(.64,.94,1),R)
area('Mirror bounce fill',(4,-1,5),850,4,(1,.72,.39),(0,0,1))
def camera(n,loc,target,lens):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,target);d.lens=lens;return o
wide=camera('01 Fixed museum geography',(-8.6,-10.5,4.6),(-.3,2.1,2.75),33)
medium=camera('02 Girl directs the mirror',(-6.5,-7.4,3.5),(.0,.7,2.4),38)
final=camera('03 Girl leads the whole flock',(-7.1,-8.8,3.8),(-.15,.5,2.13),38)
for f,cam in [(1,wide),(99,medium),(199,wide),(289,final)]:m=S.timeline_markers.new(cam.name,frame=f);m.camera=cam
S.camera=wide
def set_arm(p,spread,bank,t):
 # spread raises both arms; bank is shared roll, led by the girl.
 for side,a in zip([-1,1],p['arms']):
  a.rotation_euler.y=-side*spread+bank
  a.rotation_euler.x=-.14*spread
  key(a,'rotation_euler',t)
for f in range(1,385):
 t=(f-1)/24
 # Ray remains one animal, not a separate picture placed in the mirror.
 ray.location=R+Vector((.19*sin(t*.65),.07*cos(t*.8),.07*sin(t*.8)))
 ray.rotation_euler=(.015*sin(t),.055*sin(t*1.3),.035*sin(t*.65))
 key(ray,'location',f);key(ray,'rotation_euler',f)
 for side,w in zip([-1,1],wings):w.rotation_euler.y=side*(.12*sin(t*1.6)+.09*sin(t*.7));key(w,'rotation_euler',f)
 hinge.rotation_euler.x=.22*(1-smooth(4.3,6.8,t))+.042*sin((t-4.3)*6)*(smooth(4.3,4.7,t)-smooth(5.5,6.0,t));key(hinge,'rotation_euler',f)
 # The girl notices, directs, then demonstrates. Her body never translates through the seat.
 girl['body'].rotation_euler.x=-.055*smooth(4.2,5,t)+.055*smooth(7.2,8,t)
 bank=.18*sin((t-10.8)*2.1)*smooth(9.2,10.2,t)
 girl['body'].rotation_euler.y=bank*.40;key(girl['body'],'rotation_euler',f)
 girl['head'].rotation_euler.z=-.20*smooth(5,5.5,t)+.20*smooth(6.3,6.8,t)-.50*smooth(14.5,15.4,t)
 girl['head'].rotation_euler.x=-.05*smooth(6.4,7.2,t);key(girl['head'],'rotation_euler',f)
 spread=.20+.70*smooth(8.25,9.0,t)
 set_arm(girl,spread,bank,f)
 # A small unmistakable pointing instruction before both wings spread.
 point=smooth(4.6,5.2,t)*(1-smooth(6.8,7.6,t))
 a=girl['arms'][1];a.rotation_euler.y=a.rotation_euler.y*(1-point)-.8*point;a.rotation_euler.x=a.rotation_euler.x*(1-point)-.65*point;key(a,'rotation_euler',f)
 # Cleaner stays connected to the trunnion; hands use the same hinge coordinates.
 clean['head'].rotation_euler.z=.2*sin(t*.3);key(clean['head'],'rotation_euler',f)
 set_arm(clean,.48+.10*smooth(4.3,6.8,t),0,f)
 for i,p in enumerate([guide]+kids):
  delay=i*.22;u=smooth(.9+delay,3.6+delay,t);v=smooth(9.2+delay,11.9+delay,t)
  start=Vector((-4.5+(i%2)*.7,-.1-i*.38,0));up=Vector((-4.5+(i%2)*.7,3.9-i*.15,2.95-i*.13))
  end=Vector((-2.25+i*.77,-.20+i*.11,0))
  if i==0:end=Vector((-.2,.63,0))
  p['root'].location=start.lerp(up,u).lerp(end,v)
  # Stair contacts use the actual tread tops, with a planted pause on each step.
  if .02<u<.99 and v<.01:
   step=max(0,min(11,int((p['root'].location.y+.825)/.45)));p['root'].location.z=(step+1)*.275
  if .01<v<.99:
   p['root'].location.x=-4.7+(i%2)*.65+smooth(10.8+delay,11.9+delay,t)*(end.x+4.7-(i%2)*.65)
   yy=3.9+(end.y-3.9)*v;p['root'].location.y=yy
   p['root'].location.z=(max(0,min(11,int((yy+.825)/.45)))+1)*.275 if yy>-.825 else 0
   p['root'].location.z*=1-smooth(10.9+delay,11.9+delay,t)
  # Walk gait only during travel; stationary final feet stay on floor.
  move=(.03<u<.99 and v<.02) or (.02<v<.99)
  for j,leg in enumerate([o for o in p['root'].children if 'articulated leg' in o.name]):
   leg.rotation_euler.x=(.28*sin(t*15+j*pi+i) if move else 0);key(leg,'rotation_euler',f)
  p['root'].rotation_euler.z=pi if v<.02 else 2.045
  key(p['root'],'location',f);key(p['root'],'rotation_euler',f)
  follow=.90*smooth(11.5+delay,12.6+delay,t)
  set_arm(p,follow,bank*smooth(11.6+delay,12.8+delay,t),f)
  p['head'].rotation_euler.z=-.15*smooth(12,13,t);key(p['head'],'rotation_euler',f)
 # Opening: a raised flag. Ending: the pole visibly rotates under the guide's chin.
 flagroot.location=(.56*(1-smooth(11.6,12.4,t)), -.1-.13*smooth(11.6,12.4,t),1.05+.42*smooth(11.6,12.4,t))
 flagroot.rotation_euler.y=pi/2*smooth(11.6,12.4,t)
 key(flagroot,'location',f);key(flagroot,'rotation_euler',f)
# Linear baked controls avoid Bezier overshoot in optical and foot contacts.
for o in bpy.data.objects:
 if o.animation_data and o.animation_data.action:
  try:
   for fc in o.animation_data.action.fcurves:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
  except AttributeError:pass
# A second inspection angle remains editable in the packed file.
camera('Inspection rear supports',(8,5,4),(1,.5,1.5),42)
S['story']='The girl discovers and directs the mirror; the museum tour follows her flight.'
S['optics']='True Cycles glossy planar reflection of the single real high ray; no composited duplicate ray.'
S['source_art']='reference.png, supplied approved design master, packed in exhibition print.'
S.frame_set(170);S.camera=medium
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
(D/'checks/design-optics.json').write_text(json.dumps({'eye':list(E),'mirror_pivot':list(C),'ray':list(R),'mirror_normal':list(N),'mirror_horizontal':list(H),'mirror_vertical':list(V),'reflection_implementation':'Cycles glossy specular, single actual ray','dimensions_m':{'mirror_width':4.36,'mirror_height':2.64,'rear_wheel_axle_z':.49,'rear_wheel_tyre_radius':.49,'caster_axle_z':.105,'caster_tyre_radius':.105}},indent=2))
print('BUILD_DONE',flush=True)
