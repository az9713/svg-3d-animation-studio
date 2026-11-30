"""Film-local living silk anatomy, conforming SVG pigment, and supported acting."""
from mathutils import geometry
moth=root('Atlas silkmoth',(.95,.85,.1505),book)
body=root('Living thorax weight shift',(0,0,0),moth)
bodymat=mat('#71604b',0,.76);fur=mat('#e8d6a7',0,.83);black=mat('#252536',0,.27)
fur.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.48
thorax=ball('Continuous silk thorax',(0,-.102,.207),(.145,.190,.112),fur,body)
for v in thorax.data.vertices:
    v.co.x*=1-.12*max(0,-v.co.y)
    v.co.z+=.06*(1-v.co.y*v.co.y)*v.co.x*v.co.x
# One continuous abdomen with muscular base and six modulated segment transitions.
profile=[(-.005,.093,.085),(.040,.120,.105),(.092,.126,.112),(.104,.116,.104),(.153,.120,.106),(.166,.109,.097),(.210,.110,.098),(.225,.096,.087),(.266,.094,.084),(.280,.080,.074),(.318,.075,.069),(.333,.060,.059),(.367,.052,.049),(.384,.037,.037),(.412,.021,.024),(.432,.0015,.006)]
vs=[(rx*.90*cos(2*pi*j/40),y*.86,.162+rz*.84*sin(2*pi*j/40)) for y,rx,rz in profile for j in range(40)]
fs=[(i*40+j,i*40+(j+1)%40,(i+1)*40+(j+1)%40,(i+1)*40+j) for i in range(len(profile)-1) for j in range(40)]
fs.extend([tuple(reversed(range(40))),tuple((len(profile)-1)*40+j for j in range(40))])
me=bpy.data.meshes.new('Segmented continuous abdomen');me.from_pydata(vs,[],fs);me.update()
abd=bpy.data.objects.new('Tapered six-segment velvet abdomen',me);sc.collection.objects.link(abd);place(abd,abd.name,(0,0,0),bodymat,body);smooth(abd)
me.materials.append(mat('#397b73',0,.76));me.materials.append(fur)
for poly in me.polygons:
    band=poly.index//40
    poly.material_index=1 if band%4<2 else 2
for yy,rx,rz in profile[1:14:2]:
    line('Abdominal dorsal silk boundary',[(rx*.90*.92*cos(t),yy*.86-.003,.162+rz*.84*.98*sin(t)) for t in [pi*.18+j*pi*.64/15 for j in range(16)]],.0028,fur,body)
neck=root('Head turn toward the opposite leaf',(0,-.216,.210),body)
face=ball('Shaped shallow facial mask',(0,-.073,.007),(.092,.066,.069),fur,neck)
for v in face.data.vertices:
    v.co.x*=.86+.14*v.co.z
    v.co.y+=.13*(1-v.co.z*v.co.z)*v.co.x*v.co.x
    v.co.z-=.09*max(0,-v.co.y)
# Paired forward palps frame the mask rather than an exposed ball head.
for side in [-1,1]:
    palp=ball('Integrated tapered facial palp',(side*.021,-.124,-.022),(.021,.036,.038),fur,neck)
    for v in palp.data.vertices:v.co.x*=.55+.45*(v.co.z+1)/2
for side in [-1,1]:
    ball('Compound eye',(side*.066,-.108,.036),(.023,.024,.026),black,neck)
    ball('Eye glint',(side*.070,-.130,.045),(.004,.003,.004),pale,neck)
