from pathlib import Path
import bpy, math, json, shutil, sys, os
from mathutils import Vector, Matrix, Quaternion
R=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=8;S.cycles.use_denoising=False;S.cycles.transparent_max_bounces=64
S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.film_transparent=False;S.render.fps=24;S.frame_start=1;S.frame_end=384
S.world.color=(.02,.03,.05);S.view_settings.view_transform='Standard'
S.render.use_persistent_data=True
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
ref=R/'textures'/'reference-design-master.png';source_ref=R.parents[1]/'references'/'lantern-shoal.png'
if source_ref.exists():shutil.copy2(source_ref,ref)
imgs={};mats={}
VECTOR=json.loads((R/'vector-geometry.json').read_text())
def image_mat(p):
 k=str(p)
 if k in mats:return mats[k]
 im=bpy.data.images.load(k,check_existing=True);imgs[k]=im
 m=bpy.data.materials.new(p.stem);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
 tex=n.new('ShaderNodeTexImage');tex.image=im;tex.interpolation='Linear';em=n.new('ShaderNodeEmission');tr=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');out=n.new('ShaderNodeOutputMaterial')
 links=m.node_tree.links;links.new(tex.outputs['Color'],em.inputs[0]);links.new(tex.outputs['Alpha'],mix.inputs[0]);links.new(tr.outputs[0],mix.inputs[1]);links.new(em.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],out.inputs[0]);mats[k]=m;return m
