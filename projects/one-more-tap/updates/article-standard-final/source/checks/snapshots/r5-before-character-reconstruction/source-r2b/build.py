"""One More Tap. Run with local Blender -b -t 4 --python scripts/build.py."""
import bpy, math, json, sys, xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
D=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=64;S.eevee.use_raytracing=True
S.render.threads_mode='FIXED';S.render.threads=4
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.fps=24;S.frame_start=1;S.frame_end=384
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
S.world.color=(.07,.07,.09);S.view_settings.view_transform='AgX'
def mat(n,c,metal=0,rough=.32):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
black=mat('Black lacquer',(.013,.02,.028),.48,.19);silver=mat('Brushed silver',(.56,.65,.71),.75,.23)
white=mat('Ivory porcelain',(.83,.77,.65));skin=mat('Pearl warm complexion',(.68,.39,.27),0,.4)
hair=mat('Ink bob',(.025,.018,.022),.22,.22);lip=mat('Vermilion',(.42,.035,.042));eye=mat('Midnight eyes',(.012,.025,.034))
cloth=mat('Storm blue workwear',(.085,.16,.2),.1,.53);gold=mat('Champagne light',(.76,.57,.29),.7,.28)
dress=mat('Silver beaded crepe',(.55,.60,.62),.28,.37)
dress.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.36
for material,scale,strength,distance in [(dress,190,.15,.0018),(cloth,145,.16,.002),(black,95,.04,.001)]:
 nodes=material.node_tree.nodes;links=material.node_tree.links
 texture=nodes.new('ShaderNodeTexNoise');texture.inputs['Scale'].default_value=scale
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=distance
 links.new(texture.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],nodes['Principled BSDF'].inputs['Normal'])
wood=mat('Stage timber',(.065,.032,.018),0,.48);rose=mat('Muted rose',(.55,.17,.14));cream=mat('Warm light',(.93,.84,.66))
def empty(n,loc=(0,0,0),parent=None):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.parent=parent;o.location=loc;return o
def ball(n,loc,scale,m,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12);o=bpy.context.object;o.name=n;o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def box(n,loc,scale,m,parent=None,bevel=.035):
 bpy.ops.mesh.primitive_cube_add();o=bpy.context.object;o.name=n;o.parent=parent;o.location=loc;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:mod=o.modifiers.new('Soft crafted edges','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def rod(n,a,b,r,m,parent=None):
 o=ball(n,(0,0,0),(r,r,1),m,parent);setrod(o,a,b,r);return o
def setrod(o,a,b,r):
 a,b=Vector(a),Vector(b);o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.scale=(r,r,(b-a).length/2+r*.3)
def cone(n,loc,r1,r2,depth,m,parent=None):
 bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r1,radius2=r2,depth=depth);o=bpy.context.object;o.name=n;o.parent=parent;o.location=loc;o.data.materials.append(m);mod=o.modifiers.new('Hem bevel','BEVEL');mod.width=.04;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def text(n,body,loc,size,m,parent=None):
 c=bpy.data.curves.new(n,'FONT');c.body=body;c.align_x='CENTER';c.size=size;c.extrude=.003;o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.parent=parent;o.location=loc;o.rotation_euler=(pi/2,0,0);o.data.materials.append(m);return o
def key(o,attr,f):o.keyframe_insert(data_path=attr,frame=f)
def ease(a,b,t):
 q=max(0,min(1,t));q=q*q*(3-2*q);return a+(b-a)*q
def track(t,keys):
 for (a,v),(b,w) in zip(keys,keys[1:]):
  if t<=b:return ease(v,w,(t-a)/(b-a))
 return keys[-1][1]
# SVG art master: independent editable silver Deco ray paths become actual scene curves.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect id="lacquer" width="1280" height="720" fill="#101823"/>']
for i in range(13):
 x=140+i*83.33;y=72+abs(i-6)*17
 svg.append(f'<path id="silver-ray-{i:02}" d="M 640 640 L {x:.2f} {y:.2f}" fill="none" stroke="#a3b4c2" stroke-width="3"/>')
