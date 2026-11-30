"""Screen-space contact rig. A 1280x720 illuminated stage, 24fps, 384 frames."""
import math
def ease(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def mix(a,b,u):return a+(b-a)*u
def curve(t,keys):
 if t<=keys[0][0]:return keys[0][1]
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if t<=b:return mix(x,y,ease(t,a,b))
 return keys[-1][1]
def rot(v,a):
 a=math.radians(a);c=math.cos(a);s=math.sin(a)
 return (v[0]*c-v[1]*s,v[0]*s+v[1]*c)
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def ik(a,b,l1,l2,sign=1):
 dx=b[0]-a[0];dy=b[1]-a[1];d=max(.1,math.hypot(dx,dy));clamped=min(l1+l2-.001,max(abs(l1-l2)+.001,d))
 alpha=math.acos(max(-1,min(1,(l1*l1+clamped*clamped-l2*l2)/(2*l1*clamped))))
 theta=math.atan2(dy,dx)+sign*alpha
 elbow=(a[0]+l1*math.cos(theta),a[1]+l1*math.sin(theta))
 beta=math.degrees(math.atan2(b[1]-elbow[1],b[0]-elbow[0]))
 return elbow,math.degrees(theta),beta,d
def layer(n):
 if n=='page':return 0
 if n=='ground.flowers':return 2
 if n.startswith('red.') or n.startswith('blue.'):
  base=10 if n.startswith('red') else 20
  part=n.split('.')[1]
  return base+{'tail':-.2,'wing':-.1,'body':0,'leg':.03,'claw':.04,'strain':.55,'mouth':1,'jaw':4,'head':5,'lid':6}.get(part,0)*.1
 if n=='shield':return 20.3
 if n=='lance':return 25
 if n=='sword':return 28.5
 if n=='scabbard':return 29
 if 'boot.far' in n:return 28.2 # Sabaton toe must stay in front of the greave.
 if 'leg.far' in n:return 28
 if 'arm.far' in n:return 31
 if n=='knight.torso':return 32
 if n=='knight.face':return 33
 if n=='knight.helmet':return 34
 if 'leg.near' in n:return 35
 if 'boot.near' in n:return 36
 if 'arm.near' in n:return 37
 if 'hand.' in n:return 39 if 'near' in n else 38
 if 'sleeve' in n:return 40
 if n.startswith('smoke'):return 42
 if n=='marginalia':return 50
 if n=='frame':return 48
 return 26

def pose(frame,report=False):
 t=(frame-1)/24
 P={}
 def setp(n,x=0,y=0,a=0,sx=1,sy=None):P[n]=(x,y,a,sx,sx if sy is None else sy)
 for n in ['page','marginalia','ground.flowers','frame']:setp(n)
 load=curve(t,[(0,0),(5.25,0),(5.75,.35),(6.15,.65),(6.45,.35),(6.75,.8),(7,.45),(7.45,1),(7.65,.55),(8.10,1),(8.25,.6),(8.55,.9),(8.92,0)])
 exitmotion=ease(t,11.85,12.05)*(1-ease(t,12.8,12.95))
 # A grounded dragon approaches, then backs away to let the next patient through.
 redx=140*(1-ease(t,.1,1.5))+600*ease(t,11.85,12.95)
 bob=2*math.sin(t*9)*(1-ease(t,1.1,1.5))+2*math.sin(t*7)*ease(t,11.8,12.1)
 # Rear wedge holds until lance clears; lower jaw closes only afterward.
 jaw=curve(t,[(0,15),(.9,15),(1.7,0),(9,0),(9.55,14),(9.85,3),(10.16,15),(10.49,4),(10.75,13),(11.2,8),(12,8)])
 for part in ['body','head','lid']:setp('red.'+part,redx,bob)
 setp('red.mouth',820+redx,380+bob,0,1,max(.28,1-jaw*.048))
 setp('red.jaw',820+redx,410+bob,jaw)
 # Wing root, tail socket and free foreclaw respond to the same load pulse.
 # Mouth/jaw/tooth contact frames remain unchanged during the braced extraction.
 setp('red.wing',953+redx,432+bob,-4.5*load+2*math.sin(t*7)*exitmotion)
 setp('red.tail',1018+redx,490+bob,3.5*load-7*math.sin(t*8)*exitmotion)
 setp('red.claw',890+redx,462+bob,7*load-7*exitmotion)
 setp('red.leg.far',951+redx,528+bob)
 setp('red.leg.near',1020+redx,518+bob)
 setp('red.strain',862+redx,419+bob,0,load)

 # Eye lid appears for blink and relief; it cannot change character design.
 blink=(ease(t,1.91,2.00)-ease(t,2.04,2.14))+(ease(t,10.60,10.78)-ease(t,11.52,11.72))
 setp('red.lid',redx,bob,0,1,blink)
 # The blue dragon is initially beyond the right edge; a different shield silhouette.
 bx=640*(1-ease(t,12.95,13.85))
 bluevis=1 if t>=12.95 else 0
 for part in ['body','head']:setp('blue.'+part,bx,0,0,bluevis)
 setp('blue.mouth',820+bx,380,0,bluevis,bluevis*1.4)
 setp('blue.jaw',820+bx,410,-12,bluevis)
 for part,pivot,a in [('wing',(953,432),-1.5),('tail',(1018,490),-2),('claw',(890,462),-2),('leg.far',(951,528),0),('leg.near',(1020,518),0),('strain',(862,419),0)]:
  setp('blue.'+part,pivot[0]+bx,pivot[1],a,0 if part=='strain' else bluevis)

 setp('blue.lid',bx,0,0,bluevis,0)
 setp('shield',748+bx,425,0,.8*bluevis)
 # The red lance and its pennant are one rigid rig. Both grip targets are children
 # in the same moving frame mathematically, with IK reaching those exact datums.
 pull=curve(t,[(0,0),(5.5,0),(5.9,3),(6.25,3),(6.75,18),(6.95,18),(7.45,44),(7.62,44),(8.10,78),(8.24,78),(8.55,135),(8.92,185),(9.3,190)])
 lancea=curve(t,[(0,-8),(9.25,-8),(9.85,-12),(10.65,-7),(11.25,-7),(11.6,0)])
 # An eight-degree downward-left extraction puts the shaft below the helmet.
 # The initial shaft contact at local x=191 is exactly (791,396), between molars.
 ca=math.cos(math.radians(8));sa=math.sin(math.radians(8))
 lx=791-191*ca-pull*ca
 ly=396+191*sa+pull*sa+curve(t,[(0,0),(9.25,0),(10.65,85),(11.4,114),(11.6,119.22)])
 setp('lance',lx,ly,lancea)
 # Hip is the root of the articulated knight; torso leans around it.
 rootx=420+110*ease(t,3.6,5.0)-25*ease(t,9.15,9.8)-17*ease(t,9.6,10.3)
 lean=curve(t,[(0,0),(1.6,-5),(2.8,0),(3.55,-82),(3.85,-82),(4.7,0),(5,8),(5.65,1),(6.15,-8),(6.45,-4),(6.75,-10),(6.98,-7),(7.45,-19),(7.66,-14),(8.10,-25),(8.25,-22),(8.55,-32),(8.92,-42),(9.4,-48),(10.3,-70),(10.9,-70),(11.6,0),(16,0)])
 lean+=1.8*math.sin((t-5.5)*8)*(ease(t,5.5,5.75)-ease(t,8.55,8.9))
 hip=(rootx,475)
 def body(v):return add(hip,rot(v,lean))
 setp('knight.torso',*hip,lean)
 head=body((0,-129))
 headturn=curve(t,[(0,0),(1.7,0),(2.3,8),(3.1,0),(13.5,0),(14.1,-8),(15.6,0)])
 setp('knight.face',*head,lean+headturn)
 # Helmet lifts off in his left hand, making the final workman gesture legible.
 remove=ease(t,13.7,14.5)
 helmetpos=add(head,(-34*remove,-45*math.sin(remove*math.pi)+135*remove))
 setp('knight.helmet',*helmetpos,lean-32*remove)
 setp('scabbard',*hip,lean)
 # Two planted feet before and after; one broad boot toe braces against a lower tooth.
 walking=math.sin(t*11)*6*ease(t,3.6,3.9)*(1-ease(t,4.7,5))
 brace=ease(t,4.95,5.75)*(1-ease(t,9.08,9.75))
 footfar=(rootx-31+walking,568)
 footnear=(mix(rootx+34,650,brace),mix(568,436,brace))
 # Toe = 24px beyond ankle, local boot foot orientation zero during contact.
 for n,foot,off,sign in [('far',footfar,-15,-1),('near',footnear,15,-1)]:
  h=(rootx+off,478)
  elbow,a,b,dist=ik(h,foot,57,57,sign)
  setp('knight.leg.'+n+'.upper',*h,a)
  setp('knight.leg.'+n+'.lower',*elbow,b)
  setp('knight.boot.'+n,*foot,0)
 # Sword drawn from scabbard to a readable threat, then set on the earth.
 draw=ease(t,.35,1.05);down=ease(t,2.8,3.7)
 swordx=curve(t,[(0,407),(.35,407),(.65,442),(1.1,467),(2.8,467),(3.7,352)])
 swordy=curve(t,[(0,425),(.35,425),(.65,322),(1.1,422),(2.8,422),(3.7,567)])
 sworda=curve(t,[(0,200),(.65,200),(1.1,28),(2.8,28),(3.7,-90)])
 setp('sword',swordx,swordy,sworda)
 # Targets blend to the locked shaft hand datums before the force begins.
 reach=ease(t,4.1,5.5);release=ease(t,10.65,11.1)
 targetfar=add((lx,ly),rot((-34,0),lancea))
 targetnear=add((lx,ly),rot((26,0),lancea))
 shoulderfar=body((-17,-65));shouldernear=body((20,-65))
 restfar=add(shoulderfar,(-15,53));restnear=add(shouldernear,(25,55))
 swords_hand=add((swordx,swordy),rot((0,9),sworda))
 if t<3.8:
  targetnear=swords_hand
  targetfar=restfar
 else:
  targetfar=tuple(mix(a,b,reach*(1-release)) for a,b in zip(restfar,targetfar))
  targetnear=tuple(mix(a,b,reach*(1-release)) for a,b in zip(restnear,targetnear))
 if t>13.5:
  # Helmet is visibly cradled by the far hand. Near hand rolls the far sleeve.
  u=ease(t,13.5,14.6)
  targetfar=tuple(mix(a,b,u) for a,b in zip(restfar,(helmetpos[0],helmetpos[1]+25)))
  work=(rootx+6,429)
  targetnear=tuple(mix(a,b,ease(t,14.3,15)) for a,b in zip(restnear,work))
  # Small deliberate circular cuff-fold motion, followed by a settled pose.
  targetnear=(targetnear[0]+4*math.sin((t-14.6)*13)*ease(t,14.5,14.8)*(1-ease(t,15.5,15.8)),targetnear[1])
 arms=[]
 for n,sh,tr,L1,L2,sign in [('far',shoulderfar,targetfar,64,61,-1),('near',shouldernear,targetnear,66,62,1)]:
  el,a,b,dist=ik(sh,tr,L1,L2,sign)
  setp('knight.arm.'+n+'.upper',*sh,a)
  setp('knight.arm.'+n+'.lower',*el,b)
  setp('knight.hand.'+n,*tr,lancea if 5.5<=t<=10.3 else 0,1,1-.08*load)
  cuff=ease(t,14.7,15.3) if n=='far' else ease(t,15.3,15.7)
  p=add(sh,rot((mix(64,44,cuff),0),a))
  setp('sleeve.'+n,*p,a,1 if t>14.7 else 0)
  arms.append(dict(name=n,shoulder=sh,elbow=el,hand=tr,reach=dist,max=L1+L2))
 # Ring exits the nostrils on a continuous path, expands, rises and fades by scale.
 u=ease(t,10.72,11.7);visible=(1-ease(t,11.55,11.95))*ease(t,10.72,10.83)
 setp('smoke',670-150*u+redx,346-70*u,0,(.2+.8*u)*visible)
 setp('smoke.small',670-45*u+redx,348-35*u,0,(.7+u)*visible)
 if report:return P,dict(t=t,pull=pull,arms=arms,boot_toe=(footnear[0]+24,footnear[1]+7),brace=brace,lance_tip=add((lx,ly),rot((218,0),lancea)))
 return P
