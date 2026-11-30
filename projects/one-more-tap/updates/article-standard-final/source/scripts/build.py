"""One More Tap. Run with local Blender -b -t 4 --python scripts/build.py."""
import bpy, math, json, sys, xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi
D=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=64;S.eevee.use_raytracing=True
S.render.threads_mode='FIXED';S.render.threads=3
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
# Constructed collectible contours: rings are shaped cross-sections, not stacked spheres.
def shell(n,rings,m,parent=None,segments=48):
 verts=[];faces=[]
 for z,rx,ry,cy in rings:
  for j in range(segments):
   a=2*pi*j/segments;verts.append((rx*cos(a),cy+ry*sin(a),z))
 for k in range(len(rings)-1):
  for j in range(segments):
   a=k*segments+j;b=k*segments+(j+1)%segments;faces.append((a,b,b+segments,a+segments))
 faces.extend([tuple(reversed(range(segments))),tuple((len(rings)-1)*segments+j for j in range(segments))])
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(n,mesh);bpy.context.collection.objects.link(o);o.parent=parent;o.data.materials.append(m)
 for p in mesh.polygons:p.use_smooth=True
 mod=o.modifiers.new('Contour subdivision','SUBSURF');mod.levels=2;mod.render_levels=2
 return o
def seam(n,pts,r,m,parent):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=12;cu.bevel_depth=r;cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for p,co in zip(sp.bezier_points,pts):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.parent=parent;o.data.materials.append(m);return o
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
 # Fitted torso with shaped waist, rib cage, shoulder line and an actual neck opening.
 shell(n+' tailored torso',[(-.27,.20 if worker else .205,.145,0),(-.18,.255 if worker else .19,.16,0),(-.02,.27 if worker else .19,.16,0),(.15,.31 if worker else .255,.18,-.005),(.29,.325 if worker else .285,.155,0),(.36,.245 if worker else .22,.135,0),(.38,.115,.095,0)],cloth if worker else dress,torso)
 shell(n+' neck',[(.32,.09,.085,0),(.42,.082,.08,0),(.49,.10,.085,0)],skin if worker else white,torso)
 if not worker:
  skirt=shell(n+' fluted silver skirt',[(.79,.39,.27,0),(.82,.39,.27,0),(.99,.32,.23,0),(1.16,.235,.17,0),(1.20,.218,.16,0)],dress,root)
  for vertex in skirt.data.vertices:
   angle=math.atan2(vertex.co.y,vertex.co.x);pleat=1+.045*math.cos(12*angle);vertex.co.x*=pleat;vertex.co.y*=pleat
  for j in range(36):
   angle=j*2*pi/36;ball(n+' sewn pearl hem',(.386*cos(angle),.27*sin(angle),.798),(.012,.012,.016),cream,root)
  for side in [-1,1]:
   seam(n+' bodice princess seam',[(side*.10,-.153,-.18),(side*.115,-.168,.02),(side*.17,-.165,.21),(side*.205,-.119,.32)],.006,silver,torso)
   seam(n+' bound neckline',[(0,-.183,.18),(side*.12,-.177,.24),(side*.21,-.117,.34),(side*.17,.09,.35)],.012,cream,torso)
   seam(n+' hip beaded chevron',[(0,-.166,-.17),(side*.13,-.152,-.12),(side*.218,-.04,-.06)],.010,gold,torso)
  for j in range(11):
   x=(j-5)*.034;ball(n+' neckline pearl',(x,-.181,.18+abs(x)*.34),(.010,.009,.012),cream,torso)
  for j in range(12):
   a=j*2*pi/12;seam(n+' skirt stitched flute',[(.23*cos(a),.17*sin(a),1.17),(.30*cos(a),.22*sin(a),1.01),(.385*cos(a),.27*sin(a),.81)],.006,silver,root)
 else:
  # Bib is a separate fitted panel with an open patch pocket, buttoned straps, collar and waist belt.
  bib=box(n+' overall bib',(0,-.175,.035),(.205,.025,.205),cloth,torso,.035)
  pocket=box(n+' patch pocket',(0,-.207,-.005),(.112,.018,.085),cloth,torso,.015)
  seam(n+' pocket welt',[(-.105,-.23,.072),(0,-.23,.066),(.105,-.23,.072)],.009,silver,torso)
  seam(n+' pocket stitched U',[(-.11,-.228,.055),(-.10,-.228,-.07),(0,-.23,-.083),(.10,-.228,-.07),(.11,-.228,.055)],.0035,gold,torso)
  shell(n+' waistband',[(-.245,.226,.154,0),(-.225,.23,.16,0),(-.19,.239,.163,0),(-.18,.235,.159,0)],black,torso)
  box(n+' belt buckle',(0,-.171,-.211),(.035,.012,.023),silver,torso,.006)
  for side in [-1,1]:
   seam(n+' overall strap',[(side*.165,-.205,.12),(side*.20,-.15,.33),(side*.19,.015,.365),(side*.18,.14,.24),(side*.16,.16,-.10)],.023,black,torso)
   ball(n+' brass button',(side*.165,-.233,.135),(.026,.012,.026),gold,torso)
   seam(n+' folded shirt collar',[(side*.02,-.10,.42),(side*.135,-.135,.35),(side*.115,-.18,.24),(side*.04,-.165,.32)],.024,cloth,torso)
 head=empty(n+' expressive head',(0,0,1.98),root)
 # Chin/jaw/cheek/temple have different widths and front depths, with a separate sculpted muzzle.
 rings=[(-.335,.06,.075,.008),(-.31,.12 if worker else .095,.12,-.005),(-.24,.215 if worker else .165,.175,-.006),(-.12,.275 if worker else .235,.207,0),(.015,.285 if worker else .258,.22,0),(.14,.28 if worker else .255,.215,.01),(.26,.235,.185,.025),(.32,.14,.12,.03),(.34,.02,.02,.03)]
 shell(n+' face',rings,skin if worker else white,head)
 # Close-fitting bob made from a contoured crown and individual swept locks, with clear forehead.
 shell(n+' bob hair',[(.12,.272,.213,.047),(.23,.264,.213,.035),(.32,.20,.16,.025),(.36,.08,.07,.03),(.365,.01,.01,.03)],hair,head)
 # Shaped rear bob shell covers the back of the skull and ends in a cut hem.
 backverts=[];backfaces=[];backrings=[(-.24,.17,.11,.075),(-.19,.245,.15,.055),(.0,.28,.205,.045),(.18,.27,.205,.035),(.28,.22,.16,.035)]
 for z,rx,ry,cy in backrings:
  for j in range(25):
   a=pi*j/24;backverts.append((rx*cos(a),cy+ry*sin(a),z))
 for k in range(4):
  for j in range(24):
   v=k*25+j;backfaces.append((v,v+1,v+26,v+25))
 bm=bpy.data.meshes.new(n+' bob rear');bm.from_pydata(backverts,[],backfaces);bm.update();bo=bpy.data.objects.new(n+' bob rear shell',bm);bpy.context.collection.objects.link(bo);bo.parent=head;bo.data.materials.append(hair)
 for p in bm.polygons:p.use_smooth=True
 sm=bo.modifiers.new('Swept contour','SUBSURF');sm.levels=2;sm.render_levels=2;so=bo.modifiers.new('Cut bob thickness','SOLIDIFY');so.thickness=.018
 for j in range(7):
  a=.12+(pi-.24)*j/6;seam(n+' combed bob groove',[(.215*cos(a),.035+.165*sin(a),.27),(.275*cos(a),.04+.207*sin(a),.07),(.24*cos(a),.055+.15*sin(a),-.19)],.0035,hair,head)
 for side in [-1,1]:
  ball(n+' ear',(side*(.278 if worker else .25),.015,-.055),(.045,.037,.068),skin if worker else white,head)
  seam(n+' swept bob lock',[(side*.04,-.17,.285),(side*.19,-.17,.22),(side*.25,-.075,.09),(side*.25,.035,-.18),(side*.21,.09,-.23)],.041,hair,head)
  ball(n+' cheek',(side*(.18 if worker else .16),-.196,-.09),(.047,.011,.026),rose,head)
  ball(n+' sclera',(side*.105,-.208,.045),(.061 if worker else .065,.025,.043 if worker else .049),cream,head)
  ball(n+' pupil',(side*.105,-.231,.045),(.026,.012,.032),eye,head)
  ball(n+' catchlight',(side*.096,-.243,.058),(.008,.005,.01),white,head)
  seam(n+' eyelid',[(side*.046,-.22,.05),(side*.08,-.23,.09),(side*.13,-.225,.09),(side*.16,-.20,.06)],.007,hair,head)
  seam(n+' eyebrow',[(side*.05,-.209,.14),(side*.11,-.215,.16),(side*.17,-.19,.14)],.010,hair,head)
 shell(n+' nose bridge',[(-.05,.037,.043,-.211),(.02,.032,.045,-.21),(.10,.019,.016,-.21)],skin if worker else white,head,24)
 ball(n+' nose',(0,-.246,-.027),(.048 if worker else .032,.052,.033),skin if worker else white,head)
 mouth=ball(n+' neutral mouth',(0,-.20,-.17),(.060,.014,.015),lip,head)
 smile=[]
 for j in range(6):
  x=-.075+j*.025;xx=x+.025;o=rod(n+' smile stroke '+str(j),(x,-.207,-.18+.032*(x/.075)**2),(xx,-.207,-.18+.032*(xx/.075)**2),.008,lip,head);smile.append((o,tuple(o.scale)))
 if worker:
  shell(n+' work cap',[(.26,.275,.222,.03),(.28,.293,.235,.03),(.35,.278,.227,.03),(.40,.21,.16,.03),(.42,.05,.05,.03)],cloth,head)
  seam(n+' cap band',[(-.25,-.09,.28),(0,-.218,.28),(.25,-.09,.28)],.014,black,head)
  box(n+' cap visor',(0,-.208,.277),(.24,.10,.018),black,head,.022)
  for side in [-1,1]:ball(n+' pinned bob curl',(side*.25,.06,-.16),(.045,.065,.09),hair,head)
 else:
  seam(n+' silver headband',[(-.25,.0,.19),(-.20,-.15,.22),(0,-.21,.235),(.22,-.13,.22),(.25,.01,.19)],.015,silver,head)
  for j in range(3):
   feather=ball(n+' fan feather',(.23+j*.045,.02,.35+j*.045),(.026,.015,.13),cream,head);feather.rotation_euler.y=.25+j*.18
   seam(n+' feather rib',[(.23+j*.045,.001,.24+j*.045),(.25+j*.052,.001,.40+j*.05)],.003,gold,head)
 limbs={}
 for side in [-1,1]:
  for part in ['thigh','shin','upperarm','forearm']:limbs[part,side]=rod(n+' '+part+str(side),(0,0,0),(0,0,.4),.08,cloth if worker else white,root)
  # Shaped shoe upper wraps a broad toe, narrowed heel, tongue and welt, all carried by one shoe control.
  shoe=empty(n+' tap shoe'+str(side),parent=root);limbs['shoe',side]=shoe
  shell(n+' shaped leather upper', [(-.069,.099,.183,-.016),(-.047,.119,.203,-.021),(.01,.113,.192,-.022),(.06,.09,.14,.015),(.085,.07,.09,.060)],black,shoe)
  seam(n+' stitched vamp',[(-.09,-.07,.046),(0,-.12,.064),(.09,-.07,.046)],.005,silver,shoe)
  box(n+' shoe heel',(0,.105,-.074),(.085,.07,.02),black,shoe,.012)
  limbs['sole',side]=box(n+' silver tap plate'+str(side),(0,0,0),(.12,.20,.014),silver,root,.009)
  hand=empty(n+' glove'+str(side),parent=root);limbs['hand',side]=hand
  ball(n+' palm',(0,0,0),(.065,.043,.075),skin if worker else cream,hand)
  for j in range(4):
   x=-.047+j*.03
   if worker:
    seam(n+' curled grip finger',[(x,-.01,-.035),(x,-.047,-.047),(x,-.06,.007),(x,-.038,.025)],.014,skin,hand)
   else:
    seam(n+' gloved finger',[(x,0,-.045),(x,-.004,-.10+(abs(j-1.5)*.01)),(x,-.012,-.125+abs(j-1.5)*.012)],.012,cream,hand)
  seam(n+' thumb',[(side*.05,-.007,.035),(side*.078,-.037,.005),(side*.05,-.053,-.024)],.019,skin if worker else cream,hand)
  shell(n+' wrist cuff',[(.055,.049,.037,0),(.10,.052,.041,0),(.11,.051,.04,0)],cloth if worker else silver,hand,24)
 return dict(root=root,head=head,torso=torso,limbs=limbs,worker=worker,mouth=mouth,smile=smile)