def solidmat(color):
 key='solid:'+color
 if key in mats:return mats[key]
 def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
 m=bpy.data.materials.new(color);m.diffuse_color=(*[linear(int(color[i:i+2],16)/255) for i in (1,3,5)],1);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=m.diffuse_color;o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);mats[key]=m;return m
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
def poly(name,pts,y,mat,parent=None,uv=None,faces=None):
 me=bpy.data.meshes.new(name);me.from_pydata([(x,y,z) for x,z in pts],[],faces if faces is not None else [list(range(len(pts)))]);me.materials.append(mat);ob=bpy.data.objects.new(name,me);S.collection.objects.link(ob)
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
 if asset in VECTOR and not crop:
  data=VECTOR[asset];group=root(name,x,z,0,parent);group['editable_svg']='svg/'+asset+'.svg';group['native_vector_relief']=True
  for idx,shape in enumerate(data['shapes']):
   # A printed pigment field is not another cloth slab. Sleeve structure is the
   # editable envelope and stitched cuff; their SVG export carries the ink/pigment.
   if asset.endswith('-sleeve') and shape.get('svg_id') not in ['continuous-cloth-envelope','stitched-wrist-cuff']:continue
   if asset=='drawing' and shape.get('svg_id')!='drawing-paper-outline':continue
   pts=[((a/data['width']-.5)*w,(.5-b/data['height'])*h) for a,b in shape['points']]
   # A shallow layered cut-paper relief: geometry owns every outer and inner contour.
   depth=y-idx*.00065
   uv=[(a/data['width'],1-b/data['height']) for a,b in shape['points']]
   faces=None
   if shape['kind']=='ink-contour':
    # Closed ribbons contain a hole. Explicit quad strips avoid the invalid
    # self-intersecting n-gon that created wedges in the neutral control.
    count=len(pts)//2;faces=[]
    for j in range(count-1):
     face=[j,j+1,2*count-2-j,2*count-1-j]
     area=sum(pts[face[k]][0]*pts[face[(k+1)%4]][1]-pts[face[(k+1)%4]][0]*pts[face[k]][1] for k in range(4))
     faces.append(face if area>=0 else list(reversed(face)))
   else:
    area=sum(pts[j][0]*pts[(j+1)%len(pts)][1]-pts[(j+1)%len(pts)][0]*pts[j][1] for j in range(len(pts)))
    if area<0:pts.reverse();uv.reverse() # Every stock front points at the working camera.
   mat=image_mat(p) if shape['kind']=='surface' else solidmat(shape['fill'] if shape['fill'].startswith('#') else '#173d46')
   ob=poly(name+f' / vector {idx:03} '+shape['kind'],pts,depth,mat,group,uv if shape['kind']=='surface' else None,faces)
   ob['svg_shape_index']=idx;ob['svg_kind']=shape['kind'];ob['svg_fill']=shape['fill'];ob['svg_id']=shape.get('svg_id','')
   # Real paper-stock thickness, intentionally tiny in the illustration medium.
   if not asset.endswith('-sleeve'):
    thick=ob.modifiers.new('Cut paper thickness','SOLIDIFY');thick.thickness=.0007 if shape['kind']=='ink-contour' else .008;thick.offset=0
  return group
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
def sleeve_skin(group,shoulder,name):
 data=bpy.data.armatures.new(name+' cloth bones');rig=bpy.data.objects.new(name+' continuous cloth rig',data);S.collection.objects.link(rig);rig.parent=shoulder
 for o in bpy.context.selected_objects:o.select_set(False)
 rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
 upper=data.edit_bones.new('upper');upper.head=(0,0,0);upper.tail=(0,0,-.42)
 lower=data.edit_bones.new('forearm');lower.head=(0,0,-.42);lower.tail=(0,0,-.80);lower.parent=upper;lower.use_connect=True
 bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False);rig.hide_render=True
 for ob in group.children:
  if ob.type!='MESH':continue
  ga=ob.vertex_groups.new(name='upper');gb=ob.vertex_groups.new(name='forearm')
  for v in ob.data.vertices:
   height=v.co.z+group.location.z;t=max(0,min(1,(-height-.33)/.18));t=t*t*(3-2*t)
   # The cuff/forearm passes ahead of the coat, while the upper sleeve remains
   # behind the child's hood. This is authored cut-paper overlap, not a shader.
   v.co.y-=.13*max(0,min(1,(-height-.55)/.18))
   if t<1:ga.add([v.index],1-t,'REPLACE')
   if t>0:gb.add([v.index],t,'REPLACE')
  mod=ob.modifiers.new('Continuous shoulder elbow cuff cloth','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
  # Deform the SVG contour first, then add paper-stock thickness.
  thick=ob.modifiers.new('Cut paper thickness after cloth deformation','SOLIDIFY');thick.thickness=.0007 if ob.get('svg_kind')=='ink-contour' else .008;thick.offset=0
 rig['editable_svg_envelope']=group['editable_svg'];return rig

def person(name,who,x,z,scale=1,parent=None,embrace_hand=False):
 r=root(name,x,z,-1,parent);r.scale=(scale,scale,scale)
 legs=[];arms=[];elbows=[];hands=[];cloth=[]
 for side,xx in [('far',.19),('near',-.18)]:
  leg=root(name+' '+side+' hip',xx,1.02 if who=='boy' else 1.1,.03 if side=='far' else -.02,r)
  sprite(name+' '+side+' boot & trouser',who+'-leg',0,-.52 if who=='boy' else -.54,1.32 if who=='boy' else 1.38,1.25 if who=='boy' else 1.38,0,leg);legs.append(leg)
 sprite(name+' coat',who+'-body',0,1.45 if who=='boy' else 1.4,1.80 if who=='boy' else 1.98,1.65 if who=='boy' else 1.85,-.05,r)
 for side,xx in [('far',-.12 if who=='boy' else -.23),('near',.25 if who=='boy' else .23)]:
  arm=root(name+' '+side+' shoulder',xx,1.65 if who=='boy' and side=='far' else 1.76 if who=='boy' else 1.77,.10 if side=='far' else -.12,r)
  group=sprite(name+' '+side+' continuous sleeve',who+'-sleeve',0,-.440816,1.0,1.142857,0,arm);arms.append(arm)
  cloth.append(sleeve_skin(group,arm,name+' '+side))
  elbow=root(name+' '+side+' elbow',0,-.42,0,arm);elbows.append(elbow)
  sprite(name+' '+side+' sculpted hand','dad-embrace-hand' if embrace_hand and side=='near' else who+'-hand',0,-.714285,.90,.90,-.08,elbow)
  if who=='boy':sprite(name+' '+side+' opposing paper thumb','boy-thumb',0,-.714285,.90,.90,-.16,elbow)
  hands.append(root(name+' '+side+' hand contact',0,-.52,-.08,elbow))
 head=root(name+' head pivot',0,1.90 if who=='boy' else 1.94,-.17,r);sprite(name+' face',who+'-head',0,.22,1.72 if who=='boy' else 1.66,1.72 if who=='boy' else 1.66,0,head)
 soles=[o for leg in legs for group in leg.children for o in group.children if o.get('svg_fill')=='#142f39']
 print('R4_CHARACTER_READY',name,flush=True)
 return dict(root=r,legs=legs,arms=arms,elbows=elbows,hands=hands,cloth=cloth,head=head,soles=soles)
def setpose(p,arms=(0,0),legs=(0,0),head=0):
 for o,a in zip(p['arms'],arms):o.rotation_euler.y=math.radians(a)
 for o,a in zip(p['legs'],legs):o.rotation_euler.y=math.radians(a)
 p['head'].rotation_euler.y=math.radians(head)
 for o in p['elbows']:o.rotation_euler.y=math.radians(8)

def embrace_arm(p,index,target,bend=1):
 # Two-link native IK in the illustration plane; elbow and cuff remain connected.
 shoulder=p['arms'][index]
 world=Vector((target[0],computed_world(shoulder).translation.y,target[1]))
 local=computed_world(p['root']).inverted()@world
 dx=local.x-shoulder.location.x;dz=local.z-shoulder.location.z
 l1=.42;l2=.52;distance=min(l1+l2-.005,max(.08,math.hypot(dx,dz)))
 beta=bend*math.acos(max(-1,min(1,(distance*distance-l1*l1-l2*l2)/(2*l1*l2))))
 phi=math.atan2(-dx,-dz)
 shoulder.rotation_euler.y=phi-math.atan2(l2*math.sin(beta),l1+l2*math.cos(beta))
 p['elbows'][index].rotation_euler.y=beta
def key(o,f):
 o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f);o.keyframe_insert('scale',frame=f)
