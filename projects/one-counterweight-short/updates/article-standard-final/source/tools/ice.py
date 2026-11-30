"""A polar balancing act. All performers share a real pivoting surface."""
parts=json.loads((D/'curves.json').read_text())
ice=mat('#8cd4dc',0,.32);snow=mat('#e8f1ec');cedar=mat('#ae573a');copper=mat('#d49a53',.42)
navy=mat('#203847');feetmat=mat('#e8a245');eye=mat('#15232a',.1,.15)
sky=mat('#eeb8a4',0,.7,.22);water=mat('#69bfc8',.12,.3)
box('Apricot sky',(0,6,3.8),(23,.4,12),sky)
ball('Low winter sun',(-2.92,5.66,3.2),(.78,.09,.78),mat('#ffe8b8',0,.45,.7))
def ridge(name,points,y,m,depth=.6):
    vs=[(x,y,z) for x,z in points]+[(x,y+depth,z) for x,z in points];n=len(points)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
for i,(x,h) in enumerate([(-6,2.4),(-4.6,1.9),(-3.3,2.9),(-1.9,2.05),(-.3,2.76),(1,2.2),(2.6,3.3),(4.3,2.25),(5.9,3.3)]):
    w=1.7
    ridge('Faceted snowy ridge',[(x-w,-.25),(x-.65,.59*h),(x,h),(x+.32,.76*h),(x+w,-.25)],4.55-i*.045,mat(['#c9bbbe','#c1c8d0','#a7bac5'][i%3]))
    ridge('Sunlit summit',[(x-.65,.59*h),(x,h),(x+.32,.76*h),(x+.57,.58*h),(x+.19,.66*h),(x+.045,.60*h),(x-.18,.76*h)],4.53-i*.045,snow,.018)
box('Glacier inlet',(0,1,-.24),(23,14,.47),water,.1)
for j in range(15):
    x=-7+((j*3.21)%14);y=.9+(j*1.2%3.2)
    ball('Sliver of drift ice',(x,y,.015),(.22+(j%4)*.18,.13,.035),snow)
box('Floating ice shelf',(0,0,-.025),(9.6,2.8,.22),ice,.105)
box('Upper snow crust',(0,0,.062),(9.53,2.72,.10),snow,.048)
# Board and pivot keyed around a fixed steel axle, bounded by rubber end stops.
for y in [-.49,.49]:
    for x in [-.47,.47]:
        bar('Trestle leg',(x,y,.12),(0,y,.91),.10,mat('#448a89'),r2=.074)
    bar('Trestle foot',(-.55,y,.15),(.55,y,.15),.093,navy)
bar('Steel axle',(0,-.69,.96),(0,.69,.96),.14,navy)
for y in [-.70,.70]:ball('Brass axle cap',(0,y,.96),(.088,.026,.088),copper)
for x in [-3.79,3.79]:
    box('Fixed stop block',(x,0,.14),(.42,.73,.12),ice,.045)
    box('Rubber end cushion',(x,0,.202),(.35,.67,.045),navy,.019)
beam=root('Seesaw axle',(0,0,.96))
box('Rigid cedar balance plank',(0,0,0),(7.92,1.13,.18),cedar,.055,beam)
for y in [-.56,.56]:box('Brass edge binding',(0,y,.016),(7.82,.025,.047),copper,.009,beam)
for x in [-3.63,-2.63,-1.63,-.63,.37,1.37,2.37,3.37]:
    for y in [-.42,.42]:ball('Recessed deck rivet',(x,y,.089),(.027,.027,.009),copper,beam)
