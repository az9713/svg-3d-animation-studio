"""A brass reading lamp and a silk moth in a midnight naturalist's library."""
parts=json.loads((D/'curves.json').read_text())
wood=mat('#623425',0,.38);edge=mat('#a05d39');brass=mat('#d5a858',.72,.31)
teal=mat('#216461',.36,.32);dark=mat('#292233',.16);ink=mat('#47373a');paper=mat('#f1d99d')
pale=mat('#f8d995',.12,.32);leaf=mat('#92704b');night=mat('#233446')
box('Beveled walnut desktop',(0,0,-.28),(14,6,.55),wood,.13)
for i in range(14):
    x=-6.5+i
    line('Walnut fine inlay',[(x+.015*sin(j*1.1+i),-2.85+j*.52,.001) for j in range(12)],.006,edge)
box('Walnut front lip',(0,-2.94,-.21),(13.8,.12,.12),brass,.035)
box('Midnight wall',(0,3.7,3.7),(19,.4,9),night,.1)
# Rain-blue arched observatory window with copper mullions and a crescent moon.
sky=mat('#294557',0,.5,.075);trim=mat('#738488',.35)
def arch(xc,y,bottom,w,shoulder,m):
    pts=[(-w,bottom),(w,bottom),(w,shoulder)]+[(w*cos(i*pi/40),shoulder+w*sin(i*pi/40)) for i in range(1,41)]
    verts=[(x+xc,y,z) for x,z in pts];me=bpy.data.meshes.new('Arch');me.from_pydata(verts,[],[list(range(len(verts)))]);me.update()
    o=bpy.data.objects.new('Observatory window',me);sc.collection.objects.link(o);o.data.materials.append(m)
    line('Copper architrave',verts+[verts[0]],.062,trim)
arch(.8,3.42,.08,2.25,3.2,sky)
moon=mat('#ffd594',0,.44,1.2)
ball('Moon disk',(1.56,3.34,3.31),(.40,.027,.40),moon)
import random
stars=random.Random(891)
for j in range(42):
    x=stars.uniform(-1.28,2.8);z=stars.uniform(1.5,4.15)
    ball('Distant pinpoint',(x,3.33,z),(.013,.008,.013),moon)
for x in [-.52,.8,2.12]:
    top=3.2+(2.25**2-(x-.8)**2)**.5
    bar('Cast window mullion',(x,3.22,.1),(x,3.22,top),.046,trim)
bar('Transom',(-1.44,3.22,2.90),(3.04,3.22,2.90),.046,trim)
for side in [-1,1]:
    for j in range(6):
        x=(-5.1+j*.38) if side<0 else (3.4+j*.38)
        h=1.1+(j*17%8)*.14;m=mat(['#704751','#28544f','#785236','#414864'][j%4])
        box('Clothbound volume',(x,1.85,h/2),(.34,.85,h),m,.04)
        for z in [.17,h-.23,h-.13]:box('Gilt spine rule',(x,1.415,z),(.29,.012,.026),brass,.004)
# A tilted book block on a wedge. All printed illustrations are on its upper plane.
book=root('Open field guide',(1.1,-.40,.06))
book.rotation_euler.x=radians(26)
# Rear edge elevated; origin is front edge, so board never cuts into the table.
for side in [-1,1]:
    x=side*.94
    box('Leather binding',(x,1.02,0),(1.93,2.11,.09),teal,.055,book)
    box('Gilt paper block',(x,1.02,.075),(1.84,2.02,.11),paper,.04,book)
    box('Top printed leaf',(x,1.02,.14),(1.83,2.0,.015),mat('#f5e7c2'),.018,book)
    for k in range(3):box('Deckled page edges',(x,.022,.06+.025*k),(1.75,.014,.007),leaf,0,book)
    for y in [.13,1.89]:box('Fine page frame',(x,y,.153),(1.68,.009,.003),leaf,0,book)
    for p in [x-.84,x+.84]:box('Fine page frame',(p,1.01,.153),(.009,1.77,.003),leaf,0,book)