def pkey(p,f):
 for rig,elbow in zip(p['cloth'],p['elbows']):
  bone=rig.pose.bones['forearm'];bone.rotation_mode='QUATERNION'
  axis=bone.bone.matrix_local.to_3x3().inverted()@Vector((0,1,0));bone.rotation_quaternion=Quaternion(axis,elbow.rotation_euler.y)
  bone.keyframe_insert('rotation_quaternion',frame=f)
 for o in [p['root'],p['head'],*p['arms'],*p['elbows'],*p['legs']]:key(o,f)
def sea_surface(plane, off):
 # Wave motion is confined to the existing ocean layer. Shore and sky stay world-fixed.
 import bmesh
 bm=bmesh.new();bm.from_mesh(plane.data)
 bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=44,use_grid_fill=True)
 bm.to_mesh(plane.data);bm.free();plane.data.update()
 basis=plane.shape_key_add(name='Fixed ocean datum')
 sin_key=plane.shape_key_add(name='Traveling wave sine')
 cos_key=plane.shape_key_add(name='Traveling wave cosine')
 for keydata,phase in [(sin_key,0),(cos_key,math.pi/2)]:
  keydata.slider_min=-1;keydata.slider_max=1
  for vertex,origin in zip(keydata.data,basis.data):
   x,y,z=origin.co
   depth=max(0,min(1,(3.25-z)/6.5))
   fade=depth*depth
   angle=(x+off)*1.15+z*.7+phase
   vertex.co.x=x+.055*fade*math.cos(angle)
   vertex.co.z=z+.14*fade*math.sin(angle)
 for frame in range(1,385):
  phase=(frame-1)/24*1.65
  sin_key.value=math.cos(phase);cos_key.value=-math.sin(phase)
  sin_key.keyframe_insert('value',frame=frame);cos_key.keyframe_insert('value',frame=frame)
 plane['motion_scope']='Ocean vertices only; horizon fade, fixed shoreline, fixed sky.'
 return plane

def backdrop(off):
 # The original art supplies real mountains, watercolor sky and breaking sea.
 sprite('painted sky / mountains', 'reference',off,2.1,18.5,5.8,4,crop=(.57,0,1,.247))
 sea_surface(sprite('painted ocean','reference',off,-2.0,18.5,6.5,3.8,crop=(.365,.49,.705,.99)),off)
 # Fixed distant shore; its piers and roofs never inherit the ferry transform.
 harbor=sprite('shaped painted shoreline','harbor',off-5.4,-.70,9.5,6.65,3.3)
 harbor['source']='svg/harbor.svg';harbor['fixed_landscape']=True
 fog=sprite('low fog', 'fog',off,1.05,19,1.1,3.45)
 return fog