svg.append('<path id="proscenium" d="M 90 650 L 90 110 L 150 65 L 1130 65 L 1190 110 L 1190 650" fill="none" stroke="#e2d2aa" stroke-width="9"/>')
svg.append('<text id="marquee" x="640" y="190" fill="#e4d6b9" font-family="sans-serif" font-size="52" text-anchor="middle">ONE MORE TAP</text></svg>')
svgpath=D/'svg'/'theatre.svg'
if not svgpath.exists():svgpath.write_text(''.join(svg))
svgroot=ET.parse(svgpath).getroot()
box('Rear lacquer wall',(0,2.5,2.5),(5.5,.15,3.3),black)
for el in svgroot:
 if el.tag.endswith('path'):
  pts=el.attrib['d'].replace('M','').replace('L','').split();xy=[(float(pts[i]),float(pts[i+1])) for i in range(0,len(pts),2)]
  stroke=el.attrib.get('stroke','#a3b4c2').lower()
  ink=silver if stroke=='#a3b4c2' else gold if stroke=='#e2d2aa' else mat('SVG stroke '+el.attrib['id'],tuple(int(stroke[i:i+2],16)/255 for i in [1,3,5]),.7,.25)
  radius=.014*float(el.attrib.get('stroke-width',3))/3 if 'ray' in el.attrib['id'] else .034*float(el.attrib.get('stroke-width',9))/9
  for j,(a,b) in enumerate(zip(xy,xy[1:])):rod('SVG '+el.attrib['id']+f' {j}',((a[0]-640)/128,2.30,(720-a[1])/128),((b[0]-640)/128,2.30,(720-b[1])/128),radius,ink)
text('SVG marquee',next((el.text for el in svgroot if el.tag.endswith('text')),'ONE MORE TAP'),(0,2.22,3.18),.39,cream)
text('Theatre subtitle','THE  SILVER  ROOM',(0,2.21,2.89),.135,silver)
for side in [-1,1]:
 for i in range(5):box('Stepped Deco column',(side*(4.45+i*.13),.3,2.4),( .065,.7,2.4-i*.11),silver if i%2==0 else black)
 for y in [-.7,.7,1.7]:ball('Pearl theatre lamp',(side*4.2,y,3.7),(.065,.065,.065),cream)
# Floor is fixed; real opening at right is filled by hinged hatch.
for x in [-4.3,-3.7,-3.1,-2.5,-1.9,-1.3,-.7,-.1,.5,2.9,3.5,4.1]:
 box('Fixed stage plank',(x,.40,-.09),(.295,1.8,.09),wood)
# Hatch opening spans x .8..2.6 and y -1.4..2.2; stagehand emerges through it.
hinge=empty('HATCH hinge',(2.6,.4,0));hatch=box('Hatch lid',(-.9,0,-.09),(.9,1.8,.09),wood,hinge)
ball('Hatch pull knob',(-1.65,-.8,.05),(.075,.075,.05),silver,hinge)
rod('Hatch spring housing',(0,-.85,-.06),(0,.85,-.06),.06,silver,hinge)
for x in [-4.6,4.6]:box('Stage side supports',(x,.5,-1.6),(.18,1.7,1.5),black)
for x in [-3,0,3]:box('Stage joists',(x,1.45,-.29),(.12,.5,.2),wood)
box('Front fascia',(0,-1.55,-.74),(5.1,.14,.63),black)
for z in [-.18,-1.3]:box('Fascia silver trim',(0,-1.70,z),(5.1,.018,.018),silver)
box('Understage floor',(0,.4,-2.75),(5.1,1.8,.10),black)
# Stool, four legs genuinely meet the stage at z=0.
stool=empty('STOOL',(-1.0,.65,0))
cone('Stool upholstered seat',(0,0,.91),.43,.43,.16,black,stool)
for x in [-.27,.27]:
 for y in [-.23,.23]:rod('Stool leg',(x,y,0),(x,y,.86),.035,silver,stool)
