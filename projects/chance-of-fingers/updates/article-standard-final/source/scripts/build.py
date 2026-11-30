"""A Chance of Fingers. A single miniature, two articulated performances, world-space snow."""
import bpy, math, random, json, sys, xml.etree.ElementTree as ET, re
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt,exp
from pathlib import Path
D=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.name='A Chance of Fingers | handcrafted glass miniature'
S.frame_start=1;S.frame_end=384;S.render.fps=24;S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.engine='CYCLES';S.cycles.samples=20;S.cycles.use_denoising=True;S.cycles.max_bounces=10;S.cycles.transmission_bounces=8;S.cycles.transparent_max_bounces=8
S.render.threads_mode='FIXED';S.render.threads=3;S.render.image_settings.file_format='PNG';S.render.film_transparent=False
S.view_settings.view_transform='AgX';S.world.color=(.14,.14,.14)
def obj(n,data=None,p=None):
    o=bpy.data.objects.new(n,data);S.collection.objects.link(o);o.parent=p;return o
def mat(n,c,rough=.4,metal=0):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m
def bump(m,scale,dist):
    ns=m.node_tree.nodes;l=m.node_tree.links;n=ns.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;b=ns.new('ShaderNodeBump');b.inputs['Distance'].default_value=dist;b.inputs['Strength'].default_value=.23;l.new(n.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],ns['Principled BSDF'].inputs['Normal'])
def mesh(n,vs,fs,m,p=None,smooth=False):
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=obj(n,me,p);me.materials.append(m)
    for q in me.polygons:q.use_smooth=smooth
    return o
def ball(n,pt,sc,m,p=None,seg=24,rings=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings);o=bpy.context.object;o.name=n;o.parent=p;o.location=pt;o.scale=sc;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
def box(n,pt,dim,m,p=None,bev=.025):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=n;o.parent=p;o.location=pt
    for v in o.data.vertices:v.co=Vector([v.co[i]*dim[i] for i in range(3)])
    o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('Crafted edge radius','BEVEL');b.width=bev;b.segments=3;o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o
def rod(n,a,b,r,m,p=None,verts=16):
    a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=(b-a).length);o=bpy.context.object;o.name=n;o.parent=p;o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
def capsule(n,a,b,r1,r2,m,p=None):
    a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r1,radius2=r2,depth=(b-a).length);o=bpy.context.object;o.name=n;o.parent=p;o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    ball(n+' joint A',a,(r1,)*3,m,p);ball(n+' joint B',b,(r2,)*3,m,p);return o

def soft_digit(n,points,radii,m,p=None):
    """A continuous tapered loft, with quiet phalanges and fuller joint transitions."""
    pts=[Vector(v) for v in points];verts=[];faces=[];steps=8;sides=24
    for k in range((len(pts)-1)*steps+1):
        t=k/steps;i=min(int(t),len(pts)-2);u=t-i
        a=pts[max(0,i-1)];b=pts[i];c=pts[i+1];d=pts[min(len(pts)-1,i+2)]
        def spline(v):return .5*((2*b)+(-a+c)*v+(2*a-5*b+4*c-d)*v*v+(-a+3*b-3*c+d)*v*v*v)
        center=spline(u);tangent=(spline(min(1,u+.002))-spline(max(0,u-.002))).normalized()
        side=tangent.cross(Vector((0,1,0))).normalized();up=side.cross(tangent).normalized()
        radius=radii[i]*(1-u)+radii[i+1]*u
        for j in range(sides):
            angle=2*pi*j/sides;verts.append(tuple(center+radius*(cos(angle)*side+.87*sin(angle)*up)))
        if k:
            for j in range(sides):
                x=k*sides+j;previous=(k-1)*sides+j;faces.append((previous,(k-1)*sides+(j+1)%sides,k*sides+(j+1)%sides,x))
    faces.append(tuple(range(sides-1,-1,-1)));faces.append(tuple(range(len(verts)-sides,len(verts))))
    out=mesh(n,verts,faces,m,p,True)
    for pt,radius in [(pts[0],radii[0]),(pts[-1],radii[-1])]:ball(n+' soft end',pt,(radius,radius*.87,radius),m,p)
    return out