def ferry(name,x,z,scale=1):
 r=root(name,x,z,0);r.scale=(scale,scale,scale)
 sprite(name+' hull and wheelhouse','boat',0,0,5.3,2.12,0,r)
 sprite(name+' joined walking deck rim','boat-deck',0,0,5.3,2.12,-.26,r)
 sprite(name+' opened boarding bay and landing','boat-landing',0,0,5.3,2.12,-.11,r)
 rim=next(s for s in VECTOR['boat-deck']['shapes'] if s.get('svg_id')=='walking-deck-rim')
 topy=min(p[1] for p in rim['points']);edge=[p for p in rim['points'] if abs(p[1]-topy)<1e-6]
 left=(min(p[0] for p in edge)/1000-.5)*5.3;right=(max(p[0] for p in edge)/1000-.5)*5.3;deck_z=(.5-topy/400)*2.12
 me=bpy.data.meshes.new(name+' actual walk surface');me.from_pydata([(left,-.245,deck_z),(right,-.245,deck_z),(right,.18,deck_z),(left,.18,deck_z)],[],[(0,1,2,3)]);me.materials.append(solidmat('#e4c488'))
 deck=bpy.data.objects.new(name+' actual upper deck support surface',me);S.collection.objects.link(deck);deck.parent=r;deck['depicted_support']='SVG walking-deck-rim top contour, with native shallow depth';stock=deck.modifiers.new('Deck board thickness','SOLIDIFY');stock.thickness=.03
 r['deck_z_from_actual_svg_contour']=deck_z;r['deck_support_object']=deck.name
 for xx in [-1.87,-1.27,-.67,-.07,.53,1.06]:
  post=cord(name+' deck stanchion anchored',[(xx,deck_z),(xx,deck_z+.51)],'#aa8c5e',.014,-.235,r);post['deck_support']=deck.name
  plate=rect(name+' deck stanchion foot plate',xx,deck_z+.018,.10,.036,'#5b6252',-.25,r);plate['deck_support']=deck.name
 cord(name+' attached upper handrail',[(-1.87,deck_z+.51),(1.06,deck_z+.51)],'#e3d1a7',.022,-.235,r)
 people=[]
 for j,xx in enumerate([-1.66,-1.14,-.62,-.10,.42,.94]):
  p=person(name+f' passenger {j+1}','boy' if j%3==0 else 'dad',xx,0,.20,r);p['root'].location.y=-.08;p['root']['deck_passenger']=True;p['root']['deck_support']=deck.name;people.append(p)
 # The SVG owns the sheer, gunwale and open-deck rail; no box covers the fittings.
 return r,people

def plant_passenger(p):
 vessel=p['root'].parent;p['root'].location.z=0
 inv=computed_world(vessel).inverted()
 lowest=min((inv@computed_world(ob)@v.co).z for ob in p['soles'] for v in ob.data.vertices)
 p['root'].location.z=vessel['deck_z_from_actual_svg_contour']-lowest
def fish(name,x,z,w):
 r=root(name,x,z,-2.2);h=w*1024/1536
 # A single UV mesh cut directly to the approved carp outline (not a dense trace).
 outline=[(0,0),(78,0),(147,39),(182,101),(291,81),(254,30),(238,0),(287,0),(339,54),(397,78),(427,68),(414,38),(466,20),(524,25),(556,17),(621,24),(662,36),(738,35),(796,44),(844,63),(869,88),(870,131),(850,173),(817,210),(775,232),(722,249),(650,276),(588,291),(543,307),(510,348),(466,374),(405,386),(361,380),(421,355),(454,313),(479,287),(411,302),(345,307),(287,304),(229,283),(189,294),(140,332),(91,355),(48,359),(0,391),(0,318),(63,276),(112,262),(164,270),(199,267),(164,235),(132,192),(111,150),(74,145),(44,127),(0,128)]
 pts=[((a/1536-.29)*w,(.2-b/1024)*h) for a,b in outline];uv=[(a/1536,1-b/1024) for a,b in outline]
 poly(name+' approved paper carp',pts,0,carp_mat(),r,uv)
 return r
def computed_world(o):
 m=Matrix.LocRotScale(o.location,o.rotation_euler.to_quaternion(),o.scale)
 return computed_world(o.parent)@m if o.parent else m