rod('Stool crossbar',(-.27,-.23,.33),(.27,-.23,.33),.025,silver,stool)
for x in [1.16,1.88]:rod('Hatch ladder rail',(x,1.05,-2.65),(x,1.05,-.05),.045,silver)
for z in [-2.3,-1.85,-1.4,-.95,-.5]:rod('Hatch ladder rung',(1.16,1.05,z),(1.88,1.05,z),.035,silver)
def character(n,worker=False):
 root=empty(n+' MASTER');hip=empty(n+' hip',(0,0,1.05),root);torso=empty(n+' torso',(0,0,1.33),root)
 ball(n+' waist',(0,0,.0),(.25,.16,.32),cloth if worker else dress,torso)
 ball(n+' shoulders',(0,0,.29),(.32,.16,.21),cloth if worker else dress,torso)
 if not worker:
  skirt=cone(n+' fluted silver skirt',(0,0,1.05),.40,.23,.52,dress,root)
  for vertex in skirt.data.vertices:
   angle=math.atan2(vertex.co.y,vertex.co.x)
   pleat=1+.045*math.cos(12*angle)
   vertex.co.x*=pleat;vertex.co.y*=pleat
  for j in range(36):
   angle=j*2*pi/36
   ball(n+' sewn pearl hem',(.384*cos(angle),.384*sin(angle),.798),(.012,.012,.016),cream,root)
  for j in range(12):
   a=j*2*pi/12;rod(n+' silver fringe',(.25*cos(a),.25*sin(a),1.15),(.38*cos(a),.38*sin(a),.80),.018,gold,root)
 else:
  for x in [-.19,.19]:rod(n+' overall strap',(x,-.167,.0),(x,-.17,.43),.035,black,torso);ball(n+' brass button',(x,-.20,.12),(.035,.015,.035),gold,torso)
 head=empty(n+' expressive head',(0,0,1.98),root)
 face=ball(n+' face',(0,0,0),(.31,.25,.39),skin if worker else white,head)
 for vertex in face.data.vertices:
  vertex.co.x*=1-(.11 if worker else .23)*max(0,-vertex.co.z)**1.5
 ball(n+' bob hair',(0,.065,.15),(.327,.25,.30),hair,head)
 for side in [-1,1]:
  ball(n+' ear',(side*.304,0,-.02),(.06,.05,.085),skin if worker else white,head)
  ball(n+' cheek',(side*.19,-.215,-.08),(.069,.016,.043),rose,head)
  ball(n+' sclera',(side*.115,-.232,.055),(.079,.027,.069),cream,head)
  ball(n+' pupil',(side*.115,-.257,.055),(.036,.017,.046),eye,head)
  ball(n+' catchlight',(side*.105,-.274,.072),(.010,.006,.014),white,head)
  rod(n+' eyebrow',(side*.055,-.24,.17),(side*.183,-.22,.19),.019,hair,head)
 ball(n+' nose',(0,-.268,-.015),(.046,.064,.06),skin if worker else white,head)
 mouth=ball(n+' neutral mouth',(0,-.238,-.16),(.085,.022,.024),lip,head)
 smile=[]
 for j in range(6):
  x=-.09+j*.03;xx=x+.03
  o=rod(n+' smile stroke '+str(j),(x,-.243,-.17+.035*(x/.09)**2),(xx,-.243,-.17+.035*(xx/.09)**2),.012,lip,head);smile.append((o,tuple(o.scale)))
 if worker:
  ball(n+' work cap',(0,.02,.32),(.34,.26,.13),cloth,head);box(n+' cap visor',(0,-.23,.31),(.27,.15,.025),black,head)
  for side in [-1,1]:ball(n+' pinned bob curl',(side*.27,.06,-.16),(.075,.10,.13),hair,head)
 else:
  rod(n+' silver headband',(-.29,-.03,.23),(.29,-.03,.23),.029,silver,head)
  for j in range(3):ball(n+' fan feather',(.25+j*.055,.01,.38+j*.055),(.035,.025,.18),cream,head)
 limbs={}
 for side in [-1,1]:
  for part in ['thigh','shin','upperarm','forearm']:limbs[part,side]=rod(n+' '+part+str(side),(0,0,0),(0,0,.4),.08,cloth if worker else white,root)
  limbs['shoe',side]=box(n+' tap shoe'+str(side),(0,0,0),(.12,.21,.085),black,root)
  limbs['sole',side]=box(n+' silver tap plate'+str(side),(0,0,0),(.12,.20,.014),silver,root)
  limbs['hand',side]=ball(n+' glove'+str(side),(0,0,0),(.09,.07,.11),skin if worker else cream,root)
 return dict(root=root,head=head,torso=torso,limbs=limbs,worker=worker,mouth=mouth,smile=smile)