bar('Bound spine',(0,.02,.09),(0,2.01,.09),.071,brass,book)
# Sloped rails meet the underside of the cover along their entire upper edge.
for x in [.0,2.2]:
    ya,yb=-.38,1.32
    height=lambda y:.06+(y+.40)*math.tan(radians(26))-.045/cos(radians(26))
    profile=[(ya,-.005),(yb,-.005),(yb,height(yb)),(ya,height(ya))]
    vs=[(x+dx,y,z) for dx in [-.071,.071] for y,z in profile]
    me=bpy.data.meshes.new('Sloped bookrest foot');me.from_pydata(vs,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update()
    o=bpy.data.objects.new('Bookrest cradle',me);sc.collection.objects.link(o);o.data.materials.append(wood)
box('Fore-edge retaining lip',(0,-.064,.005),(3.9,.056,.095),brass,.014,book)
textobj('Guide imprint','FIELD GUIDE',(-.94,1.61,.158),.164,ink,parent=book)
textobj('Printed caption','VII   /   SILK MOTH',(-.94,.29,.159),.103,ink,parent=book)
textobj('Chapter','NOCTURNA',(1,1.72,.159),.139,ink,parent=book)
for i in range(7):
    box('Letterpress lines',(.93,.32+i*.15,.155),(1.22-(i%3)*.09,.018,.002),leaf,0,book)
for side in [-1,1]:
    for n,part in enumerate(parts):
        o=svg_layer(part,lambda x,y:(side*(x-4)*.0055,(47-y)*.0055,0),book,.0002)
        o.data.bevel_depth=0;o.location=(-.94,.99,.161+n*.0011)
ball('Engraved insect body',(-.94,.99,.183),(.04,.19,.012),ink,book)
# Hinged parallelogram arm, with pairs of rails, brass axle caps and a helical spring.
base=(-2.6,.50,.48)
bar('Heavy stepped base',(-2.6,.50,.02),(-2.6,.50,.24),.71,teal,r2=.64)
bar('Spun brass foot',(-2.6,.50,.23),(-2.6,.50,.28),.63,brass,r2=.56)
ball('Pivot housing',(-2.6,.50,.32),(.35,.33,.19),teal)
arms=[]
for n,L in enumerate([1.83,2.21]):
    a=root('Arm with fixed rail length '+str(n))
    for y in [-.115,.115]:
        for z in [-.07,.07]:bar('Parallel enamel rail',(0,y,z),(L,y,z),.04,teal,a)
    for x in [0,L]:
        bar('Brass bearing',(x,-.20,0),(x,.20,0),.123,brass,a)
        for y in [-.205,.205]:ball('Axle cap',(x,y,0),(.065,.017,.065),dark,a)
    line('Tension coil',[(.23+(L-.48)*k/132,-.16+.048*cos(k*pi/3),.048*sin(k*pi/3)) for k in range(133)],.015,brass,a)
    arms.append(a)
head=root('Pivoting enamel shade')
profile=[(.095,.11),(.19,.07),(.215,-.11),(.30,-.25),(.51,-.43),(.55,-.50),(.55,-.54),(.522,-.54),(.49,-.46),(.28,-.28),(.18,-.13),(.16,.03),(.09,.075)]
vs=[(r*cos(i*2*pi/64),r*sin(i*2*pi/64),z) for r,z in profile for i in range(64)]
faces=[(j*64+i,j*64+(i+1)%64,(j+1)*64+(i+1)%64,(j+1)*64+i) for j in range(len(profile)-1) for i in range(64)]
me=bpy.data.meshes.new('Spun enamel shell');me.from_pydata(vs,[],faces);me.update()
o=bpy.data.objects.new('Bell shade with visible ivory lining',me);sc.collection.objects.link(o);place(o,o.name,(0,0,0),teal,head);o.data.materials.append(pale);o.data.materials.append(brass)
for p in me.polygons:p.use_smooth=True;p.material_index=0 if p.index//64<5 else 2 if p.index//64<7 else 1
ball('Warm frosted bulb',(0,0,-.385),(.15,.15,.17),mat('#ffdb83',0,.24,4),head)
spot=light('Functional cone of reading light','SPOT',(0,0,-.55),270,'#ffcc75',.12,parent=head)
spot.data.spot_size=radians(77);spot.data.spot_blend=.65
# Film-local, editable anatomy and acting compiler.
exec(compile((D/'r3_model.py').read_text(),str(D/'r3_model.py'),'exec'))
light('Blue light from window','AREA',(1.2,2.8,4.9),130,'#93c4f8',5,(0,0,1))
light('Soft amber fill','AREA',(-3,-4,5),145,'#ffd0a0',5,(0,0,1.3))
light('Book fill','AREA',(4,-3,4),62,'#90abdf',3,(1,0,1))
# The camera keeps the lamp mechanism and both moths in one tableau.
cam((1.7,-10.2,7.5),(.04,.50,1.51),7.02)
# Soft raking light reveals the silk and the book's relief.
light('Silk edge light','AREA',(3.4,1.4,3.6),95,'#ead4a5',2.2,(1.4,.4,.4))



# Material scales follow the constructed object, with restrained surface relief.
surface_detail(wood,5.2,(.18,6.0,3.5),'#301a19','#75452b',.2,.018)
surface_detail(paper,110,(1,1,1),'#cfb98a','#f4e2bb',.14,.002)
surface_detail(mat('#f5e7c2'),145,(1,1,1),'#ddcda8','#f4e6c3',.10,.0015)
surface_detail(teal,95,(1,1,1),'#194a47','#326d61',.11,.003)
surface_detail(brass,180,(1,1,1),'#bc9958','#d1b373',.04,.0006)
# Woven covers and gilded spine ornaments stay part of their physical book.
for obj in list(bpy.data.objects):
    if obj.name.startswith('Clothbound volume'):
        material=obj.data.materials[0]
        base=material.diffuse_color
        nodes=material.node_tree.nodes;links=material.node_tree.links
        texture=nodes.new('ShaderNodeTexNoise');texture.inputs['Scale'].default_value=170
        relief=nodes.new('ShaderNodeBump');relief.inputs['Strength'].default_value=.18;relief.inputs['Distance'].default_value=.003
        links.new(texture.outputs['Fac'],relief.inputs['Height']);links.new(relief.outputs[0],nodes['Principled BSDF'].inputs['Normal'])
        x,y,z=obj.location
        for side in [-1,1]:
            line('Gilt botanical spine',[(x+side*(.034+.024*sin(k*.27)),1.406,.26+k*.035) for k in range(max(2,round((2*z-.58)/.035)))],.0045,brass)
# A gentle optical falloff subordinates the architecture to the silk and paper.
sc.camera.data.dof.use_dof=True
focus=root('Book and moth focus',(.7,.60,.73))
sc.camera.data.dof.focus_object=focus
sc.camera.data.dof.aperture_fstop=7.1
sc.camera.data.dof.aperture_blades=9

# The authorized cached ElevenLabs mix travels inside the editable native too.
# Disable VSE image compositing: the original render command still renders the 3D scene.
if (D/'audio'/'mix.wav').is_file():
    editor=sc.sequence_editor_create()
    soundtrack=editor.strips.new_sound('Cached ElevenLabs R3 story mix',str(D/'audio'/'mix.wav'),channel=1,frame_start=1)
    soundtrack.sound.pack()
    soundtrack.sound.filepath='//audio/mix.wav'
    sc.render.use_sequencer=False
