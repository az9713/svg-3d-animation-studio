"""Reference-guided broad hand; four supporting finger chains and opposed thumb.

Palm is a tapered superellipse loft with a transverse knuckle fan, rather than
a sphere hub. Four fingers curl around the right/lower globe; thumb braces the
upper right quadrant. Skin, pads, web and wrist become one closed sculpt.
"""
import bpy, math, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
C=Vector((0,0,2.95)); R=2.64
SKIN_NAME='CHILD continuous palm index and fingers'
FINGERS={
 'Index': {'points':[(3.76,.60,4.26),(2.80,1.60,4.50),(1.95,2.25,4.05),(2.20,1.78,3.73)],'r':[.37,.32,.265,.285]},
 'Middle':{'points':[(3.51,.80,3.52),(3.00,1.80,3.30),(2.05,2.30,2.70),(1.55,2.30,2.00)],'r':[.385,.335,.275,.29]},
 'Ring': {'points':[(3.62,.90,2.78),(3.00,1.70,2.40),(2.10,2.10,1.65),(1.45,1.80,1.25)],'r':[.36,.315,.26,.275]},
 'Little':{'points':[(3.88,1.00,2.15),(3.25,1.45,1.80),(2.98,1.80,1.85),(3.15,1.85,2.15)],'r':[.315,.275,.225,.24]},
 'Thumb':{'points':[(4.79,.10,4.22),(3.80,-.40,4.75),(2.90,-1.00,4.60),(2.25,-1.42,4.25)],'r':[.43,.375,.325,.34]}}

