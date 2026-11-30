"""Bounded read-only saved R7 measurements and actual texture-free evidence.
The original R6 leg instrument is reused unchanged in scope; extra tests are sampled.
"""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];OUT=D/'checks/r7-final';S=bpy.context.scene
native=Path(bpy.data.filepath);nativehash=hashlib.sha256(native.read_bytes()).hexdigest()
# Execute original bounded leg test, redirecting its outputs without its render section.
src=(D/'scripts/contact_evidence_r6.py').read_text();src=src[:src.index('# Actual geometry-only Workbench renders')]
src=src.replace("OUT=D/'checks/r6-contact-trial'","OUT=D/'checks/r7-final'")
exec(compile(src,str(D/'scripts/contact_evidence_r6.py'),'exec'),globals())
S=bpy.context.scene;OUT=D/'checks/r7-final';dg=bpy.context.evaluated_depsgraph_get()
failures=[];maxlength={};maxscale={};rows=[]
for f in [i/2 for i in range(2,769)]:
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for actor in ('JO','ADA'):
  ar=bpy.data.objects[actor+' anatomical deformation']
  for pb in ar.pose.bones:
   actual=(ar.matrix_world@pb.tail-ar.matrix_world@pb.head).length;expected=ar.data.bones[pb.name].length;e=abs(actual-expected);key=actor+'/'+pb.name
   if e>maxlength.get(key,{}).get('error_m',-1):maxlength[key]={'error_m':e,'frame':f,'actual_m':actual,'rest_m':expected}
   maxscale[key]=max(maxscale.get(key,0),max(abs(v-1) for v in pb.scale))
   if e>.002:failures.append({'frame':f,'kind':'segment_length_change','joint':key,'error_m':e})
 # The new actual hand attachment must end at the modeled wrist cuff plane.
 for side in (-1,1):
  ar=bpy.data.objects['JO anatomical deformation'];hand=bpy.data.objects['JO glove'+str(side)];actual=ar.matrix_world@ar.pose.bones['forearm'+str(side)].tail;target=hand.matrix_world@Vector((0,0,.07));gap=(actual-target).length
  if gap>.002:failures.append({'frame':f,'kind':'wrist_attachment_gap','side':side,'gap_m':gap})
 if f in [33,86,108,119,142,154,166,215,239,247]:
  ob=bpy.data.objects['Silver hammer head'];ev=ob.evaluated_get(dg);me=ev.to_mesh();top=max((ev.matrix_world@v.co).z for v in me.vertices);ev.to_mesh_clear();rows.append({'frame':f,'source':'hammer','head_actual_top_z':top,'target_z':-.18,'error_m':top+.18})
  if abs(top+.18)>.003:failures.append({'frame':f,'kind':'hammer_strike_surface_gap','gap_m':top+.18})
 # Fixed contact control is an actual transformed plate query.
controls=[]
S.frame_set(378);bpy.context.view_layer.update();ar=bpy.data.objects['JO anatomical deformation'];pb=ar.pose.bones['shin-1'];originalscale=pb.scale.copy();pb.scale.y=1.1;bpy.context.view_layer.update();err=abs((ar.matrix_world@pb.tail-ar.matrix_world@pb.head).length-.54);controls.append({'control':'actual JO shin scale 1.1','observed_segment_error_m':err,'rejected':err>.002});pb.scale=originalscale
sole=bpy.data.objects['JO silver tap plate-1'];oldloc=sole.location.copy();sole.location.z+=.03;bpy.context.view_layer.update();ev=sole.evaluated_get(dg);me=ev.to_mesh();bottom=min((ev.matrix_world@v.co).z for v in me.vertices);ev.to_mesh_clear();controls.append({'control':'actual planted sole lifted 30mm','actual_bottom_z':bottom,'rejected':abs(bottom)>.002});sole.location=oldloc
hand=bpy.data.objects['JO glove-1'];oldloc=hand.location.copy();hand.location.x+=.05;bpy.context.view_layer.update();gap=((ar.matrix_world@ar.pose.bones['forearm-1'].tail)-(hand.matrix_world@Vector((0,0,.07)))).length;controls.append({'control':'actual hand displaced 50mm','wrist_gap_m':gap,'rejected':gap>.002});hand.location=oldloc
# Limited actual evaluated-body vertex-inside-fixed-convex-prop test, no exemptions.
obstacles={o.name:tree(o) for o in bpy.data.objects if o.type=='MESH' and not o.animation_data and o.name.startswith(('R6 rung','Hatch ladder rail','Fixed stage plank','Understage floor'))}
propbounds={}
for n in obstacles:
 ob=bpy.data.objects[n];ev=ob.evaluated_get(dg);me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear();propbounds[n]=([min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)])
