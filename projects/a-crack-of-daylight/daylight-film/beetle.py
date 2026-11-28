from common import *
def create_beetle():
 root=obj('Beetle • body rig')
 jade=material('Elytra • iridescent emerald lacquer',(.062,.30,.019),.83,.23);bs(jade).inputs['Coat Weight'].default_value=.48;bs(jade).inputs['Coat Roughness'].default_value=.18
 layer=node(jade,'ShaderNodeLayerWeight');q=ramp(jade,layer,'Facing',[(0,(.018,.14,.048)),(.55,(.061,.43,.021)),(.78,(.29,.42,.024)),(1,(.70,.27,.025))]);link(jade,q,'Color',bs(jade),'Base Color');bump(jade,130,.012,.32)
 bronze=material('Bronze seams and segmented cuticle',(.24,.094,.019),.72,.3);black=material('Underbody • warm obsidian',(.038,.028,.013),.46,.32)
 eye=material('Compound eyes • port wine glass',(.014,.007,.004),.48,.14);bump(eye,150,.012,.22)
 gold=material('Warm cuticle edge',(.54,.29,.04),.79,.23)
 wing=material('Flight wings • amber membrane',(.79,.48,.14),.25,.26);bs(wing).inputs['Alpha'].default_value=.56
 vein=material('Amber wing veins',(.32,.125,.029),.44,.31)
 body=uvball('Abdomen',(-.18,0,.015),(.66,.265,.195),black,root)
 for i in range(7):
  x=-.74+i*.12;rr=sqrt(max(.12,1-((x+.18)/.67)**2))
  pts=[(x,.257*rr*cos(a*pi/12),.006-.158*rr*sin(a*pi/12)) for a in range(13)]
  tube('Ventral abdominal sternite',pts,[.012]*len(pts),bronze,root)
 uvball('Thorax shield',(.278,0,.113),(.29,.267,.221),jade,root)
 uvball('Head capsule',(.526,0,.081),(.183,.213,.167),jade,root)
 for s in [-1,1]:
  uvball('Black compound eye',(.55,s*.167,.095),(.112,.069,.119),eye,root)
  uvball('Mandible',(.665,s*.064,.024),(.069,.052,.048),bronze,root)
 covers=[];wings=[];antennae=[]
 for s in [-1,1]:
  hinge=obj('Articulated wing cover',None,root);hinge.location=(.14,s*.018,.151);covers.append(hinge)
  vs=[];fs=[];outer=[]
  for j in range(31):
   u=j/30;wid=.26*max(.025,sin(pi*(.07+.93*u))**.61);x=-.99*u
   for k in range(13):
    a=k*pi/24;vs.append((x,s*(.005+wid*sin(a)),.015+.145*sin(pi*(.13+.87*u))**.65*cos(a)-.077*u))
   outer.append(vs[-1])
  for j in range(30):
   for k in range(12):a=j*13+k;fs.append((a,a+1,a+14,a+13))
  shell=mesh('Sculpted green elytron',vs,fs,jade,hinge)
  tube('Copper elytral margin',outer,[.008]*31,gold,hinge,5)
  for k in [2,5,8]:
   pts=[vs[j*13+k] for j in range(3,28)]
   tube('Engraved elytral stria',pts,[.0035]*len(pts),bronze,hinge,4)
  h=obj('Flight-wing hinge',None,root);h.location=(.16,s*.16,.105);wings.append(h)
  outline=[(0,0,0),(-.16,s*.15,.015),(-.42,s*.28,.032),(-.72,s*.35,.063),(-.97,s*.32,.095),(-1.15,s*.19,.11),(-1.13,s*.10,.08),(-.91,s*.045,.06),(-.60,s*.015,.03)]
  center=(-.57,s*.12,.052);mesh('Amber hindwing',[center]+outline,[(0,1+i,1+(i+1)%len(outline)) for i in range(len(outline))],wing,h)
  for i in [2,3,4,5,6,7]:
   tube('Membrane vein',[outline[0],center,outline[i]],[.007,.0048,.0025],vein,h,5)
  tube('Wing perimeter',outline+[outline[0]],[.005]*(len(outline)+1),vein,h,5)
  ant=obj('Flexible antenna base',None,root);ant.location=(.63,s*.109,.127);antennae.append(ant)
  pts=[(0,0,0),(.06,s*.025,.026),(.13,s*.055,.080),(.2,s*.075,.116),(.285,s*.103,.149)]
  tube('Antenna filament',pts,[.014,.013,.011,.009,.005],bronze,ant)
  for j in range(3,9):
   a=j/9;uvball('Serrate antenna segment',(.285*a,s*.103*a,.149*a),(.022,.012,.015),gold,ant,10,6)
 legs=[]
 for s in [-1,1]:
  for j in range(3):
   segs=[]
   for label,r0,r1 in [('femur',.040,.022),('tibia',.026,.011),('tarsus',.013,.006)]:
    segs.append(tube(label,[(0,0,0),(0,0,.48),(0,0,1)],[r0,(r0+r1)*.48,r1],black if label=='tarsus' else bronze,root,8))
   legs.append((s,j,segs))
 return root,covers,wings,antennae,legs
def segment(o,a,b,f):
 a=Vector(a);b=Vector(b);d=b-a;o.location=a;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');o.scale.z=d.length
 for attr in ['location','rotation_quaternion','scale']:keyed(o,attr,f)