dancer=character('ADA',False);worker=character('JO',True)
hammer=empty('HAMMER grip',parent=worker['root']);rod('Ash hammer handle',(0,0,0),(0,0,.42),.028,wood,hammer);box('Silver hammer head',(0,0,.46),(.16,.065,.06),silver,hammer)
# Contact frames: one authority shared with audio. Coordinates in metres.
shoehits=[8,15,24,52,60,76,199,207,223,231]
hammerhits=[33,86,108,119,142,154,166,215,239,247]
events=[dict(frame=f,time=(f-1)/24,source='shoe',side=-1 if f%3==0 else 1,contact_z=0.0) for f in shoehits]+[dict(frame=f,time=(f-1)/24,source='hammer',contact_z=-.18,offscreen=f<133 or f>180) for f in hammerhits]
(D/'audio'/'contacts.json').write_text(json.dumps(sorted(events,key=lambda e:e['frame']),indent=2))
def bump(f,hit,width=6):return max(0,1-abs(f-hit)/width)
def pose(c,f,who):
 workerpose=who=='worker';L=c['limbs'];root=c['root']
 happy=track(f,[(1,0),(180,0),(195,1),(384,1)])
 c['mouth'].scale=(.085*(1-happy),.022*(1-happy),.024*(1-happy))
 for o,scale in c['smile']:o.scale=tuple(v*happy for v in scale)
 if not workerpose:
  seated=track(f,[(1,0),(91,0),(101,1),(128,1),(140,1),(180,0),(190,0)])
  bow=track(f,[(1,0),(284,0),(307,.72),(326,0),(349,.57),(369,0),(384,0)])
  crouch=track(f,[(1,0),(247,0),(255,1),(262,1),(278,0),(384,0)])
  root.location=(track(f,[(1,-1),(247,-1),(255,.25),(264,.25),(287,-1),(384,-1)]),.65*seated,-.80*crouch);root.rotation_euler=(0,0,track(f,[(1,0),(280,0),(297,.78),(315,.78),(328,.3),(365,.3),(377,0),(384,0)]))
  c['torso'].rotation_euler.x=bow;c['head'].rotation_euler=(bow,track(f,[(1,0),(34,0),(44,.16),(88,.16),(110,-.18),(180,-.18),(195,0),(265,-.2),(284,-.2),(327,0),(370,0),(377,-.22),(384,-.22)]),0)
  c['head'].location=(0,-sin(bow)*.93,1.05+cos(bow)*.93)
  c['torso'].location=(0,-sin(bow)*.28,1.05+cos(bow)*.28)
  for side in [-1,1]:
   lift=max(bump(f,h,5) for h in shoehits if (h//2)%2==(0 if side<0 else 1)) if shoehits else 0
   # At impact zero; raise then lower on the lead-in, hold flat after.
   lift=max([max(0,1-abs((f-(h-4))/4)) for h in shoehits if (h%3==0)==(side<0)]+[0])*.23
   foot=Vector((side*.19,-.05,.10+lift+seated*.99+.8*crouch));hip=Vector((side*.17,0,1.16));knee=Vector((side*.22,-.02-seated*.48-crouch*.25,.64+seated*.81+.45*crouch))
   if side>0:foot.z-=.002*bump(f,370,7)
   for p,a,b,r in [('thigh',hip,knee,.085),('shin',knee,foot,.067)]:setrod(L[p,side],a,b,r)
   L['shoe',side].location=foot;L['sole',side].location=foot+Vector((0,0,-.086))
   shoulder=Vector((side*.29,0,1.64));elbow=Vector((side*.53,-.02,1.35));hand=Vector((side*.70,-.06,1.36))
   if f<30:elbow.z+=.25;hand.z+=.5
   if 35<f<88:hand=Vector((side*.5,-.14,1.28))
   if seated>.5:elbow=Vector((side*.46,.04,1.20));hand=Vector((side*.37,-.02,1.04))
   if 254<=f<=262 and side>0:
    angle=track(f,[(1,0),(254,0),(278,1.45),(384,1.45)])
    hand=Vector((2.6-1.65*cos(angle)+.05*sin(angle)-root.location.x,-.4,1.65*sin(angle)+.05*cos(angle)-root.location.z))
    elbow=(shoulder+hand)/2+Vector((.07,0,-.04))
   if f>285:
    for v in [shoulder,elbow,hand]:
     y,z=v.y,v.z-1.05;v.y=y*cos(bow)-z*sin(bow);v.z=1.05+y*sin(bow)+z*cos(bow)
   for p,a,b,r in [('upperarm',shoulder,elbow,.062),('forearm',elbow,hand,.052)]:setrod(L[p,side],a,b,r)
   L['hand',side].location=hand
 else:
  rise=track(f,[(1,0),(271,0),(299,1),(384,1)])
  root.location=(track(f,[(1,1.52),(290,1.52),(307,.45),(384,.45)]),.20,-2.65+2.65*rise)
  bow=track(f,[(1,0),(320,0),(341,.58),(361,0),(384,0)])
  c['head'].location=(0,-sin(bow)*.93,1.05+cos(bow)*.93);c['torso'].rotation_euler.x=bow
  c['torso'].location=(0,-sin(bow)*.28,1.05+cos(bow)*.28)
  c['head'].rotation_euler=(bow,-.15 if f<285 else .08,0)
  for side in [-1,1]:
   foot=Vector((side*.18,-.01,.10));knee=Vector((side*.22,-.1,.62));hip=Vector((side*.16,0,1.13))
   # Lift each shoe through the open hatch before stepping left onto the fixed deck.
   if 287<=f<=307:
    if side<0:
     wx=track(f,[(287,1.34),(291,1.34),(295,.60),(307,.27)])
     wz=track(f,[(287,-.92),(291,.20),(294,.20),(295,.10),(307,.10)])
    else:
     wx=track(f,[(287,1.70),(295,1.70),(299,.74),(307,.63)])
     wz=track(f,[(287,-.92),(291,-.40),(295,.20),(298,.20),(299,.10),(307,.10)])
    foot.x=wx-root.location.x;foot.z=wz-root.location.z
   for p,a,b,r in [('thigh',hip,knee,.10),('shin',knee,foot,.08)]:setrod(L[p,side],a,b,r)
   L['shoe',side].location=foot;L['sole',side].location=foot+Vector((0,0,-.086))
   shoulder=Vector((side*.29,0,1.63));elbow=Vector((side*.48,-.06,1.31));hand=Vector((side*.40,-.16,1.14))
   if side<0 and f<260:
    # Underside repairs: top face of hammer reaches exactly the board underside.
    lift=max([bump(f,h,6) for h in hammerhits]+[0]);hand=Vector((-.60,-.1,1.37+.58*lift));elbow=Vector((-.64,-.1,1.36+.17*lift));hammer.location=hand;hammer.rotation_euler=(0,0,0)
   if f>320:
    for v in [shoulder,elbow,hand]:
     y,z=v.y,v.z-1.05;v.y=y*cos(bow)-z*sin(bow);v.z=1.05+y*sin(bow)+z*cos(bow)
   if side<0 and f>=260:hammer.location=hand;hammer.rotation_euler=(0,track(f,[(260,.3),(320,.3),(330,-.45),(350,-.45),(362,.3),(384,.3)]),0)
   for p,a,b,r in [('upperarm',shoulder,elbow,.082),('forearm',elbow,hand,.065)]:setrod(L[p,side],a,b,r)
   L['hand',side].location=hand
for f in range(1,385):
 pose(dancer,f,'dancer');pose(worker,f,'worker')
 loose=next(o for o in bpy.data.objects if o.name.startswith('Fixed stage plank') and abs(o.location.x+.7)<.01)
 loose.location.z=-.09-.002*bump(f,370,7);key(loose,'location',f)
 hinge.rotation_euler.y=track(f,[(1,0),(254,0),(278,1.45),(384,1.45)])
 key(hinge,'rotation_euler',f)
 for c in [dancer,worker]:
  for o in [c['root'],c['head'],c['torso'],c['mouth'],*[p[0] for p in c['smile']],*c['limbs'].values()]:
   for attr in ['location','rotation_euler','scale']:key(o,attr,f)
 for attr in ['location','rotation_euler']:key(hammer,attr,f)
# Cameras: main, feet and face, literal under-stage cross-section, curtain call.
def camera(n,loc,target,lens=55):
 d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=lens;return o
wide=camera('01 Proscenium',(.4,-11,4.9),(0,.3,1.6),9.2)
test=camera('02 The floor answers',(-3.2,-8,3.3),(-1,.1,1.30),5.0)
below=camera('03 Honest underside',(1.6,-1.23,-1.08),(1.45,.35,-1.08),3.65)
duet=camera('04 Trading rhythm',(.5,-10,4.4),(.1,.2,1.2),5.9)
call=camera('05 A first curtain call',(.5,-10,4.0),(.25,.2,1.25),5.5)
for f,c in [(1,wide),(37,test),(133,below),(181,duet),(253,call)]:m=S.timeline_markers.new(c.name,frame=f);m.camera=c
S.camera=wide
def area(n,loc,target,power,color,size):
 d=bpy.data.lights.new(n,'AREA');o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.energy=power;d.color=color;d.shape='DISK';d.size=size
area('Warm key',(-3,-5,6),(-.8,0,1),700,(1,.84,.66),5)
area('Silver rim',(3,1,5),(0,0,1.5),850,(.61,.77,1),3)
area('Front softbox',(2,-4,3),(0,0,1),350,(.84,.91,1),4)
area('Understage practical',(1,-.9,-1),(1.5,.4,-1.3),130,(1,.7,.42),2)
# Discrete contact keyframes, linear interpolation prevents overshoot.
for o in bpy.data.objects:
 if o.animation_data and o.animation_data.action:
  for layer in o.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
S.frame_set(1);S.render.filepath='//frames/frame_';bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'One More Tap.blend'))
print('BUILD_OK',len(bpy.data.objects),flush=True)
if '--' in sys.argv:
 args=sys.argv[sys.argv.index('--')+1:]
 if args and args[0]=='samples':
  for f in [24,108,154,223,305,342,380]:
   S.frame_set(f);S.render.filepath=str(D/'checks'/f'sample-{f:03}.jpg');bpy.ops.render.render(write_still=True)