def smoothstep(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def pose_value(f):return 1-smoothstep((f-130)/11)*(1-smoothstep((f-234)/14))

def build_hand(hand,skin,nailmat):
 parts=[]
 def mesh(name,vs,fs):
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob.parent=hand;me.materials.append(skin);parts.append(ob);return ob
 def ell(name,p,scale,rot=0):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20);ob=bpy.context.object;ob.name=name;ob.parent=hand;ob.location=p;ob.scale=scale;ob.rotation_euler.y=rot;ob.data.materials.append(skin);parts.append(ob)
 def loft(name,points,radii,depth=.86):
  pts=[Vector(p) for p in points];vs=[];fs=[];sides=32;steps=12
  for k in range((len(pts)-1)*steps+1):
   t=k/steps;i=min(int(t),len(pts)-2);u=t-i;a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
   def sp(v):return .5*((2*b)+(-a+c)*v+(2*a-5*b+4*c-d)*v*v+(-a+3*b-3*c+d)*v*v*v)
   p=sp(u);tangent=(sp(min(1,u+.001))-sp(max(0,u-.001))).normalized();side=tangent.cross(Vector((0,1,0))).normalized();up=side.cross(tangent).normalized()
   # Soft phalanx profile: restrained joint narrowing between broad pads.
   r=(radii[i]*(1-u)+radii[i+1]*u)*(1-.085*math.sin(math.pi*u)**2)
   for j in range(sides):
    ang=math.tau*j/sides;vs.append(p+r*(math.cos(ang)*side+depth*math.sin(ang)*up))
   if k:
    for j in range(sides):fs.append(((k-1)*sides+j,(k-1)*sides+(j+1)%sides,k*sides+(j+1)%sides,k*sides+j))
  fs.extend([tuple(range(sides-1,-1,-1)),tuple(range(len(vs)-sides,len(vs)))])
  ob=mesh(name,vs,fs)
  for p,r in [(pts[0],radii[0]),(pts[-1],radii[-1])]:ell(name+' integrated pad',p,(r,r*depth,r))
  return ob
 # Flattened planar palm: x axis from knuckles to cuff, y depth, z hand width.
 sections=[(3.15,.42,3.30,.34,1.35),(3.85,.43,3.34,.46,1.48),(4.45,.44,3.40,.52,1.45),(5.12,.46,3.47,.46,1.17),(5.72,.48,3.56,.40,.83),(6.28,.50,3.60,.35,.57),(6.95,.50,3.60,.38,.56)]
 vs=[];fs=[];sides=48
 for k,(x,y,z,dy,dz) in enumerate(sections):
  for j in range(sides):
   a=math.tau*j/sides
   # exponent .82 retains softened planes without square corners.
   co=lambda q:math.copysign(abs(q)**.82,q)
   vs.append((x,y+dy*co(math.cos(a)),z+dz*co(math.sin(a))))
  if k:
   for j in range(sides):fs.append(((k-1)*sides+j,(k-1)*sides+(j+1)%sides,k*sides+(j+1)%sides,k*sides+j))
 fs.extend([tuple(range(sides-1,-1,-1)),tuple(range(len(vs)-sides,len(vs)))])
 palm=mesh('R4 broad planar palm heel and tapered wrist',vs,fs)
 sub=palm.modifiers.new('Soft planar palm transitions','SUBSURF');sub.levels=3;bpy.context.view_layer.objects.active=palm;bpy.ops.object.modifier_apply(modifier=sub.name)
 # Thenar sweep originates laterally, distinct from the four-knuckle edge.
 ell('R4 diagonal thenar saddle',(4.64,.18,4.02),(.87,.38,.62),-.40)
 loft('R4 tapered first web',[(4.45,.23,4.30),(4.02,.25,4.46),(3.76,.25,4.30)],[.35,.24,.18],.83)
 for name,spec in FINGERS.items():loft('R4 '+name+' differentiated phalanges',spec['points'],spec['r'],.86)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in parts:ob.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=SKIN_NAME
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 rem=ob.modifiers.new('Joined anatomical clay sculpt','REMESH');rem.mode='VOXEL';rem.voxel_size=.028;rem.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=rem.name)
 sm=ob.modifiers.new('Soften anatomical joins','SMOOTH');sm.factor=.50;sm.iterations=14;bpy.ops.object.modifier_apply(modifier=sm.name)
 for p in ob.data.polygons:p.use_smooth=True
 seat_loaded_pads(ob)
 ob['functional_parts']='planar palm; four knuckle roots; thenar saddle and tapered web; index/middle/ring/little three-phalanx chains; thumb two phalanges; pads; dorsal inset nails; tapered wrist'
 ob['construction']='R4 native sculpt from broad loft and differentiated articulated digit chains; no sphere projection'
 ob.shape_key_add(name='Contact');op=ob.shape_key_add(name='Relaxed open grasp')
 # Membership is closest digit centreline; shape deformation tapers to zero at roots.
 for v in op.data:v.co+=open_delta(v.co)
 nails=[]
 for name,spec in FINGERS.items():
  tip=Vector(spec['points'][-1]);prev=Vector(spec['points'][-2]);t=(tip-prev).normalized()
  dorsal=Vector((0,-1 if name=='Thumb' else 1,.12));dorsal=(dorsal-t*dorsal.dot(t)).normalized()
  side=t.cross(dorsal).normalized();dorsal=side.cross(t).normalized();rad=spec['r'][-1]
  # Every nail vertex is seated on the actual sculpted dorsal skin, so the
  # thin plate curves with its finger rather than appearing as an end cap.
  center=tip-t*.19;vs=[];fs=[];rings=8;sides=40
  ob.data.calc_loop_triangles()
  others=[Vector(s['points'][-1]) for nm,s in FINGERS.items() if nm!=name]
  eligible={v.index for v in ob.data.vertices if (v.co-tip).length<.57 and all((v.co-tip).length<(v.co-q).length for q in others)}
  tris=[tuple(tr.vertices) for tr in ob.data.loop_triangles if all(i in eligible for i in tr.vertices)]
  bvh=BVHTree.FromPolygons([v.co for v in ob.data.vertices],tris,all_triangles=True)
  for k in range(rings+1):
   q=.001 if k==0 else k/rings
   for j in range(sides):
    a=math.tau*j/sides;rounded=lambda v:math.copysign(abs(v)**.68,v)
    p=center+side*(rounded(math.cos(a))*rad*.50*q)+t*(rounded(math.sin(a))*rad*.78*q)
    pos,normal,idx,dist=bvh.ray_cast(p+dorsal*1.2,-dorsal)
    if pos is None:raise RuntimeError('Nail seating ray missed distal '+name)
    vs.append(pos+normal*.004)
   if k:
    for j in range(sides):fs.append(((k-1)*sides+j,(k-1)*sides+(j+1)%sides,k*sides+(j+1)%sides,k*sides+j))
  fs.append(tuple(range(sides-1,-1,-1)))
  fs=[tuple(reversed(face)) for face in fs] # dorsal-facing top, thickness embeds into skin
  me=bpy.data.meshes.new(name+' curved inset nail');me.from_pydata(vs,[],fs);me.update();n=bpy.data.objects.new('CHILD '+name+' thin seated nail',me);bpy.context.scene.collection.objects.link(n);n.parent=hand;me.materials.append(nailmat)
  sol=n.modifiers.new('Real curved nail thickness','SOLIDIFY');sol.thickness=.012;sol.offset=-1
  bev=n.modifiers.new('Soft nail perimeter','BEVEL');bev.width=.003;bev.segments=2
  for p in me.polygons:p.use_smooth=True
  n.shape_key_add(name='Contact');opened_nail=n.shape_key_add(name='Relaxed open grasp')
  for v in opened_nail.data:v.co+=open_delta(v.co)
  n['rest_center']=[0,0,0];n['digit']=name;n['dorsal_direction']=list(dorsal);n['r4_nail_outward_winding']=True;nails.append(n)
 pivot=bpy.data.objects.new('Thumb gripping hinge',None);bpy.context.scene.collection.objects.link(pivot);pivot.parent=hand;pivot['role']='compatibility marker; actual thumb and web are continuous native skin'
 for f in range(1,385):key_pose(f,ob,nails)
 return ob

