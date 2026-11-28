from common import *
from xml.etree import ElementTree
rng=random.Random(1941)
svg=ElementTree.parse(D/'patterns.svg')
def outline(id):
 return [tuple(map(float,p.split(','))) for p in svg.find(".//*[@id='"+id+"']").attrib['points'].split()]
FEATHER=outline('feather')
def grain(name,dark,light,stretch=(1,10,10),rough=.37):
 m=material(name,light,.06,rough);tex=node(m,'ShaderNodeTexCoord')
 mul=node(m,'ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=stretch;link(m,tex,'Generated',mul,0)
 q=noise(m,5.2,4);q.inputs['Distortion'].default_value=1.15;link(m,mul,'Vector',q,'Vector')
 rr=ramp(m,q,'Fac',[(.16,dark),(.87,light)]);link(m,rr,'Color',bs(m),'Base Color')
 b=node(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.016;b.inputs['Strength'].default_value=.25;link(m,q,'Fac',b,'Height');link(m,b,'Normal',bs(m),'Normal')
 bs(m).inputs['Coat Weight'].default_value=.22;return m
woods=[grain(n,tuple(x*.39 for x in c),c) for n,c in [('Wild cherry',(.42,.125,.040)),('Walnut',(.235,.068,.027)),('Copper beech',(.57,.222,.071)),('Aged mahogany',(.31,.081,.033)),('Honey pearwood',(.65,.285,.099))]]
brass=material('Hammered gilt brass',(.62,.334,.086),.83,.27);bump(brass,68,.007)
dark=material('Blued steel',(.042,.051,.052),.78,.26);ebony=material('Polished onyx eyes',(.01,.006,.003),.32,.115);bs(ebony).inputs['Coat Weight'].default_value=.65
amber=material('Burnished iris',(.36,.121,.027),.59,.25)
gold=material('Ochre down',(.92,.462,.075),.0,.72);bs(gold).inputs['Sheen Weight'].default_value=.48
flax=material('Pale golden filaments',(1,.712,.26),0,.8);honey=material('Honey filaments',(.78,.337,.036),0,.76)
bill=material('Apricot beak',(.92,.29,.043),.05,.34)
shell=material('Pale sage speckled porcelain',(.71,.77,.52),0,.48)
vn=node(shell,'ShaderNodeTexVoronoi');vn.inputs['Scale'].default_value=19
rr=ramp(shell,vn,'Distance',[(.19,(.147,.073,.035)),(.237,(.71,.77,.52))]);link(shell,rr,'Color',bs(shell),'Base Color')
def block(name,loc,dims,m,parent=None,bevel=.045):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.parent=parent;o.location=loc
 for v in o.data.vertices:
  v.co=Vector([v.co[i]*dims[i] for i in range(3)])
 o.data.materials.append(m)
 if bevel:
  mod=o.modifiers.new('Worn edges','BEVEL');mod.width=bevel;mod.segments=3
  o.modifiers.new('Corner normals','WEIGHTED_NORMAL')
 return o
def rod(name,a,b,r,m,parent=None):
 return tube(name,[a,b],[r,r],m,parent,20)
def disc(name,ctr,r,depth,m,parent=None):
 x,y,z=ctr
 return rod(name,(x,y-depth/2,z),(x,y+depth/2,z),r,m,parent)
def circle(name,ctr,r,thick,m,parent=None):
 x,y,z=ctr;pts=[(x+r*cos(k*2*pi/96),y,z+r*sin(k*2*pi/96)) for k in range(97)]
 return tube(name,pts,[thick]*len(pts),m,parent,8)
def feather(name,loc,target,width,m,parent,bow=.10):
 # The SVG boundary is dimensioned along x. The spine stands proud of the shell.
 a=Vector(loc);d=Vector(target)-a;side=Vector((-d.z,0,d.x)).normalized();normal=Vector((0,-1,0))
 pts=[a+d*(u/100)+side*(v/17*width)+normal*(bow*sin(pi*u/100)) for u,v in FEATHER]
 spine=[a+d*u+normal*((bow+.055)*sin(pi*u)) for u in [0,.10,.24,.42,.59,.76,.90,1]]
 vs=pts+spine+[p-normal*.025 for p in pts];faces=[]
 for j in range(7):
  a0=j;a1=j+1;b0=(14-j)%14;b1=(13-j)%14;h0=14+j;h1=h0+1
  for face in [(a0,a1,h1,h0),(h0,h1,b1,b0)]:faces.append(tuple(dict.fromkeys(face)))
 for j in range(14):faces.append((j,(j+1)%14,22+(j+1)%14,22+j))
 faces.append(tuple(range(35,21,-1)))
 o=mesh(name,vs,faces,veneer(m),parent,False)
 uv=[(.045+.91*u/100,.53+.42*v/17) for u,v in FEATHER]
 uvset(o,uv+[(.045+.91*u,.53) for u in [0,.10,.24,.42,.59,.76,.90,1]]+uv)
 return o
veneers={}
def veneer(base):
 if base.name in veneers:return veneers[base.name]
 m=base.copy();m.name='Bookmatched veneer '+base.name
 tex=node(m,'ShaderNodeTexImage');tex.image=bpy.data.images.load(str(D/'carved-feather.jpg'),check_existing=True)
 old=bs(m).inputs['Base Color'].links[0].from_node
 mx=node(m,'ShaderNodeMixRGB');mx.inputs[0].default_value=.83;link(m,old,'Color',mx,1);link(m,tex,'Color',mx,2);link(m,mx,'Color',bs(m),'Base Color')
 b=node(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.011;b.inputs['Strength'].default_value=.18;link(m,tex,'Color',b,'Height');link(m,b,'Normal',bs(m),'Normal')
 bs(m).inputs['Coat Weight'].default_value=.06;bs(m).inputs['Roughness'].default_value=.49;veneers[base.name]=m;return m
def pointbill(name,length,width,height,m,parent,lower=False):
 sign=-1 if lower else 1
 v=[(0,-width,0),(0,width,0),(.01,0,sign*height),(length,0,-.045)]
 return mesh(name,v,[(0,1,2),(0,2,3),(2,1,3),(1,0,3)],m,parent,False)
def fibers(name,center,rad,mats,parent,count):
 c=Vector(center);vs=[];faces=[];indices=[]
 for k in range(count):
  zz=rng.uniform(-1,1);ang=rng.random()*2*pi;norm=Vector((sqrt(1-zz*zz)*cos(ang),sqrt(1-zz*zz)*sin(ang),zz))
  p=c+Vector([rad[i]*norm[i] for i in range(3)]);tan=norm.cross(Vector((0,1,0))).normalized()
  if norm.x<-.34 and abs(norm.z)<.36:continue
  ln=rng.uniform(.009,.047);off=(norm+Vector((.43,0,.19)))*ln;w=rng.uniform(.0016,.004);j=len(vs)
  vs.extend([p-tan*w,p+tan*w,p+off*.55+tan*w*.35,p+off]);faces.extend([(j,j+1,j+2),(j,j+2,j+3)]);indices.extend([k%len(mats)]*2)
 o=mesh(name,vs,faces,None,parent);[o.data.materials.append(m) for m in mats]
 for p,i in zip(o.data.polygons,indices):p.material_index=i
 return o
