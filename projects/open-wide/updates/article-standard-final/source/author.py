"""Original manuscript artwork. SVG paths are the source of the actual Blender meshes."""
from pathlib import Path
import math, json, random, html, re
from svgpathtools import parse_path
D=Path(__file__).resolve().parent
INK='#412b31'; GOLD='#c69a42'; PALE='#f4dc8b'; LAPIS='#244c83'; RED='#b94336'; PAPER='#ead5a9'
groups={}; shapes=[]; current=None
def group(name,pivot=(0,0)):
 global current
 current=name;groups[name]={'pivot':pivot}
def path(d,fill,stroke=INK,width=2.5,name=None):
 shapes.append(dict(group=current,d=d,fill=fill,stroke=stroke,width=width,name=name or f'{current}.{len(shapes):04}'))
def poly(pts,fill,stroke=INK,width=2,name=None):
 path('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts)+' Z',fill,stroke,width,name)
def line(pts,color=INK,width=2,name=None):
 path('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts),None,color,width,name)
def ellipse(x,y,rx,ry,fill,stroke=INK,width=2,name=None):
 k=.55228475
 path(f'M{x-rx},{y} C{x-rx},{y-k*ry} {x-k*rx},{y-ry} {x},{y-ry} C{x+k*rx},{y-ry} {x+rx},{y-k*ry} {x+rx},{y} C{x+rx},{y+k*ry} {x+k*rx},{y+ry} {x},{y+ry} C{x-k*rx},{y+ry} {x-rx},{y+k*ry} {x-rx},{y} Z',fill,stroke,width,name)
 shapes[-1]['ellipse']=[x,y,rx,ry]
def leaf(x,y,ang,s=1,col=GOLD):
 a=math.radians(ang);co=math.cos(a);si=math.sin(a)
 def p(u,v):return (x+s*(co*u-si*v),y+s*(si*u+co*v))
 pts=[p(0,0),p(13,-11),p(28,0),p(12,6)]
 poly(pts,col,INK,.8);line([p(2,0),p(22,0)],PALE,.8)
def flower(x,y,s=1):
 for i in range(5):
  a=i*math.tau/5;ellipse(x+math.cos(a)*5*s,y+math.sin(a)*5*s,4*s,5*s,RED,INK,.6)
 ellipse(x,y,2.5*s,2.5*s,PALE,INK,.7)
def gold_roundel(x,y,r):
 ellipse(x,y,r,r,GOLD,INK,1.8);ellipse(x,y,r-5,r-5,None,PALE,1)
 for i in range(12):
  a=i*math.tau/12;line([(x+math.cos(a)*(r-10),y+math.sin(a)*(r-10)),(x+math.cos(a)*(r-4),y+math.sin(a)*(r-4))],PALE,1)

def build():
 random.seed(142)
 group('page')
 poly([(0,0),(1280,0),(1280,720),(0,720)],PAPER,None)
 # Parchment variations are broad translucent-looking vector fields, not pixel tiles.
 path('M0,0 L1280,0 L1280,130 C980,80 1050,39 740,84 C340,30 180,126 0,89 Z','#e1c89a',None)
 path('M0,650 C250,604 370,691 610,660 C900,622 1100,682 1280,611 L1280,720 L0,720 Z','#d8bc88',None)
 for x,y in [(20,20),(1260,20),(20,700),(1260,700)]:
  ellipse(x,y,9,9,'#a77b48',None)
 poly([(46,94),(1234,94),(1234,628),(46,628)],LAPIS,INK,3)
 poly([(62,110),(1218,110),(1218,612),(62,612)],GOLD,INK,2)
 poly([(78,126),(1202,126),(1202,596),(78,596)],'#efe0b9',INK,2)
 # Repeating gold diaper of the lapis frame.
 for x in range(56,1220,26):
  for y in [102,620]:poly([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],PALE,None)
 for y in range(128,599,26):
  for x in [54,1226]:poly([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],PALE,None)
 # Painted landscape and field of stars.
 path('M80,520 C210,467 302,525 414,484 C593,430 635,509 748,474 C953,429 1094,479 1200,458 L1200,595 L80,595 Z','#ccd0ae',None)
 path('M80,554 C264,517 384,565 544,534 C742,515 959,567 1200,516 L1200,595 L80,595 Z','#a9b298',None)
 path('M80,576 C290,544 440,573 650,563 C890,553 1040,570 1200,556 L1200,595 L80,595 Z','#d5c392',None)
 line([(80,575),(1200,575)],'#766b54',1.5)
 for i in range(32):
  x=random.uniform(320,1170);y=random.uniform(150,295)
  if 770<x<1030 and y>200:continue
  poly([(x-3,y),(x,y-5),(x+3,y),(x,y+5)],GOLD,None)
 gold_roundel(960,220,61)
 # Gatehouse, visibly sitting on the ground.
 poly([(111,574),(111,306),(131,306),(131,291),(153,291),(153,306),(176,306),(176,291),(197,291),(197,306),(217,306),(217,574)],'#b9b4aa',INK,2.5)
 poly([(218,574),(218,355),(294,355),(294,574)],'#aaa697',INK,2)
 poly([(104,305),(164,239),(224,305)],RED,INK,2.5)
 line([(124,289),(164,247),(204,289)],PALE,2)
 path('M139,574 L139,457 C139,424 186,424 186,457 L186,574 Z','#5b4949',INK,3)
 path('M149,574 L149,459 C149,437 176,437 176,459 L176,574 Z','#322e36',None)
 for y in [352,388,424,466,508,548]:
  line([(112,y),(137,y)],'#817c75',1)
  line([(187,y),(215,y)],'#817c75',1)
 for y in [374,414,454,494,534]:line([(220,y),(293,y)],'#79796e',1)
 for x,y in [(164,330),(243,392),(272,437)]:
  path(f'M{x-6},{y+19} L{x-6},{y} Q{x},{y-14} {x+6},{y} L{x+6},{y+19} Z',LAPIS,INK,2)
 line([(164,240),(164,175)],INK,2)
 path('M165,177 C185,164 202,188 225,178 L219,202 C199,209 183,183 165,201 Z',RED,INK,2)
 poly([(185,184),(200,187),(199,195),(186,192)],PALE,None)
 # Drawn gate leaf, iron straps and stone arch joints clarify construction.
 for y in [467,512,552]:
  line([(150,y),(175,y)],'#9c7a55',2)
  for x in [152,173]:ellipse(x,y,1.1,1.1,GOLD,None)
 for x in [157,165]:line([(x,447),(x,572)],'#6c5951',.8)
 for a in [205,230,255,280,305,330]:
  z=math.radians(a);line([(162.5+23.5*math.cos(z),457+24*math.sin(z)),(162.5+31*math.cos(z),457+31*math.sin(z))],INK,.9)
 # Gilded growing marginalia, with acanthus, berries, medallions.
 group('marginalia')
 for side in [0,1]:
  base=25 if side==0 else 1255
  path(f'M{base},590 C{base+(-16 if side else 16)},470 {base+(-14 if side else 14)},397 {base},330 C{base+(-12 if side else 12)},260 {base+(-17 if side else 17)},210 {base},133',None,GOLD,3)
  for i,y in enumerate(range(150,596,36)):
   leaf(base,y,(-15 if i%2 else 165) if not side else (15 if i%2 else 195),.58,PALE if i%3 else LAPIS)
   if i%3==1:flower(base+(9 if not side else-9),y+15,.7)
 for x in range(110,1200,60):
  path(f'M{x-24},661 Q{x},638 {x+24},661 Q{x},684 {x-24},661',None,GOLD,1.7)
  leaf(x,660,-24,.65,PALE);leaf(x+22,662,151,.45,LAPIS)
 for x in [82,1198]:
  gold_roundel(x,73,21);flower(x,73,1.8)
 # Grass, blue irises, and gilt pebbles clarify the support plane.
 group('ground.flowers')
 for x in [114,238,315,357,1000,1100,1164]:
  line([(x,580),(x+3,548)],'#5b7354',1.5)
  leaf(x+1,567,-20,.42,'#5e7b65');leaf(x+2,560,180,.32,'#5e7b65')
  flower(x+3,548,.65)
 for x,y in [(308,578),(370,589),(990,584),(1134,578)]:ellipse(x,y,5,2,GOLD,INK,.7)

 for dragon in ['red','blue']:
  c=RED if dragon=='red' else LAPIS
  hi='#db7450' if dragon=='red' else '#517ba1'
  shade='#853d3b' if dragon=='red' else '#233d60'
  belly='#d8ae52' if dragon=='red' else '#bfad74'
  group(dragon+'.tail',(1018,490))
  # Sinuous tail attached to the haunch rather than a free ribbon.
  path('M1018,490 C1114,452 1146,522 1111,548 C1075,574 1066,544 1095,541 C1129,534 1110,507 1085,521 C1054,540 1026,533 1008,520 Z',c,INK,3)
  path('M1090,520 Q1127,497 1140,506 Q1132,517 1136,531 Q1116,523 1107,538 Z',GOLD,INK,2)
  group(dragon+'.wing',(953,432))
  # Wing is behind the barrel; its shoulder-root is a real shared datum.
  path('M953,432 C942,369 973,319 1060,288 C1033,334 1054,347 1094,350 C1050,374 1062,401 1095,420 C1037,403 1015,439 1004,465 Z',shade,INK,3)
  path('M953,432 Q983,365 1060,288 Q1020,352 1016,386 Q1049,358 1094,350',None,GOLD,2)
  path('M1016,386 Q1006,409 1004,465 M1016,386 L1095,420',None,GOLD,2)
  path('M968,414 C976,374 1004,335 1043,308 C1024,338 1016,358 1013,382 C994,384 979,401 968,414 Z',hi,None)
  path('M1023,389 Q1054,366 1082,358 Q1058,377 1064,397 Q1041,390 1023,398 Z',hi,None)
  path('M1019,404 Q1054,401 1080,416 Q1040,411 1010,448 Z',c,None)
  for ax,ay,bx,by in [(973,397,1008,346),(981,404,1014,365),(1030,389,1064,370),(1028,411,1054,412)]:
   path(f'M{ax},{ay} Q{(ax+bx)/2-5},{(ay+by)/2} {bx},{by}',None,PALE,.85)

  group(dragon+'.body')
  path('M799,383 C814,348 839,342 859,365 C885,402 906,416 950,410 C1009,400 1057,445 1052,500 C1045,546 1006,567 947,556 C890,546 871,507 862,466 C852,425 812,425 799,383 Z',c,INK,3.5)
  # Broad pigment fields describe the shoulder and haunch before small marks.
  path('M855,368 C881,402 908,429 955,421 C1002,414 1035,442 1038,477 C1012,458 991,449 960,453 C914,458 889,428 872,411 Z',hi,None)
  path('M896,474 C914,520 952,546 998,539 C1014,537 1028,529 1039,516 C1020,551 984,558 947,549 C918,541 900,508 896,474 Z',shade,None)
  path('M1027,464 C1039,477 1040,501 1030,515 C1014,533 995,534 974,528 C1007,523 1027,497 1027,464 Z',shade,None)
  path('M812,392 C848,393 855,423 871,449 C889,483 897,513 935,535 C909,528 888,504 878,478 C862,442 853,422 819,416 Z',belly,INK,2)
  for y in range(423,501,14):line([(852+(y-423)*.36,y),(874+(y-423)*.40,y+2)],'#88653a',1)
  # Scales follow barrel curvature: narrowing and inclined at the flanks.
  for row,v in enumerate([-.72,-.40,-.08,.26,.58]):
   for col in range(8):
    u=-1.10+col*.30+(row%2)*.13
    x=966+83*math.sin(u)*math.sqrt(1-v*v);y=480+61*v
    w=3.0+3.0*math.cos(u);h=2.2+2.1*math.cos(u)
    angle=math.radians(-u*14+v*9);co=math.cos(angle);si=math.sin(angle)
    def scalept(a,b):return (x+co*a-si*b,y+si*a+co*b)
    A=scalept(-w,-h*.4);B=scalept(0,h);C=scalept(w,-h*.4)
    path(f'M{A[0]:.2f},{A[1]:.2f} Q{B[0]:.2f},{B[1]:.2f} {C[0]:.2f},{C[1]:.2f}',None,PALE if row==0 else GOLD,.9)
  # Sparse tilted neck scales follow the bend; belly plates keep a separate rhythm.
  for x,y,a in [(862,400,42),(873,420,34),(886,437,23)]:
   pts=[(x-4,y-3),(x+1,y+4),(x+7,y+2)]
   path(f'M{pts[0][0]},{pts[0][1]} Q{pts[1][0]},{pts[1][1]} {pts[2][0]},{pts[2][1]}',None,GOLD,1)
  # Spine fills mask the old barrel contour; open side contours omit cross-base seams.
  for x,y in [(858,380),(879,409),(912,418),(947,410),(979,416),(1009,432)]:
   poly([(x-8,y),(x+1,y-24),(x+11,y+5)],GOLD,None)
   line([(x-8,y),(x+1,y-24),(x+11,y+5)],INK,1.7)
  # Shoulder mantle overlaps the wing root rather than competing with its outline.
  path('M946,418 Q961,414 977,428 L971,441 Q957,431 950,438 Z',c,None)
  path('M947,419 Q964,418 976,430 M950,438 Q960,431 971,441',None,INK,1.6)
  # Far and near legs have grounded, broad, deliberately drawn feet.
  group(dragon+'.leg.far',(951,528))
  path('M963,520 Q979,535 969,554 L977,569 L938,571 L928,566 L944,549 L936,528 Z',shade,INK,2.5)
  group(dragon+'.leg.near',(1020,518))
  path('M1033,504 Q1050,533 1027,551 L1049,567 L1002,570 L987,563 Q1008,549 1007,529 Z',c,INK,3)
  for x in [1007,1021,1034]:poly([(x,565),(x+5,558),(x+11,567)],PALE,INK,1)
  group(dragon+'.claw',(890,462))
  path('M885,450 Q861,460 850,486 L831,494 L834,503 L868,501 Q889,486 900,468 Z',c,INK,2.8)
  for x in [833,846,859]:poly([(x,500),(x+5,491),(x+9,500)],PALE,INK,1)
  group(dragon+'.mouth',(820,380))
  path('M674,351 Q743,337 822,367 Q850,396 830,432 Q764,468 663,447 L676,420 L793,395 L676,383 Z','#512c37',INK,3)
  path('M691,435 C719,412 777,419 800,425 C774,446 728,445 691,443 Z','#b96667',None)
  group(dragon+'.head')
  path('M792,379 C758,375 718,380 682,374 C660,370 652,355 665,344 L685,333 C694,306 723,298 754,307 C775,277 822,292 844,313 C865,333 856,368 837,389 L812,410 L808,384 Z',c,INK,3.4)
  path('M673,347 Q689,335 705,339 Q718,351 711,365 L678,365 Q665,361 673,347 Z',hi,None)
  path('M780,306 C803,295 834,310 844,332 C851,350 842,369 826,382 L815,392 C823,372 821,358 813,348 C806,332 794,319 780,306 Z',shade,None)
  path('M709,339 Q722,314 748,319 L737,326 Q724,328 719,344 Z',hi,None)
  path('M686,350 Q696,344 704,350',None,PALE,1.15)
  path('M792,310 Q814,310 828,326',None,PALE,1.25)

  # Opaque horn roots interrupt the scalp line, without a closed ink baseline.
  path('M771,307 Q775,285 763,262 Q794,273 802,298 Z',GOLD,None)
  path('M771,307 Q775,285 763,262 Q794,273 802,298',None,INK,2)
  path('M812,303 Q833,283 834,268 Q851,287 836,317 Z',GOLD,None)
  path('M812,303 Q833,283 834,268 Q851,287 836,317',None,INK,2)
  path('M770,308 Q788,309 802,298 M812,304 Q824,312 837,317',None,'#88653a',1.1)
  path('M736,332 Q755,312 778,332 Q766,349 743,344 Z',PALE,INK,2)
  ellipse(756,332,4,9,INK,None)
  path('M731,320 Q756,309 779,321',None,INK,3)
  ellipse(681,349,5,3,INK,None)
  path('M687,370 Q735,381 791,374 Q809,375 812,391',None,'#6f3337',2)
  # Rear molar tips delimit the 12px thick red lance at y=396.
  for x,y,h in [(687,375,14),(717,378,11),(750,378,11),(789,377,13)]:
   path(f'M{x-7},{y} Q{x-8},{y+7} {x},{y+h} Q{x+7},{y+7} {x+7},{y} Z',PALE,INK,1.7)
  if dragon=='blue':
   # Round curled gold horns and a cheek rosette distinguish this customer.
   path('M804,294 C782,269 810,244 826,267 C837,286 817,293 816,277',None,GOLD,7)
   flower(818,348,.8)
   path('M793,353 Q806,371 822,367 M732,319 Q752,315 772,323',None,PALE,1.3)
  else:
   path('M818,337 Q838,334 845,347 M815,346 L836,359',None,GOLD,1.4)
  group(dragon+'.jaw',(820,410))
  path('M820,410 C821,443 785,460 733,464 C705,468 670,462 661,450 Q651,438 668,431 C686,447 739,441 788,423 L808,403 Z',c,INK,3)
  path('M666,448 Q725,459 785,437',None,GOLD,2)
  path('M677,451 C716,461 772,447 802,424 C787,448 741,461 707,458 Z',shade,None)
  path('M681,451 C710,457 735,454 758,448',None,PALE,1)

  for x,y,h in [(681,443,18),(718,443,18),(753,437,18),(791,425,23)]:
   path(f'M{x-7},{y} Q{x-7},{y-8} {x},{y-h} Q{x+8},{y-9} {x+7},{y} Z',PALE,INK,1.7)
  # Light claw/brace datum is the broad anterior lower tooth shoulder.
  group(dragon+'.strain',(862,419))
  path('M859,408 Q870,410 876,420 M861,416 Q872,421 878,432',None,INK,1.6)
  group(dragon+'.lid')
  path('M735,331 Q757,317 778,332 Q758,345 735,331 Z',c,INK,1.5)

 group('lance',(600,396))
 # Shaft is a physical separate SVG surface from the flag and metal ferrule.
 path('M510,391 L795,391 L818,396 L795,401 L510,401 Z','#bc302e',INK,1.9,name='LANCE.shaft')
 path('M511,391 L788,391 L806,396 L510,395 Z','#e6784e',None)
 poly([(794,391),(818,396),(794,401),(800,396)],PALE,INK,1,name='LANCE.tip')
 path('M562,401 L562,454 L603,444 L632,450 L620,427 L631,409 Z',RED,INK,2.3,name='LANCE.pennant')
 path('M572,404 L572,444 L600,437 L617,441 L607,426 L619,416 Z',PALE,None)
 poly([(586,417),(594,412),(603,422),(593,434),(584,429)],LAPIS,INK,1)
 for x in [513,530]:poly([(x,390),(x+6,390),(x+6,402),(x,402)],GOLD,INK,.7)

 group('shield',(748,404))
 path('M708,362 L748,351 L791,365 L787,421 Q772,453 747,466 Q721,453 706,423 Z',GOLD,INK,3,name='SHIELD.rim')
 path('M716,369 L748,360 L782,370 L778,417 Q766,443 747,456 Q727,442 715,418 Z',RED,INK,2,name='SHIELD.field')
 poly([(747,361),(755,363),(755,444),(747,453),(739,446),(739,363)],PALE,None)
 poly([(716,391),(781,391),(780,405),(715,405)],PALE,None)
 ellipse(747,398,6,6,GOLD,INK,1)
 for x,y in [(725,378),(769,379),(727,420),(768,420)]:ellipse(x,y,2,2,PALE,None)

 # Knight's head, cuirass and heraldic surcoat share one locked master.
 group('knight.torso',(420,475))
 path('M407,371 L433,371 L436,401 L404,401 Z','#b98863',INK,2)
 path('M395,400 Q417,388 444,400 L453,460 L445,485 L393,485 L386,455 Z',LAPIS,INK,3)
 poly([(391,448),(449,448),(450,459),(390,459)],'#7b4c36',INK,2)
 poly([(415,448),(430,448),(430,460),(415,460)],GOLD,INK,1)
 path('M394,406 Q419,419 447,405 L443,442 Q417,453 393,438 Z','#c7c7b7',INK,2.5)
 path('M395,410 Q402,415 412,416 L410,443 Q401,442 396,436 Z','#e8dfbc',None)
 path('M433,414 L445,410 L441,439 L432,443 Z','#879da1',None)
 path('M397,408 Q414,419 437,410',None,PALE,1)
 poly([(415,414),(426,414),(426,444),(415,444)],GOLD,INK,1)
 poly([(405,423),(437,423),(437,433),(405,433)],GOLD,INK,1)
 path('M394,460 L389,493 L415,487 L420,494 L444,488 L450,461',LAPIS,INK,2)
 line([(403,464),(400,482)],'#7894a0',1.5);line([(434,464),(438,482)],'#7894a0',1.5)
 # Chain collar.
 path('M399,385 L440,385 L444,402 Q420,415 394,402 Z','#777d7d',INK,2)
 for row in range(3):
  for col in range(6):
   x=402+col*6.1+(row%2)*2.5;y=389+row*5.0+3.5*(1-((x-420)/23)**2)
   ellipse(x,y,3.3,2.0,None,'#c7d1c7',.85)
 # Overlapping steel lames and side rivets describe an assembled cuirass.
 for y in [420,435]:
  path(f'M394,{y} Q416,{y+10} 444,{y-1}',None,'#59696d',.9)
 for x,y in [(396,416),(441,415),(397,435),(439,437)]:ellipse(x,y,1.2,1.2,PALE,INK,.6)
 group('knight.face',(420,360))
 path('M402,337 Q419,326 436,339 L440,368 L431,388 L414,391 L400,375 Z','#cd9871',INK,2.5)
 path('M402,341 Q394,328 409,321 Q430,315 438,332 L433,341 Q424,330 408,340 L408,354 L401,357 Z','#674438',INK,2)
 ellipse(429,353,2,2,INK,None)
 path('M436,354 L446,362 L436,366 M421,374 Q430,380 438,374',None,INK,1.7)
 path('M411,369 Q423,362 432,369 L441,371 Q431,377 424,372 Q417,377 411,369 Z','#684235',None)
 group('knight.helmet',(420,357))
 path('M395,338 Q395,318 420,315 Q446,316 448,340 L446,383 L421,397 L397,384 Z','#b7bdb2',INK,3)
 path('M421,319 L421,389 L439,380 L440,340 Z','#d8d7bf',None)
 path('M398,348 L445,348 L445,357 L398,357 Z','#3c3d48',INK,1.4)
 poly([(418,341),(425,341),(425,386),(418,390)],GOLD,INK,1)
 line([(402,366),(411,366)],INK,2);line([(402,373),(411,373)],INK,2)
 for x,y in [(401,340),(441,340),(401,381),(440,380)]:ellipse(x,y,2,2,PALE,INK,.7)
 path('M419,317 C390,296 416,271 453,274 C424,285 446,302 430,318 Z',RED,INK,2.5)
 path('M420,312 Q414,289 439,282',None,GOLD,1.8)
 # Moving limbs: local +x bones allow exact screen-space two-link IK.
 for name,length,kind in [('arm.far.upper',64,'arm'),('arm.far.lower',61,'arm'),('arm.near.upper',66,'arm'),('arm.near.lower',62,'arm'),('leg.far.upper',57,'leg'),('leg.far.lower',57,'leg'),('leg.near.upper',57,'leg'),('leg.near.lower',57,'leg')]:
  group('knight.'+name)
  r=11 if kind=='arm' else 14
  path(f'M0,{-r} L{length-6},{-r*.72} Q{length+5},0 {length-6},{r*.72} L0,{r} Q-10,0 0,{-r} Z','#aab3ad' if 'near' in name else'#85918e',INK,2.5)
  path(f'M4,{-r+3} L{length-8},{-r*.72+3}',None,PALE,2)
  ellipse(0,0,r+1,r+1,GOLD,INK,2)
  ellipse(0,0,4,4,'#d3d4bc',INK,1)
 for name in ['far','near']:
  group('knight.hand.'+name)
  # Concave fist: separated thumb notch, curled finger group and visible cuff.
  path('M-12,-9 Q-12,-14 -6,-14 L4,-12 Q11,-11 12,-5 L8,-2 L10,1 Q11,7 6,10 L-4,11 Q-10,12 -13,7 L-14,2 L-10,0 L-8,4 L-2,5 L4,3 L4,-1 L-2,-3 L-9,-2 Z','#d1aa7d',INK,1.8,name='GRIP.'+name+'.palm-thumb-fingers')
  path('M-9,-2 Q-3,-6 4,-4 M-4,-11 L-3,-6 M1,-10 L2,-5 M6,-8 L7,-4',None,'#755244',.9)
  path('M-12,5 Q-7,9 -2,8',None,PALE,1)
 for name in ['far','near']:
  group('knight.boot.'+name)
  # Same toe/heel support datums; instep notch and articulated toe plates.
  path('M-15,-16 Q-5,-18 1,-12 L3,-5 Q10,-1 19,0 L24,4 L24,7 L6,7 L3,4 L-5,4 L-8,7 L-20,7 L-20,1 L-14,-2 Z','#646c69',INK,2.0,name='BOOT.'+name+'.sabaton')
  path('M-14,1 Q-7,-3 2,-2 M6,0 L5,4 M12,1 L11,5 M-18,5 L-9,5 M7,6 L22,6',None,PALE,1.05)
 group('sword')
 poly([(-5,-6),(-4,-117),(0,-133),(5,-117),(5,-6)],'#c9d5c8',INK,2,name='SWORD.blade')
 poly([(-3,-114),(0,-128),(0,-8),(-3,-8)],'#f4edd0',None)
 poly([(-20,-8),(20,-8),(20,-1),(-20,-1)],GOLD,INK,2)
 poly([(-4,0),(5,0),(5,24),(-4,24)],'#80523b',INK,1.5)
 ellipse(0,26,7,5,GOLD,INK,1.5)
 group('scabbard',(420,475))
 path('M395,458 L411,464 L374,552 L366,556 L364,546 Z','#714337',INK,2)
 line([(394,466),(370,545)],GOLD,2)
 group('smoke')
 ellipse(0,0,25,14,None,'#9c9e8b',8)
 path('M-23,-4 Q0,-23 22,-5',None,'#c4c5ac',3)
 # Breath mark flourish.
 group('smoke.small')
 path('M0,0 C-26,-12 -5,-25 -29,-34 C-42,-38 -52,-34 -46,-25',None,'#abb099',4)
 group('sleeve.far')
 path('M-8,-14 L10,-14 L10,14 L-8,14 Z','#ead5a9',INK,2)
 line([(-5,-6),(8,-6)],'#b89b72',1)
 group('sleeve.near')
 path('M-8,-14 L10,-14 L10,14 L-8,14 Z','#ead5a9',INK,2)
 line([(-5,-6),(8,-6)],'#b89b72',1)
 # Foreground folio frame masks the travelling characters at the picture window.
 group('frame')
 for pts in [[(0,0),(1280,0),(1280,126),(0,126)],[(0,596),(1280,596),(1280,720),(0,720)],[(0,126),(78,126),(78,596),(0,596)],[(1202,126),(1280,126),(1280,596),(1202,596)]]:
  poly(pts,PAPER,None)
 for x0,y0,x1,y1 in [(46,94,1234,126),(46,596,1234,628),(46,126,78,596),(1202,126,1234,596)]:
  poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],LAPIS,INK,2)
 for x0,y0,x1,y1 in [(62,110,1218,126),(62,596,1218,612),(62,126,78,596),(1202,126,1218,596)]:
  poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],GOLD,INK,1.5)
 for x in range(56,1220,26):
  for y in [102,620]:poly([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],PALE,None)
 for y in range(128,599,26):
  for x in [54,1226]:poly([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],PALE,None)