# R4: sculpted, overlapping silk masses and an articulated tapered support skeleton.
def swept_tube(name,points,radii,parent,material,flatten=1):
    points=[Vector(p) for p in points];verts=[];rings=12;frame_u=None
    for i,(c,r) in enumerate(zip(points,radii)):
        tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        if frame_u is None:
            reference=Vector((0,1,0)) if abs(tangent.z)>.8 else Vector((0,0,1))
            u=tangent.cross(reference).normalized()
        else:
            u=(frame_u-tangent*frame_u.dot(tangent)).normalized()
        frame_u=u.copy();v=tangent.cross(u).normalized()
        verts.extend(c+u*cos(j*2*pi/rings)*r+v*sin(j*2*pi/rings)*r*flatten for j in range(rings))
    faces=[(i*rings+j,i*rings+(j+1)%rings,(i+1)*rings+(j+1)%rings,(i+1)*rings+j) for i in range(len(points)-1) for j in range(rings)]
    faces.extend([tuple(reversed(range(rings))),tuple((len(points)-1)*rings+j for j in range(rings))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);sc.collection.objects.link(obj);place(obj,name,(0,0,0),material,parent);smooth(obj)
    return obj

def cubic(a,b,c,d,t):return (1-t)**3*Vector(a)+3*(1-t)**2*t*Vector(b)+3*(1-t)*t*t*Vector(c)+t**3*Vector(d)

antennas=[]
for side in [-1,1]:
    ant=root('Rooted comb antenna '+str(side),(side*.052,-.110,.076),neck);antennas.append(ant)
    # Curved scape, then a single tapering rachis that rises above the eye line.
    controls=[(0,.010,-.010),(side*.045,-.070,.140),(side*.120,-.095,.285),(side*.230,-.100,.320)]
    pts=[cubic(*controls,j/28) for j in range(29)]
    swept_tube('Curved living antennal scape and rachis',pts,[.012*(1-j/28)**.75+.0012 for j in range(29)],ant,bodymat)
    for j in range(3,25,2):
        t=j/28;a=pts[j];tangent=(pts[j+1]-pts[j-1]).normalized()
        lateral=Vector((-side*.62,-.10,.78)).normalized()
        length=.083*sin(pi*t)**.8*(1-.32*t)
        for direction in [-1,1]:
            # Broad lower fronds curl forward; upper fronds shorten into the rachis tip.
            end=a+lateral*direction*length+tangent*(.015+.026*t)+Vector((0,0,.012))
            b=a+lateral*direction*length*.38-tangent*.013
            c=end-tangent*.028+Vector((0,0,.004))
            branch=[cubic(a,b,c,end,k/10) for k in range(11)]
            swept_tube('Graduated curved silk antennal frond',branch,[.0058*sin(pi*k/10)**.7+.0018*(1-k/10)+.0003 for k in range(11)],ant,fur,flatten=.55)

def silk_tuft(name,a,vector,width,parent,material=fur):
    a=Vector(a);vector=Vector(vector);axis=vector.normalized();u=axis.cross(Vector((0,0,1)))
    if u.length<.01:u=axis.cross(Vector((0,1,0)))
    u.normalize();v=axis.cross(u).normalized();verts=[]
    profile=[(0,.65),(.12,.92),(.30,1),(.50,.88),(.70,.63),(.88,.30),(1,.015)]
    for t,w in profile:
        c=a+vector*t+Vector((0,0,.012*sin(pi*t)))
        for j in range(12):verts.append(c+u*cos(j*pi/6)*width*w+v*sin(j*pi/6)*width*w*.38)
    faces=[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(len(profile)-1) for j in range(12)]
    faces.extend([tuple(reversed(range(12))),tuple((len(profile)-1)*12+j for j in range(12))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);sc.collection.objects.link(obj);place(obj,name,(0,0,0),material,parent);smooth(obj);return obj

# Seven large flowing mantle masses. Each is a broad low shell tapering to a tip,
# with a transverse ridge and embedded basal region, never repeated swollen pills.
def mantle(name,start,end,width,thickness,material):
    verts=[];N=22;M=12
    for layer in [0,1]:
        for i in range(N+1):
            t=i/N;cx=start[0]+(end[0]-start[0])*t;cy=start[1]+(end[1]-start[1])*t
            w=width*(.60+.65*sin(pi*t))*(1-t)**.55+.0003
            for j in range(M+1):
                q=-1+2*j/M;x=cx+w*q
                # Common dorsal envelope makes the bases flow into one organism.
                z=.207+.112*max(.02,1-(x/.155)**2-((cy+.102)/.208)**2)**.5
                z+=thickness*(1-q*q)*sin(pi*(.12+.88*t))-.008*(1-t)-(.008 if layer else 0)
                z-=.025*t*t
                verts.append((x,cy,z))
    stride=M+1;count=(N+1)*stride;faces=[]
    for layer in [0,1]:
        off=layer*count
        for i in range(N):
            for j in range(M):
                f=(off+i*stride+j,off+i*stride+j+1,off+(i+1)*stride+j+1,off+(i+1)*stride+j)
                faces.append(f if layer==0 else tuple(reversed(f)))
    boundary=list(range(stride))+[i*stride+M for i in range(1,N+1)]+[N*stride+j for j in range(M-1,-1,-1)]+[i*stride for i in range(N-1,0,-1)]
    faces.extend((a,b,b+count,a+count) for a,b in zip(boundary,boundary[1:]+boundary[:1]))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);place(o,name,(0,0,0),material,body);smooth(o)
    o['construction']='Low flowing mantle shell, buried base, tapered terminal; shared thoracic envelope'
    return o
mantle('Central swept cream neck mantle',(0,-.255),(0,-.035),.065,.020,fur)
for side in [-1,1]:
    mantle('Swept pointed shoulder mantle '+str(side),(side*.030,-.235),(side*.175,-.067),.047,.011,fur)
    mantle('Lateral long silk skirt '+str(side),(side*.055,-.075),(side*.135,.172),.041,.009,fur)
    mantle('Anterior collar side point '+str(side),(side*.032,-.255),(side*.155,-.147),.030,.012,fur)
mantle('Single teal dorsal saddle',(0,-.137),(0,.131),.069,.019,mat('#397b73',0,.78))
# A few narrow terminal wisps start inside the main masses.
for side in [-1,1]:
    silk_tuft('Rooted narrow cheek terminal',(side*.105,-.176,.267),(side*.071,.060,-.016),.013,body)
    silk_tuft('Rooted narrow flank terminal',(side*.105,.068,.243),(side*.029,.101,-.040),.012,body)

# Coxa, full femur, slim gently bowed tibia, flexible ankle and four-part tarsus.
def shaped_segment(name,radius,profile,parent):
    points=[(0,-.006*sin(pi*t),t-.5) for t,w in profile]
    obj=swept_tube(name,points,[radius*w for t,w in profile],parent,bodymat,flatten=.86)
    obj['rest_length']=1.0
    return obj
legs=[]
for side in [-1,1]:
    for k,(root_y,foot_x,foot_y) in enumerate([(-.225,.325,-.420),(-.110,.390,-.035),(.018,.350,.315)]):
        socket=Vector((side*.116,root_y,.174));foot=Vector((side*foot_x,foot_y,.006))
        coxa=ball(['Fore','Middle','Hind'][k]+' leg coxa '+str(side),socket,(.029,.035,.030),bodymat,moth)
        femur=shaped_segment('Articulated femur '+str((side,k)),.025,[(0,.55),(.08,.79),(.23,1),(.48,.94),(.72,.70),(.91,.49),(1,.46)],moth)
        tibia=shaped_segment('Articulated tibia '+str((side,k)),.012,[(0,.90),(.09,1),(.25,.82),(.52,.63),(.80,.48),(1,.38)],moth)
        knee=ball('Living femorotibial condyle '+str((side,k)),(0,0,.49),(.012,.011,.018),bodymat,femur)
        # The same six contact anchors and same fixed parent preserve page support.
        toe_dir=Vector((side*[.72,.92,.65][k],[-.70,-.12,.76][k],0)).normalized()
        toe_points=[foot+toe_dir*t for t in [0,.016,.031,.046,.055]]
        tarsus=line('Planted tarsus '+str((side,k)),toe_points,.009,bodymat,moth)
        for point,radius in zip(tarsus.data.splines[0].points,[1,.85,.67,.49,.34]):point.radius=radius
        for branch in [-1,1]:
            end=toe_points[-1];lateral=Vector((-toe_dir.y,toe_dir.x,0))*branch
            swept_tube('Paired terminal tarsal grip '+str((side,k)),[end+Vector((0,0,.001)),end+toe_dir*.008+lateral*.004+Vector((0,0,.002)),end+toe_dir*.013+lateral*.005+Vector((0,0,-.001))],[.0037,.0027,.0012],moth,bodymat)
        ankle=foot+Vector((-side*.014,.020,.017))
        swept_tube('Flexed anatomical ankle '+str((side,k)),[ankle,foot+Vector((-side*.006,.009,.009)),foot],[.0055,.0065,.0085],moth,bodymat)
        legs.append((side,k,socket,foot,coxa,femur,tibia,tarsus))

def fit_segment(obj,a,b):
    delta=b-a;obj.location=(a+b)/2;obj.rotation_mode='QUATERNION';q=delta.to_track_quat('Z','Y')
    if q.dot(obj.rotation_quaternion)<0:q.negate()
    obj.rotation_quaternion=q;obj.scale.z=delta.length/obj['rest_length']

def bezier_outline(part):
    result=[]
    for segment in part['segments']:
        a,b,c,d=[Vector(v) for v in segment]
        for j in range(18):
            t=j/18;result.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
    return result
def inside(point,poly):
    x,y=point;hit=False
    for i,a in enumerate(poly):
        b=poly[(i+1)%len(poly)]
        if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:hit=not hit
    return hit
def silk_camber(x,y):
    span=max(0,min(1,abs(x)/1.10))
    return .070*sin(pi*span)*max(.22,1-(y/.82)**2)+.018*sin(pi*span)*(y+.10)+.012*sin(2*pi*span)*(y/.8)
outlines=[bezier_outline(part) for part in parts]
wings=[]
for side in [-1,1]:
    wr=root('Left wing hinge' if side<0 else 'Right wing hinge',(side*.092,-.080,.236),body);wings.append(wr)
    points=[];edges=[]
    for outline in outlines:
        start=len(points);points.extend([Vector((side*(v.x-4)*.0081,(47-v.y)*.0081)) for v in outline])
        edges.extend((start+j,start+(j+1)%len(outline)) for j in range(len(outline)))
    for xx in range(1,40):
        for yy in range(-24,31):
            src=Vector((4+xx*.026/.0081,47-yy*.026/.0081))
            if inside(src,outlines[0]) or inside(src,outlines[7]):points.append(Vector((side*xx*.026,yy*.026)))
    vv,ee,ff,*_=geometry.delaunay_2d_cdt(points,edges,[],0,1e-6)
    faces=[];assign=[]
    for face in ff:
        c=sum((vv[i] for i in face),Vector((0,0)))/len(face);src=Vector((abs(c.x)/.0081+4,47-c.y/.0081));color=None
        for index,outline in enumerate(outlines):
            if inside(src,outline):color=index
        if color is not None and (inside(src,outlines[0]) or inside(src,outlines[7])):faces.append(tuple(face));assign.append(color)
    me=bpy.data.meshes.new('Conforming SVG silk membrane');me.from_pydata([(v.x,v.y,silk_camber(v.x,v.y)) for v in vv],[],faces);me.update()
    membrane=bpy.data.objects.new('Continuous cambered SVG pigment membrane '+str(side),me);sc.collection.objects.link(membrane);place(membrane,membrane.name,(0,0,0),parent=wr)
    for part in parts:
        material=mat(part['color']);shader=material.node_tree.nodes['Principled BSDF'];shader.inputs['Roughness'].default_value=.64;shader.inputs['Sheen Weight'].default_value=.38;me.materials.append(material)
    for face,index in zip(me.polygons,assign):face.material_index=index;face.use_smooth=True
    # Remove numerical slivers at intersecting pigment boundaries; use analytic
    # smooth surface normals so tiny constrained triangles cannot make foil dents.
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    for v in bm.verts:v.co.z=0
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000008)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000004)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.018],cuts=3,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    for v in bm.verts:v.co.z=silk_camber(v.co.x,v.co.y)
    bm.to_mesh(me);bm.free();me.update()
    normals=[]
    for v in me.vertices:
        x,y=v.co.x,v.co.y;eps=.0001
        nx=-(silk_camber(x+eps,y)-silk_camber(x-eps,y))/(2*eps)
        ny=-(silk_camber(x,y+eps)-silk_camber(x,y-eps))/(2*eps)
        normals.append(Vector((nx,ny,1)).normalized())
    me.normals_split_custom_set_from_vertices(normals)
    solid=membrane.modifiers.new('Silk membrane true thickness','SOLIDIFY');solid.thickness=.006;solid.offset=-1
    membrane['svg_source']='design.svg';membrane['construction']='Conforming face regions on one cambered surface; no stacked pigment geometry';membrane['svg_region_names']=[p['name'] for p in parts]
    for j in range(2):
        covert=silk_tuft('Broad rooted wing tegula',(side*(.006+j*.022),-.04+j*.067,.006),(side*(.125-j*.019),.027,.001),.028-j*.005,wr)
        for vertex in covert.data.vertices:vertex.co.z+=silk_camber(vertex.co.x,vertex.co.y)
    for k,(ex,ey) in enumerate([(85,95),(119,80),(137,58),(69,11),(80,-5),(48,-25)]):
        pts=[]
        for j in range(128):
            t=j/127;src=Vector((8+(ex-8)*t,46+(ey-46)*t))
            # A vein remains inside the actual membrane, including its width.
            # The short edge fringe is separately authored below.
            supported=all(inside(src+Vector(offset),outlines[0]) or inside(src+Vector(offset),outlines[7]) for offset in [(0,0),(.55,0),(-.55,0),(0,.55),(0,-.55)])
            if not supported:
                if pts:break
                continue
            x=side*(src.x-4)*.0081;y=(47-src.y)*.0081;pts.append((x,y,silk_camber(x,y)+.0015))
        if len(pts)>2:
            vein=line('Contour-hosted root silk vein',pts,.0018,leaf,wr)
            vein['attachment']='Each center/width support sample inside authored forewing or hindwing contour; edge inset .00445'
    for index in [0,7]:
        outline=outlines[index]
        for j in range(0,len(outline),3):
            src=outline[j];v=Vector((side*(src.x-4)*.0081,(47-src.y)*.0081,0))
            if abs(v.x)<.22 or inside(src,outlines[7 if index==0 else 0]):continue
            nxt=outline[(j+1)%len(outline)];tangent=Vector((side*(nxt.x-src.x),-(nxt.y-src.y),0)).normalized();normal=Vector((-tangent.y,tangent.x,0))
            if normal.dot(v)<0:normal=-normal
            a=v+Vector((0,0,silk_camber(v.x,v.y)));b=a+normal*(.012+.004*sin(j*2));line('Directional silk edge fringe',[a,b],.0018,fur,wr)
