"""Four seasons of the same hand-built woodland specimen. Run inside Blender."""
import bpy, math, random, sys, os, json
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise_vector, noise
import xml.etree.ElementTree as ET
from math import sin,cos,pi,exp,sqrt
P=Path(__file__).resolve().parent.parent
R=random.Random(418025)
U=R.uniform
T=2*pi
V=Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name="The Hollow Year"
s.frame_start=1
s.frame_end=384
s.render.fps=24
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.resolution_percentage=100
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.denoiser='OPTIX'
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.cycles.transparent_max_bounces=3
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.filepath="//final-frames/frame-"
s.render.use_file_extension=True
s.render.film_transparent=False
s.view_settings.view_transform="AgX"
s.world=bpy.data.worlds.new("Skylight")
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.51,.59,.68,1)
bg.inputs[1].default_value=.36
def gpu():
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for mode in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=mode
            prefs.refresh_devices()
            active=[d for d in prefs.devices if d.type==mode]
            if active:
                for d in prefs.devices:d.use=d.type==mode
                s.cycles.device='GPU'
                print('render device',active[0].name,flush=True)
                return
        except Exception:pass
gpu()
def node(nt,t):return nt.nodes.new(t)
def plug(nt,a,b):nt.links.new(a,b)
def keys(v,prop,values):
    for f,val in values:
        setattr(v,prop,val)
        v.keyframe_insert(data_path=prop,frame=f)
def season(v,prop,values):
    # Seasonal centers are widely spaced; Blender's clamped Beziers ease between them.
    keys(v,prop,list(zip((1,48,134,227,350,384),(values[0],*values,values[-1]))))
