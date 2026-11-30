from pathlib import Path
import json
W=Path(__file__).resolve().parent/'source-project'
p=W/'author.py';s=p.read_text()
def rep(a,b):
 global s
 assert a in s,a[:90];s=s.replace(a,b,1)
rep("  group(dragon+'.body')\n  # Sinuous tail", "  group(dragon+'.tail',(1018,490))\n  # Sinuous tail")
rep("  # Wing's membranes and spars connect directly to shoulder.","  group(dragon+'.wing',(953,432))\n  # Wing is behind the barrel; its shoulder-root is a real shared datum.")
rep("  path('M799,383", "  group(dragon+'.body')\n  path('M799,383")
a=s.index('  # Scale rows follow the barrel.');b=s.index('  # Far and near legs',a)
s=s[:a]+'''  # Scales follow barrel curvature: narrowing and inclined at the flanks.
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
''' +s[b:]
rep("  path('M963,520", "  group(dragon+'.leg.far',(951,528))\n  path('M963,520")
rep("  path('M1033,504", "  group(dragon+'.leg.near',(1020,518))\n  path('M1033,504")
rep("  path('M885,450", "  group(dragon+'.claw',(890,462))\n  path('M885,450")
rep("  path('M771,307 Q775,285 763,262 Q794,273 802,298 Z',GOLD,INK,2)\n  path('M812,303 Q833,283 834,268 Q851,287 836,317 Z',GOLD,INK,2)","""  # Opaque horn roots interrupt the scalp line, without a closed ink baseline.
  path('M771,307 Q775,285 763,262 Q794,273 802,298 Z',GOLD,None)
  path('M771,307 Q775,285 763,262 Q794,273 802,298',None,INK,2)
  path('M812,303 Q833,283 834,268 Q851,287 836,317 Z',GOLD,None)
  path('M812,303 Q833,283 834,268 Q851,287 836,317',None,INK,2)
  path('M770,308 Q788,309 802,298 M812,304 Q824,312 837,317',None,'#88653a',1.1)""")
rep("   flower(818,348,.8)","   flower(818,348,.8)\n   path('M793,353 Q806,371 822,367 M732,319 Q752,315 772,323',None,PALE,1.3)")
rep("  group(dragon+'.lid')", "  group(dragon+'.strain',(862,419))\n  path('M859,408 Q870,410 876,420 M861,416 Q872,421 878,432',None,INK,1.6)\n  group(dragon+'.lid')")
rep(" for y in [390,396,402]:\n  for x in range(401,439,7):path(f'M{x-2},{y} Q{x},{y+5} {x+3},{y}',None,PALE,.8)",""" for row in range(3):
  for col in range(6):
   x=402+col*6.1+(row%2)*2.5;y=389+row*5.0+3.5*(1-((x-420)/23)**2)
   ellipse(x,y,3.3,2.0,None,'#c7d1c7',.85)
 # Overlapping steel lames and side rivets describe an assembled cuirass.
 for y in [420,435]:
  path(f'M394,{y} Q416,{y+10} 444,{y-1}',None,'#59696d',.9)
 for x,y in [(396,416),(441,415),(397,435),(439,437)]:ellipse(x,y,1.2,1.2,PALE,INK,.6)""")
rep("  path('M-10,-9 L6,-10 Q14,-5 11,1 L7,10 L-8,10 L-14,3 Z','#d1aa7d',INK,2.3)\n  for x in [-4,1,6]:line([(x,-8),(x,5)],'#755244',1)","""  # Concave fist: separated thumb notch, curled finger group and visible cuff.
  path('M-12,-9 Q-12,-14 -6,-14 L4,-12 Q11,-11 12,-5 L8,-2 L10,1 Q11,7 6,10 L-4,11 Q-10,12 -13,7 L-14,2 L-10,0 L-8,4 L-2,5 L4,3 L4,-1 L-2,-3 L-9,-2 Z','#d1aa7d',INK,1.8,name='GRIP.'+name+'.palm-thumb-fingers')
  path('M-9,-2 Q-3,-6 4,-4 M-4,-11 L-3,-6 M1,-10 L2,-5 M6,-8 L7,-4',None,'#755244',.9)
  path('M-12,5 Q-7,9 -2,8',None,PALE,1)""")
rep("  path('M-17,-14 L0,-15 L4,-5 L22,0 L24,7 L-20,7 Z','#646c69',INK,2.5)\n  path('M-16,3 L18,3',None,PALE,1.5)","""  # Same toe/heel support datums; instep notch and articulated toe plates.
  path('M-15,-16 Q-5,-18 1,-12 L3,-5 Q10,-1 19,0 L24,4 L24,7 L6,7 L3,4 L-5,4 L-8,7 L-20,7 L-20,1 L-14,-2 Z','#646c69',INK,2.0,name='BOOT.'+name+'.sabaton')
  path('M-14,1 Q-7,-3 2,-2 M6,0 L5,4 M12,1 L11,5 M-18,5 L-9,5 M7,6 L22,6',None,PALE,1.05)""")