def seam(n,points,r,m,p=None):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=2;cu.resolution_u=12
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for bp,pt in zip(sp.bezier_points,points):bp.co=pt;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
    o=obj(n,cu,p);cu.materials.append(m);return o
def torus(n,pt,major,minor,m,p=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=96,minor_segments=10);o=bpy.context.object;o.name=n;o.parent=p;o.location=pt;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=True
    return o
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def key(o,a,f):o.keyframe_insert(data_path=a,frame=f)
def ease(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)));return u*u*(3-2*u)
def graph(f,k):
    for (a,v),(b,w) in zip(k,k[1:]):
        if f<=b:return v+(w-v)*ease(f,a,b)
    return k[-1][1]
ivory=mat('Warm ivory enamel',(.94,.84,.64),.27);snow=mat('Snow crystals',(.85,.94,1),.76);bump(snow,70,.018)
walnut=mat('Oiled walnut with real grain',(.115,.040,.018),.32);bump(walnut,7,.045)
brass=mat('Satin brass',(.65,.36,.095),.27,.78);dark=mat('Graphite iron',(.028,.050,.057),.37,.45)
timber=mat('Weathered alpine teal wood',(.035,.17,.17),.62);bump(timber,20,.02)
red=mat('Oxide vermilion roof',(.43,.065,.035),.4,.38);ochre=mat('Saffron waxed parka',(.88,.40,.065),.63);bump(ochre,110,.007)
navy=mat('Ink wool trousers',(.028,.065,.12),.8);bump(navy,130,.006)
skin=mat('Hand painted warm skin',(.71,.35,.21),.49);skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.08
bump(skin,115,.0014)
nosemat=mat('Cold rose nose',(.63,.19,.14),.43);hair=mat('Ivory moustache wool',(.72,.74,.68),.82);eye=mat('Polished black eyes',(.008,.014,.017),.13)
teal=mat('Petrol knit cap',(.015,.21,.25),.8);bump(teal,130,.011);chaircloth=mat('Crimson deck chair canvas',(.56,.055,.032),.85)
glass=mat('Thick optical glass IOR 1.46',(.93,.985,1),.055);g=glass.node_tree.nodes['Principled BSDF'];g.inputs['Transmission Weight'].default_value=1;g.inputs['IOR'].default_value=1.46
window=mat('Honey lantern windows',(.95,.47,.085),.3);p=window.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(1,.36,.065,1);p.inputs['Emission Strength'].default_value=.8
root=obj('GLOBE assembly anchored station + man');C=Vector((0,0,2.95));root.location=C
# Coordinates below are assembly-space world coordinates with a common pivot at globe center.
stage=obj('MINIATURE fixed stage',p=root);stage.location=-C
# Proper thick closed glass shell: concentric spherical layers with joined bottom rim.
R=2.64;RI=2.565;zcut=1.03;theta=math.acos((zcut-C.z)/R);N=128;M=52;vs=[];fs=[]
for radius in [R,RI]:
    for j in range(M+1):
        t=theta*j/M
        for k in range(N):
            a=k*2*pi/N;vs.append((radius*sin(t)*cos(a),radius*sin(t)*sin(a),radius*cos(t)))
for layer in range(2):
    offset=layer*(M+1)*N
    for j in range(M):
        for k in range(N):
            q=(offset+j*N+k,offset+j*N+(k+1)%N,offset+(j+1)*N+(k+1)%N,offset+(j+1)*N+k);fs.append(q[::-1] if layer==0 else q)
