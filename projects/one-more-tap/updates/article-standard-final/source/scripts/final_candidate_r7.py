"""ONE capped source candidate. Frozen R6 legs; integrated body/arms/contacts.
Invoked only by original build.py --r7-final. No network, assets or rendering.
"""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'scripts'))
import contact_plan_r6 as plan
S=bpy.context.scene;OUT=D/'checks/r7-final';OUT.mkdir(parents=True,exist_ok=True)
# Reuse the already tested exact leg construction without saving over R6 evidence.
text=(D/'scripts/contact_trial_r6.py').read_text()
text=text[:text.index("S['r6_contact_scope']")]
text=text.replace("OUT=D/'checks'/'r6-contact-trial'","OUT=D/'checks'/'r7-final'")
exec(compile(text,str(D/'scripts/contact_trial_r6.py'),'exec'),globals())
root=bpy.data.objects['JO MASTER'];rig=bpy.data.objects['JO anatomical deformation']
head=bpy.data.objects['JO expressive head'];torso=bpy.data.objects['JO torso']
hammer=bpy.data.objects['HAMMER grip']
hits=[c['frame'] for c in json.loads((D/'audio/contacts.json').read_text()) if c['source']=='hammer']
fail=[];previous={};contact_records=[]
def curve(f,keys):return plan.curve(f,keys)
def bend(f):return curve(f,[(1,0),(298,0),(310,1.20),(316,1.50),(330,1.50),(344,.18),(350,0),(356,.48),(368,0),(384,0)])
def solve(a,b,pole,l1,l2,f,label):
 d=(b-a).length
 if d>l1+l2-.0001 or d<abs(l1-l2)+.0001:
  fail.append({'frame':f,'kind':'unreachable_arm_target','label':label,'distance_m':d,'available_m':l1+l2})
  b=a+(b-a).normalized()*min(l1+l2-.0001,max(abs(l1-l2)+.0001,d));d=(b-a).length
 axis=(b-a)/d;along=(l1*l1-l2*l2+d*d)/(2*d);p=pole-a;p-=axis*p.dot(axis)
 if p.length<1e-6:p=Vector((1,0,0))-axis*axis.x
 return a+axis*along+p.normalized()*math.sqrt(max(0,l1*l1-along*along)),b
def bone_pair(side,a,k,b,f):
 hinge=(k-a).cross(b-k).normalized();desired={}
 for part,start,end in [('upperarm',a,k),('forearm',k,b)]:
  name=part+str(side);y=(end-start).normalized();x=hinge;z=x.cross(y).normalized();M=Matrix((x,y,z)).transposed().to_4x4();M.translation=start
  bone=rig.data.bones[name];pb=rig.pose.bones[name];base=desired[bone.parent.name]@bone.parent.matrix_local.inverted()@bone.matrix_local if bone.parent else bone.matrix_local
  pb.matrix_basis=base.inverted()@M;pb.scale=(1,1,1)
  if name in previous and pb.rotation_quaternion.dot(previous[name])<0:pb.rotation_quaternion.negate()
  previous[name]=pb.rotation_quaternion.copy();desired[name]=M
  for attr in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=attr,frame=f)
# Reweight both anatomical shells using rest volumes. Seat weights remain bilateral;
# near each joint only its actual anatomical neighbours contribute.
for actor in ('JO','ADA'):
 ar=bpy.data.objects[actor+' anatomical deformation']
 for family in ('continuous pelvis articulated legs','continuous shoulder elbow anatomy'):
  ob=bpy.data.objects[actor+' '+family];lower='pelvis' in family
  groups={n:ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n) for n in ar.data.bones.keys()}
  for v in ob.data.vertices:
   p=v.co;weights={}
   if lower:
    trunk=max(0,min(1,(p.z-.94)/.20));weights['body']=trunk*trunk*4
    sides=(-1,1);parts=('thigh','shin')
   else:
    trunk=max(0,min(1,(.33-abs(p.x))/.14));weights['body']=trunk*trunk*4
    sides=(-1,1);parts=('upperarm','forearm')
   for side in sides:
    for part in parts:
     n=part+str(side);b=ar.data.bones[n];a=b.head_local;c=b.tail_local;delta=c-a;t=max(0,min(1,(p-a).dot(delta)/delta.length_squared));dist=(p-(a+delta*t)).length
     weights[n]=math.exp(-dist*dist/(.0064 if lower else .0049))
   total=sum(weights.values()) or 1
   for g in ob.vertex_groups:
    try:g.remove([v.index])
    except RuntimeError:pass
   for n,w in weights.items():
    if w/total>1e-5:groups[n].add([v.index],w/total,'REPLACE')