# Gatehouse construction receives the same functional-detail treatment.
rep(" # Gilded growing marginalia", """ # Drawn gate leaf, iron straps and stone arch joints clarify construction.
 for y in [467,512,552]:
  line([(150,y),(175,y)],'#9c7a55',2)
  for x in [152,173]:ellipse(x,y,1.1,1.1,GOLD,None)
 for x in [157,165]:line([(x,447),(x,572)],'#6c5951',.8)
 for a in [205,230,255,280,305,330]:
  z=math.radians(a);line([(162.5+23.5*math.cos(z),457+24*math.sin(z)),(162.5+31*math.cos(z),457+31*math.sin(z))],INK,.9)
 # Gilded growing marginalia""")
p.write_text(s)
p=W/'motion.py';s=p.read_text()
s=s.replace("  return base+{'body':0,'mouth':1,'jaw':4,'head':5,'lid':6}.get(part,0)*.1", "  return base+{'tail':-.2,'wing':-.1,'body':0,'leg':.03,'claw':.04,'strain':.55,'mouth':1,'jaw':4,'head':5,'lid':6}.get(part,0)*.1")
s=s.replace(" # A grounded dragon approaches", " load=curve(t,[(0,0),(5.25,0),(5.75,.35),(6.15,.65),(6.45,.35),(6.75,.8),(7,.45),(7.45,1),(7.65,.55),(8.10,1),(8.25,.6),(8.55,.9),(8.92,0)])\n exitmotion=ease(t,11.85,12.05)*(1-ease(t,12.8,12.95))\n # A grounded dragon approaches")
s=s.replace(" setp('red.jaw',820+redx,410+bob,jaw)", """ setp('red.jaw',820+redx,410+bob,jaw)
 # Wing root, tail socket and free foreclaw respond to the same load pulse.
 # Mouth/jaw/tooth contact frames remain unchanged during the braced extraction.
 setp('red.wing',953+redx,432+bob,-4.5*load+2*math.sin(t*7)*exitmotion)
 setp('red.tail',1018+redx,490+bob,3.5*load-7*math.sin(t*8)*exitmotion)
 setp('red.claw',890+redx,462+bob,7*load-7*exitmotion)
 setp('red.leg.far',951+redx,528+bob)
 setp('red.leg.near',1020+redx,518+bob)
 setp('red.strain',862+redx,419+bob,0,load)
""")
s=s.replace(" setp('blue.jaw',820+bx,410,-12,bluevis)", """ setp('blue.jaw',820+bx,410,-12,bluevis)
 for part,pivot,a in [('wing',(953,432),-1.5),('tail',(1018,490),-2),('claw',(890,462),-2),('leg.far',(951,528),0),('leg.near',(1020,518),0),('strain',(862,419),0)]:
  setp('blue.'+part,pivot[0]+bx,pivot[1],a,0 if part=='strain' else bluevis)
""")
s=s.replace("[(0,0),(6.1,0),(6.75,18)","[(0,0),(5.5,0),(5.9,3),(6.25,3),(6.75,18)")
s=s.replace("(5,8),(6,0),(6.75,-10)","(5,8),(5.65,1),(6.15,-8),(6.45,-4),(6.75,-10)")
s=s.replace(" lean+=.8*math.sin((t-6.1)*26)*(ease(t,6.1,6.4)-ease(t,8.65,8.9))", " lean+=1.8*math.sin((t-5.5)*8)*(ease(t,5.5,5.75)-ease(t,8.55,8.9))")
s=s.replace("setp('knight.hand.'+n,*tr,lancea if 5.5<=t<=10.3 else 0)","setp('knight.hand.'+n,*tr,lancea if 5.5<=t<=10.3 else 0,1,1-.08*load)")
p.write_text(s)
for n in ['build.py','pack_scene.py']:
 p=W/n;s=p.read_text().replace("render.threads=3","render.threads=2");p.write_text(s)
p=W/'validate_svg.py';s=p.read_text().replace("helper=SKILL/'scripts/check_svg_budget.py'","helper=D/'helpers/check_svg_budget.py'\n  if not helper.exists():helper=SKILL/'scripts/check_svg_budget.py'");p.write_text(s)
(R:=W.parent).joinpath('FINAL-SOURCE-BRIEF.md').write_text('''This is the ONE final OpenWide R3 source pass. No second creative pass follows assessment. Original329ab source/native/evidence are preserved; published movies remain unchanged.

Functional families and authored work: Knight's assembled plate/lame/collar links, shaped thumb/finger grip and articulated sabaton; red/blue dragon's horn roots, dorsal spines, shoulder/wing socket, tail socket, curved scale fields and separate neck/belly mark systems; lance/shaft/ferrule/pennant and shield retain their actual locked contact artwork; castle gate leaf/iron straps/arch masonry, ground support, folio/border/flowers, sword/scabbard and smoke remain the manuscript stage.

Coordinated effort is one load curve driving the knight's preparatory lean and fist compression, dragon shoulder-rooted wing, tail, free foreclaw and neck strain lines. Jaw/tooth/boot brace contacts and knee branches stay unchanged. The red exit gains appendage response; a physically solved walk or force simulation is not claimed. The blue patient's original curled horn/rosette identity gains a distinct cheek/brow contour and restrained wing/tail posture.

This remains intentionally layered, flat manuscript artwork. No volumetric joint/palm certificate or self artistic score is implied. The parent owns the one full film and independent final assessment. Failed tests stay in the final candidate, UNAPPROVED, under the user cap.
''')
print('FINAL_SOURCE_AUTHORED; NO_ASSESSMENT_OR_SECOND_PASS')