dancer=character('ADA',False);worker=character('JO',True)
hammer=empty('HAMMER grip',parent=worker['root']);rod('Ash hammer handle',(0,0,0),(0,0,.42),.028,wood,hammer);box('Silver hammer head',(0,0,.46),(.16,.065,.06),silver,hammer)
# A load-bearing hanger: leather bridge laps the belt, rivets fix it, link carries a ring.
leather=mat('Blackened steel hanger bracket',(.035,.025,.018),.65,.42)
mount_anchor=Vector((-.18,-.09,-.21));mount_outer=Vector((-.55,-.23,-.24))
bridge=box('JO tool hanger bridge',(mount_anchor+mount_outer)/2,((mount_outer-mount_anchor).length/2,.04,.014),leather,worker['torso'],.008);bridge.rotation_euler=(mount_outer-mount_anchor).to_track_quat('X','Z').to_euler()
for y in [-.078,-.102]:ball('JO hanger fixing rivet',(-.18,y,-.18),(.012,.012,.006),silver,worker['torso'])
seam('JO tool hanger mounting link',[(-.55,-.23,-.24),(-.55,-.225,-.27),(-.55,-.19,-.298)],.009,silver,worker['torso'])
loop=seam('JO hammer belt loop',[(-.55+.060*cos(j*2*pi/48),-.13+.060*sin(j*2*pi/48),-.298) for j in range(48)],.008,silver,worker['torso']);loop.data.splines[0].use_cyclic_u=True
# Use the evaluated tube crown, rather than its nominal bevel radius, as the support surface.
bpy.context.view_layer.update();le=loop.evaluated_get(bpy.context.evaluated_depsgraph_get());lm=le.to_mesh();loop.location.z=-.29-max(v.co.z for v in lm.vertices);le.to_mesh_clear()
bpy.context.view_layer.update();le=loop.evaluated_get(bpy.context.evaluated_depsgraph_get());lm=le.to_mesh();hanger_points=[le.matrix_world@v.co for v in lm.vertices];le.to_mesh_clear()
hanger_angle=.30;hanger_axis=Vector((sin(hanger_angle),0,cos(hanger_angle)))
hanger_head=Vector((-.55,-.13,max(p.z+.06/cos(hanger_angle)+(p.x+.55)*math.tan(hanger_angle) for p in hanger_points)))
hanger_grip=hanger_head-hanger_axis*.16
# Static hand/ladder geometry provides a real front-surface clearance, not a contact exemption.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
def descendant(o,parent):
 while o:
  if o==parent:return True
  o=o.parent
 return False
