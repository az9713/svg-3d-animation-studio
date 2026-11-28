from common import *
from beetle import segment
from bisect import bisect_left
ROWS=json.loads((D/'leaf-outline.json').read_text())
def surf(x,y):
 u=(x-.48)/3.27
 if not 0<u<1:return .002
 i=min(len(ROWS)-1,max(1,bisect_left([r[0] for r in ROWS],u)))
 a,b=ROWS[i-1:i+1];k=(u-a[0])/max(.00001,b[0]-a[0]);v=.5+y/2.3
 if a[1]+k*(b[1]-a[1])<v<a[2]+k*(b[2]-a[2]):
  return .012+.39*u**1.65+.12*y*y+.029*cos(u*26)*y*y
 return .002
def wall(z,f,r=.0,y=0):
 a=tilt(f);return -5.02+(2.5+sqrt(r*r-y*y)-sin(a)*(z-.01))/cos(a)
# Positive and negative transforms refer to opposite sides of the same glass.
H1=wall(1.00+.024,40,2.4,.064)-.7354
H2=wall(1.27+.024,286,2.435,.064)+.73775
KX=[(1,-1.46),(19,-1.43),(24,-1.39),(34,-1.26),(40,H1),(43,H1-.065),(57,H1-.065),(70,-1.17),(167,-1.17),(205,.82),(221,2.26),(239,2.26),(253,2.55),(263,2.55),(270,2.53),(279,1.69),(286,H2),(289,H2+.20),(298,H2+.30),(311,H2+.30),(324,H2+.30),(357,4.66),(360,4.76)]
FLIGHT=[(1,0),(21,0),(27,.33),(39,1),(42,1),(53,.65),(66,0),(263,0),(268,.37),(280,1),(286,1),(290,.8),(296,0)]
HEIGHT=[(1,.0),(23,.0),(34,.49),(40,.73),(44,.69),(51,.48),(65,0),(262,0),(269,.05),(279,.56),(286,.99),(288,.95),(293,.44),(296,0)]
YAW=[(1,0),(239,0),(255,pi),(308,pi),(325,2*pi),(365,2*pi)]
OPEN=[(1,0),(18,0),(27,1),(51,1),(66,0),(253,0),(258,0),(268,1),(296,1),(303,.8),(311,0)]
def pose(f):
 x=curve(f,KX);dy=curve(f,YAW);alt=curve(f,HEIGHT)
 crouch=.045*sm((f-161)/12)*(1-sm((f-194)/15))
 z=.272+path_surface(x,0)+alt-crouch
 return x,z,dy,curve(f,FLIGHT),curve(f,OPEN)
def animate_bug(rig,f):
 root,covers,wings,ants,legs=rig;x,z,angle,fly,opened=pose(f);root.location=(x,0,z);root.rotation_euler=(0,0,angle);keyed(root,'location',f);keyed(root,'rotation_euler',f)
 for idx,s in enumerate([-1,1]):
  h=covers[idx];h.rotation_euler=(s*.45*opened,.82*opened,-s*.64*opened);keyed(h,'rotation_euler',f)
  w=wings[idx];w.rotation_euler=(s*(.30+.48*sin((f-1)*1.25))*fly,.06+.28*opened,-s*(.05+1.24*opened))
  w.scale=(.55+.45*opened,.15+.85*opened,.32+.68*opened);keyed(w,'rotation_euler',f);keyed(w,'scale',f)
  a=ants[idx];bend=curve(f,[(1,.38),(31,.38),(39,1.82),(52,1.85),(69,.17),(270,.3),(285,1.84),(291,1.82),(300,.26)])
  a.rotation_euler=(0,-.08*sin(f*.12),s*bend);keyed(a,'rotation_euler',f)
 for s,j,segs in legs:
  ax=[.32,.075,-.26][j];rest=[.55,-.015,-.64][j];lat=[.35,.48,.42][j];hip=(ax,s*.187,-.015)
  # Opposing tripods plant at a fixed world position, including through turns.
  period=8;phase=((f-1)/period+(j+(s>0))*.5)%1
  center=f-phase*period+.25*period
  def plant(t):
   cx=curve(t,KX);yaw=curve(t,YAW)
   return Vector((cx+rest*cos(yaw)-s*lat*sin(yaw),rest*sin(yaw)+s*lat*cos(yaw)))
  p,q=plant(center),plant(center+period)
  swing=max(0,(phase-.50)/.50);reach=p.lerp(q,sm(swing))
  lift=min(.142,(p-q).length*.52)*sin(pi*swing)**2
  wx,wy=reach;dx=wx-x
  tipx=(cos(angle)*dx+sin(angle)*wy)*(1-fly)+(rest-.13)*fly
  tipy=(-sin(angle)*dx+cos(angle)*wy)*(1-fly)+s*(lat+.05)*fly
  stem=.032*exp(-((wy+.06)/.085)**2)*sm((wx-.01)/.09)*(1-sm((wx-.74)/.13))
  tipz=(max(path_surface(wx,wy),surf(wx,wy),stem)+.014-z+lift)*(1-fly)+(-.12+.10*sin(f*.22+j))*fly
  if 261<f<279:
   tipz+=.22*fly*(1-fly)*(1-sm((f-273)/6))
  if j==0 and 220<f<239:
   rub=sm((f-220)/4)*(1-sm((f-235)/4))
   tipx=(1-rub)*tipx+rub*(.06+.13*cos((f-225)*pi/4))
   tipy=(1-rub)*tipy+rub*s*.24
   tipz=(1-rub)*tipz+rub*.18
  ankle=(tipx-.085,s*(abs(tipy)-.033),tipz+.052)
  knee=(ax+(rest-ax)*.38-.08*fly,s*(lat+.085),.075+.14*fly+.04*lift)
  pts=[hip,knee,ankle,(tipx,tipy,tipz)]
  for k in range(3):segment(segs[k],pts[k],pts[k+1],f)

