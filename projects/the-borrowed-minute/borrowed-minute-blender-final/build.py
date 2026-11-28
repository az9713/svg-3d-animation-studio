"""Extend the approved packed local Blender shot. Its 48 poses occupy frames 235–282."""
from pathlib import Path
import bpy,math,sys,json
import numpy as np
from mathutils import Vector,Matrix
from math import pi,sin,cos
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from plumage import groom,down_shader
s=bpy.context.scene;O=bpy.data.objects
s.name='The Borrowed Minute - full performance';s.frame_start=1;s.frame_end=360;s.render.fps=24
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=13;s.cycles.use_denoising=True;s.cycles.max_bounces=3
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97;s.render.filepath='//frames/film-'
s.frame_set(1)
def V(x,y,v):return Vector((x,y,706-v))
def keys(o,attr,f):o.keyframe_insert(data_path=attr,frame=f)
def e(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)));return u*u*(3-2*u)
def pulse(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)));return sin(pi*u)**2
def graph(f,seq):
    value=seq[0][1]
    for (a,v),(b,w) in zip(seq,seq[1:]):
        if f<=b:return v+(w-v)*e(f,a,b)
    return seq[-1][1]
def empty(n,pt):
    o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.location=pt;return o
def mesh(n,v,faces,material):
    m=bpy.data.meshes.new(n);m.from_pydata(v,[],faces);m.update();o=bpy.data.objects.new(n,m);s.collection.objects.link(o);m.materials.append(material);return o
def parenting(o,p):
    world=o.matrix_world.copy();o.parent=p;o.matrix_world=world
def mat(n,color,rough=.48,metal=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
def box(n,pt,dim,m,bevel=2):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pt);o=bpy.context.object;o.name=n
    for v in o.data.vertices:v.co=Vector([v.co[i]*dim[i] for i in range(3)])
    o.data.materials.append(m)
    if bevel:
        q=o.modifiers.new('Rounded edge','BEVEL');q.width=bevel;q.segments=3;o.modifiers.new('Flat face normals','WEIGHTED_NORMAL')
    return o
def sphere(n,pt,sc,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=pt);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
wood=O['Right pilaster'].data.materials[0];brass=O['Pinned shoulder axle'].data.materials[0]
black=mat('Dark interior of the beak',(.10,.027,.012))
# Preserve the signed-off motion, including the material animation that closes the eyes.
for act in bpy.data.actions:
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:
                        for pt in (kp.co,kp.handle_left,kp.handle_right):pt.x+=234
                    fc.update()
s.frame_set(235);s.timeline_markers.clear()
baby=O['Chick travel and lift'];head=O['head'];wing=O['wing'];face=O['face']
body=O['Chick breast'];rootpos=baby.location.copy()
O['Down filaments on breast'].hide_render=True
mats=[down_shader('Amber crimped underdown',(.93,.48,.125)),down_shader('Fine sunlit barbules',(1.,.67,.26))]
coat=mat('Camera-matched golden breast down',(.85,.39,.052),.88)
nt=coat.node_tree;bsdf=nt.nodes['Principled BSDF'];tx=nt.nodes.new('ShaderNodeTexImage')
tx.image=bpy.data.images.load(str(D/'golden-breast.png'));bsdf.inputs['Sheen Weight'].default_value=.32
for slot in ['Base Color','Emission Color']:nt.links.new(tx.outputs[0],bsdf.inputs[slot])
bsdf.inputs['Emission Strength'].default_value=.45
for skin in [body]+[o for o in baby.children if o.name.startswith('Folded chick pinion')]:
    skin.data.materials[0]=coat
    uv=skin.data.uv_layers.active
    for loop in skin.data.loops:
        xyz=skin.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(.5+.49*xyz.x,.5+.49*xyz.z)