def worldpoint(o,v=(0,0,0)):
 p=computed_world(o)@Vector(v);return(p.x,p.z)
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
boyA=person('BOY / cabin','boy',-2.45,-2.01,1.12);drawA=sprite('boy drawing','drawing',-1.58,.43,1.1,1.1,-1.15)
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
boyC=crowdC[0]
capC=caption(60,'There!')

# SET D: actual moving mooring line drops over shore-fixed bollard.
fogD=backdrop(90);sprite('mooring pier','pier',90,-2.5,17,4,-.15)
boll=sprite('fixed bollard / rope contact','bollard',90,-.95,3.8,3.8,-1)
ropeD=cord('mooring rope loop',[(90,1)]*65,'#e5bd79',.045,-1.3)
ropeLead=cord('mooring line lead to ferry',[(90,0),(97,1)],'#e5bd79',.045,-1.3)

# SET E: stationary moored ferry, gangplank firmly landing on the pier, run and hug.
fogE=backdrop(120);shipE,crowdE=ferry('FERRY / moored',124,-.38,.90)
sprite('reunion pier','pier',120,-3.02,18,3.1,-.25)
plank=poly('gangplank supported at both ends',[(121.35,-1.84),(123.5,-.48),(123.75,-.48),(121.55,-2.00)],-1.4,solidmat('#b4925d'))
thick=plank.modifiers.new('Gangplank timber thickness','SOLIDIFY');thick.thickness=.09
for dz in [0,.13]:cord('gangplank edge',[(121.4,-1.84+dz),(123.5,-.48+dz)],'#e1c18b',.022,-1.42)
for j in range(12):
 u=j/11;xx=121.4+2.1*u;zz=-1.84+1.36*u
 cord('gangplank tread board joint',[(xx,zz),(xx+.17,zz-.10)],'#614f3d',.009,-1.43)
for yy in [-1.28,-1.57]:
 far=yy==-1.28
 cord('gangplank supported handrail',[(121.4,-1.13),(123.185,.026)],'#d1b077',.027,yy)
 cord('gangplank intentional bent rail return',[(123.185,.026),(123.23,.005),(123.25,-.055)] if not far else [(123.185,.026),(123.25,.04),(123.30,.02),(123.31,-.07),(123.28,-.11)],'#d1b077',.027,yy)
 cord('gangplank load bearing stringer',[(121.4,-1.95),(123.5,-.59)] if not far else [(121.4,-1.95),(123.47,-.61)],'#4d5448',.042,yy)
 if far:
  seat=poly('gangplank far broad seated bearing tongue',[(123.40,-.65),(123.72,-.52),(123.76,-.48),(123.50,-.48),(123.39,-.57)],yy,solidmat('#b4925d'))
  thick=seat.modifiers.new('Bearing tongue shallow stock','SOLIDIFY');thick.thickness=.035
  rect('gangplank far rail return seated shoe',123.28,-.11,.12,.055,'#4d5448',yy-.008)
 for u in [0,.25,.5,.75,.85]:
  xx=121.4+2.1*u;zz=-1.84+1.36*u
  cord('gangplank post attached to stringer',[(xx,zz-.10),(xx,zz+.71)],'#b9935e',.023,yy)
  rect('gangplank post bolt',xx,zz+.03,.06,.065,'#294a50',yy-.028)
dadE=person('DAD / reunion','dad',117.98,-1.84,.91,embrace_hand=True);boyE=person('BOY / reunion','boy',123.4,-.52,.59)
boyE['root'].location.y=-1.10 # Hood in front of Dad's embracing sleeve; sleeve remains ahead of red coat.
sprite('reunion bollard','bollard',116.45,-2.0,1.4,1.4,-1.35)
cord('taut mooring line to ship',[(116.45,-1.80),(118,-1.35),(122,-.41)],'#d6b273',.022,.2)
fishE=fish('CARP / finale',119,3.0,6.2);cordE=cord('kite line / finale',[(118,-.3),(119,2.2)],radius=.010)
drawingE=sprite('drawing held in hug','drawing',119.0,-.35,.67,.67,-1.245)
capDad=caption(120,'You saw my fish?');capBoy=caption(120,'EVERYBODY saw it!')
capDad.location.z=-2.95;capBoy.location.z=-2.95

