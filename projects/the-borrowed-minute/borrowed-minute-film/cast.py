from craft import *
def adult():
 cart=obj('Brass carriage')
 block('Carriage chassis',(0,0,.31),(2.36,1.01,.16),brass,cart)
 wheels=[]
 for x in [-.87,.87]:
  for y in [-.39,.39]:
   h=obj('Rolling wheel axle',None,cart);h.location=(x,y,.20);wheels.append(h);disc('Lathe turned wheel',(0,0,0),.17,.105,brass,h);disc('Axle screw',(0,-.07,0),.065,.04,dark,h)
 rod('Pivot post',(-.14,0,.38),(-.14,0,.79),.075,brass,cart)
 rod('Perch crossbar',(-.49,-.04,.80),(.32,-.04,.80),.072,brass,cart)
 brake=obj('Toe-operated brake',None,cart);brake.location=(.38,-.13,.57);rod('Brass brake paddle',(0,0,0),(.39,0,.25),.055,brass,brake);disc('Brake pin',(0,0,0),.076,.12,dark,brake)
 chest=obj('Cuckoo body swivel',None,cart);chest.location=(0,0,1.56)
 o=uvball('Pearwood carved torso',(-.10,0,.09),(.88,.419,.52),woods[2],chest,44,26);o.rotation_euler.y=-.38
 for s in [-1,1]:
  for i in range(13):
   u=i/12;x=-.81+u*1.40;y=s*(.17+.22*sin(pi*u));z=-.14+.32*u
   feather('Carved breast scallop',(x+.16,y,z+.26),(x-.16,y*.90,z-.12),.113,woods[(i+2)%5],chest,.027)
 for j in range(6):
  yy=(j-2.5)*.074
  feather('Narrow tail vane',(-.57,yy,.04),(-1.72-.17*sin(j),yy*2,-.28+.065*j),.126,woods[j%5],chest,.023)
 # Rows of overlapping coverts describe the barrel of the bird even with wings open.
 for side in [-1,1]:
  for row in range(5):
   angle=-.93+row*.46
   for j in range(8):
    x=.48-j*.137+.034*(row%2);rr=sqrt(max(.13,1-((x+.1)/.88)**2))
    y=side*(.422*rr*cos(angle));z=.09+.34*(x+.10)+.49*rr*sin(angle)
    feather('Body plumage',(x,y,z),(x-.30,y*.94,z-.08-.024*row),.094,woods[(j+row)%5],chest,.021)
 for s in (-1,1):
  xx=.09 if s==-1 else -.19
  tube('Articulated wooden leg',[(xx, s*.17,1.42),(xx-.12,s*.19,1.13),(xx+.12,s*.18,.87)],[.091,.059,.057],woods[1],cart,12)
  for k in range(3):
   tipx=xx+.13+.15*k;yy=s*.18
   tube('Perching toe',[(xx+.10,yy,.88),(tipx,yy-.06,.87),(tipx+.04,yy-.13,.80),(tipx+.015,yy-.12,.77)],[.040,.035,.024,.008],woods[3],cart,8)
 toe=obj('Brake toe joint',None,cart);toe.location=(.18,-.18,.88)
 tube('Extended brake toe',[(0,0,0),(.20,.01,.08),(.45,.05,.02),(.56,.05,-.015)],[.044,.044,.036,.018],woods[2],toe,9)
 head=obj('Neck swivel',None,chest);head.location=(.40,0,.41)
 uvball('Neck collar',(0,0,.06),(.29,.26,.32),woods[1],head)
 o=uvball('Turned cuckoo head',(.14,0,.32),(.46,.345,.45),woods[2],head,40,28);o.rotation_euler.y=.17
 for s in (-1,1):
  for j in range(3):
   for i in range(6):
    u=i/5;zz=.12+.14*j+.08*sin(pi*u)
    feather('Incised face feather',(.39-u*.42,s*(.23+.036*j),zz+.09),(.14-u*.48,s*(.22+.03*j),zz+.01),.081,woods[(j+i//2+2)%5],head,.015)
  disc('Eye setting',(.36,s*.287,.39),.147,.045,brass,head)
  uvball('Dark glass cuckoo eye',(.36,s*.316,.40),(.115,.061,.117),ebony,head)
 for j in range(7):
  x=.25-j*.062
  feather('Chiseled crest',(x,0,.60),(x-.26-.045*j,(j-3)*.044,.74+.05*sin(j*.7)),.095,woods[(j+2)%5],head,.016)
 upper=pointbill('Upper cuckoo bill',.64,.145,.118,woods[1],head);upper.location=(.49,0,.25)
 jaw=obj('Opening cuckoo bill',None,head);jaw.location=(.49,0,.24)
 pointbill('Lower cuckoo bill',.57,.13,.069,woods[3],jaw,True)
 wings=[]
 for s in [-1,1]:
  h=obj('Pinned marquetry wing',None,chest);h.location=(.19,s*.37,.31);wings.append(h)
  for k in range(9):
   u=k/8
   feather('Primary flight carving',(-.16-.24*u,s*.025,-.02-.30*u),(-1.76+.42*u,s*(.085+.08*u),-.18-.45*u),.118,woods[(k+1)%5],h,.035)
  for row in range(3):
   for k in range(6-row):
    u=k/(6-row)
    x=.10-.52*u-.28*row;z=.095-.42*u-.095*row
    feather('Overlapping walnut covert',(x,s*(.04+.026*row),z),(x-.65-.22*u,s*(.12+.018*row),z-.22),.12+.028*u,woods[(k+row*2)%5],h,.050)
  disc('Gilded shoulder rivet',(0,s*.14,0),.082,.064,brass,h)
 return cart,chest,head,jaw,wings,wheels,brake,toe

def hatchling():
 r=obj('Hatchling root')
 for s in [-1,1]:
  foot=obj('Chick ankle',None,r);foot.location=(.012,s*.1,.10)
  tube('Chick leg',[(.04,0,.09),(.07,0,-.08),(-.01,0,-.20)],[.028,.023,.020],bill,foot,8)
  for k in [-1,0,1]:
   tube('Chick toe',[(-.01,0,-.20),(-.09,k*.027,-.23),(-.18+.025*abs(k),k*.06,-.24)],[.017,.012,.002],bill,foot,7)
  for detail in foot.children:
   detail.hide_render=True;detail.keyframe_insert('hide_render',frame=1);detail.keyframe_insert('hide_render',frame=242)
   detail.hide_render=False;detail.keyframe_insert('hide_render',frame=243)
 b=uvball('Felted down body',(.04,0,.38),(.35,.318,.37),gold,r,40,22)
 fibers('Fine breast down',(.04,0,.38),(.35,.318,.37),[gold,flax,honey],r,1800)
 h=obj('Chick head',None,r);h.location=(-.045,0,.76)
 uvball('Golden down head',(0,0,0),(.372,.343,.355),gold,h,44,28)
 fibers('Individual down filaments',(0,0,0),(.372,.343,.355),[gold,flax,honey],h,2700)
 eyes=[];lids=[]
 for s in [-1,1]:
  e=uvball('Chick glossy eye',(-.203,s*.287,.048),(.080,.058,.088),ebony,h);eyes.append(e)
  zz=.041;pts=[(-.277+i*.014,s*(.296+.026*sin(i*pi/11)),zz+.030*sin(i*pi/11)) for i in range(12)]
  lid=tube('Closed eyelid',pts,[.006+.009*sin(i*pi/11) for i in range(12)],woods[1],h,6);lids.append(lid)
 for j in range(7):
  u=(j-3)*.025;tube('Crown wisps',[(.04,u,.27),(.04+.06,u,.37),(.14+.009*j,u,.42-.005*abs(j-3))],[.021,.012,.0015],flax,h,5)
 beak=pointbill('Ivory orange upper bill',.28,.129,.095,bill,h);beak.location=(-.313,0,-.019);beak.rotation_euler.z=pi
 jaw=obj('Chick jaw hinge',None,h);jaw.location=(-.29,0,-.026);jaw.rotation_euler.z=pi
 pointbill('Chick lower bill',.26,.117,.057,bill,jaw,True)
 wings=[]
 for s in [-1,1]:
  w=obj('Reaching downy wing',None,r);w.location=(-.095 if s==-1 else .12,s*.21,.49);wings.append(w)
  o=uvball('Plump chick wing',(.03,s*.097,-.14),(.130,.103,.215),gold,w)
  for k in range(5):
   x=.03+(k-2)*.041;y=s*(.08+.024*k);z=-.30+.018*k
   o=uvball('Downy flight feather',(x,y,z),(.047,.049,.139-.010*k),flax if k%2 else gold,w,16,10)
   o.rotation_euler.y=.12*(k-2)
 return r,h,jaw,eyes,lids,wings
