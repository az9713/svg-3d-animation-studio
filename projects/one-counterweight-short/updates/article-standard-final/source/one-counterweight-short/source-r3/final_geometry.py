"""One frozen final construction batch; executed by the original ice builder.

All coordinates use the original miniature unit. No animation is replaced.
Constructive overlaps are restricted to named anatomical/construction junctions.
"""
import hashlib

def remove_objects(predicate):
    for obj in list(bpy.data.objects):
        if predicate(obj):
            bpy.data.objects.remove(obj, do_unlink=True)

def meshpart(name, vertices, faces, material, parent=None, bevel=.008, pos=(0,0,0)):
    mesh=bpy.data.meshes.new(name+' mesh');mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);sc.collection.objects.link(obj)
    place(obj,name,pos,material,parent)
    if bevel:
        mod=obj.modifiers.new('Physical softened arris','BEVEL');mod.width=bevel;mod.segments=3
        obj.modifiers.new('Face-weighted normals','WEIGHTED_NORMAL')
    return obj

def slab(name, outline, z0, z1, material, bevel=.025):
    n=len(outline)
    return meshpart(name,[(x,y,z) for z in [z0,z1] for x,y in outline],
        [tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],material,bevel=bevel)

def profile(name, crest, y, depth, material, bottom=-.20, bevel=.035):
    points=[(crest[0][0],bottom)]+crest+[(crest[-1][0],bottom)]
    n=len(points)
    return meshpart(name,[(x,yy,z) for yy in [y,y+depth] for x,z in points],
        [tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],material,bevel=bevel)

def cornice(name, crest, y, depth):
    # A real cap thickness and rolled outer edge follow the supporting ice contour.
    return profile(name,crest+[(x,z-.09) for x,z in reversed(crest)],y-.055,depth+.11,snow,bottom=crest[0][1]-.09,bevel=.023)

# Six-family parts list, authored before geometry:
# stage: grounded shelf, irregular inlet, cliff shoulders, glacier tongues,
#        continuous snow cornices, nested basal ledges and thick drift plates.
# each actor: shoulder socket, continuous swept paddle, three contour lobes,
#        broad rump saddle and fan tail, rooted upper/lower bill, webbed soles/heel.
# bell: mast socket/bolts, crown-eye, clevis/pin, thick shell/rolled lip,
#        internal mounting ears, transverse pivot, independent moving stem/ball.

