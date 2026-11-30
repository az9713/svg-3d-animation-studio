"""Isolated physical staging: continuous porch, mitered chair, authored hem fold.
No obstacle boolean or live carving; no skeletal segment scaling.
"""
import bpy,math,bmesh
from mathutils import Vector

def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)

def plank(name,poly,material,parent):
 n=len(poly);vs=[(x,y,z) for z in [1.105,1.16] for x,y in poly];faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob.parent=parent;ob.data.materials.append(material);mod=ob.modifiers.new('Crafted wood edge','BEVEL');mod.width=.004;mod.segments=2;return ob

def clip(poly):
 # Static porch outline, cut to the glass-clear inside corner at construction.
 for k in range(64):
  a=(k+.5)*2*math.pi/64;n=Vector((math.cos(a),math.sin(a)));r=1.74*math.cos(math.pi/64);out=[]
  for i,P in enumerate(poly):
   A=Vector(P);B=Vector(poly[(i+1)%len(poly)]);da=A.dot(n)-r;db=B.dot(n)-r
   if da<=0:out.append(tuple(A))
   if (da<0)!=(db<0):out.append(tuple(A+(B-A)*(da/(da-db))))
  poly=out
 return poly

def fold(p,k):
 p=p.copy();u=smooth((.65-p.z)/.27);p.y-=.17*u*k;p.z+=.18*u*k;return p

def canvas_footprint(poly):
 # Numerical intersection of a body facet with seat support footprint. This
 # clips diagnostic polygons only; no rendered chair/body mesh is carved.
 for axis,bound,sign in [(0,.295,-1),(0,.945,1),(1,-.84,-1),(1,-.58,1)]:
  out=[]
  for i,A in enumerate(poly):
   B=poly[(i+1)%len(poly)];da=sign*(A[axis]-bound);db=sign*(B[axis]-bound)
   if da<=0:out.append(A)
   if (da<0)!=(db<0):out.append(A+(B-A)*(da/(da-db)))
  poly=out
  if not poly:break
 return poly

def ensure():
 O=bpy.data.objects;S=bpy.context.scene;S.frame_set(1);bpy.context.view_layer.update();hips=O['Pelvis pivot'];stage=O['WEATHERMAN master root'].parent
 if O.get('BODY porch extension 00'):return
 timber=O['Deck slat'].data.materials[0]
 for ob in [o for o in O if o.name.startswith('Deck slat')]:
  # Preserve source material/identity while replace rest plank with same continuous floor height.
  ob.hide_render=True;ob.hide_viewport=True;ob['_body_replaced_deck']=True
 for i in range(19):
  y=-1.25+i*.10;poly=clip([(-.295,y-.0465),(1.255,y-.0465),(1.255,y+.0465),(-.295,y+.0465)]);plank('BODY porch extension %02d'%i,poly,timber,stage)
 # Continuous side stringers connect the extension to the established station deck.
 for x in [-.295,1.235]:plank('BODY porch edge rail',clip([(x-.013,-1.295),(x+.013,-1.295),(x+.013,.5965),(x-.013,.5965)]),timber,stage)
 for ob in [o for o in O if o.parent==stage and o.type=='MESH' and o.name.startswith(('Chair','Striped chair sling'))]:
  M=stage.matrix_world.inverted()@ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co;p.x=.62+(p.x-.725)*( .70/.55);p.y+=.14;v.co=inv@p
  ob['rest_staging']='Chair recentered and widened around human hips, translated backward .16; fixed throughout film.'
 for ob in [o for o in O if o.name.startswith(('Chair front leg','Chair back leg'))]:
  bm=bmesh.new();bm.from_mesh(ob.data);M=stage.matrix_world.inverted()@ob.matrix_world
  for v in bm.verts:v.co=M@v.co
  cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,1.16),plane_no=(0,0,1),clear_inner=True)
  boundary=[e for e in bm.edges if e.is_boundary];bmesh.ops.holes_fill(bm,edges=boundary,sides=0);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));inv=M.inverted()
  for v in bm.verts:v.co=inv@v.co
  bm.to_mesh(ob.data);bm.free();ob['construction']='Static horizontal miter at actual continuous deck top, no pose-dependent terrain cut.'
 for ob in [o for o in O if o.name.startswith('Striped chair sling')]:
  mod=ob.modifiers.new('Real canvas thickness below authored top','SOLIDIFY');mod.thickness=.003;mod.offset=-1;mod.use_even_offset=True
 # Authored cloth rest-shape deformation, driven only by the seated pose.
 targets=[o for o in O if o.parent==hips and (o.name.startswith(('Ochre parka body','Coat zip','Parka patch pocket','Brass coat fastening')))]
 for ob in targets:
  if ob.type!='MESH':continue
  ob.shape_key_add(name='Basis');key=ob.shape_key_add(name='Authored seated hem fold');M=hips.matrix_world.inverted()@ob.matrix_world;inv=M.inverted()
  for i,v in enumerate(ob.data.vertices):key.data[i].co=inv@fold(M@v.co,1)
  ob['_body_hem_key']=True
 # Lower seam curve follows the same cloth field; retain editable spline.
 seam=O.get('Parka stitched lower hem')
 if seam:
  seam['_body_seam_rest']=[list(p.co) for sp in seam.data.splines for p in sp.bezier_points]
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20);seat=bpy.context.object;seat.name='BODY trouser pelvis seat';seat.parent=hips;seat.location=(0,.02,.57);seat.scale=(.21,.15,.1125);seat.data.materials.append(O['Trouser thigh'].data.materials[0]);seat['construction']='Fixed trouser pelvis volume joins both fixed-length thighs; supported by actual chair canvas in seated pose.'
 for p in seat.data.polygons:p.use_smooth=True

