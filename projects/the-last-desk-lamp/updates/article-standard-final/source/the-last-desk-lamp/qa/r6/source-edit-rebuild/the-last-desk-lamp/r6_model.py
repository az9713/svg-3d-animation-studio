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
# Continuous intersegment furrows run over the dorsal surface, not just its sides.
# Broad proximal segments graduate toward the pointed terminal; their scalloped
# anterior boundaries describe nested flexible cuticle without separate torus rings.
anchors=[(-.015,.077),(.035,.104),(.071,.116),(.094,.108),(.108,.093),(.143,.110),(.163,.098),(.176,.084),(.209,.096),(.226,.084),(.239,.071),(.267,.079),(.283,.066),(.296,.054),(.322,.061),(.339,.047),(.352,.036),(.378,.039),(.397,.026),(.423,.010),(.438,.001)]
profile=[]
for i in range(len(anchors)-1):
    ya,ra=anchors[i];yb,rb=anchors[i+1]
    for n in range(5):
        t=n/5;u=t*t*(3-2*t);profile.append((ya+(yb-ya)*t,ra+(rb-ra)*u,ra+(rb-ra)*u))
profile.append((.438,.001,.0015))
vs=[]
for y,rx,rz in profile:
    for j in range(40):
        a=2*pi*j/40;dorsal=max(0,sin(a));t=(y+.015)/.453
        vs.append((rx*.90*cos(a),y*.86-.012*dorsal*abs(cos(a)),.162-.019*t+rz*.84*sin(a)))