def sampled(d):
 p=parse_path(d);out=[]
 for seg in p:
  count=max(1,min(30,int(seg.length(error=.2)/7)))
  if seg.__class__.__name__ in ['CubicBezier','QuadraticBezier','Arc']:count=max(8,count)
  if not out:out.append((seg.start.real,seg.start.imag))
  for i in range(1,count+1):
   z=seg.point(i/count);out.append((z.real,z.imag))
 return out

def prepare():
 build()
 for i,s in enumerate(shapes):
  px,py=groups[s['group']]['pivot']
  s['points']=[(round(x-px,4),round(y-py,4)) for x,y in sampled(s['d'])]
  s['closed']=s['d'].rstrip().lower().endswith('z')
 (D/'art/master.json').write_text(json.dumps(dict(groups=groups,shapes=shapes),separators=(',',':')))

def svg(frame,dst):
 from motion import pose,layer
 state=pose(frame)
 palette=list(dict.fromkeys(s['fill'] for s in shapes if s['fill']))
 classes={c:'c'+str(i) for i,c in enumerate(palette)}
 def num(v):return f'{float(v):.1f}'.rstrip('0').rstrip('.') if float(v)%1 else str(int(float(v)))
 def compact(d):return re.sub(r'-?\d*\.?\d+(?:e[-+]?\d+)?',lambda m:num(m.group()),d,flags=re.I).replace(' L','L').replace(' C','C').replace(' Q','Q').replace(' Z','Z')
 o=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" fill="none" stroke="#412b31" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">','<title>Open Wide, Your Majesty — editable manuscript master</title>','<style>'+''.join('.'+classes[c]+'{fill:'+c+'}' for c in palette)+'</style>']
 for name in sorted(groups,key=layer):
  tr=state[name];px,py=groups[name]['pivot'];x,y,rot,sx,sy=tr
  if abs(sx*sy)<1e-7:continue
  o.append(f'<g id="{name}" transform="translate({x:.4f},{y:.4f}) rotate({rot:.4f}) scale({sx:.4f},{sy:.4f}) translate({-px},{-py})">')
  for s in shapes:
   if s['group']!=name:continue
   at=' class="'+classes[s['fill']]+'"' if s['fill'] else ''
   if s['stroke']!=INK:at+=' stroke="'+(s['stroke'] or 'none')+'"'
   if s['width']!=2:at+=' stroke-width="'+num(s['width'])+'"'
   if s['name'].startswith(('LANCE.','SHIELD.','SWORD.')):at+=' id="'+s['name']+'"'
   if 'ellipse' in s:
    x,y,rx,ry=s['ellipse'];o.append(f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{num(rx)}" ry="{num(ry)}"{at}/>')
   else:o.append(f'<path d="{compact(s["d"])}"{at}/>')
  o.append('</g>')
 o.append('<g id="lettering" fill="#68452e" stroke="none" text-anchor="middle" font-family="Georgia,serif"><text x="640" y="71" font-size="28" letter-spacing="4">OPEN WIDE, YOUR MAJESTY</text><text x="640" y="699" font-size="12" letter-spacing="5">A SMALL ACT OF CHIVALRY · XVI</text></g></svg>')
 Path(dst).write_text('\n'.join(o),encoding='utf-8')

if __name__=='__main__':
 prepare()
 for f,name in [(64,'01-the-inconvenience'),(181,'02-the-heave'),(365,'03-the-next-patient')]:svg(f,D/'art'/f'{name}.svg')
 print('MASTER',len(groups),'groups',len(shapes),'editable shapes')