lv=[];lf=[]
for o in bpy.data.objects:
 if o.name.startswith('Hatch ladder'):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();k=len(lv);lv.extend([e.matrix_world@v.co for v in m.vertices]);lf.extend([tuple(k+i for i in p.vertices) for p in m.polygons]);e.to_mesh_clear()
ladder_surface=BVHTree.FromPolygons(lv,lf)
brace_vertices={}
for side in [-1,1]:
 h=worker['limbs']['hand',side];inv=h.matrix_world.inverted();points=[]
 for o in bpy.data.objects:
  if o.type in ['MESH','CURVE'] and descendant(o,h):
   e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();points.extend([inv@e.matrix_world@v.co for v in m.vertices]);e.to_mesh_clear()
 brace_vertices[side]=points

def brace_y(side,railx,railz):
 # Full brace is vertical and faces the ladder. Every hand vertex must remain 1 mm
 # in front of the actual assigned rail AND rungs; fingertips lightly steady it.
 safe=1.05
 for v in brace_vertices[side]:
  hit,normal,index,distance=ladder_surface.ray_cast(Vector((railx-v.x,-3,railz+v.z)),Vector((0,1,0)),8)
  if hit is not None:safe=min(safe,hit.y+v.y-.001)
 return safe

# Contact frames: one authority shared with audio. Coordinates in metres.
shoehits=[8,15,24,52,60,76,199,207,223,231]
hammerhits=[33,86,108,119,142,154,166,215,239,247]
events=[dict(frame=f,time=(f-1)/24,source='shoe',side=-1 if f%3==0 else 1,contact_z=0.0) for f in shoehits]+[dict(frame=f,time=(f-1)/24,source='hammer',contact_z=-.18,offscreen=f<133 or f>180) for f in hammerhits]
(D/'audio'/'contacts.json').write_text(json.dumps(sorted(events,key=lambda e:e['frame']),indent=2))
def bump(f,hit,width=6):return max(0,1-abs(f-hit)/width)
def solve_joint(a,b,pole,length=.56):
 delta=b-a;dist=max(delta.length,.0001);axis=delta.normalized();mid=(a+b)/2
 toward=Vector(pole)-mid;toward-=axis*toward.dot(axis)
 if toward.length<.001:toward=Vector((0,-1,0))
 return mid+toward.normalized()*math.sqrt(max(.001,length*length-(dist/2)**2))