# The bell is hung from a post behind the board. Its striker rests just above the adult's crown.
post=mat('#a64239');bar('Bell mast',(3.58,.90,.12),(3.58,.90,4.15),.083,post)
bar('Mast brace',(3.58,.9,3.5),(3.02,.65,4.08),.052,post)
bar('Cantilever',(3.62,.92,4.11),(2.46,-.02,4.11),.085,post)
for z in [.47,1.27,2.07,2.87,3.67]:bar('Painted signal stripe',(3.58,.90,z),(3.58,.90,z+.16),.084,snow)
ball('Signal finial',(3.58,.9,4.19),(.116,.116,.14),copper)
def bellshape(center):
    rr=[(.09,.31),(.16,.28),(.22,.18),(.25,0),(.32,-.08),(.345,-.11),(.345,-.145),(.30,-.145),(.27,-.08),(.21,.00)]
    vs=[(r*cos(i*2*pi/48),r*sin(i*2*pi/48),z) for r,z in rr for i in range(48)]
    fs=[(j*48+i,j*48+(i+1)%48,(j+1)*48+(i+1)%48,(j+1)*48+i) for j in range(len(rr)-1) for i in range(48)]
    me=bpy.data.meshes.new('Turned brass');me.from_pydata(vs,[],fs);me.update()
    o=bpy.data.objects.new('Harbor bell',me);sc.collection.objects.link(o);place(o,o.name,center,copper);smooth(o)