def col(c):return tuple(c)+(1,)
def material(name,lo,hi,scale=12,rough=.6,bump=.05,snow=False,stretch=(1,1,1),fall=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree;n=nt.nodes;p=n.get("Principled BSDF")
    geom=node(nt,'ShaderNodeNewGeometry')
    mul=node(nt,'ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=stretch
    plug(nt,geom.outputs['Position'],mul.inputs[0])
    def no(sc,detail):
        q=node(nt,'ShaderNodeTexNoise');q.inputs['Scale'].default_value=sc;q.inputs['Detail'].default_value=detail
        plug(nt,mul.outputs[0],q.inputs['Vector']);return q.outputs['Fac']
    broad=no(scale,4.2);fine=no(scale*5.2,2.0)
    ramp=node(nt,'ShaderNodeValToRGB');r=ramp.color_ramp
    r.elements[0].position=.24;r.elements[0].color=col(lo)
    r.elements[1].position=.77;r.elements[1].color=col(hi)
    plug(nt,broad,ramp.inputs[0]);color=ramp.outputs[0]
    if fall:
        mix=node(nt,'ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[2].default_value=col(fall)
        season(mix.inputs[0],'default_value',[0,0,1,.9])
        plug(nt,color,mix.inputs[1]);color=mix.outputs[0]
    if snow:
        sep=node(nt,'ShaderNodeSeparateXYZ');plug(nt,geom.outputs['Normal'],sep.inputs[0])
        add=node(nt,'ShaderNodeMath');add.operation='ADD';plug(nt,sep.outputs['Z'],add.inputs[0]);plug(nt,broad,add.inputs[1])
        cover=node(nt,'ShaderNodeValToRGB');cover.color_ramp.elements[0].position=.60;cover.color_ramp.elements[1].position=.93
        plug(nt,add.outputs[0],cover.inputs[0])
        factor=node(nt,'ShaderNodeMath');factor.operation='MULTIPLY';plug(nt,cover.outputs[0],factor.inputs[0])
        season(factor.inputs[1],'default_value',[0,0,0,.98])
        mix=node(nt,'ShaderNodeMixRGB');plug(nt,factor.outputs[0],mix.inputs[0]);plug(nt,color,mix.inputs[1]);mix.inputs[2].default_value=(.81,.88,.95,1)
        color=mix.outputs[0]
    plug(nt,color,p.inputs['Base Color'])
    q=node(nt,'ShaderNodeBump');q.inputs['Strength'].default_value=.25;q.inputs['Distance'].default_value=bump
    plug(nt,fine,q.inputs['Height']);plug(nt,q.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=rough
    return m
soil=material('Peat • roots and silt',(.024,.013,.008),(.13,.071,.031),8,.91,.045,True)
moss=[material('Bryophyte • '+str(i),a,b,27,.74,.014,True,fall=(1.25,.71,.36)) for i,(a,b) in enumerate([
 ((.034,.055,.008),(.26,.34,.044)),((.036,.075,.013),(.21,.39,.064)),((.072,.080,.015),(.36,.37,.061)),((.023,.057,.022),(.14,.28,.068))])]
bark=material('Oak • wet fissured bark',(.027,.014,.009),(.22,.12,.052),4,.61,.075,True,(3,3,.32))
sap=material('Oak • split heartwood',(.093,.042,.016),(.51,.30,.115),6,.69,.03,True,(5,5,.42))
dark=material('Deep hollow',(.006,.004,.003),(.049,.027,.014),14,.93,.019)
fern=material('Lady fern • pinnae',(.029,.062,.008),(.31,.46,.05),8,.43,.011,True,fall=(1.55,.52,.14))
stem=material('Fern rachis',(.069,.09,.016),(.33,.35,.063),9,.54,.009,True)
stone=[material('Waterworn schist '+str(i),a,b,6,.27,.027,True,(1,1,2.6)) for i,(a,b) in enumerate([((.039,.054,.049),(.19,.22,.18)),((.055,.048,.041),(.27,.215,.147)),((.027,.038,.043),(.145,.17,.171))])]
root=material('Fine root filaments',(.055,.033,.018),(.30,.16,.065),12,.8,.012,True)
petal=material('Wood anemone • porcelain blush',(.52,.35,.51),(.97,.90,.88),10,.38,.004)
pollen=material('Yellow pollen',(.52,.22,.012),(.99,.70,.075),33,.63,.009)
cap=material('Mycena • honey cap',(.21,.063,.012),(.82,.40,.075),11,.31,.014,True)
gill=material('Mycena • pale gills',(.29,.18,.09),(.77,.60,.34),12,.64,.013,True)
autumn=[material('Oak litter '+str(i),a,b,8,.43,.02,True) for i,(a,b) in enumerate([((.20,.045,.009),(.72,.25,.025)),((.11,.033,.012),(.46,.13,.028)),((.26,.105,.015),(.87,.46,.054))])]
slick=material('Rain • clear highlights',(.30,.46,.49),(.66,.82,.88),3,.12,.001)
snowmat=material('Fresh snow crystals',(.65,.76,.85),(.98,1,1),46,.54,.008)
eye=material('Eye • obsidian',(.001,.002,.002),(.012,.009,.006),12,.12,.001)
eftmat=material('Newt • moist amber skin',(.16,.048,.015),(.53,.22,.05),21,.31,.006)
birdback=material('Robin • olive mantle',(.09,.064,.036),(.29,.21,.105),18,.75,.008)
birdred=material('Robin • orange bib',(.31,.055,.009),(.77,.24,.029),20,.79,.007)
birdcream=material('Robin • down',(.22,.18,.13),(.62,.55,.42),25,.8,.008)
birdwing=material('Robin • flight feathers',(.035,.032,.029),(.19,.16,.096),15,.69,.009)
beak=material('Horn and feet',(.035,.021,.012),(.15,.087,.041),19,.51,.005)
plinth=material('Blackened brass • rolled foot',(.024,.020,.014),(.105,.086,.052),9,.31,.008)
brass=material('Weathered brass • pinstripe',(.22,.12,.037),(.59,.37,.105),10,.36,.008)
PL={el.attrib['id']:[(float(p.split(',')[0])/100,float(p.split(',')[1])/100) for p in el.attrib['points'].split()] for el in ET.parse(P/'source/botanical-plates.svg').iter() if 'points' in el.attrib}
class Mesh:
    def __init__(self):self.v=[];self.f=[];self.mi=[];self.m=[]
    def face(self,vs,m):
        if m not in self.m:self.m.append(m)
        self.f.append(tuple(vs));self.mi.append(self.m.index(m))
    def ring(self,points):
        i=len(self.v);self.v.extend(points);return list(range(i,len(self.v)))
    def link(self,a,b,m):
        for i in range(len(a)):j=(i+1)%len(a);self.face([a[i],a[j],b[j],b[i]],m)
    def object(self,name,smooth=True):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.materials.clear()
        for m in self.m:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.mi)
        if smooth:me.polygons.foreach_set('use_smooth',[True]*len(self.f))
        me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o);return o
def tube(B,points,radii,m,n=7):
    old=None
    for i,p in enumerate(points):
        p=V(p);d=V(points[min(i+1,len(points)-1)])-V(points[max(i-1,0)])
        d.normalize();side=d.cross(V((0,0,1)) if abs(d.z)<.87 else V((0,1,0))).normalized();up=d.cross(side)
        ring=B.ring([p+radii[i]*(side*cos(T*j/n)+up*sin(T*j/n)) for j in range(n)])
        if old:B.link(old,ring,m)
        else:B.face(ring[::-1],m)
        old=ring
    B.face(old,m)
def oval(B,c,sz,m,n=16,k=10,warp=0,tilt=0):
    c=V(c);old=None
    for j in range(k+1):
        t=pi*(j+.002)/(k+.004);ring=[]
        for i in range(n):
            a=T*i/n;v=V((sin(t)*cos(a),sin(t)*sin(a),cos(t)))
            fac=1+warp*noise(c+v*2.3)
            v=V((v.x*sz[0],v.y*sz[1],v.z*sz[2]))*fac
            ring.append(c+V((v.x*cos(tilt)-v.z*sin(tilt),v.y,v.z*cos(tilt)+v.x*sin(tilt))))
        r=B.ring(ring)
        if old:B.link(r,old,m)
        old=r
def blade(B,shape,p,d,side,curve,m):
    p,d,side,curve=map(V,(p,d,side,curve))
    # Build both sides around a raised central vein. Outline comes from the SVG.
    coords=PL[shape];tip=next(i for i,(x,y) in enumerate(coords) if x==1)
    mid=lambda x:p+d*x+curve*(4*x*(1-x))
    for edge in (coords[:tip+1], [coords[0]]+coords[:tip:-1]+[coords[tip]]):
        a=[]
        for x,y in edge:
            q=mid(x);a.append(B.ring([q,q+side*y+V((0,0,-abs(y)*side.length*.17))]))
        for i in range(len(a)-1):B.face([a[i][0],a[i+1][0],a[i+1][1],a[i][1]],m)
def h(x,y):
    # Pond bowl and two damp hummocks; same surface for terrain and all anchors.
    pool=((x-.28)/1.52)**2+((y+.51)/.82)**2
    return .47+.18*sin(x*1.6+y*.8)+.09*cos(2.7*y-x*.8)+.11*noise(V((x*2.7,y*2.7,.7)))-.73*exp(-pool*1.08)+.23*exp(-((x+1.29)**2+(y-.38)**2)*2)
def xy(r,a):return (3.32*r*cos(a)*(1+.018*sin(5*a)),2.45*r*sin(a)*(1+.022*cos(3*a)))
B=Mesh();last=None
for j in range(73):
    rr=max(.0003,j/72);ring=[]
    for i in range(192):
        a=T*i/192;x,y=xy(rr,a);ring.append((x,y,h(x,y)))
    rr=B.ring(ring)
    if last:
        for i in range(192):
            k=(i+1)%192;x,y,z=ring[i];m=soil if z<.32 or noise(V((x*2,y*2,1)))>.38 else moss[(i//28+j//15)%4]
            B.face([last[i],rr[i],rr[k],last[k]],m)
    last=rr
for j in range(1,12):
    ring=[]
    for i in range(192):
        a=T*i/192;x,y=xy(1-.012*(j/11)**3,a);z=h(x,y)*(1-j/11)-.51*j/11
        ring.append((x,y,z))
    rr=B.ring(ring);B.link(rr,last,soil);last=rr
B.object('01 • Peat monolith and excavated pond')
for z,rad,thick,m in [(-.55,1.005,.07,plinth),(-.615,1,.014,brass),(-.65,.989,.035,plinth)]:
    B=Mesh();rings=[]
    for zz,rad2 in [(z-thick,rad-.012),(z-thick*.8,rad),(z+thick*.8,rad),(z+thick,rad-.009)]:
        rings.append(B.ring([(*xy(rad2,T*i/192),zz) for i in range(192)]))
    for a,b in zip(rings,rings[1:]):B.link(a,b,m)
    B.face(rings[-1],m);B.object('Rolled specimen foot')
B=Mesh()
for i in range(680):
    a=U(0,T);pts=[];span=U(.015,.08);drop=U(.06,.45);frac=U(.05,.90)
    for j in range(6):
        t=j/5;x,y=xy(1.001,a+span*t+.004*sin(t*8+i));pts.append((x,y,h(x,y)*(1-frac)-.50*frac-drop*t))
    if pts[-1][2]>-.52:tube(B,pts,[.004,.005,.004,.003,.002,.0007],root,4)
B.object('Peat cross-section • exposed hair roots')
# Moss cushions and individual shoot leaves, following bank contours.
B=Mesh()
for i in range(11800):
    x,y=xy(sqrt(R.random())*.995,U(0,T));z=h(x,y)
    if z<.235 or noise(V((x*2.7,y*2.7,2)))>.39 or (x+1.24)**2+(y-.5)**2<.29:continue
    m=R.choice(moss);l=U(.034,.11);a=U(0,T)
    for j in range(R.randrange(4,8)):
        a+=2.40;dx=cos(a);dy=sin(a);q=l*U(.22,.61);w=l*U(.09,.19)
        v=B.ring([(x,y,z-.008),(x+dx*q-dy*w,y+dy*q+dx*w,z+l*.42),(x+dx*q*1.5,y+dy*q*1.5,z+l*U(.61,1.2)),(x+dx*q+dy*w,y+dy*q-dx*w,z+l*.42),(x+dx*q,y+dy*q,z+l*.57)])
        for k in range(4):B.face([v[k],v[(k+1)%4],v[4]],m)
B.object('02 • Individual moss shoots')
# Water follows the exact terrain intersection; physically modeled concentric wavelets.
water=material('Tea water • reflected sky',(.016,.043,.040),(.058,.112,.092),3,.14,.017)
p=water.node_tree.nodes.get('Principled BSDF');p.inputs['Metallic'].default_value=.34;p.inputs['Coat Weight'].default_value=.65
season(p.inputs['Roughness'],'default_value',[.16,.105,.18,.32])
B=Mesh();size=106;rows=[]
for j in range(size+1):
    row=[]
    for i in range(size+1):
        x=-1.64+3.81*i/size;y=-1.72+2.79*j/size
        row.append(B.ring([(x,y,.183+.004*sin(20*x+7*y)*sin(6*y))])[0])
    rows.append(row)
for j in range(size):
    for i in range(size):
        ids=[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]
        if min(h(B.v[k][0],B.v[k][1]) for k in ids)<.23:B.face(ids,water)
pond=B.object('03 • Tea pool');ice=material('Pond ice • frosted',(.15,.27,.29),(.57,.73,.76),8,.31,.008)
iceobj=pond.copy();iceobj.data=pond.data.copy();s.collection.objects.link(iceobj);iceobj.data.materials[0]=ice;iceobj.location.z=.010;iceobj.name='Frozen waterline'
B=Mesh()
for i in range(390):
    x,y=xy(sqrt(R.random())*.96,U(0,T));z=h(x,y)
    if z>.40 and R.random()<.8:continue
    if (x+1.24)**2+(y-.5)**2<.48:continue
    r=U(.024,.14)*(1.65 if i%14==0 else 1)
    oval(B,(x,y,z+.018),(r*U(.8,1.5),r*U(.6,1),r*U(.33,.73)),R.choice(stone),12,7,.25)
# Newt basking stone
rock=(1.32,-.80);rz=max(.23,h(*rock))+.08
oval(B,(*rock,rz),(.58,.37,.20),stone[0],32,17,.10)
B.object('04 • Wet schist, gravel and basking stone')
