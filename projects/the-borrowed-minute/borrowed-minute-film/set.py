from craft import *
def gear(name,loc,r,n):
 h=obj(name);h.location=loc
 verts=[];faces=[]
 for j in range(n*4):
  a=j*2*pi/(n*4);t=r*(1.0 if j%4 in [1,2] else .92)
  for radius,yy in [(t,-.08),(t,.08),(.83*r,.08),(.83*r,-.08)]:verts.append((radius*cos(a),yy,radius*sin(a)))
 for j in range(n*4):
  for k in range(4):
   a=j*4+k;b=j*4+(k+1)%4;c=((j+1)%(4*n))*4;faces.append((a,b,c+(k+1)%4,c+k))
 mesh('Cut brass gear rim',verts,faces,brass,h,False)
 for j in range(7):
  a=2*pi*j/7
  rod('Spoke',(0,0,0),(.86*r*cos(a),0,.86*r*sin(a)),.034*r,brass,h)
 disc('Bearing cap',(0,0,0),.13*r,.26,brass,h)
 return h
def clock():
 plane=texmat('Photographic walnut rear wall','clock-workshop.jpg',True)
 o=mesh('Carved clock interior',[(-5.4,2.25,-.86),(5.4,2.25,-.86),(5.4,2.25,5.22),(-5.4,2.25,5.22)],[(0,1,2,3)],plane);uvset(o,[(0,0),(1,0),(1,1),(0,1)])
 block('Walnut plinth',(0,.15,-.135),(10,3.4,.28),woods[1],bevel=.07)
 for y in [-.39,.39]:block('Carriage guide rail',(-.95,y,.030),(4.64,.095,.055),dark,bevel=.018)
 shelf=block('Nest shelf',(1.66,.06,.375),(2.52,1.90,.19),woods[0],bevel=.07)
 cutter=block('Carriage clearance template',(.34,0,.19),(1.46,1.09,.47),dark,bevel=0)
 slot=shelf.modifiers.new('Underside guide slot','BOOLEAN');slot.operation='DIFFERENCE';slot.object=cutter
 bpy.context.view_layer.objects.active=shelf
 for mod in list(shelf.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(cutter,do_unlink=True)
 for x in [.65,2.61]:disc('Shelf brass screw',(x,-.904,.37),.057,.04,brass)
 d=obj('Clock face');d.location=(-3.68,.60,2.05)
 ivory=material('Warm porcelain dial',(.87,.71,.45),.04,.32);bump(ivory,90,.005)
 disc('Gilt brass bezel',(0,.03,0),1.30,.19,brass,d);disc('Enamelled dial',(0,-.075,0),1.23,.09,ivory,d);circle('Inner chapter ring',(0,-.143,0),.923,.007,brass,d)
 for j in range(60):
  a=j*pi/30;t=1.185 if j%5 else 1.16
  rod('Minute hash',(t*sin(a),-.13,t*cos(a)),(1.205*sin(a),-.13,1.205*cos(a)),.006 if j%5 else .011,dark,d)
 for j,value in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
  a=j*pi/6;data=bpy.data.curves.new('Roman numeral','FONT');data.body=value;data.align_x='CENTER';data.align_y='CENTER';data.size=.197;data.extrude=.002
  o=obj('Enamel '+value,data,d);o.location=(1.052*sin(a),-.138,1.052*cos(a));o.rotation_euler.x=pi/2;data.materials.append(dark)
 hands=[]
 for length,y in [(.71,-.175),(.96,-.215)]:
  v=[(ww*.010,0,u*length/100) for u,ww in outline('hand')];o=mesh('Pierced steel hand',v,[tuple(range(len(v)))],dark,d,False);o.location.y=y
  o.modifiers.new('Forged thickness','SOLIDIFY').thickness=.021;hands.append(o)
 disc('Pivot button',(0,-.24,0),.085,.11,brass,d)
 # The physical hatch opens away from the running carriage.
 hatch=obj('Hatch hinge');hatch.location=(-3.18,.93,2.18)
 block('Hatch panel',(.44,0,0),(.88,.115,1.38),woods[3],hatch,.045)
 for z in [-.43,.43]:rod('Hatch hinge pin',(0,0,z-.10),(0,0,z+.10),.045,brass,hatch)
 glow=material('Sun through open hatch',(1,.80,.40));bs(glow).inputs['Emission Color'].default_value=(1,.65,.25,1);bs(glow).inputs['Emission Strength'].default_value=1.8
 block('Sunlit hatch recess',(-2.74,1.07,2.18),(.86,.05,1.36),glow,bevel=.08)
 m=texmat('Window onto the sunlit garden','hatch-light.jpg',True)
 pane=mesh('Garden through hatch',[(-3.16,1.035,1.505),(-2.32,1.035,1.505),(-2.32,1.035,2.855),(-3.16,1.035,2.855)],[(0,1,2,3)],m);uvset(pane,[(0,0),(1,0),(1,1),(0,1)])
 for x in [-3.24,-2.24]:block('Hatch jamb',(x,1,2.18),(.13,.17,1.64),woods[0])
 for z in [1.41,2.95]:block('Hatch lintel',(-2.74,1,z),(1.14,.17,.13),woods[2])
 gs=[gear('Great wheel',(1.75,1.73,2.96),1.28,38),gear('Transfer wheel',(.01,1.83,3.05),.52,16),gear('Low wheel',(3.03,1.72,1.34),.81,24)]
 # Continuous twig loops and their small cut ends.
 twig=[grain('Willow twig '+str(i),tuple(v*.42 for v in c),c,rough=.65) for i,c in enumerate([(.30,.13,.052),(.48,.22,.064),(.21,.092,.031)])]
 for k in range(63):
  layer=k%7/6;a0=rng.uniform(0,2*pi);arc=rng.uniform(1.8,4.5);r=.58+.39*layer+rng.uniform(-.046,.046);p=[]
  for i in range(22):
   a=a0+i*arc/21;rr=r+.032*sin(a*7+k)
   p.append((1.47+rr*cos(a),.04+.79*rr*sin(a),.49+.37*layer+.065*sin(a*4+k)+.025*sin(i*1.5)))
  thick=rng.uniform(.026,.045);tube('Woven willow',p,[thick*(.44+.55*sin(pi*i/21)**.35) for i in range(22)],twig[k%3],n=6)
 uvball('Nest lining',(1.47,.04,.59),(.75,.56,.136),woods[1])
 for k in range(85):
  a=rng.uniform(0,2*pi);r=rng.uniform(.66,.96);z=.54+(r-.66)*.93+rng.uniform(-.035,.045);dr=rng.uniform(-.07,.19);span=rng.uniform(.43,1.16)
  pts=[(1.47+(r+dr*j/9)*cos(a+span*j/9),.04+.79*(r+dr*j/9)*sin(a+span*j/9),z+.035*sin(j*.65+k)+.022*j/9) for j in range(10)]
  tube('Loose willow fibre',pts,[.014*(1-.89*j/9) for j in range(10)],twig[k%3],n=5)
 return hands,hatch,gs
def egg():
 # Continuous jagged equator in a single egg. Upper shell tips away from the chick.
 cx,cy,cz=1.47,.04,1.215;rx,ry,rz=.55,.64,.66
 lids=[]
 for upper in [False,True]:
  anchor=Vector((cx+(.49 if upper else 0),cy+.04,cz+.03 if upper else cz))
  h=obj('Upper shell hinge' if upper else 'Lower shell support');h.location=anchor;lids.append(h)
  v=[];faces=[];N=66;M=16
  for j in range(M+1):
   t=j/M
   for k in range(N):
    a=2*pi*k/N;seam=.08+.13*sin(a*13)+.067*sin(a*21+.3)
    phi=seam+(pi*.499-seam)*t if upper else -pi*.499+(seam+pi*.499)*t
    p=Vector((cx+rx*cos(phi)*cos(a)*(1-.1*sin(phi)),cy+ry*cos(phi)*sin(a)*(1-.1*sin(phi)),cz+rz*sin(phi)))
    v.append(tuple(p-anchor))
  for j in range(M):
   for k in range(N):
    i=j*N+k;nextj=j*N+(k+1)%N;faces.append((i,nextj,nextj+N,i+N))
  o=mesh('Broken eggshell lid' if upper else 'Eggshell cup',v,faces,shell,h);mod=o.modifiers.new('Porcelain shell thickness','SOLIDIFY');mod.thickness=.017
 return lids