def penguin(label,scale,colors):
    rig=root(label+' support',parent=beam);body=root(label+' torso',parent=rig)
    blu=mat(colors[0]);cream=mat('#f7ead1');accent=mat(colors[1])
    width,depth,head_width={'Pip':(1.13,1.02,.94),'Dot':(.92,.94,1.04),'Kit':(1.04,.98,.91),'Captain':(1.10,1.08,1.04)}[label]
    silhouette=ball(label+' silhouette',(0,0,.52),(.37,.32,.49),blu,body)
    bpy.context.view_layer.objects.active=silhouette
    carving=silhouette.modifiers.new('Carving surface resolution','SUBSURF');carving.levels=2;bpy.ops.object.modifier_apply(modifier=carving.name)
    for v in silhouette.data.vertices:
        v.co.normalize()
        angle=math.atan2(abs(v.co.x),-v.co.y);z=.52+.49*v.co.z;cut=0
        if .72<angle<1.52:
            u=(angle-.72)/.80
            distance=min(abs(z-(.24+row*.082+.060*sin(pi*u))) for row in range(6))
            cut=.017*math.exp(-(distance/.011)**2)*sin(pi*u)**.45
        v.co.x*=width*(1-.09*v.co.z);v.co.y*=depth*(1-.04*v.co.z)
        v.co.x*=1-cut;v.co.y*=1-cut
    silhouette['design']='Hand-carved pear silhouette; stable actor-specific width and depth'
    skull=ball(label+' round head',(0,-.01,.95),(.325,.302,.302),blu,body)
    for v in skull.data.vertices:
        v.co.x*=head_width*(1+.06*v.co.z)*(.91+.09*min(1,(v.co.z+1)*1.6))
        v.co.y*=.96 if label in ['Dot','Kit'] else 1.0
    # The tail is a joined carved wedge, not another sphere attached to the rump.
    verts=[(-.10,.24,.23),(.10,.24,.23),(.09,.44,.14),(0,.53,.18),(-.09,.44,.14),(0,.28,.34)]
    me=bpy.data.meshes.new(label+' tail carving');me.from_pydata(verts,[],[(0,1,2,3,4),(0,5,1),(1,5,2),(2,5,3),(3,5,4),(4,5,0)]);me.update()
    tail=bpy.data.objects.new(label+' carved tail',me);sc.collection.objects.link(tail);place(tail,tail.name,(0,0,0),blu,body)
    # Editable SVG insignia relief in front of the modeled belly.
    patch=root(label+' painted bib',(0,0,0),body)
    for j,part in enumerate(parts):
        o=svg_layer(part,lambda x,y:((x-49)*.00765,(53-y)*.0084,0),patch,.001)
        # Triangulate and conform the editable SVG relief onto the curved belly.
        import bmesh
        from mathutils.geometry import tessellate_polygon
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        original=o.data
        segs=part['segments'];outline=[]
        for seg in segs:
            v=[Vector(((a-49)*.00765,(53-b)*.0084,0)) for a,b in seg]
            for q in range(9):
                t=q/9;co=(1-t)**3*v[0]+3*t*(1-t)**2*v[1]+3*t*t*(1-t)*v[2]+t**3*v[3]
                if not outline or (co-outline[-1]).length>1e-6:outline.append(co)
        idx=tessellate_polygon([outline]);mesh=bpy.data.meshes.new(part['name']+' draped')
        mesh.from_pydata(outline,[],idx);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
        for vtx in bm.verts:
            xx,zz=vtx.co.x,.535+vtx.co.y
            nz=(zz-.52)/.49;rx=.37*width*(1-.09*nz);ry=.32*depth*(1-.04*nz)
            yy=-ry*math.sqrt(max(.02,1-(xx/rx)**2-nz*nz))-.004*(j+1)
            vtx.co=(xx,yy,zz)
        bm.to_mesh(mesh);bm.free();mesh.update()
        m=o.data.materials[0];old=o
        o=bpy.data.objects.new(label+' / '+part['name'],mesh);sc.collection.objects.link(o);place(o,o.name,(0,0,0),m,patch)
        smooth(o);bpy.data.objects.remove(old,do_unlink=True)
        if part['name']=='star':o.data.materials[0]=copper
        if part['name'] in ['scarf','tail']:o.data.materials[0]=accent
    eyes=[];flippers=[]
    for side in [-1,1]:
        ball('Ivory face patch',(side*.126,-.242,.949),(.147,.079,.147),cream,body)
        e=ball('Black bead eye',(side*.113,-.311,.972),(.039,.026,.048),eye,body);eyes.append(e)
        ball('Catchlight',(side*.113-.009,-.330,.986),(.012,.008,.013),snow,body)
        sh=root(label+' flipper shoulder',(side*.301,-.012,.72),body)
        paddle=ball('Tapered flipper',(side*.078,0,-.153),(.094,.112,.235),blu,sh);paddle.rotation_euler.y=-side*.30
        for v in paddle.data.vertices:
            taper=.69+.31*(v.co.z+1)/2;v.co.x*=taper;v.co.y*=.74+.26*(v.co.z+1)/2
        flippers.append(sh)
    verts=[(-.068,-.284,.897),(.068,-.284,.897),(0,-.334,.943),(0,-.478,.871),(-.052,-.294,.865),(.052,-.294,.865),(0,-.440,.852)]
    me=bpy.data.meshes.new(label+' folded bill');me.from_pydata(verts,[],[(0,2,3),(2,1,3),(0,3,4),(1,5,3),(4,3,6),(3,5,6),(4,6,5),(0,4,5,1,2)]);me.update()
    beak=bpy.data.objects.new(label+' carved mandarin bill',me);sc.collection.objects.link(beak);place(beak,beak.name,(0,0,0),feetmat,body);beak['head_attachment']=True
    bill_seam=line('Bill parting line',[(-.055,-.32,.874),(0,-.478,.87),(.055,-.32,.874)],.003,mat('#a76a32'),body);bill_seam['head_attachment']=True
    # Feather seams are shallow depressions in the mantle mesh itself.
    silhouette['mantle_carving']='Six scalloped furrows per side, radial depth 0.017 of local radius'
    soles=[ball('Planted webbed foot',(side*.126,-.07,.044),(.115,.166,.044),feetmat,rig) for side in [-1,1]]
    rig.scale=(scale,)*3
    return rig,body,soles,flippers,eyes
birds=[penguin('Pip',.84,('#293d4d','#d96843')),penguin('Dot',.85,('#34465c','#449fa1')),penguin('Kit',.83,('#373d54','#e9b942')),penguin('Captain',1.49,('#213b4f','#aa4143'))]