# JO's acting now follows the contact body path, with a waist hinge during transfer.
frames=sorted(set([i/2 for i in range(2,769)]+[i/16 for i in range(260*16,378*16+1)]))
grasp_axis=Vector((2**-.5,0,2**-.5));grasp_center=Vector((0,-.062,-.015))
for index,f in enumerate(frames):
 S.frame_set(int(f),subframe=f-int(f));r,yaw=plan.root(f);R=Vector(r);Q=Matrix.Rotation(yaw,3,'Z');inv=Q.inverted();bow=bend(f);B=Matrix.Rotation(bow,3,'X')
 torso.location=(0,-math.sin(bow)*.28,1.05+math.cos(bow)*.28);torso.rotation_euler=(bow,0,0)
 head.location=(0,-math.sin(bow)*.93,1.05+math.cos(bow)*.93);head.rotation_euler=(bow,curve(f,[(1,-.12),(178,-.12),(195,.12),(260,.12),(310,0),(344,-.18),(378,0),(384,0)]),0)
 for ob in (torso,head):
  for attr in ('location','rotation_euler'):ob.keyframe_insert(data_path=attr,frame=f)
 pb=rig.pose.bones['body'];M=Matrix.Rotation(bow,4,'X');M.translation=Vector((0,0,1.05))-B@Vector((0,0,1.05));pb.matrix_basis=rig.data.bones['body'].matrix_local.inverted()@M@rig.data.bones['body'].matrix_local
 for attr in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=attr,frame=f)
 # The same hammer answers all ten cached impacts. World-space strike face z=-.18.
 lift=max([max(0,1-abs(f-h)/6) for h in hits]+[0]);work=R+Q@Vector((-.43,-.06,1.18))
 strike=Vector((1.95,.60,-.70));grip=work.lerp(strike,lift) if f<250 else R+Q@Vector((-.53,-.10,1.10))
 # During the climb the tool is seated in its existing hanger and both hands can brace.
 stow=curve(f,[(1,0),(249,0),(258,1),(332,1),(344,0),(384,0)])
 original_hanger=Vector((-.55,-.13,1.03));localgrip=inv@(grip-R);localgrip=localgrip.lerp(original_hanger,stow)
 angle=.30*stow;axis=Vector((math.sin(angle),0,math.cos(angle)))
 hammer.location=localgrip-axis*.0;hammer.rotation_euler=(0,angle,0)
 for attr in ('location','rotation_euler'):hammer.keyframe_insert(data_path=attr,frame=f)
 for side in (-1,1):
  hand=bpy.data.objects['JO glove'+str(side)]
  shoulder=Vector((side*.29,0,1.05))+B@Vector((0,0,.58));world_sh=R+Q@shoulder
  active=258<=f<=306;deck=side==1 and 306<f<=333
  contact=None
  if f<258 and side==-1 or f>=340 and side==-1:
   gripworld=R+Q@localgrip;targetaxis=Q@axis;qw=grasp_axis.rotation_difference(targetaxis);origin=gripworld-qw@grasp_center;contact='hammer shaft'
  elif active:
   center=Vector((1.88 if side<0 else 1.16,1.05,min(-.05,world_sh.z+.12)))
   qw=grasp_axis.rotation_difference(Vector((0,0,1)));origin=center-qw@Vector((0,-.079,-.015));contact='fixed ladder rail'
  elif deck:
   origin=Vector((.75,1.05,.13));qw=Quaternion((1,0,0,0));contact='fixed deck palm'
  else:
   origin=R+Q@(Vector((side*.43,-.18,1.05))+B@Vector((0,0,.10)));qw=(Q@B).to_quaternion()
  wrist_world=origin+qw@Vector((0,0,.07));wrist=inv@(wrist_world-R)
  a=rig.data.bones['upperarm'+str(side)].length;b=rig.data.bones['forearm'+str(side)].length
  elbow,wrist=solve(shoulder,wrist,shoulder+Vector((side*.45,-.55,-.10)),a,b,f,str(side))
  bone_pair(side,shoulder,elbow,wrist,f)
  # Reached wrist owns the hand, so an unreachable requested contact remains a measured failure.
  reached=R+Q@wrist;origin=reached-qw@Vector((0,0,.07));hand.location=inv@(origin-R);hand.rotation_euler=(Q.to_quaternion().inverted()@qw).to_euler()
  for attr in ('location','rotation_euler'):hand.keyframe_insert(data_path=attr,frame=f)
  if f.is_integer():contact_records.append({'frame':f,'side':side,'contact':contact,'wrist_world':list(reached)})
 if index%300==0:print('R7_WHOLEBODY_BAKE',f,flush=True)