def pose(f):
 O=bpy.data.objects;hips=O['Pelvis pivot'];man=O['WEATHERMAN master root'];stage=man.parent;k=hips.location.y/.20;hips.location.y=.24*k;hips.location.z=-.13*k
 for ob in O:
  if ob.get('_body_hem_key'):
   key=ob.data.shape_keys.key_blocks['Authored seated hem fold'];key.value=k;key.keyframe_insert(data_path='value',frame=f)
 seam=O.get('Parka stitched lower hem')
 if seam and seam.get('_body_seam_rest'):
  M=hips.matrix_world.inverted()@seam.matrix_world;inv=M.inverted();i=0
  for sp in seam.data.splines:
   for p in sp.bezier_points:
    old=p.co.copy();p.co=inv@fold(M@Vector(seam['_body_seam_rest'][i]),k);delta=p.co-old;p.handle_left+=delta;p.handle_right+=delta;p.keyframe_insert(data_path='co',frame=f);p.keyframe_insert(data_path='handle_left',frame=f);p.keyframe_insert(data_path='handle_right',frame=f);i+=1
 bpy.context.view_layer.update()
 # At full sitting, actual fixed trouser surface rests on the original canvas plane.
 seat=O['BODY trouser pelvis seat'];inv=stage.matrix_world.inverted();P=Vector((.295,-.84,1.49));n=Vector((0,.01,.26)).normalized();distance=min(n.dot(inv@(seat.matrix_world@v.co)-P) for v in seat.data.vertices);delta=-distance/n.z
 hips.location.z+=max(0,delta)*k;hips.keyframe_insert(data_path='location',frame=f);bpy.context.view_layer.update()
 upper=Vector((0,-.03,-.18));lower=Vector((0,-.015,-.25));L1=upper.length;L2=lower.length
 for iteration in range(40):
  for side in [-1,1]:
   hip=O['Anatomical hip '+str(side)];knee=O['Knee '+str(side)];target=hips.matrix_world.inverted()@O['Planted ankle '+str(side)].matrix_world.translation;A=hip.location;D=target-A;d=D.length;assert abs(L1-L2)<d<L1+L2,('unreachable fixed ankle',f,side,d);direction=D.normalized();pole=hips.matrix_world.inverted().to_3x3()@man.matrix_world.to_3x3()@Vector((0,-1,0));bend=(pole-direction*pole.dot(direction)).normalized();x=(L1*L1-L2*L2+d*d)/(2*d);E=A+direction*x+bend*math.sqrt(max(0,L1*L1-x*x));hip.rotation_quaternion=upper.rotation_difference(E-A);knee.rotation_quaternion=lower.rotation_difference(hip.rotation_quaternion.inverted()@(target-E));hip.keyframe_insert(data_path='rotation_quaternion',frame=f);knee.keyframe_insert(data_path='rotation_quaternion',frame=f)
  bpy.context.view_layer.update()
  samples=[]
  for name in ['BODY trouser pelvis seat','Trouser thigh','Trouser thigh.001','Trouser thigh joint A','Trouser thigh joint A.001','Trouser thigh joint B','Trouser thigh joint B.001']:
   ob=O[name];M=inv@ob.matrix_world
   ob.data.calc_loop_triangles();vs=[M@v.co for v in ob.data.vertices]
   for t in ob.data.loop_triangles:
    poly=canvas_footprint([vs[i] for i in t.vertices]);samples.extend(n.dot(p-P) for p in poly)
  correction=max(0,-min(samples,default=0)/n.z)
  if correction<1e-7:break
  hips.location.z+=correction;hips.keyframe_insert(data_path='location',frame=f);bpy.context.view_layer.update()
 return {'frame':f,'sit':k,'seat_rest_offset':delta,'hips_z':hips.location.z}