count=groom(body,mats,820,1721)
pinions=sorted([o for o in baby.children if o.name.startswith('Folded chick pinion')],key=lambda o:o.location.x)
for i,p in enumerate(pinions):count+=groom(p,mats,145,410+i)
(D/'checks'/'plumage.json').write_text(json.dumps({'native_curves':count,'breast_strands':820*18,'generation_seed':1721,'detail':'Two curved layers, clustered roots, tapered tips and honey-to-gold shading.'},indent=2))
# Split the existing carved bill along the visible grain line. Both halves keep their UVs.
contour=[(723,240),(739,251),(762,278),(781,306),(796,335),(805,358),(816,369),(780,372),(710,283),(712,252)]
N=len(contour);vv=[(x-541,y,230-v) for y in [-125,125] for x,v in contour]
ff=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
cut=mesh('Temporary bill partition',vv,ff,black);cut.parent=head;cut.location=(0,0,0)
# Match the world transform, apply both booleans on the posed sculpture.
jaw=head.copy();jaw.data=head.data.copy();s.collection.objects.link(jaw);jaw.animation_data_clear();jaw.name='Articulated lower cuckoo bill'
bpy.context.view_layer.update()
for ob,mode in ((jaw,'INTERSECT'),(head,'DIFFERENCE')):
    mod=ob.modifiers.new('Separate jaw','BOOLEAN');mod.operation=mode;mod.object=cut;mod.solver='EXACT'
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cut,do_unlink=True)
assert 0<len(jaw.data.vertices)<len(head.data.vertices),(len(jaw.data.vertices),len(head.data.vertices))
jaw.parent=head;pivot=Vector((184,0,-12));jaw.location=pivot;jaw.rotation_euler=(0,0,0)
for v in jaw.data.vertices:v.co-=pivot
# Animate the chick's lower lip and the down immediately below it on the actual face.
base=face.shape_key_add(name='Approved smile');gape=face.shape_key_add(name='Syllables and answering coo')
for i,v in enumerate(base.data):
    x=v.co.x+811;vv=392-v.co.z
    w=math.exp(-((x-774)/24)**2-((vv-417)/7.2)**2)*max(0,min(1,(-v.co.y+2)/17))
    gape.data[i].co.z-=6*w
# A hinged hatch behind the silhouette opens onto a bright slit on the left.
hinge=empty('Hatch hinge',V(286,197,218));door=box('Carved noon hatch',V(350,197,217),(128,9,210),wood,6)
bpy.context.view_layer.update();parenting(door,hinge)
lightmat=mat('Warm light outside the hatch',(.71,.43,.18))
bs=lightmat.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(1,.64,.30,1);bs.inputs['Emission Strength'].default_value=1.1
box('Daylight through hatch',V(350,226,217),(126,6,202),lightmat,3)
for x in [282,417]:box('Clock hatch jamb',V(x,209,217),(9,18,228),wood,3)
for v in [106,327]:box('Clock hatch lintel',V(350,209,v),(144,18,12),wood,3)
# The actual shell cap shares the exact analytic sawtooth of the lower cup.
N,M=112,16;verts=[];faces=[];hinge_pt=V(1096,16,397)
for inner in (0,1):
    for j in range(M+1):
        for k in range(N):
            a=2*pi*k/N;rim=.13+.52*cos(a)+.40*sin(a)+.043*sin(17*a)+.054*sin(31*a+.1)
            ph=rim+(.499*pi-rim)*j/M
            verts.append(V(998+(112-inner*2)*cos(ph)*cos(a),16+(92-inner*2)*cos(ph)*sin(a),452-(94-inner*2)*sin(ph))-hinge_pt)
for side in (0,1):
    off=side*(M+1)*N
    for j in range(M):
        for k in range(N):
            a=off+j*N+k;b=off+j*N+(k+1)%N;poly=(a,b,b+N,a+N);faces.append(poly if side==0 else poly[::-1])
for k in range(N):
    j=(k+1)%N;off=(M+1)*N;faces.append((k,j,j+off,k+off))