# Four individually carved heads retain their own stable geometry and body rigs.
headjoints=[]
for j,(rig,body,feet,flippers,eyes) in enumerate(birds):
    joint=root(['Pip hesitant head','Dot watchful head','Kit determined head','Captain watchful head'][j],(0,0,.85),body)
    for o in list(body.children):
        if o!=joint and ((o.type=='MESH' and o.location.z>.80) or o.get('head_attachment',False)):
            o.parent=joint;o.matrix_parent_inverse=joint.matrix_basis.inverted()
    headjoints.append(joint)
    inkmat=mat('#253641')
    for side in [-1,1]:
        # A short sculpted brow gives each face a different natural expression.
        brow=[(side*.113+(k-4)*.012,-.305,.104+.006*sin(k*pi/8)+(j-1.5)*.002*(k-4)) for k in range(9)]
        line('Carved brow '+str(j),brow,.008,inkmat,joint)
    for side,hinge in zip([-1,1],flippers):
        for n in range(5):
            x=side*(.037+n*.019);z=-.10-n*.026
            points=[(x+side*.011*sin(k*pi/14),-.102,z-k*.008) for k in range(15)]
            line('Carved flipper quill',points,.0032,mat('#517681'),hinge)
    # Two chest seams and fine front toe grooves describe a carved collectible.
    for foot in feet:
        for xx in [-.28,.28]:
            points=[(xx,-.91+k*.055,math.sqrt(max(.01,1-xx*xx-(-.91+k*.055)**2))+.025) for k in range(14)]
            line('Carved webbed toe',points,.018,mat('#a56832'),foot)

initial=[-2,-1.08,-.14,2.44];final=[-3.54,-2.62,-1.70,2.44]
beats=[(30,72),(82,126),(136,183)]
def stance(f,j,side):
    if j==3:return initial[j]+side*.126*1.49,0
    a,b=beats[j];cycles=[3,4,5][j]
    u=max(0,min(cycles,(f-a)/(b-a)*cycles))
    dist=(final[j]-initial[j])/cycles
    if u>=cycles:return final[j]+side*.126*birds[j][0].scale.x,0
    step=int(u);phase=u-step
    u2=max(0,min(1,(phase-(.055 if side<0 else .555))/.385))
    return initial[j]+dist*(step+u2*u2*(3-2*u2))+side*.126*birds[j][0].scale.x,.081*sin(pi*u2)
def xpos(f,j):return (stance(f,j,-1)[0]+stance(f,j,1)[0])/2
# Quasistatic breakaway under load followed by a damped, inertia-limited rotation.
# Positive angle lowers the right side. First contact with a stop halts angular travel.
limit=radians(9.65);angle=limit;omega=0;angles=[];contact=None
for f in range(1,289):
    torque=sum(xpos(f,j) for j in range(3))+3.02*2.44
    for sub in range(8):
        omega+=(torque*1.7-omega*1.65)/(24*8)
        angle+=omega/(24*8)
        if angle>=limit:angle=limit;omega=min(0,omega)
        if angle<=-limit:
            angle=-limit;omega=max(0,omega)
            if contact is None:contact=f
    angles.append(angle)