def chain_membership(p):
 best=None
 for name,spec in FINGERS.items():
  pts=[Vector(v) for v in spec['points']]
  for i,(a,b) in enumerate(zip(pts,pts[1:])):
   t=max(0,min(1,(p-a).dot(b-a)/(b-a).length_squared));dist=(p-a.lerp(b,t)).length
   if best is None or dist<best[0]:best=(dist,name,(i+t)/3)
 return best

def seat_loaded_pads(ob):
 # This is a bounded grasp-pose translation of distal tissue along a digit's
 # contact normal, not radial projection of vertices onto the sphere. It
 # retains the sculpt's rounded pads and articulated chains. Exact triangles
 # choose the sub-millimetre pose offset after the silhouette was built.
 import numpy as np
 from hand_r3_audit import nearest_triangle_radius
 ob.data.calc_loop_triangles();tri=np.array([tuple(t.vertices) for t in ob.data.loop_triangles],dtype=np.int32)
 points=np.array([tuple(v.co) for v in ob.data.vertices]);receipts={}
 membership=[chain_membership(v.co) for v in ob.data.vertices]
 for name,spec in FINGERS.items():
  if name=='Little':continue
  tip=np.array(spec['points'][-1]);normal=(tip-np.array(C));normal/=np.linalg.norm(normal)
  weight=np.array([smoothstep((u-.35)/.40) if nm==name else 0 for d,nm,u in membership])
  region=np.linalg.norm(points-tip,axis=1)<.64
  region &= weight>.6
  padtri=tri[np.all(region[tri],axis=1)]
  def gap(s):return nearest_triangle_radius(points+weight[:,None]*normal*s-np.array(C),padtri)-R
  low,high=-.16,.16
  if not gap(low)<.0004<gap(high):raise RuntimeError('Loaded pad pose exceeds 0.16-unit bound: '+name)
  for _ in range(26):
   mid=(low+high)/2
   if gap(mid)<.0004:low=mid
   else:high=mid
  s=(low+high)/2;points+=weight[:,None]*normal*s;receipts[name]={'distal_pose_translation':s,'target_gap':.0004,'actual_gap':gap(0)}
 for v,p in zip(ob.data.vertices,points):v.co=p
 ob.data.update();ob['loaded_pad_pose_receipt']=str(receipts)

def open_delta(p):
 dist,name,u=chain_membership(p)
 w=smoothstep((u-.10)/.70)*smoothstep((.9-dist)/.4)
 return Vector((.45,-.20 if name=='Thumb' else .25,.35 if name=='Thumb' else -.12))*w

def key_pose(f,skinobj=None,nails=None):
 skinobj=skinobj or bpy.data.objects[SKIN_NAME];value=pose_value(f)
 block=skinobj.data.shape_keys.key_blocks['Relaxed open grasp'];block.value=value;block.keyframe_insert(data_path='value',frame=f)
 nails=nails or [o for o in bpy.data.objects if o.name.startswith('CHILD ') and 'thin seated nail' in o.name]
 for n in nails:
  n.location=(0,0,0);block=n.data.shape_keys.key_blocks['Relaxed open grasp'];block.value=value;block.keyframe_insert(data_path='value',frame=f)