fs=[(i*40+j,i*40+(j+1)%40,(i+1)*40+(j+1)%40,(i+1)*40+j) for i in range(len(profile)-1) for j in range(40)]
fs.extend([tuple(reversed(range(40))),tuple((len(profile)-1)*40+j for j in range(40))])
me=bpy.data.meshes.new('Segmented continuous abdomen');me.from_pydata(vs,[],fs);me.update()
abd=bpy.data.objects.new('Tapered six-segment velvet abdomen',me);sc.collection.objects.link(abd);place(abd,abd.name,(0,0,0),bodymat,body);smooth(abd)
me.materials.append(mat('#397b73',0,.76));me.materials.append(fur)
for poly in me.polygons:
    band=poly.index//40
    poly.material_index=1 if (band//8)%2==0 else 2
abd['construction']='One closed abdomen; graduated dorsal/ventral intersegment furrows sculpted in mesh, no applied boundary wires'
neck=root('Head turn toward the opposite leaf',(0,-.216,.210),body)
face=ball('Shaped shallow facial mask',(0,-.073,.007),(.092,.066,.069),fur,neck)
for v in face.data.vertices:
    x,y,z=v.co
    # Broad cheekbones, a compact raised brow, and a narrowing chin; the front
    # surface is hollowed at the two embedded eye bases rather than a flat disc.
    v.co.x*=.62+.34*sin(pi*(z+1)/2)+.10*max(0,z)
    front=max(0,-y)
    sockets=sum(math.exp(-((x-s*.72)**2/.085+(z-.38)**2/.12)) for s in [-1,1])
    v.co.y+=front*(.15*sockets-.10*max(0,z)-.06*(1-abs(x)))
    v.co.z-=.14*front*max(0,-z)
# Paired forward palps frame the mask rather than an exposed ball head.
for side in [-1,1]:
    palp=ball('Integrated tapered facial palp',(side*.020,-.126,-.020),(.020,.031,.043),fur,neck)
    for v in palp.data.vertices:
        t=(v.co.z+1)/2;v.co.x*=.16+.84*t**.6
        v.co.x+=side*.19*(1-t);v.co.y-=.20*(1-t)**1.3
for side in [-1,1]:
    ball('Compound eye',(side*.062,-.108,.036),(.023,.024,.026),black,neck)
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
    swept_tube('Organic scape collar '+str(side),[(0,.015,-.018),(side*.002,.007,-.005),(side*.006,-.009,.023),(side*.011,-.019,.049)],[.021,.019,.014,.0108],ant,fur,flatten=.72)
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
    axis=Vector((end[0]-start[0],end[1]-start[1]));axis.normalize();lateral=Vector((axis.y,-axis.x))
    for layer in [0,1]:
        for i in range(N+1):
            t=i/N;cx=start[0]+(end[0]-start[0])*t;cy=start[1]+(end[1]-start[1])*t
            w=width*(.43+.70*sin(pi*t))*(1-t)**.85+.00015
            for j in range(M+1):
                q=-1+2*j/M;x=cx+lateral.x*w*q;y=cy+lateral.y*w*q
                z=.207+.112*max(.001,1-(x/.155)**2-((y+.102)/.208)**2)**.5
                # Buried common roots emerge into a low keel; rims and tips
                # thin continuously rather than tracing thick parallel plates.
                relief=thickness*(1-q*q)*sin(pi*t)**.85-.009*(1-t)**2
                edge=.0012*(1-t)**1.5
                z+=relief if not layer else min(relief-edge,-.002*(1-t))
                z-=.010*t*t
                verts.append((x,y,z))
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
mantle('Central swept cream neck mantle',(0,-.255),(0,-.045),.056,.015,fur)
for side in [-1,1]:
    mantle('Swept pointed shoulder mantle '+str(side),(side*.020,-.235),(side*.167,-.086),.038,.010,fur)
    mantle('Lateral long silk skirt '+str(side),(side*.050,-.110),(side*.124,.085),.029,.008,fur)
    mantle('Anterior collar side point '+str(side),(side*.023,-.250),(side*.132,-.166),.024,.010,fur)
mantle('Single teal dorsal saddle',(0,-.125),(0,.065),.058,.012,mat('#397b73',0,.78))
# A few narrow terminal wisps start inside the main masses.
for side in [-1,1]:
    silk_tuft('Rooted narrow cheek terminal',(side*.105,-.176,.267),(side*.071,.060,-.016),.013,body)
    silk_tuft('Rooted narrow flank terminal',(side*.075,.010,.258),(side*.029,.090,-.030),.012,body)

# Coxa, full femur, slim gently bowed tibia, flexible ankle and four-part tarsus.
def shaped_segment(name,radius,profile,parent):
    points=[(0,-.006*sin(pi*t),t-.5) for t,w in profile]
    obj=swept_tube(name,points,[radius*w for t,w in profile],parent,bodymat,flatten=.86)
    obj['rest_length']=1.0
    return obj
legs=[];leg_condyles={}
for side in [-1,1]:
    for k,(root_y,foot_x,foot_y) in enumerate([(-.225,.325,-.420),(-.110,.390,-.035),(.018,.350,.315)]):
        socket=Vector((side*.116,root_y,.174));foot=Vector((side*foot_x,foot_y,.006))
        coxa=ball(['Fore','Middle','Hind'][k]+' leg coxa '+str(side),socket,(.029,.035,.030),bodymat,moth)
        for v in coxa.data.vertices:
            v.co.x*=.76+.24*(v.co.x*side+1)/2
            v.co.y+=side*.12*v.co.x*(1-v.co.z*v.co.z)
        femur=shaped_segment('Articulated femur '+str((side,k)),.025,[(0,.60),(.08,.78),(.23,.96),(.48,.88),(.72,.68),(.91,.51),(1,.46)],moth)
        tibia=shaped_segment('Articulated tibia '+str((side,k)),.012,[(0,.91),(.09,.98),(.25,.86),(.52,.68),(.80,.49),(1,.41)],moth)
        knee=ball('Living femorotibial condyle '+str((side,k)),(0,0,0),(.012,.0105,.013),bodymat,moth)
        leg_condyles[(side,k)]=knee
        # The same six contact anchors and same fixed parent preserve page support.
        toe_dir=Vector((side*[.72,.92,.65][k],[-.70,-.12,.76][k],0)).normalized()
        # Four articulated cuticular lobes on one continuous flexed tarsus.
        # Size and original plantar anchor are retained; dedicated macro views
        # expose the natural small form instead of enlarging it for the camera.
        knots=[(0,.009),(.12,.0085),(.23,.0060),(.29,.0069),(.40,.0064),(.48,.0048),(.55,.0057),(.66,.0051),(.73,.0037),(.80,.0044),(.90,.0038),(1,.0028)]
        toe_points=[];toe_radii=[]
        for a,b in zip(knots,knots[1:]):
            for n in range(3):
                u=n/3;t=a[0]+(b[0]-a[0])*u;r=a[1]+(b[1]-a[1])*(u*u*(3-2*u))
                toe_points.append(foot+toe_dir*(.055*t)+Vector((0,0,.0015*sin(pi*t))));toe_radii.append(r)
        toe_points.append(foot+toe_dir*.055);toe_radii.append(.0028)
        tarsus=swept_tube('Planted tarsus '+str((side,k)),toe_points,toe_radii,moth,bodymat)
        sole_offset=-.003-min(v.co.z for v in tarsus.data.vertices)
        for v in tarsus.data.vertices:v.co.z+=sole_offset
        tarsus['construction']='Four graduated flexion lobes joined by narrower continuous cuticle; fixed original sole contact'
        for branch in [-1,1]:
            end=toe_points[-1];lateral=Vector((-toe_dir.y,toe_dir.x,0))*branch
            controls=[end,end+toe_dir*.006+lateral*.007+Vector((0,0,.004)),end+toe_dir*.013+lateral*.007+Vector((0,0,-.003)),end+toe_dir*.012+lateral*.0045+Vector((0,0,-.0078))]
            swept_tube('Paired terminal tarsal grip '+str((side,k)),[cubic(*controls,n/12) for n in range(13)],[.0030*(1-n/12)**.8+.0002 for n in range(13)],moth,bodymat)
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
    saddle_points=[(side*x,y,silk_camber(side*x,y)+z) for x,y,z in [(-.028,-.012,-.016),(.005,-.008,.009),(.045,.0,.012),(.098,.008,.005),(.155,.015,.0002),(.195,.020,0)]]
    saddle=swept_tube('Organic thorax to membrane root saddle '+str(side),saddle_points,[.027,.043,.042,.030,.014,.001],wr,fur,flatten=.31)
    saddle['construction_union']='Adjacent thorax/root/membrane organic saddle only; tapered outer tip blends into membrane, no remote contact exemption'
    for j in range(2):
        covert=silk_tuft('Broad rooted wing tegula',(side*(.006+j*.018),-.035+j*.055,.004),(side*(.155-j*.032),-.018+j*.070,-.002),.026-j*.006,wr)
        for vertex in covert.data.vertices:vertex.co.z=vertex.co.z*.48+silk_camber(vertex.co.x,vertex.co.y)
        covert['construction']='Low tegular lap covers broad root saddle, with buried basal region and membrane-tapered edge'
    # Branches follow the swept forewing and broad hind fan, rather than straight
    # spokes that leave the narrow waist and truncate to capsule-like root stubs.
    vein_routes=[[(.025,-.018),(.24,-.02),(.48,-.32),(.70,-.43)],[(.025,-.018),(.28,-.02),(.70,-.28),(1.02,-.32)],[(.025,-.018),(.28,-.02),(.65,.0),(.86,.0)],[(.055,.035),(.22,.08),(.40,.20),(.59,.28)],[(.055,.035),(.24,.11),(.49,.30),(.63,.45)],[(.055,.035),(.23,.14),(.34,.38),(.37,.60)]]
    for k,controls in enumerate(vein_routes):
        pts=[]
        for j in range(128):
            t=j/127;p=cubic(*controls,t);src=Vector((4+p.x/.0081,47-p.y/.0081))
            # A vein remains inside the actual membrane, including its width.
            # The short edge fringe is separately authored below.
            supported=all(inside(src+Vector(offset),outlines[0]) or inside(src+Vector(offset),outlines[7]) for offset in [(0,0),(1.0,0),(-1.0,0),(0,1.0),(0,-1.0)])
            if not supported:
                if pts:break
                continue
            x=side*(src.x-4)*.0081;y=(47-src.y)*.0081;pts.append((x,y,silk_camber(x,y)))
        if len(pts)>2:
            radii=[([.0042,.0034,.0048,.0044,.0035,.0030][k])*(1-j/(len(pts)-1))**.8+.00012 for j in range(len(pts))]
            pts=[(x,y,z+r*.30) for (x,y,z),r in zip(pts,radii)]
            vein=swept_tube('Contour-hosted root silk vein',pts,radii,wr,leaf,flatten=.45)
            vein['attachment']='Native tapered flattened vein section crosses membrane surface along its length; lower section deliberately embedded, ends taper into cuticle'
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
        leg_condyles[(side,k)].location=knee;key(leg_condyles[(side,k)],'location',f)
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