camdata=bpy.data.cameras.new('Cinema Camera');cam=bpy.data.objects.new('Cinema Camera',camdata);S.collection.objects.link(cam);S.camera=cam;cam.location=(0,-40,0);cam.rotation_euler=(math.pi/2,0,0);camdata.type='ORTHO';camdata.ortho_scale=16
def ease(a):return max(0,min(1,a))**2*(3-2*max(0,min(1,a)))
samples=[]
for f in range(1,385):
 if f%96==1:print('R4_KEY_PHASE',f,flush=True)
 t=(f-1)/24
 # Camera cuts; a slight move accompanies each dramatic beat.
 off=0 if t<3 else 30 if t<6 else 60 if t<10.5 else 90 if t<11.75 else 120
 cam.location.x=off;cam.location.z=0;camdata.ortho_scale=16
 if t>=11.75:
  reunion_focus=ease((t-12.0)/1.35)
  cam.location.x=120.5-1.3*reunion_focus
  cam.location.z=-.1-.45*reunion_focus
  camdata.ortho_scale=12.2-3.4*reunion_focus
 key(cam,f);camdata.keyframe_insert('ortho_scale',frame=f)
 for c,visible in [(capA,t<1.52),(capA2,1.62<t<2.78),(capC,6.02<t<6.85),(capDad,13.05<t<14.22),(capBoy,14.23<t<15.98)]:
  factor=camdata.ortho_scale/16 if c in [capDad,capBoy] else 1
  c.scale=(factor,)*3 if visible else (0,0,0)
  if c in [capDad,capBoy]:
   c.location.x=cam.location.x
   c.location.z=cam.location.z-camdata.ortho_scale*9/32+.70*factor
  key(c,f)
 # Cabin pointing, tilt toward the danger; drawing remains held at raised hand.
 setpose(boyA,arms=(-114,25),legs=(0,0),head=-8 if t<1.5 else 9);pkey(boyA,f)
 cabin_grip=worldpoint(boyA['hands'][0]);drawA.location.x=cabin_grip[0]+.38;drawA.location.z=cabin_grip[1]-.43;key(drawA,f)
 setpose(skipper,arms=(-54,64),head=8*math.sin(t*3));pkey(skipper,f)
 rockA.location.x=max(-.7,8-3.0*t);key(rockA,f)
 # Lamp starts in Dad's hand, reaches the kite mouth and ascends together.
 q=ease((t-3.0)/1.1);rise=ease((t-4.12)/1.5)
 setpose(dadB,arms=(-100+39*rise,-75+15*rise),legs=(-7,6),head=-7);pkey(dadB,f)
 anchor=worldpoint(dadB['hands'][1])
 fishB.location.z=anchor[1]-.55+3.5*rise;fishB.location.x=anchor[0]-3.55+.8*rise+.10*math.sin(t*2)*rise;fishB.rotation_euler.y=.025*math.sin(t*3)*rise;key(fishB,f)
 mouth=worldpoint(fishB,(3.55,0,.55));knot=worldpoint(fishB,(1.6,0,-.7))
 lampB.location.x=anchor[0]+(mouth[0]-anchor[0])*q;lampB.location.z=anchor[1]+(mouth[1]-anchor[1])*q;key(lampB,f)
 move_cord(cordB,[anchor,knot]);move_cord(clip,[worldpoint(fishB,(1.7,0,.70)),knot,mouth])
 for ob in [cordB,clip]:
  for p in ob.data.splines[0].points:p.keyframe_insert('co',frame=f)
 # Vessel steers above the fixed rock. Wake records the curved trajectory.
 u=max(0,min(1,(t-6)/4.5));shipC.location.x=66.3-3.5*u;shipC.location.z=-.45+1.05*math.sin(u*math.pi*.62)+.075*math.sin(shipC.location.x*1.15-t*1.65);shipC.rotation_euler.y=.026*math.cos(shipC.location.x*1.15-t*1.65);key(shipC,f)
 fishC.location.z=2.25+.08*math.sin(t*3);fishC.rotation_euler.y=.015*math.sin(t*3+.4);key(fishC,f)
 setpose(dadC,arms=(-95,-67),legs=(-8,9),head=-9);pkey(dadC,f)
 anchorC=worldpoint(dadC['hands'][1]);knotC=worldpoint(fishC,(2.0,0,-1.03));mouthC=worldpoint(fishC,(4.34,0,.70))
 move_cord(cordC,[anchorC,knotC]);move_cord(bridleC,[worldpoint(fishC,(2.13,0,.59)),knotC,mouthC]);lampC.location.x=mouthC[0];lampC.location.z=mouthC[1];key(lampC,f)
 for ob in [cordC,bridleC]:
  for p in ob.data.splines[0].points:p.keyframe_insert('co',frame=f)
 trail=[]
 for j in range(50):
  v=u-(j/49)*.70;trail.append((66.3-3.5*v+2.25,-.45+1.05*math.sin(v*math.pi*.62)-.64+.035*math.sin(j*.9+t*5)))
 move_cord(wake,trail)
 for p in wake.data.splines[0].points:p.keyframe_insert('co',frame=f)
 setpose(boyC,arms=(120,-145),head=-16);plant_passenger(boyC);pkey(boyC,f)
 for p in crowdC[1:]:setpose(p,arms=(0,0),head=-5);plant_passenger(p);pkey(p,f)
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
 setpose(boyE,arms=(swing*(1-hug)+70*hug,-swing*(1-hug)-10*hug),legs=(swing,-swing),head=-11*hug)
 dadE['root'].rotation_euler.y=math.radians(5*hug)
 setpose(dadE,arms=(-68-12*hug,-95+70*hug),legs=(0,0),head=13*hug)
 if hug>.001:
  # Target the child's upper coat and Dad's waist, rather than detached hand cards.
  target=worldpoint(boyE['root'],(-.25,0,1.55))
  old=dadE['arms'][1].rotation_euler.y;olde=dadE['elbows'][1].rotation_euler.y
  embrace_arm(dadE,1,target,1)
  dadE['arms'][1].rotation_euler.y=old*(1-hug)+dadE['arms'][1].rotation_euler.y*hug
  dadE['elbows'][1].rotation_euler.y=olde*(1-hug)+dadE['elbows'][1].rotation_euler.y*hug
  embrace_arm(boyE,0,(118.15,-1.12),1)
  boyE['elbows'][1].rotation_euler.y=math.radians(-8*hug)
 pkey(boyE,f);pkey(dadE,f)
 grip=worldpoint(boyE['hands'][1]);drawingE.location.x=grip[0]+.20;drawingE.location.z=grip[1]-.24;drawingE.rotation_euler.y=.12*hug;key(drawingE,f)
 fishE.location.z=3+.065*math.sin(t*3);key(fishE,f)
 move_cord(cordE,[worldpoint(dadE['hands'][0]),worldpoint(fishE,(.9,0,-.32))])
 for p in cordE.data.splines[0].points:p.keyframe_insert('co',frame=f)
 for j,p in enumerate(crowdE):
  # Crowd stands on the open upper deck to make the last-line wave readable.
  p['root'].scale=(.27,.27,.27)
  a=128+24*math.sin(t*7+j*.6) if t>13.6 else 10
  setpose(p,arms=(-a,a),head=5*math.sin(t*3+j));plant_passenger(p);pkey(p,f)
 if 6<=t<=10.5:
  # Axis-aligned hull/rock envelope is deliberately conservative.
  hull_bottom=shipC.location.z-.80*.91;rock_top=-2.43+(.5-85/400)*2.3
  samples.append(dict(frame=f,hull_bottom=round(hull_bottom,4),rock_top=round(rock_top,4),vertical_clearance=round(hull_bottom-rock_top,4),ship_x=round(shipC.location.x,4)))
for action in bpy.data.actions:
 try:
  for fc in action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 except:pass
# All objects are genuine editable meshes/curves, materials and baked transform rigs.
S['film']='Lantern Shoal';S['design']='Approved lantern-shoal.png, watercolor cut-paper staging';S['physical_units']='Illustrative world units; not a fluid or cloth simulation';S['SVG_edit']='Use rebuild_r6.py to consume exact saved SVG edits; make_assets.py regenerates authored masters.'
import hashlib
S['r6_final_policy']='One final creative candidate; no post-assessment art revisions.'
S['r6_build_source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
S['r6_embrace_svg_sha256']=hashlib.sha256((R/'svg/dad-embrace-hand.svg').read_bytes()).hexdigest()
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