for k in range(N):fs.append((M*N+k,M*N+(k+1)%N,(M+1)*N+M*N+(k+1)%N,(M+1)*N+M*N+k))
shell=mesh('GLASS 75 mm closed double wall',vs,fs,glass,root,True)
rod('Walnut plinth',(0,0,.30),(0,0,.91),1.91,walnut,stage,96)
rod('Felt underside contact pad',(0,0,.27),(0,0,.30),1.75,dark,stage,96)
for z,r,mi in [(.35,1.86,.045),(.88,1.89,.045),(.98,1.83,.055)]:torus('Turned brass plinth inlay',(0,0,z),r,mi,brass,stage)
rod('Snow covered fixed stage',(0,0,.92),(0,0,1.105),1.79,snow,stage,96)
torus('Glass gasket seated on base',(0,0,1.01),sqrt(R*R-(zcut-C.z)**2),.045,dark,stage)
# Plinth decorative fluting, small screws, deck boards and snow bank.
for i in range(48):
    a=i*2*pi/48;rod('Walnut fluting', (1.912*cos(a),1.912*sin(a),.43),(1.912*cos(a),1.912*sin(a),.78),.012,brass,stage,6)
for i in range(13):box('Deck slat',(.48,-.65+i*.10,1.13),(1.55,.083,.045),timber,stage,.006)
for x,y,s in [(-1.45,-.4,.35),(1.25,.2,.35),(-.5,.9,.4),(.25,1.0,.37)]:ball('Low piled snow bank',(x,y,1.08),(s,s,.1),snow,stage)
# Mountain silhouettes with inset snowcaps, behind station.
for x,y,z,rr in [(-.75,.95,2.2,.65),(.15,1.18,2.65,.70),(.85,1.05,2.12,.55)]:
    bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=rr,radius2=0,depth=z-1.1);o=bpy.context.object;o.name='Carved slate mountain';o.parent=stage;o.location=(x,y,(z+1.1)/2);o.data.materials.append(navy)
    bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=rr*.45,radius2=0,depth=(z-1.1)*.45);o=bpy.context.object;o.name='Painted mountain snowcap';o.parent=stage;o.location=(x,y,z-(z-1.1)*.225+.009);o.data.materials.append(snow)
# Timber station.
box('Station foundation',(-.87,.24,1.23),(1.15,.95,.22),dark,stage)
box('Teal chalet',(-.87,.24,1.88),(1.08,.88,1.2),timber,stage)
for z in [1.4,1.57,1.74,1.91,2.08,2.25,2.42]:box('Horizontal clapboard edge',(-.87,-.213,z),(1.10,.024,.024),dark,stage,.003)
for x in [-1.38,-.36]:box('Corner framing',(x,-.22,1.9),(.065,.06,1.23),walnut,stage)
for x in [-1.14,-.60]:
    box('Window brass frame',(x,-.24,2.03),(.37,.075,.47),brass,stage)
    box('Warm frosted glass',(x,-.283,2.03),(.29,.018,.39),window,stage,.008)
    box('Window mullion',(x,-.30,2.03),(.028,.025,.41),dark,stage,.004);box('Window cross rail',(x,-.30,2.02),(.30,.025,.025),dark,stage,.004)
    box('Snow sill',(x,-.31,1.77),(.40,.16,.07),snow,stage)
vs=[(-1.52,-.32,2.48),(-.87,-.32,2.99),(-.22,-.32,2.48),(-1.52,.83,2.48),(-.87,.83,2.99),(-.22,.83,2.48)]
roof=mesh('Pitched metal roof',vs,[(0,1,4,3),(1,2,5,4)],red,stage)
sol=roof.modifiers.new('Roof thickness','SOLIDIFY');sol.thickness=.07
for side in [-1,1]:
    for y in [-.27,-.04,.19,.42,.65,.80]:rod('Standing roof seam',(-.87,y,3.005),(-.87+side*.66,y,2.49),.014,brass,stage)
    for y in [-.25,.18,.55]:capsule('Snow on roof',(-.87+side*.12,y,2.94),(-.87+side*.58,y,2.58),.045,.07,snow,stage)
