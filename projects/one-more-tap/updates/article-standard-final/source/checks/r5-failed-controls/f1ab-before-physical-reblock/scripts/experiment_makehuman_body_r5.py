"""Experimental MakeHuman CC0 below-neck topology input; original head/garments/rig stay native.
No addon code or service. Joint centers are measured from OBJ helper groups, not rig defaults.
"""
import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parents[1];A=D/'asset-sources/makehuman-core';Q=D/'checks/r5-experiments';Q.mkdir(exist_ok=True)
V=[];groups={};name=''
for line in (A/'base.obj').read_text().splitlines():
 if line.startswith('v '):
  x,y,z=map(float,line.split()[1:4]);V.append(Vector((x/10,-z/10,y/10)))
 elif line.startswith('g '):name=line[2:];groups.setdefault(name,[])
 elif line.startswith('f '):groups[name].append(tuple(int(x.split('/')[0])-1 for x in line.split()[1:]))
def joint(name):
 ids={i for face in groups[name] for i in face};return sum((V[i] for i in ids),Vector())/len(ids)
def frame(a,b,normal):
 y=(b-a).normalized();x=normal-y*normal.dot(y)
 if x.length<.0001:x=Vector((1,0,0))-y*y.x
 x.normalize();z=x.cross(y).normalized();return Matrix((x,y,z)).transposed()
bodyweights=json.loads((A/'weights.default.json').read_text())['weights'];source_groups={i:{} for i in range(len(V))}

def target_name(name):
 side='1' if name.endswith('.L') else '-1' if name.endswith('.R') else None
 for prefix,target in [('upperleg','thigh'),('lowerleg','shin'),('upperarm','upperarm'),('lowerarm','forearm'),('wrist','forearm'),('metacarpal','forearm'),('finger','forearm'),('foot','shin'),('toe','shin')]:
  if side and name.startswith(prefix):return target+side
 if name.startswith(('pelvis','root','spine04','spine05')):return 'pelvis'
 return 'body'
for name,weights in bodyweights.items():
 target=target_name(name)
 for i,w in weights:source_groups[i][target]=source_groups[i].get(target,0)+w
P=joint('joint-pelvis');N=joint('joint-neck');transforms={}
for side,label in [(-1,'r'),(1,'l')]:
 sh=joint('joint-'+label+'-shoulder');el=joint('joint-'+label+'-elbow');wr=joint('joint-'+label+'-hand');hi=joint('joint-'+label+'-upper-leg');kn=joint('joint-'+label+'-knee');an=joint('joint-'+label+'-ankle')
 armnormal=(el-sh).cross(wr-el).normalized();legnormal=(kn-hi).cross(an-kn).normalized()
 for name,a,b,normal in [('upperarm',sh,el,armnormal),('forearm',el,wr,armnormal),('thigh',hi,kn,legnormal),('shin',kn,an,legnormal)]:transforms[name+str(side)]=(a,b,frame(a,b,normal))

# Only actual body faces are retained. Head identity, gloved hands and shoes are the existing film assets.
neck=N.z+.004;ankles=[joint('joint-'+s+'-ankle') for s in ['l','r']];wrist_planes=[]
for label in ['l','r']:
 wr=joint('joint-'+label+'-hand');el=joint('joint-'+label+'-elbow');wrist_planes.append((wr,(wr-el).normalized()))
valid=set()
for i,p in enumerate(V):
 if p.z>neck or p.z<min(a.z for a in ankles)-.015:continue
 if any((p-wr).length<.25 and (p-wr).dot(axis)>.003 for wr,axis in wrist_planes):continue
 valid.add(i)