cup=O['Hollow cracked shell'];cap=mesh('Matching upper eggshell',verts,faces,cup.data.materials[0]);cap.location=hinge_pt
cap.data.materials.append(cup.data.materials[1])
for p in cap.data.polygons:p.material_index=int(p.index>=M*N);p.use_smooth=True
eggroot=empty('Egg rocking in nest',V(998,16,534));bpy.context.view_layer.update()
for o in [cup,cap]:parenting(o,eggroot)
cap0=cap.location.copy()
# A toe pulls the brass pedal into its stop. The carriage and adult share a parent.
cart=empty('Moving carriage and performer',(0,0,0));bpy.context.view_layer.update()
fixed_names=['body','leg','wing','head','Shoulder hinge shaft','Pinned shoulder axle','Footrest rivet','Front wheel','Rear wheel','Brass carriage','Toe support','Perch rod']
for ob in [O[n] for n in fixed_names]+[o for o in O if o.name.startswith('Carriage edge casting')]:parenting(ob,cart)
pedal=empty('Brake pedal pivot',V(379,6,566));pedal.parent=cart
lever=box('Brake lever',V(406,6,565),(62,18,6),brass,3)
lever.rotation_euler.y=-.13
bpy.context.view_layer.update();parenting(lever,pedal)
pad=box('Stamped brake pad',V(426,6,560.4),(16,21,4),brass,2)
bpy.context.view_layer.update();parenting(pad,pedal)
pin=box('Brake support bracket',V(380,16,595),(12,18,49),wood,3)
bpy.context.view_layer.update();parenting(pin,cart)
leg=O['leg'];kb=leg.shape_key_add(name='Perching toes');brake=leg.shape_key_add(name='Toe brake press')
for i,v in enumerate(kb.data):
    x=v.co.x+334;vv=433-v.co.z
    w=max(0,min(1,(x-393)/45))*max(0,min(1,(vv-498)/27))
    brake.data[i].co.z-=11*w
# Counter-rotating wheels and gears keep their molded hubs.
for name,center in [('Great wheel',V(911,249,195)),('Great wheel.001',V(643,276,85))]:
    wheel=O[name];rig=empty(name+' arbor',center);bpy.context.view_layer.update();parenting(wheel,rig)
    members=[o for o in O if o.name.startswith(('Wheel spoke','Turned hub')) and o.parent is None and abs(o.location.y-center.y)<10]
    for el in members:parenting(el,rig)
hands=[O['Hour hand'],O['Minute hand']]
for ob in hands:
    # These faces have world-space vertices. Move their origin onto the arbor.
    center=V(0,0,263)
    for v in ob.data.vertices:v.co-=center
    ob.location=center
# Lift each folded pinion up from its shoulder. Long down tips extend the silhouette.
reachrig=[]
for side,ob in zip((-1,1),pinions):
    pivot=empty('Chick shoulder '+str(side),ob.matrix_world.translation+Vector((0,0,22)))
    bpy.context.view_layer.update();parenting(pivot,baby);bpy.context.view_layer.update();parenting(ob,pivot)
    for j in range(3):
        p=sphere('Down feather tip',pivot.matrix_world.translation+Vector((side*(2+j*2),-2,-40+j*4)),(7,10,18-j*2),body.data.materials[0]);bpy.context.view_layer.update();parenting(p,pivot)
    reachrig.append((side,pivot))