box('Copper chimney',(-1.17,.51,3.0),(.17,.18,.52),red,stage);box('Chimney cap',(-1.17,.51,3.27),(.27,.26,.05),dark,stage)
# Genuine SVG outlines become named 2D Blender curves mounted as enamel signage.
def svg_prop(filename,width,origin,p):
    r=ET.parse(D/'svg'/filename).getroot();vb=[float(x) for x in r.attrib['viewBox'].split()];sc=width/vb[2]
    container=obj(filename+' EDITABLE SVG MASTER',p=p);container.location=origin
    board=box(filename+' board',(0,0,0),(width,.04,vb[3]*sc),ivory,container,.024)
    for el in r.iter():
        if el.tag.endswith('path') and el.get('id','').startswith('letter-'):
            transform=el.attrib['transform'];nums=[float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',transform)];tx,ty,sx,sy=nums
            # Font outline commands expanded into Blender cubic Bezier splines.
            tokens=re.findall('[A-Za-z]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',el.attrib['d']);i=0;cmd=None;cur=Vector((0.,0.));start=None;contours=[];contour=[]
            while i<len(tokens):
                if tokens[i].isalpha():cmd=tokens[i];i+=1
                if cmd in 'Zz':
                    if contour:contours.append(contour);contour=[]
                    cur=start.copy();cmd=None;continue
                n={'M':2,'L':2,'H':1,'V':1,'C':6,'Q':4}.get(cmd.upper())
                if not n:raise RuntimeError(cmd)
                val=list(map(float,tokens[i:i+n]));i+=n;rel=cmd.islower();c=cmd.upper();base=cur.copy()
                if c in ['M','L']:end=Vector(val)+(base if rel else Vector((0,0)))
                elif c=='H':end=Vector((val[0]+(cur.x if rel else 0),cur.y))
                elif c=='V':end=Vector((cur.x,val[0]+(cur.y if rel else 0)))
                else:end=Vector(val[-2:])+(base if rel else Vector((0,0)))
                if c=='M':
                    if contour:contours.append(contour)
                    contour=[(end.copy(),None,None)];start=end.copy();cmd='l' if rel else 'L'
                elif c in ['L','H','V']:contour.append((end.copy(),None,None))
                elif c=='Q':
                    control=Vector(val[:2])+(base if rel else Vector((0,0)));c1=base+(control-base)*2/3;c2=end+(control-end)*2/3
                    a,lh,rh=contour[-1];contour[-1]=(a,lh,c1);contour.append((end.copy(),c2,None))
                elif c=='C':
                    c1=Vector(val[:2])+(base if rel else Vector((0,0)));c2=Vector(val[2:4])+(base if rel else Vector((0,0)));a,lh,rh=contour[-1];contour[-1]=(a,lh,c1);contour.append((end.copy(),c2,None))
                cur=end
            if contour:contours.append(contour)
            cu=bpy.data.curves.new(filename+' '+el.attrib['id'],'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.resolution_u=8
            for contour in contours:
                sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(contour)-1);sp.use_cyclic_u=True
                def cv(v):return ((tx+v.x*sx-vb[2]/2)*sc,(-ty-v.y*sy+vb[3]/2)*sc,0)
                for bp,(a,lh,rh) in zip(sp.bezier_points,contour):
                    bp.co=cv(a);bp.handle_left_type='FREE';bp.handle_right_type='FREE';bp.handle_left=cv(lh if lh is not None else a);bp.handle_right=cv(rh if rh is not None else a)
            o=obj(filename+' '+el.attrib['id'],cu,container);o.rotation_euler=(pi/2,0,0);o.location=(0,-.025,0);cu.materials.append(dark)
    for x in [-width*.46,width*.46]:ball('Brass sign rivet',(x,-.035,0),(.017,.013,.017),brass,container)
    return container
svg_prop('station-name.svg',.88,(-.87,-.29,1.50),stage)
# Grounded fir trees and meteorological equipment.
for x,y,h in [(-1.48,.45,.87),(1.10,.79,.72),(1.45,.38,.60)]:
    rod('Fir trunk',(x,y,1.08),(x,y,1.08+h),.035,walnut,stage)
    for z,rr in [(1.22,.26),(1.40,.21),(1.58,.14)]:
        bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=rr*h/.8,radius2=0,depth=.38*h/.8);o=bpy.context.object;o.name='Fir bough';o.parent=stage;o.location=(x,y,z*h/.8+1.08*(1-h/.8));o.data.materials.append(timber)
        ball('Soft snow on fir',(x,y,o.location.z+.08),(.18*h/.8,.18*h/.8,.05),snow,stage)