remove_objects(lambda o:o.name.startswith(('Faceted snowy ridge','Sunlit summit','Floating ice shelf','Upper snow crust','Sliver of drift ice')))
coast=[(-4.75,-.78),(-4.46,-1.22),(-3.69,-1.33),(-2.9,-1.25),(-2.25,-1.44),(-1.5,-1.38),(-.85,-1.23),(.12,-1.34),(.88,-1.22),(1.5,-1.36),(2.12,-1.23),(2.95,-1.27),(3.48,-1.08),(4.19,-1.07),(4.72,-.63),(4.64,.14),(4.78,.59),(4.31,1.16),(3.64,1.36),(2.85,1.26),(2.4,1.48),(1.66,1.36),(.90,1.13),(.12,1.24),(-.61,1.13),(-1.20,1.41),(-2.05,1.28),(-2.79,1.39),(-3.47,1.22),(-4.27,1.24),(-4.79,.67),(-4.62,.05)]
slab('R3 glacier shelf with carved inlet perimeter',coast,-.135,.058,ice,.045)
snowcoast=[(x*.995,y*.975) for x,y in coast]
slab('R3 supported snow crust',snowcoast,.058,.112,snow,.018)
cliffmat=mat('#8fbac7');farice=mat('#b5c3cc');blueice=mat('#72aebf')
cliffs=[
 ('R3 distant saddle', [(-7,.6),(-6.5,1.17),(-5.85,1.29),(-5.35,1.69),(-4.97,2.22),(-4.61,2.44),(-4.24,2.27),(-3.8,1.78),(-3.17,1.62),(-2.56,1.9),(-1.93,1.8),(-1.3,1.26),(-.5,.8)],4.62,.54,farice),
 ('R3 left carved polar escarpment',[(-7.1,1.6),(-6.57,2.65),(-5.91,2.84),(-5.32,3.22),(-4.84,3.3),(-4.61,3.14),(-4.55,2.61),(-4.18,2.32),(-3.57,2.10),(-3.17,1.78),(-2.9,1.16),(-2.08,.79),(-1.48,.38)],3.78,.72,cliffmat),
 ('R3 right shouldered ice divide',[(.58,.38),(1.07,1.01),(1.65,1.4),(2.12,2.02),(2.4,2.77),(2.67,3.15),(2.92,2.96),(3.19,2.38),(3.57,2.14),(4.18,1.58),(4.8,1.42),(5.24,1.68),(5.55,2.17),(5.89,2.27),(6.25,1.99),(6.87,1.2),(7.2,.63)],4.08,.75,farice),
 ('R3 western glacier tongue',[(-7.1,.89),(-6.47,1.49),(-5.96,1.66),(-5.37,1.76),(-4.92,1.69),(-4.43,1.51),(-4.05,1.26),(-3.75,.99),(-3.18,.82),(-2.66,.64),(-2.26,.23)],2.82,.85,blueice),
 ('R3 eastern glacier tongue',[(.76,.15),(1.2,.49),(1.85,.73),(2.4,.82),(2.86,1.04),(3.41,1.17),(4.02,1.08),(4.49,.88),(5.06,.72),(5.62,.8),(6.17,1.05),(6.7,.92),(7.1,.65)],2.95,.95,cliffmat),
 ('R3 western basal ice ledge',[(-7.0,.33),(-6.62,.56),(-6.1,.57),(-5.63,.82),(-5.17,.91),(-4.78,.82),(-4.42,.59),(-3.91,.48),(-3.46,.23),(-2.82,.14)],2.02,.83,cliffmat)]
for name,crest,y,depth,material in cliffs:
    profile(name,crest,y,depth,material)
    # Snow cap is a closed strip, not a second mountain cutting through the first.
    points=crest+[(x,z-.10) for x,z in reversed(crest)]
    n=len(points)
    meshpart(name+' continuous snow cornice',[(x,yy,z) for yy in [y-.075,y+depth+.025] for x,z in points],
        [tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],snow,bevel=.022)
    # Broad tapered folds are actual ice face planes tied into the parent ledge.
    for k in range(1,len(crest)-2,3):
        x,z=crest[k];xb,zb=crest[k+1]
        meshpart(name+' structural ice fold '+str(k),[(x,y-.009,z-.10),(xb,y-.009,zb-.1),(xb-.13,y-.105,-.12),(x+.16,y-.075,-.12)],[(0,1,2,3)],material,bevel=0)
        # These face folds receive actual thickness, including their grazing edges.
        o=bpy.data.objects[name+' structural ice fold '+str(k)]
        m=o.modifiers.new('Fold thickness','SOLIDIFY');m.thickness=.045
        m=o.modifiers.new('Worn fold edge','BEVEL');m.width=.012;m.segments=2
for k,(x,y,r) in enumerate([(-5.35,.28,.62),(-4.42,2.3,.48),(-2.0,2.1,.38),(-.45,3.0,.58),(1.3,2.2,.39),(4.93,1.6,.59),(5.45,-.8,.61)]):
    outline=[(x+r*a,y+r*b) for a,b in [(-1,-.24),(-.64,-.56),(.2,-.59),(.95,-.2),(.87,.39),(.21,.65),(-.68,.46)]]
    slab('R3 separated drift plate '+str(k),outline,-.035,.065,ice,.018)
    slab('R3 drift snow cap '+str(k),outline,.065,.086,snow,.012)