def climb_foot(f,side):
 # Anatomical sides never change identity: side -1 becomes the right rail when facing away.
 x0=1.52+side*.18;xf=1.52-side*.18
 if side<0:
  x=track(f,[(1,x0),(248,x0),(256,xf),(316,xf),(322,1.60),(328,1.45),(332,1.35),(340,.27),(344,.27),(384,.27)])
  y=track(f,[(1,.19),(248,.19),(256,.90),(330,.90),(334,-.18),(340,-.18),(344,.02),(384,.19)])
  keys=[(1,-2.55),(272,-2.55),(282,-1.715),(292,-1.715),(302,-.815),(316,-.815),(322,-.365),(330,-.365),(338,.22),(340,.22),(344,.10),(384,.10)]
  approach=(248,256);swings=[(272,282),(292,302),(316,322),(330,338)]
 else:
  x=track(f,[(1,x0),(256,x0),(264,xf),(322,xf),(330,.63),(384,.63)])
  y=track(f,[(1,.19),(256,.19),(264,.90),(322,.90),(330,.49),(384,.19)])
  keys=[(1,-2.55),(264,-2.55),(272,-2.165),(282,-2.165),(292,-1.265),(302,-1.265),(312,-.365),(322,-.365),(326,.22),(328,.22),(330,.10),(384,.10)]
  approach=(256,264);swings=[(264,272),(282,292),(302,312)]
 z=track(f,keys)
 if approach[0]<f<approach[1]:z+=.08*sin(pi*(f-approach[0])/(approach[1]-approach[0]))
 # Withdraw the toe from a rung before lifting; each other shoe remains planted.
 for a,b in swings:
  if a<=f<=b and b<=322:
   za=track(a,keys);zb=track(b,keys)
   z=track(f,[(a,za),(a+1,za+.04),(b-2,zb),(b,zb)])
   y-=track(f,[(a,0),(a+2,.16),(b-2,.16),(b,0)])
 if side<0 and 330<=f<=340:y-=track(f,[(330,0),(332,.18),(338,.18),(340,0)])
 return Vector((x,y,z))