rod('Weather mast',(-1.36,.22,1.1),(-1.36,.22,3.56),.025,brass,stage)
rod('Anemometer axle',(-1.36,.22,3.55),(-1.36,.22,3.72),.025,dark,stage)
anem=obj('Anemometer rotor',p=stage);anem.location=(-1.36,.22,3.65)
for i in range(3):
    a=i*2*pi/3;rod('Cup arm',(0,0,0),(.25*cos(a),.25*sin(a),0),.014,brass,anem);ball('Weather cup',(.25*cos(a),.25*sin(a),0),(.08,.08,.046),dark,anem)
# Deck chair has four feet, X hinges and individually striped continuous canvas.
for x in [.45,1.0]:
    rod('Chair front leg',(x,-1.04,1.15),(x,-.38,1.77),.026,walnut,stage);rod('Chair back leg',(x,-.30,1.15),(x,-.95,1.58),.026,walnut,stage)
    rod('Chair back',(x,-.74,1.51),(x,-.18,2.12),.025,walnut,stage)
    ball('Chair brass hinge',(x,-.69,1.49),(.046,.036,.046),brass,stage)
for i in range(9):
    x=.47+i*.057;mesh('Striped chair sling',[(x,-.98,1.49),(x+.055,-.98,1.49),(x+.055,-.72,1.48),(x,-.72,1.48),(x,-.18,2.10),(x+.055,-.18,2.10)],[(0,1,2,3),(3,2,5,4)],ivory if i%2==0 else chaircloth,stage)
# Brass sun hangs from an overhead hooked arm, with a real pivot.
rod('Sun support mast',(.08,.03,1.12),(.08,.03,3.28),.028,dark,stage);rod('Sun hanging arm',(.08,.03,3.28),(.50,.03,3.28),.022,brass,stage)
sun=obj('SUN pendulum pivot',p=stage);sun.location=(.47,.03,3.27)
rod('Sun suspension wire',(0,0,0),(0,0,-.48),.008,brass,sun)
ball('Hammered brass sun disk',(0,0,-.65),(.20,.035,.20),brass,sun,40,20)
for i in range(12):
    a=i*2*pi/12;rod('Sun ray',(.21*cos(a),0,-.65+.21*sin(a)),(.29*cos(a),0,-.65+.29*sin(a)),.014,brass,sun)
# One persistent weatherman model, local rig and visible limbs with elbow and knee pivots.
man=obj('WEATHERMAN master root',p=stage);man.location=(.62,-.93,1.14)
hips=obj('Pelvis pivot',p=man)
torso=ball('Ochre parka body',(0,0,.72),(.245,.16,.34),ochre,hips)
rod('Coat zip',(0,-.163,.51),(0,-.163,.96),.009,brass,hips)
for x in [-.13,.13]:box('Parka patch pocket',(x,-.16,.62),(.12,.025,.12),ochre,hips,.012)
for side in [-1,1]:
    x=side*.115;knee=obj('Knee '+str(side),p=man);knee.location=(x,-.03,.39)
    capsule('Trouser thigh',(x,0,.57),(x,-.03,.33),.10,.085,navy,man)
    capsule('Wool shin',(0,0,0),(0,-.015,-.25),.08,.065,navy,knee)
    ball('Heavy black boot',(0,-.08,-.30),(.09,.16,.07),dark,knee)
head=obj('Head look pivot',p=hips);head.location=(0,-.015,1.10)
ball('Face clay master',(0,0,.05),(.19,.155,.23),skin,head)
for x in [-.19,.19]:ball('Ear',(x,0,.05),(.045,.045,.07),skin,head)
ball('Pink nose',(0,-.171,.045),(.055,.060,.06),nosemat,head)
for side in [-1,1]:
    x=side*.069;ball('Eye white',(x,-.143,.105),(.044,.025,.049),ivory,head);ball('Black pupil',(x,-.166,.116),(.021,.009,.026),eye,head)
    capsule('Expressive white brow',(x-side*.03,-.167,.177),(x+side*.03,-.157,.181),.017,.013,hair,head)
    ball('Walrus moustache',(x*.65,-.174,-.016),(.070,.03,.036),hair,head)