# Fixed material lengths: analytic two-link IK, with authored pole direction.
leg_rest={}
for side,k,socket,foot,coxa,femur,tibia,tarsus in legs:
    knee=socket+Vector((side*[.101,.137,.105][k],[-.086,.012,.107][k],[-.028,-.042,-.031][k]))
    ankle=foot+Vector((-side*.014,.020,.017))
    leg_rest[(side,k)]=((knee-socket).length*1.06,(ankle-knee).length*1.10,knee.copy())

def solve_knee(hip,ankle,L1,L2,pole):
    axis=ankle-hip;d=axis.length;axis/=d
    assert abs(L1-L2)<d<L1+L2,('Unreachable fixed leg',d,L1,L2)
    a=(L1*L1-L2*L2+d*d)/(2*d)
    perpendicular=pole-hip-axis*(pole-hip).dot(axis);perpendicular.normalize()
    return hip+axis*a+perpendicular*max(0,L1*L1-a*a)**.5

# Curiosity, portrait pause, acknowledgment, asymmetric display, shade answer, hero hold.
for sample in range(575):
    f=1+sample/2
    portrait=ramp(f,22,55);transfer=ramp(f,83,116)
    a1=radians(82-12*portrait-13*transfer);a2=radians(26-5*portrait-7*transfer);x,y,z=base
    for arm,L,ang in zip(arms,[1.83,2.21],[a1,a2]):
        arm.location=(x,y,z);arm.rotation_euler.y=-ang;key(arm,'location',f);key(arm,'rotation_euler',f);x+=L*cos(ang);z+=L*sin(ang)
    answer=sin(pi*ramp(f,179,202));head.location=(x,y,z);head.rotation_euler.y=radians(12-29*portrait-10*transfer+4.3*answer);key(head,'location',f);key(head,'rotation_euler',f)
    acknowledge=ramp(f,117,135);recenter=ramp(f,185,217)
    neck.rotation_euler.z=radians(-6-25*portrait-37*acknowledge+44*recenter);neck.rotation_euler.x=radians(-8-8*portrait+21*acknowledge-8*recenter);key(neck,'rotation_euler',f)
    for side,wr,start,end in [(-1,wings[0],141,176),(1,wings[1],150,188)]:
        overshoot=sin(pi*ramp(f,end-5,end+18));wr.rotation_euler.y=-side*radians(70-64*ramp(f,start,end)-3.8*overshoot);wr.rotation_euler.z=radians(side*(1.8*ramp(f,start,end)-1.2*ramp(f,end,end+22)));key(wr,'rotation_euler',f)
    shift=.013*sin(pi*ramp(f,119,161))-.006*sin(pi*ramp(f,194,222));rise=.006*sin(pi*ramp(f,132,190));body.location=(shift,0,rise);key(body,'location',f)
    for side,ant in zip([-1,1],antennas):
        ant.rotation_euler.y=radians(side*(7*sin(pi*ramp(f,120,148))+3*sin(pi*ramp(f,195,221))));ant.rotation_euler.z=-neck.rotation_euler.z*.90+radians(side*4*sin(pi*ramp(f,127,156)));key(ant,'rotation_euler',f)
    for side,k,socket,foot,coxa,femur,tibia,tarsus in legs:
        hip=socket+Vector((shift,0,rise));ankle=foot+Vector((-side*.014,.020,.017));L1,L2,pole=leg_rest[(side,k)];knee=solve_knee(hip,ankle,L1,L2,pole);coxa.location=hip;key(coxa,'location',f)
        fit_segment(femur,hip,knee);fit_segment(tibia,knee,ankle)
        for ob in [femur,tibia]:
            for prop in ['location','rotation_quaternion','scale']:key(ob,prop,f)

# Sparse contact/handling marks, limited to the surfaces where they belong.
for start,length in [(-2.13,.12),(-1.62,.065),(-.84,.05),(.24,.08)]:
    line('Handled shade rim enamel wear',[(.551*cos(start+j*length/8),.551*sin(start+j*length/8),-.504+.002*sin(j)) for j in range(9)],.0028,brass,head)
for i in range(6):
    y=.28+i*.23
    line('Restrained gutter paper fiber',[(.074+j*.006,y+.012*sin(j+i),.149) for j in range(6)],.0009,leaf,book)

# True printed ink belongs to the actual paper surface, not floating solid bars.
exec(compile((D/'r5_flat_ink.py').read_text(),str(D/'r5_flat_ink.py'),'exec'))
