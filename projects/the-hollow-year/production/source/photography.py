# Studio sweep. The large floor reflects changing seasonal light and receives the real contact shadow.
floor=material('Studio cyclorama',(.052,.060,.046),(.135,.139,.10),.34,.8,.0001)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.69))
o=bpy.context.object;o.name='Continuous studio sweep';o.data.materials.append(floor)
def lamp(name,loc,size,powers,colors):
    d=bpy.data.lights.new(name,'AREA');d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(V((0,0,.4))-o.location).to_track_quat('-Z','Y').to_euler()
    season(d,'energy',powers);season(d,'color',colors)
lamp('Dawn window',(-3.6,-4.5,6),4.5,[550,290,390,320],[(1,.84,.70),(.64,.78,1),(1,.64,.37),(.79,.87,1)])
lamp('High rim • across the pool',(1.5,3.8,5.2),3.0,[780,820,1350,770],[(1,.91,.67),(.74,.88,1),(1,.62,.28),(.85,.92,1)])
lamp('Low card • eye catchlight',(3.3,-4,2.9),3.8,[190,230,115,240],[(.84,1,.91),(.60,.85,.97),(1,.79,.58),(.67,.80,1)])
exec(compile((P/'source/weather.py').read_text(encoding='utf-8-sig'), 'weather.py','exec'),globals())
exec(compile((P/'source/flight.py').read_text(encoding='utf-8-sig'),'flight.py','exec'),globals())
s.frame_set(1)
s['reference']='OpenAI ChatGPT Learn / From concept art to editable SVGs and 3D scenes / woodland comparison, right-hand model'
s['sequence']='One unbroken 384-frame camera move through four overlapping seasons'
s['herbarium_source']='source/botanical-plates.svg'
bpy.context.preferences.filepaths.save_version=0
mixfile=P/'Woodland soundscape.wav'
if mixfile.exists():
    seq=s.sequence_editor_create()
    strip=seq.strips.new_sound('Original woodland soundscape',str(mixfile),1,1)
    strip.sound.pack()
    strip.sound.filepath='//Woodland soundscape.wav'
    s.render.use_sequencer=False
bpy.ops.wm.save_as_mainfile(filepath=str(P/'The Hollow Year.blend'),compress=True)
print('SAVED WOODLAND',len(s.objects),flush=True)