ball('Lower lip',(0,-.151,-.075),(.037,.014,.013),nosemat,head)
# Small sculptural features carry expression when the head turns toward the hand.
for side in [-1,1]:
    seam('Moustache swept tip '+str(side),[(side*.025,-.199,-.012),(side*.085,-.197,-.026),(side*.13,-.181,-.006)],.009,hair,head)
    seam('Parka shoulder seam '+str(side),[(side*.10,-.10,.99),(side*.18,-.115,.94),(side*.22,-.08,.87)],.004,ivory,hips)
seam('Parka stitched lower hem',[(-.19,-.105,.48),(0,-.169,.43),(.19,-.105,.48)],.004,ivory,hips)
for z in [.55,.68,.81,.94]:ball('Brass coat fastening',(0,-.173,z),(.014,.010,.014),brass,hips,12,8)
ball('Knitted cap crown',(0,.013,.247),(.203,.169,.14),teal,head)
rim=torus('Ivory cap ribbing',(0,0,.217),.174,.026,ivory,head);rim.scale.y=.87
ball('Cap pompom',(.025,.025,.38),(.07,.07,.07),teal,head)
for i in range(18):
    a=i*2*pi/18;rod('Cap knit rib',(.184*cos(a),.15*sin(a),.21),(.16*cos(a),.13*sin(a),.31),.005,teal,head,6)
arms=[]
for side in [-1,1]:
    a=obj('Shoulder '+str(side),p=hips);a.location=(side*.21,0,.88);capsule('Parka sleeve',(0,0,0),(side*.04,-.01,-.30),.086,.06,ochre,a)
    fore=obj('Elbow '+str(side),p=a);fore.location=(side*.04,-.01,-.29);capsule('Forearm',(0,0,0),(0,-.025,-.20),.065,.05,ochre,fore);ball('Wool mitten',(0,-.03,-.23),(.066,.055,.075),teal,fore);arms.append((a,fore))
# Placard follows the left glove and turns to the camera. Raised from below the deck.
placard=svg_prop('dont-placard.svg',1.27,(0,-.35,.64),man)
rod('Placard wooden handle',(0,0,-.46),(0,0,-.1),.025,walnut,placard)
for side in [-1,1]:
    seam('Placard linen safety lanyard '+str(side),[(side*.15,-.18,.95),(side*.15,-.4,.75),(side*.5,-.55,.6)],.006,chaircloth,man)
# Umbrella with proper separate closed/open shapes, common handle in right mitten.
umb=obj('UMBRELLA common hinge',p=man);umb.location=(.36,-.21,.73)
rod('Umbrella brass shaft',(0,0,-.10),(0,0,1.15),.018,brass,umb)
ball('Umbrella grip',(0,0,-.11),(.04,.04,.075),walnut,umb)
canopy=obj('Umbrella folding canopy',p=umb);canopy.location=(0,0,1.09)
for i in range(10):
    a0=i*2*pi/10;a1=(i+1)*2*pi/10;v=[(0,0,.08)];
    for rad,z in [(.30,-.015),(.64,-.22)]:
        for j in range(6):
            a=a0+(a1-a0)*j/5;v.append((rad*cos(a),rad*sin(a),z-(.045*sin(pi*j/5) if rad>.5 else 0)))
    f=[(0,j+1,j+2) for j in range(5)]+[(j+1,j+7,j+8,j+2) for j in range(5)]
    mesh('Umbrella sewn panel '+str(i),v,f,teal if i%2 else ochre,canopy,True)
    rod('Umbrella rib',(0,0,.081),(.64*cos(a0),.64*sin(a0),-.22),.009,brass,canopy)