faces=[face for face in groups['body'] if all(i in valid for i in face)];used=sorted({i for face in faces for i in face});index={old:new for new,old in enumerate(used)};remapped=[tuple(index[i] for i in face) for face in faces]
records=[]
for actor in ['ADA','JO']:
 rig=bpy.data.objects[actor+' anatomical deformation'];root=bpy.data.objects[actor+' MASTER'];worker=actor=='JO'
 if 'pelvis' not in rig.data.bones:
  bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bone=rig.data.edit_bones.new('pelvis');bone.head=(0,0,.91);bone.tail=(0,0,1.17);bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
 def mapped(p,target):
  if target in ['body','pelvis']:
   q=p-P;return Vector((q.x*(1.35 if worker else 1.22),q.y*(1.18 if worker else 1.04),1.13+q.z*(.59/(N.z-P.z))))
  a,b,F=transforms[target];bone=rig.data.bones[target];q=F.transposed()@(p-a);scale=bone.length/(b-a).length;radial={'upperarm':1.35 if worker else 1.12,'forearm':1.18 if worker else 1.0,'thigh':1.10 if worker else .96,'shin':1.24 if worker else 1.0}[target.rstrip('-1')];return bone.head_local+bone.matrix_local.to_3x3()@Vector((q.x*radial,q.y*scale,q.z*radial))
 verts=[];normalized=[]
 for i in used:
  weights=source_groups[i];total=sum(weights.values());weights={n:w/total for n,w in weights.items()};point=sum((mapped(V[i],n)*w for n,w in weights.items()),Vector());verts.append(point);normalized.append(weights)
 old=[o for o in bpy.data.objects if o.name.startswith(actor+' continuous ') and o.name.endswith(('shoulder elbow anatomy','pelvis articulated legs'))];material=old[0].data.materials[0]
 for ob in old:bpy.data.objects.remove(ob,do_unlink=True)
 me=bpy.data.meshes.new(actor+' adapted hm08 continuous body topology');me.from_pydata(verts,[],remapped);me.update();ob=bpy.data.objects.new(actor+' continuous anatomical body',me);bpy.context.collection.objects.link(ob);ob.parent=root;me.materials.append(material)
 bm=bmesh.new();bm.from_mesh(me);boundary=[e for e in bm.edges if e.is_boundary];bmesh.ops.holes_fill(bm,edges=boundary,sides=0);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 for polygon in me.polygons:polygon.use_smooth=True
 for name in ['body','pelvis']+[p+str(s) for s in [-1,1] for p in ['upperarm','forearm','thigh','shin']]:ob.vertex_groups.new(name=name)
 for i,weights in enumerate(normalized):
  for name,w in weights.items():ob.vertex_groups[name].add([i],w,'REPLACE')
 arm=ob.modifiers.new('Native official anatomical weight field','ARMATURE');arm.object=rig;arm.use_deform_preserve_volume=True
 sub=ob.modifiers.new('Anatomical joint loops','SUBSURF');sub.levels=1;sub.render_levels=1
 ob['provenance']='CC0 MakeHuman hm08 body faces below measured neck; original head/hair/wardrobe and controls retained; measured helper-joint retarget; official broad-group weights';records.append({'actor':actor,'vertices':len(me.vertices),'source_vertices':used,'source_obj_sha256':hashlib.sha256((A/'base.obj').read_bytes()).hexdigest(),'note':'EXPERIMENT ONLY; no anatomy or Form acceptance'})
path=Q/'makehuman-body-scaffold.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path));(Q/'makehuman-body-scaffold-map.json').write_text(json.dumps({'native_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'source_native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'records':records,'license':'CC0 core graphical asset data, no addon runtime'},indent=2))
source=(D/'scripts/locate_self_contact_r5.py').read_text().replace("o.name.startswith(('ADA continuous shoulder','ADA continuous pelvis','JO continuous shoulder','JO continuous pelvis'))","o.name.endswith('continuous anatomical body')").replace("D/'checks/r5-located-body-self-contact.json'","D/'checks/r5-experiments/makehuman-body-self-contact.json'");exec(compile(source,str(D/'scripts/locate_self_contact_r5.py'),'exec'))