assert contact and contact>150
# The bell striker is placed from the exact rigid transform of the head at the upper stop.
p=Vector((2.44,-.02,.09+1.49*(.95+.302)))
from mathutils import Matrix
crown=Vector((0,0,.96)) + Matrix.Rotation(-limit,3,'Y')@p
bellz=crown.z+.29
bellshape((crown.x,-.02,bellz))
bar('Bell hanger',(crown.x,-.02,bellz+.31),(crown.x,-.02,4.11),.038,navy)
bar('Hanger link',(crown.x,-.02,4.11),(2.46,-.02,4.11),.045,post)
striker=root('Hinged bell striker',(crown.x,-.02,bellz+.16))
bar('Striker stem',(0,0,0),(0,0,-.36),.024,navy,striker)
ball('Brass clapper',(0,0,-.37),(.084,.084,.080),copper,striker)
for f,angle in enumerate(angles,1):
    beam.rotation_euler.y=angle;key(beam,'rotation_euler',f)
    for j,(rig,body,feet,flips,eyes) in enumerate(birds):
        sca=rig.scale.x;center=xpos(f,j);rig.location=(center,0,.09)
        headjoint=headjoints[j]
        headjoint.rotation_euler.x=(-.15*(ramp(f,7,20)-ramp(f,43,63))) if j==3 else .055*sin((f+13*j)*.13)*(ramp(f,20,34)-ramp(f,178,193))
        headjoint.rotation_euler.z=(-.28*(ramp(f,38,61)-ramp(f,166,191))) if j==3 else (.10*(j-1)*(ramp(f,15,32)-ramp(f,80+j*30,103+j*30)))
        if j==3:headjoint.rotation_euler.x+=.16*sin(pi*ramp(f,contact+20,contact+50))
        else:headjoint.rotation_euler.x+=.10*sin(pi*ramp(f,contact+8+j*4,contact+30+j*4))
        key(headjoint,'rotation_euler',f)

        key(rig,'location',f);lift=0
        for side,sole in zip([-1,1],feet):
            x,h=stance(f,j,side);sole.location=((x-center)/sca,-.07,.044+h/sca);key(sole,'location',f);lift+=h
        body.location.z=lift*.18
        body.rotation_euler.y=.038*sin(f*.49+j)*min(1,lift/.04)
        key(body,'location',f);key(body,'rotation_euler',f)
        # The captain looks up and reaches, then watches the three volunteers.
        ask=(ramp(f,7,20)-ramp(f,43,63)) if j==3 else 0
        for ii,e in enumerate(eyes):
            e.location.z=.972+.048*(ask if j==3 else .36*(ramp(f,15,31)-ramp(f,51,66)))
            e.location.x=(-1 if ii==0 else 1)*.113+(.022 if j<3 else -.019)*(ramp(f,27,47)-ramp(f,180,199))
            key(e,'location',f)
        for side,fl in zip([-1,1],flips):
            celebrate=ramp(f,contact+4+j,contact+17+j)
            fl.rotation_euler.y=-side*(.10+(2.35*ask if side==1 else .15*ask)+.28*lift/.081+celebrate*(.88+.21*sin((f-contact)*.16+j)))
            key(fl,'rotation_euler',f)
        for e in eyes:
            blink=max(0,1-abs(f-(contact+3+j*2))/4)
            e.scale.z=.048*(1-.83*blink);key(e,'scale',f)
    elapsed=(f-contact)/24
    striker.rotation_euler.y=0 if elapsed<0 else .53*math.exp(-2.2*elapsed)*sin(13*elapsed)
    key(striker,'rotation_euler',f)
(D/'motion.json').write_text(json.dumps(dict(clapper_contact_frame=contact,contact_seconds=(contact-1)/24,angular_stop_degrees=9.65,relative_masses=[1,1,1,3.02],initial_positions=initial,final_positions=final,angle_degrees=[round(math.degrees(a),5) for a in angles]),indent=2))
light('Low polar sun','AREA',(-4,-4,7),850,'#ffe2bf',5,(0,0,1.3))
light('Glacier fill','AREA',(3,-2,5),570,'#c9f5ff',4,(0,0,1))
light('Pink rim on feathers','AREA',(-1,3,5),720,'#ffd9c6',4,(0,0,1.4))
cam((1.1,-14,4.35),(0,0,1.94),9.4)

# Tightly scaled grain and paint variation explain the miniature's material.
surface_detail(cedar,12,(.12,8,5),'#8e442e','#b66d43',.18,.006)
surface_detail(copper,160,(1,1,1),'#bc904e','#ddbc78',.055,.0009)
surface_detail(snow,100,(1,1,1),'#d7e4df','#f0f3df',.10,.0015)
for c in ['#293d4d','#34465c','#373d54','#213b4f']:
    m=mat(c);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.39
    surface_detail(m,75,(2,2,.18),c,'#385565',.13,.0022)
surface_detail(mat('#f7e7be'),115,(1,1,.26),'#e3d6b1','#fcf0cb',.13,.0018)

# Film-private final construction batch, run before the original builder saves.
_counter_final = D/'source-r3'/'final_geometry.py'
if D.name == 'one-counterweight-short' and _counter_final.exists():
    exec(compile(_counter_final.read_text(), str(_counter_final), 'exec'))