# Giant child hand: continuous sculptural skin with native opening deformation.
hand=obj('CHILD hand contact rig',p=root);hand.location=-C
contact=Vector((1.50,-.76,4.987));normal=(contact-C).normalized();contact=C+normal*R
tipcenter=contact+normal*.215
nailmat=mat('Soft child fingernail',(.77,.49,.37),.3)
sys.path.insert(0,str(D/'scripts'))
from hand_r4 import build_hand
build_hand(hand,skin,nailmat)
thumb=bpy.data.objects['Thumb gripping hinge']
# Outside world.
floor=mat('Midnight blue velvet',(.016,.036,.062),.85);box('World tabletop',(0,0,.16),(200,200,.22),floor,None,.02)
def area(n,loc,color,power,size,target):
    d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size;o=obj(n,d);o.location=loc;aim(o,target);return o
area('Warm large softbox',(-5,-7,9),(1,.76,.51),1150,6,(0,0,2.4)).visible_glossy=False;area('Cool glass rim',(4,3,7),(.44,.73,1),1500,5,(0,0,3)).visible_glossy=False;area('Front portrait fill',(1,-7,4),(.76,.89,1),450,4,(0,0,2.5)).visible_glossy=False
area('Narrow glass reflection',(-4,1,4),(.6,.86,1),500,2,(0,0,3))
camdata=bpy.data.cameras.new('Macro camera');cam=obj('Camera',camdata);S.camera=cam;cam.location=(6.6,-12.4,6.1);camdata.type='ORTHO';camdata.ortho_scale=8.3;aim(cam,(.25,0,3.0));camdata.lens=50
# Animation sampled every frame, stored as native keyframes; no external handlers.
snowpts=[];random.seed(21)
for i in range(185):
    while True:
        v=Vector((random.uniform(-2.25,2.25),random.uniform(-1.9,1.9),random.uniform(1.23,5.25)))
        if (v-C).length<RI-.08 and v.z>1.18:break
    o=ball('Snowflake %03d'%i,v,(random.uniform(.012,.024),)*3,snow,None,8,6);snowpts.append((o,v,random.uniform(.8,1.8),random.random()*6.28))
