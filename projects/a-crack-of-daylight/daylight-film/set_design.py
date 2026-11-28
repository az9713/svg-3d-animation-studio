from common import *
def scene_set():
 ground=texmat('Forest floor • photographic relief','ground.png');bump(ground,95,.023,.24)
 t=next(v for v in ground.node_tree.nodes if v.type=='TEX_IMAGE');b=node(ground,'ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=.038;link(ground,t,'Color',b,'Height');link(ground,b,'Normal',bs(ground),'Normal')
 xx=[-22,-5,-1]+[.30+.065*i for i in range(99)]+[10,22]
 yy=[-14,-4]+[-1.65+.075*i for i in range(45)]+[4,20]
 vv=[(x,y,bank(x,y)) for x in xx for y in yy];n=len(yy)
 ff=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(xx)-1) for j in range(n-1)]
 o=mesh('Forest floor',vv,ff,ground);uvset(o,[(-1+3*(x+22)/44,-1+3*(y+14)/34) for x,y,z in vv])
 sky=texmat('Woodland bokeh • approved keyframe crop','woodland.jpg',True)
 o=mesh('Distant woodland',[(-18,8,-2),(18,8,-2),(18,8,14),(-18,8,14)],[(0,1,2,3)],sky);uvset(o,[(0,0),(1,0),(1,1),(0,1)])
 leaf=texmat('Beech • SVG pigments and venation','leaf.png');bs(leaf).inputs['Roughness'].default_value=.36;bs(leaf).inputs['Coat Weight'].default_value=.26
 # Modulate the SVG pigment with live procedural cuticle grain.
 tex=next(v for v in leaf.node_tree.nodes if v.type=='TEX_IMAGE');q=noise(leaf,56,5);mix=node(leaf,'ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.47;link(leaf,tex,'Color',mix,1);link(leaf,q,'Fac',mix,2);link(leaf,mix,'Color',bs(leaf),'Base Color');bump(leaf,95,.012,.33)
 vs=[];uv=[];fs=[];rows=json.loads((D/'leaf-outline.json').read_text())
 for i,(u,lo,hi) in enumerate(rows):
  for k in range(9):
   v=lo+(hi-lo)*k/8;x=.48+3.27*u;y=(v-.5)*2.3
   z=.012+.39*u**1.65+.12*abs(y)**2+.029*cos(u*26)*y*y
   vs.append((x,y,z));uv.append((u,1-v))
  if i:
   for k in range(8):
    idx=(i-1)*9+k;fs.append((idx,idx+9,idx+10,idx+1))
 o=mesh('V-notched beech leaf • SVG outline',vs,fs,leaf);uvset(o,uv)
 stem=material('Beech petiole',(.255,.079,.024))
 tube('Leaf stem',[(.08,-.12,.011),(.26,-.07,.014),(.48,0,.017),(.86,0,.035)],[.012,.014,.012,.009],stem)
 glass=material('Aqua glass • clear core and grazing highlights',(.49,.79,.72),.24,.13)
 tr=node(glass,'ShaderNodeBsdfTransparent');fr=node(glass,'ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.38
 mx=node(glass,'ShaderNodeMixShader');link(glass,fr,'Fac',mx,0);link(glass,tr,0,mx,1);link(glass,bs(glass),0,mx,2);link(glass,mx,0,glass.node_tree.nodes.get('Material Output'),'Surface')
 rim=glass.copy();rim.name='Aqua glass • thick rolled lip';bs(rim).inputs['Base Color'].default_value=(.15,.50,.41,1)
 pivot=obj('Jar • grounded far-rim pivot');pivot.location=(-5.02,0,.01)
 vs=[];fs=[];materials=[]
 profile=[(2.42,0),(2.48,0),(2.51,.026),(2.525,.064),(2.516,.104),(2.479,.132),(2.456,.129),(2.451,.161),(2.48,.19),(2.48,.218),(2.451,.242),(2.437,.27),(2.435,3.10),(2.39,3.32),(2.26,3.43),(.01,3.43),(.01,3.395),(2.245,3.395),(2.36,3.29),(2.40,3.10),(2.40,.28),(2.402,.13),(2.405,.056),(2.42,0)]
 N=152
 for rr,z in profile:
  for k in range(N):
   a=k*2*pi/N;vs.append((2.5+rr*cos(a),rr*sin(a),z))
 for j in range(len(profile)-1):
  for k in range(N):
   a=j*N+k;fs.append((a,j*N+(k+1)%N,(j+1)*N+(k+1)%N,a+N));materials.append(1 if j<10 else 0)
 jar=mesh('Hollow jar • outer and inner surfaces',vs,fs,glass,pivot);jar.data.materials.append(rim)
 for p,i in zip(jar.data.polygons,materials):p.material_index=i
 droplet=material('Dew • catchlight',(.55,.71,.60),.78,.13);bs(droplet).inputs['Coat Weight'].default_value=.52
 rng=random.Random(47)
 for i in range(95):
  a=rng.uniform(-pi,0.12);z=rng.uniform(.31,2.65);rr=rng.uniform(.008,.043) if i else .098
  p=(2.5+2.436*cos(a),2.436*sin(a),z);drop=uvball('Clinging condensation',p,(rr*.64,rr*.55,rr*(1.48 if i%5==0 else .92)),droplet,pivot,10,7)
 ivory=material('Inkcap • warm ivory gills',(.80,.66,.42),.0,.55);capmat=material('Inkcap • pleated vellum',(.79,.66,.48),.02,.36);bump(capmat,70,.013)
 stipe=material('Stipe • satin ivory',(.73,.61,.43),.04,.4);shrooms=[]
 for i,(cy,r,weight) in enumerate([(-1.12,.33,1),(-1.55,.235,.73),(-1.84,.174,.60)]):
  cx=-2.52+sqrt(2.435**2-cy**2);g=obj('Inkcap growing '+str(i));g.location=(cx,cy,0);shrooms.append((g,cx,weight))
  tube('Tapered stipe',[(.034,0,.006),(.036,0,.31),(-.015,.015,.67),(0,0,.87)],[r*.24,r*.22,r*.16,r*.15],stipe,g,14)
  vv=[];ff=[];N=120
  for j,(rad,h) in enumerate([(0.025,1),(.24,.984),(.49,.92),(.73,.82),(.91,.705),(1,.65),(.68,.693),(.28,.763),(.04,.805)]):
   for k in range(N):
    a=2*pi*k/N;w=rad*r*(1+.034*cos(40*a)*rad);vv.append((w*cos(a),w*sin(a),h+.012*rad*cos(40*a)))
  for j in range(8):
   for k in range(N):ff.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
  cap=mesh('Radially folded cap',vv,ff,capmat,g);cap.data.materials.append(ivory)
  for p in cap.data.polygons:
   if p.index//N>=5:p.material_index=1
  for j in range(26):
   a=j*2*pi/26;tube('Inkcap lamella',[(.06*cos(a),.06*sin(a),.775),(.56*r*cos(a),.56*r*sin(a),.701),(.96*r*cos(a),.96*r*sin(a),.657)],[.007,.009,.004],ivory,g,3)
 # Delicate groundcover with a clear walking corridor.
 greens=[material('Moss leaf '+str(i),c,.04,.46) for i,c in enumerate([(.10,.16,.018),(.20,.28,.045),(.28,.33,.049),(.065,.107,.026)])]
 vv=[];ff=[];mi=[]
 for i in range(3100):
  x=rng.uniform(-6,6);y=rng.uniform(-4,5)
  if abs(y)<.8 or (abs(y)<2 and -1.15<x<.6):continue
  if sin(3*x+.8*y)+cos(4*y-.6*x)<-.48:continue
  h=rng.uniform(.035,.22)*(1.3 if y>1.3 else 1)
  for k in range(rng.randint(4,8)):
   a=rng.uniform(0,2*pi);l=h*rng.uniform(.6,1.6);w=l*.18;idx=len(vv)
   vv.extend([(x,y,.01),(x+l*.53*cos(a)-w*sin(a),y+l*.53*sin(a)+w*cos(a),h*.55),(x+l*cos(a),y+l*sin(a),h),(x+l*.53*cos(a)+w*sin(a),y+l*.53*sin(a)-w*cos(a),h*.55),(x+l*.48*cos(a),y+l*.48*sin(a),h*.7)])
   ff.extend([(idx,idx+1,idx+4),(idx+1,idx+2,idx+4),(idx+2,idx+3,idx+4),(idx+3,idx,idx+4)]);mi.extend([rng.randrange(4)]*4)
 moss=mesh('Moss rosettes',vv,ff)
 for m in greens:moss.data.materials.append(m)
 for p,i in zip(moss.data.polygons,mi):p.material_index=i
 return pivot,jar,shrooms