# Physical join parts: tread collars, bolted rail feet, deck screws, shoe welt/plate fixings.
silver=bpy.data.materials['Brushed silver'];black=bpy.data.materials['Black lacquer']
def cylinder(n,loc,r,depth,axis,material,parent=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=depth);o=bpy.context.object;o.name=n;o.parent=parent;o.location=loc;o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();o.data.materials.append(material);b=o.modifiers.new('Actual edge arris','BEVEL');b.width=.0015;b.segments=2;return o
for z in plan.RUNG_Z:
 for x in (1.16,1.88):cylinder('R7 welded tread socket',(x,1.05,z),.047,.055,(1,0,0),silver)
for x in (1.16,1.88):
 cylinder('R7 rail bolted foot',(x,1.05,-2.64),.072,.020,(0,0,1),silver)
 for dx in (-.043,.043):cylinder('R7 rail foot anchor',(x+dx,1.05,-2.624),.009,.012,(0,0,1),black)
for actor in ('ADA','JO'):
 for side in (-1,1):
  shoe=bpy.data.objects[actor+' tap shoe'+str(side)]
  for x in (-.073,.073):
   for y in (-.125,.125):cylinder(actor+' R7 plate fixing screw',(x,y,-.095),.006,.004,(0,0,1),silver,shoe)
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=True
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
S.render.threads_mode='FIXED';S.render.threads=2;S.frame_set(1);S['final_iteration']='R7 SINGLE CAPPED SOURCE CANDIDATE — UNAPPROVED'
S['r7_scope']='Exact R6 fixed-length legs; integrated torso, garment weights, unscaled arm chains, grip targets, joined ladder/footwear; sampled evidence only. No dynamic simulation.'
S['r7_preferred_48_frame_transfer']='frames 305–352 inclusive; excerpt seconds 12.6666667 through 14.6666667 from cached mix'
S.render.filepath='//r7-frames/frame_';bpy.ops.file.pack_all()
target=OUT/'One More Tap-r7-final.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target))
record={'native':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'status':'UNAPPROVED','final_candidate_cap':1,'arm_target_failures':fail,'contact_targets':contact_records,'audio_mix_sha256':hashlib.sha256((D/'audio/mix.wav').read_bytes()).hexdigest(),'source_sha256':{str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [D/'scripts/build.py',D/'scripts/reconstruct_r5.py',D/'scripts/contact_trial_r6.py',D/'scripts/contact_plan_r6.py',Path(__file__),D/'svg/theatre.svg']},'settings':{'engine':S.render.engine,'samples':S.eevee.taa_render_samples,'resolution':[S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage],'frames':[S.frame_start,S.frame_end],'fps':S.render.fps,'threads':S.render.threads},'preferred_48_frame_proof':[305,352],'policy':'One coherent candidate then freeze, diagnose/render/review/document and STOP regardless failure.'}
(OUT/'frozen-candidate.json').write_text(json.dumps(record,indent=2));print('R7_FROZEN',record['sha256'],'TARGET_FAILURES',len(fail),flush=True)