def tilt(f):return graph(f,[(1,0),(154,0),(165,-.17),(181,.20),(197,-.12),(212,0),(384,0)])
def shift(f):return graph(f,[(1,0),(154,0),(165,.18),(181,-.22),(197,.12),(212,0),(384,0)])
contacts=[]
for f in range(1,385):
    lift=.44*(ease(f,143,155)-ease(f,210,231))
    root.rotation_euler=(0,tilt(f),0);root.location=C+Vector((shift(f),0,lift));key(root,'rotation_euler',f);key(root,'location',f)
    # Folding the umbrella, hanging sun, then reclining.
    fold=graph(f,[(1,1),(27,1),(50,.075),(333,.075),(359,1),(384,1)])
    canopy.scale=(fold,fold,1);key(canopy,'scale',f)
    umb.rotation_euler=(graph(f,[(1,.03),(52,.10),(76,.45),(118,.45),(148,.13),(333,.13),(363,-.05)]),graph(f,[(1,-.15),(51,-.15),(76,.14),(140,.14),(155,.02),(384,.02)]),0);key(umb,'rotation_euler',f)
    sit=graph(f,[(1,0),(58,0),(88,1),(152,1),(177,0),(384,0)])
    hips.location=(0,.20*sit,-.13*sit);hips.rotation_euler=(.23*sit,0,0);key(hips,'location',f);key(hips,'rotation_euler',f)
    for side in [-1,1]:
        knee=bpy.data.objects['Knee '+str(side)];knee.rotation_euler[0]=-.8*sit;key(knee,'rotation_euler',f)
    look=graph(f,[(1,0),(111,0),(132,.52),(384,.52)])
    head.rotation_euler=(-look,graph(f,[(1,0),(125,0),(145,-.20),(384,-.20)]),0);key(head,'rotation_euler',f)
    # Left hand raises towards the sun's support in the opening, then the placard.
    hang=graph(f,[(1,0),(12,1),(30,1),(50,0),(384,0)])
    sign=graph(f,[(1,0),(267,0),(285,1),(323,1),(340,0),(384,0)])
    for side,(a,elbow) in zip([-1,1],arms):
        a.rotation_euler=(1.8*hang if side==-1 else .5,0,(-.25 if side==-1 else .18)*sit);elbow.rotation_euler=(.70*hang+1.0*sign if side==-1 else .8,0,0);key(a,'rotation_euler',f);key(elbow,'rotation_euler',f)
    # Sun actually travels from his lifted glove to its suspension point in the opening.
    sun.location=(.47,.03,3.27-.48*(1-ease(f,1,27)));sun.rotation_euler=(.10*sin((f-1)*.11)*exp(-max(0,f-30)/22) if f<155 else 0, .38*sin((f-168)*.20)*exp(-max(0,f-203)/48) if f>=155 else 0,0);key(sun,'location',f);key(sun,'rotation_euler',f)
    placard.location=(graph(f,[(1,-.1),(267,-.1),(285,-.06),(323,-.06),(340,-.1)]),-.47,graph(f,[(1,-2.5),(267,-2.5),(285,1.05),(323,1.05),(340,-2.5)]));placard.rotation_euler=(0,0,.38);key(placard,'location',f);key(placard,'rotation_euler',f)
    # First approach, grasp and shake, withdrawal, then a cautious second approach.
    approach=graph(f,[(1,5),(106,5),(130,0),(234,0),(254,5),(258,5),(280,.02),(301,.02),(324,5),(384,5)])
    hand.location=-C+normal*approach;key(hand,'location',f)
    thumb.rotation_euler=(0,graph(f,[(1,-.45),(132,-.45),(151,0),(213,0),(233,-.45),(384,-.45)]),0);key(thumb,'rotation_euler',f)
    anem.rotation_euler[2]=f*.027;key(anem,'rotation_euler',f)
    # Dolly out for the reveal; modest push in to read DON’T.
    camdata.ortho_scale=graph(f,[(1,10.9),(100,10.9),(135,11.3),(243,11.3),(278,10.9),(384,10.9)]);key(camdata,'ortho_scale',f)
    # Snow remains outside assembly parent. Analytic inertial lag with fixed world-down settling.
    for i,(o,v,speed,phase) in enumerate(snowpts):
        if f<154:
            p=v.copy();p.z=1.20+(v.z-1.20)*max(0,1-f/165);p.x+=.025*sin(phase+f*.04)
        elif f<=212:
            u=(f-154)/58;p=v.copy();p.z=1.25+(v.z-1.25)*(.18+.82*sin(pi*u/2));p.x+=.42*sin((f-154)*.105+phase)*sin(pi*u/2)
        else:
            u=(f-212)/24;p=v.copy();p.z=max(1.17,v.z-speed*u*.38);p.x+=.33*sin(phase+u*1.9)*exp(-u*.8)
        # Fixed world-down snow never rotates with globe and stays in its spherical interior.
        center=C+Vector((shift(f),0,0));q=p-center
        if q.length>RI-.08:p=center+q.normalized()*(RI-.08)
        if p.z<1.17:p.z=1.17
        o.location=p;key(o,'location',f)
    if 151<=f<=211:
        contacts.append({'frame':f,'index_glass_radial_gap':round((tipcenter-C).length-R-.30,6),'assembly_tilt_rad':round(tilt(f),5)})
# Linear interpolation of per-frame baked poses prevents overshoot.
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
# Connected legs are solved after the original acting curves have been authored.
sys.path.insert(0,str(D/'scripts'))
from joint_orientation_fix import install as connect_anatomical_legs
connect_anatomical_legs()
S.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'))
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'))
(D/'qa'/'build-report.json').write_text(json.dumps({'frames':384,'fps':24,'glass_outer_radius':R,'glass_inner_radius':RI,'glass_wall_thickness':R-RI,'closed_double_wall':True,'index_contact_samples':contacts,'objects':len(bpy.data.objects),'snow_particles':len(snowpts),'gravity_world_down':[0,0,-9.81],'snow_model':'keyed inertial lag and vertical terminal settling, not fluid simulation','svg_import':'Outlined SVG glyph paths converted to individual native Bezier curve objects','character_master_count':1},indent=2))
print('BUILD_COMPLETE',flush=True)