cam=s.camera
insert=cam.copy();insert.data=cam.data.copy();s.collection.objects.link(insert);insert.name='Brake pedal detail'
insert.location=V(427,-2450,528);insert.data.ortho_scale=417
for f in range(1,361):
    t=(f-1)/24
    if f<=234:
        born=e(f,85,116);scale=.37+.63*born
        baby.scale=(scale,)*3;keys(baby,'scale',f)
        baby.location=rootpos+Vector((22*(1-born),6*(1-born),-30*(1-born)+7*pulse(f,152,175)));keys(baby,'location',f)
        angle=graph(f,[(1,-156),(56,-156),(77,-142),(104,-8),(158,-8),(176,-4),(191,-153),(216,-153),(234,0)])
        pitch=graph(f,[(1,-39),(43,-39),(50,-46),(61,-39),(106,-21),(159,-21),(193,-42),(216,-42),(234,-21)])
        head.location.x=541+38*max(0,(-angle-45)/115);head.location.y=111-96*max(0,(-angle-45)/115);keys(head,'location',f)
        head.rotation_euler=(0,math.radians(pitch),math.radians(angle));keys(head,'rotation_euler',f)
    if f==235:baby.scale=(1,1,1);keys(baby,'scale',f)
    if f>=283:
        breath=pulse(f,319,348)
        face.location.z=face['rest_z']+1.7*breath;keys(face,'location',f)
        for eye in [O['Awake eye'],O['Awake eye.001']]:
            eye.location.z=eye['rest_z']+1.7*breath;keys(eye,'location',f)
    openbill=.35*pulse(f,43,57)+.12*e(f,48,54)*(1-e(f,105,132))
    jaw.rotation_euler.y=openbill;keys(jaw,'rotation_euler',f)
    gape.value=.95*pulse(f,159,165)+.88*pulse(f,165,173)+.92*pulse(f,324,345);keys(gape,'value',f)
    for side,rig in reachrig:
        reach=e(f,133,161)*(1-e(f,217,235))
        rig.rotation_euler.y=-side*math.radians(111)*reach
        rig.rotation_euler.x=-.10*reach;keys(rig,'rotation_euler',f)
    tap=.040*pulse(f,57,62)-.049*pulse(f,64,70)
    eggroot.rotation_euler.y=tap;keys(eggroot,'rotation_euler',f)
    tip=e(f,83,112)
    cap.rotation_euler=(math.radians(-14)*tip,math.radians(154)*tip,math.radians(13)*tip);keys(cap,'rotation_euler',f)
    cap.location=cap0+Vector((119*e(f,85,118),69*e(f,78,115),25*e(f,77,83)-144*e(f,92,122)+9*pulse(f,108,120)));keys(cap,'location',f)
    cart.location.x=66*(1-e(f,14,131));keys(cart,'location',f)
    pedal.rotation_euler.y= .133*e(f,123,131);keys(pedal,'rotation_euler',f);brake.value=e(f,123,131);keys(brake,'value',f)
    hinge.rotation_euler.z=math.radians(-76)*e(f,8,34);keys(hinge,'rotation_euler',f)
    for i,hand in enumerate(hands):
        hand.rotation_euler.y=-(.011 if i==0 else .105)*(1-e(f,1,17));keys(hand,'rotation_euler',f)
    for n,speed in [('Great wheel arbor',-.034),('Great wheel.001 arbor',.079)]:
        g=O[n];g.rotation_euler.y=speed*t;keys(g,'rotation_euler',f)
    # Use the approved shot's camera and its full width at takeoff.
    cam.location.x=graph(f,[(1,111),(12,111),(46,584),(65,604),(78,928),(103,928),(127,604),(282,604),(351,650)])
    cam.location.z=706-graph(f,[(1,257),(12,257),(46,353),(65,353),(78,390),(103,390),(127,353),(282,353),(351,367)])
    cam.data.ortho_scale=graph(f,[(1,690),(12,690),(46,1360),(65,1360),(78,650),(103,650),(127,1300),(282,1300),(351,1160)])
    keys(cam,'location',f);keys(cam.data,'ortho_scale',f)
for f,title in [(1,'Noon'),(45,'CU'),(58,'Two taps'),(77,'Hatch'),(131,'Brake'),(161,'Mama?'),(198,'Tick'),(212,'Tock'),(235,'Approved crossing begins'),(252,'Over the lip'),(263,'Feet down'),(278,'Wing settles'),(326,'Answering coo')]:
    s.timeline_markers.new(title,frame=f)
for f,c,n in [(1,cam,'Performance view'),(116,insert,'Cut to the foot'),(144,cam,'Back to the two birds')]:
    marker=s.timeline_markers.new(n,frame=f);marker.camera=c
s.frame_set(1)
master=bpy.data.scenes.new('Master - local picture and stereo')
master.frame_start=1;master.frame_end=360;master.render.fps=24
master.render.resolution_x=1280;master.render.resolution_y=720;master.render.resolution_percentage=100
master.view_settings.view_transform='Standard'
ed=master.sequence_editor_create();ed.strips.new_scene('Continuous clock performance',s,1,1)
snd=ed.strips.new_sound('ElevenLabs score, dialogue and clockwork mix',str(D/'audio'/'mix.wav'),2,1)
snd.sound.pack();master.sync_mode='AUDIO_SYNC'
master.render.image_settings.media_type='VIDEO';master.render.image_settings.file_format='FFMPEG'
master.render.ffmpeg.format='MPEG4';master.render.ffmpeg.codec='H264';master.render.ffmpeg.audio_codec='AAC'
master.render.filepath='//The-Borrowed-Minute-master.mp4'
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'The Borrowed Minute.blend'),compress=True)