def worker_foot_yaw(f,side,root,hip,worldfoot):
 yaw=track(f,[(1,0),(248 if side<0 else 256,0),(256 if side<0 else 264,pi),(322 if side>0 else 326,pi),(326 if side>0 else 344,0),(384,0)])
 if side<0 and 316<=f<=344:
  wh=root.location+root.rotation_euler.to_matrix()@hip;delta=worldfoot-wh;heading=math.atan2(delta.x,-delta.y);turn=(heading-yaw+pi)%(2*pi)-pi;blend=track(f,[(316,0),(322,1),(338,1),(344,0)]);yaw+=turn*blend
 return yaw

def pose(c,f,who):
 workerpose=who=='worker';L=c['limbs'];root=c['root']
 happy=track(f,[(1,0),(180,0),(195,1),(384,1)])
 c['mouth'].scale=(.085*(1-happy),.022*(1-happy),.024*(1-happy))
 for o,scale in c['smile']:o.scale=tuple(v*happy for v in scale)
 if not workerpose:
  seated=track(f,[(1,0),(91,0),(101,1),(128,1),(140,1),(180,0),(190,0)])
  bow=track(f,[(1,0),(305,0),(315,.08),(344,0),(356,.62),(368,0),(384,0)])
  crouch=track(f,[(1,0),(243,0),(255,1),(262,1),(282,0),(384,0)])
  root.location=(track(f,[(1,-1),(233,-1),(255,.25),(264,.25),(294,-1),(384,-1)]),1.0*seated+.28*crouch,-.68*crouch);root.rotation_euler=(0,0,track(f,[(1,0),(280,0),(297,.78),(315,.78),(328,.3),(365,.3),(377,0),(384,0)]))
  c['torso'].rotation_euler.x=bow;c['head'].rotation_euler=(bow,track(f,[(1,0),(34,0),(44,.16),(88,.16),(110,-.18),(180,-.18),(195,0),(265,-.2),(284,-.2),(327,0),(370,0),(377,-.22),(384,-.22)]),0)
  c['head'].location=(0,-sin(bow)*.93,1.05+cos(bow)*.93)
  c['head'].rotation_euler.z=track(f,[(1,0),(305,0),(315,.25),(326,.25),(336,0),(384,0)])
  c['torso'].location=(0,-sin(bow)*.28,1.05+cos(bow)*.28)
  for side in [-1,1]:
   lift=max(bump(f,h,5) for h in shoehits if (h//2)%2==(0 if side<0 else 1)) if shoehits else 0
   # At impact zero; raise then lower on the lead-in, hold flat after.
   lift=max([max(0,1-abs((f-(h-4))/4)) for h in shoehits if (h%3==0)==(side<0)]+[0])*.23
   foot=Vector((side*.19,-.05-.35*seated-.28*crouch,.10+lift+seated*.99+.68*crouch));hip=Vector((side*.17,0,1.16));knee=Vector((side*.22,-.02-seated*.48-crouch*.25,.64+seated*.81+.45*crouch))
   knee=solve_joint(hip,foot,(side*.17,-.80,(hip.z+foot.z)*.5),max(.535,(foot-hip).length*.505))
   if side>0:foot.z-=.002*bump(f,370,7)
   for p,a,b,r in [('thigh',hip,knee,.085),('shin',knee,foot,.067)]:setrod(L[p,side],a,b,r)
   L['shoe',side].location=foot;L['sole',side].location=foot+Vector((0,0,-.086))
   shoulder=Vector((side*.29,0,1.64));elbow=Vector((side*.53,-.02,1.35));hand=Vector((side*.70,-.06,1.36))
   if f<30:elbow.z+=.25;hand.z+=.5
   if 35<f<88:hand=Vector((side*.5,-.14,1.28))
   if seated>.5:elbow=Vector((side*.46,.04,1.20));hand=Vector((side*.37,-.02,1.04))
   if side>0 and 307<f<343:
    invite=track(f,[(307,0),(315,1),(334,1),(343,0)])
    elbow=elbow.lerp(Vector((.52,-.05,1.42)),invite);hand=hand.lerp(Vector((.82,-.07,1.62)),invite)
   reach=0;orient_grip=0
   if side>0 and 248<=f<=274:
    angle=track(f,[(1,0),(254,0),(278,1.45),(384,1.45)]);normal=Vector((sin(angle),0,cos(angle)))
    knob=Vector((2.6-1.65*cos(angle)+.05*sin(angle),-.4,1.65*sin(angle)+.05*cos(angle)))
    reach=track(f,[(248,0),(254,1),(274,1)]);orient_grip=track(f,[(248,0),(254,1),(260,1),(266,0),(274,0)])
    target=knob+normal*track(f,[(248,.09),(258,.09),(260,.25),(270,.25)])
    if f>260:
     a260=track(260,[(1,0),(254,0),(278,1.45)]);n260=Vector((sin(a260),0,cos(a260)))
     k260=Vector((2.6-1.65*cos(a260)+.05*sin(a260),-.4,1.65*sin(a260)+.05*cos(a260)))
     target=(k260+.25*n260).lerp(Vector((.65,-.4,.95)),track(f,[(260,0),(264,1),(274,1)]))
     if f>264:target=target.lerp(hand+root.location,track(f,[(264,0),(274,1)]))
    hand=hand.lerp(target-root.location,reach);elbow=solve_joint(shoulder,hand,Vector((.65,-.85,1.2))-root.location,.55)
   if f>285:
    for v in [shoulder,elbow,hand]:
     y,z=v.y,v.z-1.05;v.y=y*cos(bow)-z*sin(bow);v.z=1.05+y*sin(bow)+z*cos(bow)
   elbow=solve_joint(shoulder,hand,shoulder+Vector((side*.25,-.60,-.22)),max(.34,(hand-shoulder).length*.54))
   for p,a,b,r in [('upperarm',shoulder,elbow,.062),('forearm',elbow,hand,.052)]:setrod(L[p,side],a,b,r)
   L['hand',side].location=hand
   q=(hand-elbow).to_track_quat('-Z','Y')
   if orient_grip:
    targetq=normal.to_track_quat('Z','Y');wrist_angle=q.to_matrix().col[2].angle(targetq.to_matrix().col[2]);q=q.slerp(targetq,orient_grip*min(1,math.radians(65)/max(.001,wrist_angle)))
   L['hand',side].rotation_euler=q.to_euler()
 else:
  root.location=(track(f,[(1,1.52),(312,1.52),(326,1.20),(336,.75),(340,.63),(344,.45),(384,.45)]),track(f,[(1,.20),(248,.20),(256,.56),(264,.56),(312,.56),(318,.60),(322,.62),(326,.85),(330,.85),(338,.70),(344,.50),(384,.50)])-.20*track(f,[(1,0),(330,0),(344,1),(384,1)]),track(f,[(1,-2.65),(272,-2.65),(282,-2.265),(292,-1.815),(302,-1.365),(312,-.915),(322,-.915),(330,-.65),(338,-.15),(344,0),(384,0)]))
  root.location.x+=track(f,[(1,0),(322,0),(326,-.36),(328,-.35),(332,-.30),(336,-.10),(340,0),(384,0)])
  root.rotation_euler.z=track(f,[(1,0),(248,0),(264,pi),(312,pi),(344,0),(384,0)])
  def tolocal(v):
   v=Vector(v)-root.location;a=root.rotation_euler.z
   return Vector((v.x*cos(a)+v.y*sin(a),-v.x*sin(a)+v.y*cos(a),v.z))
  bow=track(f,[(1,0),(344,0),(356,.58),(368,0),(384,0)])
  c['head'].location=(0,-sin(bow)*.93,1.05+cos(bow)*.93);c['torso'].rotation_euler.x=bow
  c['torso'].location=(0,-sin(bow)*.28,1.05+cos(bow)*.28)
  c['head'].rotation_euler=(bow,track(f,[(1,-.15),(280,-.15),(292,.08),(384,.08)]),track(f,[(1,0),(322,0),(338,-.45),(342,0),(384,0)]))
  for side in [-1,1]:
   hip=Vector((side*.16,0,1.13));worldfoot=climb_foot(f,side);foot=tolocal(worldfoot)
   stagefold=track(f,[(1,0),(308 if side>0 else 326,0),(312 if side>0 else 332,1),(384,1)])
   xfold=track(f,[(1,0),(304 if side>0 else 326,0),(308 if side>0 else 332,1),(384,1)])
   polex=worldfoot.x+math.copysign(.60,worldfoot.x-root.location.x)*(1-xfold)
   poley=(.18+(1.7-.18)*stagefold)*(1-track(f,[(1,0),(332,0),(344,1),(384,1)]))+.10*track(f,[(1,0),(332,0),(344,1),(384,1)])
   stand=track(f,[(1,0),(330,0),(340,1),(384,1)])
   polex+=side*.65*stand*cos(root.rotation_euler.z);poley+=side*.65*stand*sin(root.rotation_euler.z)
   if side<0:poley-=1.20*stand
   yaw=worker_foot_yaw(f,side,root,hip,worldfoot);toe=Vector((sin(yaw-root.rotation_euler.z),-cos(yaw-root.rotation_euler.z),0));pole=(hip+foot)*.5+toe*.70;knee=solve_joint(hip,foot,pole,max(.54,(foot-hip).length*.505))
   for p,a,b,r in [('thigh',hip,knee,.10),('shin',knee,foot,.08)]:setrod(L[p,side],a,b,r)
   L['shoe',side].location=foot;L['sole',side].location=foot+Vector((0,0,-.086))
   yaw=worker_foot_yaw(f,side,root,hip,worldfoot)
   L['shoe',side].rotation_euler.z=yaw-root.rotation_euler.z;L['sole',side].rotation_euler.z=yaw-root.rotation_euler.z
   shoulder=Vector((side*.29,0,1.63));hand=Vector((side*.40,-.16,1.14))
   if side<0:
    carry=track(f,[(1,0),(330,0),(338,1),(384,1)]);hand.x-=.22*carry;hand.y+=.46*carry
    lift=max([bump(f,h,6) for h in hammerhits]+[0]);repair=Vector((-.60,-.1,1.37+.58*lift))
    belt=hanger_grip.copy();stow=track(f,[(1,0),(247,0),(258,1),(326,1),(338,0),(384,0)])
    pickup=track(f,[(1,0),(322,0),(330,1),(338,0),(384,0)])
    if f<=258:hand=repair.lerp(belt,stow)
    elif f<=264:hand=belt.copy()
    else:hand=hand.lerp(belt,pickup)
    lift_out=.14*track(f,[(1,0),(330,0),(332,1),(336,1),(338,0),(384,0)])
    hand.z+=lift_out
    tool_hand=repair.lerp(belt,stow) if f<=258 else (belt.copy() if f<=330 else hand.copy())
    tool_angle=track(f,[(1,0),(247,0),(258,.30),(338,.30),(344,-.45),(360,-.45),(368,.3),(384,.3)])
    grip_offset=track(f,[(1,0),(247,0),(258,.30),(384,.30)])
    tool_axis=Vector((sin(tool_angle),0,cos(tool_angle)))
    hammer.location=tool_hand-tool_axis*grip_offset;hammer.rotation_euler=(0,tool_angle,0)
   if f>=258:
    railz=min(-.05,root.location.z+1.52)
    railx=1.88 if side<0 else 1.16
    engage=track(f,[(1,0),(258,0),(264,1),(296,1),(304,0),(384,0)])
    safe_y=brace_y(side,railx,railz) if engage else .90
    railhand=tolocal((railx,safe_y-.10*(1-engage),railz))
    hand=hand.lerp(railhand,engage)
   deck_engage=0
   if side>0:
    deck_engage=track(f,[(1,0),(308,0),(316,1),(330,1),(334,0),(384,0)])
    hand=hand.lerp(tolocal((.76,.52,.075)),deck_engage)
   # A palm on the deck supports the transfer until the torso is above the planted shoe.
   if bow:
    for v in [shoulder,hand]:
     y,z=v.y,v.z-1.05;v.y=y*cos(bow)-z*sin(bow);v.z=1.05+y*sin(bow)+z*cos(bow)
    if side<0:hammer.location=hand-tool_axis*grip_offset
   wrist=hand.copy()
   if f>=258:wrist=wrist.lerp(hand+Vector((0,.07,.07)),engage)
   elbow=solve_joint(shoulder,wrist,shoulder+Vector((side*.30,-.60,.65 if side<0 else .25)),max(.35,(wrist-shoulder).length*.54))
   for p,a,b,r in [('upperarm',shoulder,elbow,.082),('forearm',elbow,wrist,.065)]:setrod(L[p,side],a,b,r)
   L['hand',side].location=hand;q=(hand-elbow).to_track_quat('-Z','Y')
   if f>=258:q=q.slerp(Quaternion((1,0,0,0)),engage)
   if deck_engage:q=q.slerp(Vector((0,0,1)).to_track_quat('Z','Y'),deck_engage)
   L['hand',side].rotation_euler=q.to_euler()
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
import runpy
runpy.run_path(str(D/'scripts'/'reconstruct_r5.py'),init_globals={'D':D,'dancer':dancer,'worker':worker,'skin':skin,'white':white,'cloth':cloth,'dress':dress,'cream':cream,'silver':silver,'wood':wood,'black':black,'box':box,'shell':shell,'seam':seam})
if '--r7-final' in sys.argv:
 runpy.run_path(str(D/'scripts'/'final_candidate_r7.py'))
elif '--r6-contact' in sys.argv:
 runpy.run_path(str(D/'scripts'/'contact_trial_r6.py'))
else:
 S.frame_set(1);S.render.filepath='//frames/frame_';bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'One More Tap.blend'))
print('BUILD_OK',len(bpy.data.objects),flush=True)
if '--' in sys.argv:
 args=sys.argv[sys.argv.index('--')+1:]
 if args and args[0]=='samples':
  for f in [24,108,154,223,305,342,380]:
   S.frame_set(f);S.render.filepath=str(D/'checks'/f'sample-{f:03}.jpg');bpy.ops.render.render(write_still=True)