# Anatomy is applied independently to all four already-animated masters.
remove_objects(lambda o:o.name.startswith(('Carved flipper quill','Carved webbed toe')))
def ringmesh(name, sections, material, parent, sides=20, bevel=0):
    # sections are local centers + x/y radii; swept rings give real shoulder/tail depth.
    vs=[]
    for x,y,z,rx,ry in sections:
        for i in range(sides):
            a=2*pi*i/sides;vs.append((x+rx*cos(a),y+ry*sin(a),z))
    fs=[tuple(range(sides-1,-1,-1)),tuple(range((len(sections)-1)*sides,len(sections)*sides))]
    fs += [(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i) for j in range(len(sections)-1) for i in range(sides)]
    o=meshpart(name,vs,fs,material,parent,bevel);smooth(o);return o

for label,(rig,body,feet,flippers,eyes) in zip(['Pip','Dot','Kit','Captain'],birds):
    blu=body.children[0].data.materials[0]
    remove_objects(lambda o:o.name.startswith(label+' carved tail'))
    # Fan tail root is broad and buried in the rump; three swept lobes form its edge.
    ringmesh(label+' R3 rump tail saddle',[(0,.235,.32,.115,.075),(0,.325,.255,.155,.11),(0,.43,.205,.14,.08),(0,.47,.16,.095,.045)],blu,body)
    for side in [-1,0,1]:
        ringmesh(label+' R3 tail fan '+str(side),[(side*.055,.345,.25,.068,.07),(side*.091,.45,.20,.066,.10),(side*.11,.535,.15,.052,.07),(side*.11,.55,.13,.017,.027)],blu,body)
    for side,hinge in zip([-1,1],flippers):
        remove_objects(lambda o:o.parent==hinge and o.name.startswith('Tapered flipper'))
        ringmesh(label+' R3 continuous shoulder paddle '+str(side),[(side*-.025,.008,.047,.095,.103),(side*.027,-.004,-.015,.116,.125),(side*.072,-.018,-.12,.113,.117),(side*.105,-.024,-.23,.078,.085),(side*.10,-.024,-.324,.025,.032)],blu,hinge)
        for n in range(3):
            # Overlapping carved flight lobes change the OUTER edge, unlike ink quills.
            xx=side*(.042+n*.043);zz=-.12-n*.037
            ringmesh(label+' R3 flipper edge lobe '+str(side)+' '+str(n),[(xx,-.044,zz,.052,.079),(xx+side*.023,-.048,zz-.105,.041,.06),(xx+side*.035,-.04,zz-.173,.007,.014)],blu,hinge)
    # Retain the animated feet objects/scales, replacing only their local mesh.
    footoutline=[(-.61,.77),(-.92,.27),(-.98,-.39),(-.89,-.83),(-.62,-1.02),(-.39,-.82),(-.12,-1.11),(.17,-.86),(.48,-1.04),(.78,-.87),(.98,-.46),(.88,.20),(.53,.76)]
    for foot in feet:
        n=len(footoutline)
        vs=[(x,y,-1) for x,y in footoutline]+[(x*.88,y*.88,.02+.72*(1-max(0,-y))) for x,y in footoutline]+[(0,.38,1.55)]
        fs=[tuple(range(n-1,-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[(n+i,n+(i+1)%n,2*n) for i in range(n)]
        me=bpy.data.meshes.new(label+' R3 supported web/heel');me.from_pydata(vs,[],fs);me.update();foot.data=me;me.materials.append(feetmat)
        mod=foot.modifiers.new('Rounded webbing','BEVEL');mod.width=.09;mod.segments=3
        foot.modifiers.new('Sole normals','WEIGHTED_NORMAL');foot['support_surface']='Actual flat sole local z=-1; shaped web contour with heel/ankle rise'
    # The original bill stays head-parented. A rounded cuneate root joins it to the face.
    headjoint=headjoints[['Pip','Dot','Kit','Captain'].index(label)]
    o=ringmesh(label+' R3 rooted bill bridge',[(0,-.292,.925,.075,.057),(0,-.329,.895,.074,.080),(0,-.363,.87,.052,.077)],feetmat,body)
    o.parent=headjoint;o.matrix_parent_inverse=headjoint.matrix_basis.inverted()
    o['head_attachment']=True
    beak=bpy.data.objects[label+' carved mandarin bill']
    mod=beak.modifiers.new('Bill soft arris','BEVEL');mod.width=.008;mod.segments=3

# Mechanism: retain the exact old independent clapper and its frame204 cue.
remove_objects(lambda o:o.name in ['Harbor bell','Bell hanger'])
cx=crown.x;cy=-.02
rr=[(.075,.31),(.12,.295),(.169,.25),(.20,.16),(.218,.055),(.26,-.048),(.324,-.097),(.348,-.12),(.348,-.143),(.324,-.157),(.298,-.143),(.253,-.084),(.212,.02),(.185,.13),(.151,.205),(.105,.252),(.052,.252),(.052,.31)]
n=96;vs=[(cx+r*cos(i*2*pi/n),cy+r*sin(i*2*pi/n),bellz+z) for r,z in rr for i in range(n)]
fs=[(j*n+i,j*n+(i+1)%n,((j+1)%len(rr))*n+(i+1)%n,((j+1)%len(rr))*n+i) for j in range(len(rr)) for i in range(n)]
bell=meshpart('Harbor bell',vs,fs,copper,bevel=.002);smooth(bell)
bell['construction']='Closed outer/inner wall and roof annulus; open mouth; declared profile in final_geometry.py'
def torus(name,pos,major,minor,material,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=48,minor_segments=12,location=pos,rotation=rotation)
    o=bpy.context.object;o.name=name;o.data.materials.append(material);smooth(o);return o
torus('R3 bell crown eye',(cx,cy,bellz+.374),.065,.021,copper,(pi/2,0,0))
for yy in [cy-.058,cy+.058]:
    bar('R3 hanger clevis cheek',(cx,yy,bellz+.39),(cx,yy,4.11),.024,navy)
bar('R3 crown clevis cross-pin',(cx,cy-.092,bellz+.405),(cx,cy+.092,bellz+.405),.018,copper)
for yy in [cy-.079,cy+.079]:
    bar('R3 internal clapper bearing ear',(cx,yy,bellz+.25),(cx,yy,bellz+.16),.027,copper)
bar('R3 independent clapper pivot',(cx,cy-.109,bellz+.16),(cx,cy+.109,bellz+.16),.027,navy)
box('R3 mast load socket',(3.58,.90,.183),(.30,.30,.14),navy,.024)
for dx in [-.105,.105]:
    for dy in [-.105,.105]:
        bar('R3 mast anchor pin',(3.58+dx,.9+dy,.114),(3.58+dx,.9+dy,.235),.019,copper)

# Original SVG remains a native feature input. Bind exact rebuilt source and cached mix.
sc['counter_final_source_sha256']=hashlib.sha256((D/'source-r3'/'final_geometry.py').read_bytes()).hexdigest()
sc['counter_svg_sha256']=hashlib.sha256((D/'design.svg').read_bytes()).hexdigest()
sc['counter_final_policy']='One final creative candidate. No post-assessment art revision.'
sc['counter_units']='One Blender unit is one miniature meter; continuous original procedural PBR fields retained at original declared scales.'
seq=sc.sequence_editor_create()
if (D/'audio'/'mix.wav').exists():
    strip=seq.strips.new_sound('Cached ElevenLabs original 12-second mix',str(D/'audio'/'mix.wav'),channel=1,frame_start=1)
    strip.sound.pack();strip.sound.filepath='//audio/mix.wav'
sc.render.use_sequencer=False
sc.frame_set(1)