bodyrows=[]
for f in (24,108,142,154,223,254,260,280,299,306,310,316,323,330,337,344,356,370,378):
 S.frame_set(f);bpy.context.view_layer.update()
 for actor in ('JO','ADA'):
  for family in ('continuous pelvis articulated legs','continuous shoulder elbow anatomy','continuous sculpted glove-1','continuous sculpted glove1'):
   ob=bpy.data.objects[actor+' '+family];ev=ob.evaluated_get(dg);me=ev.to_mesh();verts=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear();lo=[min(v[i] for v in verts) for i in range(3)];hi=[max(v[i] for v in verts) for i in range(3)]
   for n,t in obstacles.items():
    blo,bhi=propbounds[n]
    if any(hi[i]<blo[i] or lo[i]>bhi[i] for i in range(3)):continue
    inside=0;deepest=0
    for v in verts[::4]:
     if any(v[i]<blo[i] or v[i]>bhi[i] for i in range(3)):continue
     hit,normal,idx,d=t.find_nearest(v)
     if hit is not None and (v-hit).dot(normal)<-.002 and d>.002:inside+=1;deepest=max(deepest,d)
    if inside:bodyrows.append({'frame':f,'mesh':ob.name,'prop':n,'sampled_inside_vertices':inside,'max_depth_m':deepest})
measurement={'native_sha256':nativehash,'scope':'767 integer/half-frame bone lengths/scales and JO modeled wrist attachments; ten actual hammer head strike surfaces; 19-frame every-fourth evaluated body vertex containment in individual convex props. Boolean hand bores disabled for performance. No continuous collision proof, no edge-only crossing proof, no self collision/dynamic stability certificate.','maximum_segment_length_errors':maxlength,'maximum_pose_scale_errors':maxscale,'strike_surfaces':rows,'joint_and_strike_failures':failures,'body_prop_vertex_failures':bodyrows,'rejecting_controls':controls,'status':'UNAPPROVED; sampled failures explicit','controls_all_rejected':all(c['rejected'] for c in controls)}
(OUT/'wholebody-measurements.json').write_text(json.dumps(measurement,indent=2));print('R7_DIAGNOSTICS',len(failures),len(bodyrows),flush=True)
# Actual texture-free Workbench images; saved native is never overwritten.
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.type=='BOOLEAN':mod.show_viewport=True
S.timeline_markers.clear();S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.57,.57,.57);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD';S.world.color=(.05,.05,.05)
camdata=bpy.data.cameras.new('R7 evidence camera');cam=bpy.data.objects.new('R7 evidence camera',camdata);bpy.context.collection.objects.link(cam);camdata.type='ORTHO';S.camera=cam;ledger=[]
def visibility(prefixes):
 for ob in bpy.data.objects:
  if ob.type in ('MESH','CURVE','FONT'):ob.hide_render=bool(ob.get('construction_helper',False)) or not ob.name.startswith(prefixes)
def render(name,f,target,offset,scale):
 S.frame_set(f);camdata.ortho_scale=scale;target=Vector(target);cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();path=OUT/(name+'.png');S.render.filepath=str(path);bpy.ops.render.render(write_still=True);ledger.append({'frame':f,'view':name,'path':str(path.relative_to(D)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
for actor,x,y in [('ADA',-1,0),('JO',.485,.8)]:
 visibility((actor+' ',));target=(x,y,1.17)
 for view,offset in [('front',(0,-6,0)),('side',(-6,0,0)),('rear',(0,6,0)),('three-quarter',(4,-6,0))]:render(actor.lower()+'-family-'+view,378,target,offset,3.4)
 render(actor.lower()+'-shoulder-join',378,(x,y,1.55),(.7,-4,.1),1.2)
 render(actor.lower()+'-pelvis-join',378,(x,y,1.0),(.6,4,0),1.1)
visibility(('JO ','R6 rung','R7 ','Hatch ladder','Fixed stage plank','Ash hammer','Silver hammer','Hammer retention'))
for f in (306,316,323,330,337,344,356):
 for view,offset in [('front',(0,-7,0)),('side',(-7,0,0)),('rear',(0,7,0))]:render('transfer-%03d-%s'%(f,view),f,(.95,.75,.55),offset,4.3)
visibility(('R6 rung','R7 ','Hatch ladder','Fixed stage plank'))
render('ladder-join-detail',316,(1.53,1.05,-.2),(2,-4,.3),1.25)
visibility(('ADA ','JO ','Fixed stage plank','Understage floor','Hatch ladder','R6 rung','R7 ','Ash hammer','Silver hammer','Hammer retention','Hatch lid','Hatch pull','HATCH'))
for f in (24,108,154,223,254,316,344,370,378):render('story-%03d'%f,f,(.2,.65,.05 if f==154 else 1.1),(.4,-10,1.7),6.4)
(OUT/'render-receipt.json').write_text(json.dumps({'native_sha256':nativehash,'instrument_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'renderer':'BLENDER_WORKBENCH single clay color; textures disabled; actual evaluated native geometry','renders':ledger,'artistic_verdict':'UNVERIFIED; independent parent review required'},indent=2));print('R7_EVIDENCE_COMPLETE',len(ledger),flush=True)
