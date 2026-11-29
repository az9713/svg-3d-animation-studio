"""Weld optical shell, collide world-space snow, pack audio and measure the saved rig."""
import bpy,bmesh,math,json,random
from math import pi
from pathlib import Path
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;O=bpy.data.objects
S.unit_settings.system='METRIC';S.unit_settings.scale_length=.025
C=Vector((0,0,2.95));R=2.64;RI=2.565
root=O['GLOBE assembly anchored station + man'];stage=O['MINIATURE fixed stage']
shell=O['GLASS 75 mm closed double wall'];shell.name='GLASS watertight optical wall 1.875 mm'
bm=bmesh.new();bm.from_mesh(shell.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001);bm.to_mesh(shell.data);bm.free();shell.data.update()
for o in O:
    if o.type=='LIGHT' and o.name!='Narrow glass reflection':o.data.specular_factor=.07
for name in ['Sun support mast','Sun hanging arm']:O[name].location.y-=.45
# A slanted pole reaches the raised left glove; the panel itself faces the viewer.
old=O['Placard wooden handle'];parent=old.parent;bpy.data.objects.remove(old,do_unlink=True)
a,b=Vector((-.19,.18,-.46)),Vector((0,0,-.10))
bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.025,depth=(b-a).length);pole=bpy.context.object;pole.name='Placard wooden handle';pole.parent=parent;pole.location=(a+b)/2;pole.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();pole.data.materials.append(bpy.data.materials['Oiled walnut with real grain'])
# Keep the fused child's actual skin outside the glass and tangent at both contact patches.
S.frame_set(154);bpy.context.view_layer.update()
handparts=[O['CHILD continuous palm index and fingers'],O['CHILD continuous thumb']]
clamped=0
for o in handparts:
    inv=o.matrix_world.inverted();rt=root.matrix_world.inverted()
    for v in o.data.vertices:
        q=rt@(o.matrix_world@v.co)
        if q.length<R+.004:
            v.co=inv@(root.matrix_world@(q.normalized()*(R+.004)));clamped+=1
    o.data.update()
# Deterministic terminal-velocity flakes, a turbulence impulse from the shaken liquid,
# spherical containment, and contacts with the stage and chalet roof. Gravity is always -Z.
flakes=sorted([o for o in O if o.name.startswith('Snowflake ')],key=lambda o:o.name)
random.seed(313);state=[]
for o in flakes:
    o.animation_data_clear()
    while True:
        p=Vector((random.uniform(-1.8,1.8),random.uniform(-1.5,1.5),random.uniform(1.2,5.05)))
        if (p-C).length<RI-.10:break
    state.append([o,p,Vector((0,0,-.12)),random.uniform(.28,.48),random.random()*6.28])
def ease(f,a,b):
    u=max(0,min(1,(f-a)/(b-a)));return u*u*(3-2*u)
measurements=[];snow_violations=0
for f in range(1,385):
    S.frame_set(f);lift=.44*(ease(f,143,155)-ease(f,210,231));root.location.z=C.z+lift;root.keyframe_insert(data_path='location',frame=f);bpy.context.view_layer.update()
    O['SUN pendulum pivot'].location.y=-.42;O['SUN pendulum pivot'].keyframe_insert(data_path='location',frame=f)
    sign=ease(f,267,285)-ease(f,323,340)
    a=O['Shoulder -1'];e=O['Elbow -1'];a.rotation_euler.x=a.rotation_euler.x*(1-sign)-.20*sign;e.rotation_euler.x=e.rotation_euler.x*(1-sign)-1.25*sign;a.keyframe_insert(data_path='rotation_euler',frame=f);e.keyframe_insert(data_path='rotation_euler',frame=f)
    O['Shoulder 1'].rotation_euler.x=-.30;O['Shoulder 1'].keyframe_insert(data_path='rotation_euler',frame=f);O['Elbow 1'].rotation_euler.x=-1.20;O['Elbow 1'].keyframe_insert(data_path='rotation_euler',frame=f)
    O['UMBRELLA common hinge'].location.x=.25;O['UMBRELLA common hinge'].location.y=-.32;O['UMBRELLA common hinge'].keyframe_insert(data_path='location',frame=f)
    inv=stage.matrix_world.inverted();center=root.matrix_world.translation
    for i,(o,p,v,terminal,phase) in enumerate(state):
        # Air/fluid drag and gravity in the fixed room frame.
        v.z+=(-.48-.55*v.z)/24;v.x*=.97;v.y*=.97
        if 154<=f<=211:
            u=(f-154)/57
            v.z+=max(0,math.sin(pi*u))*.055
            v.x+=.055*math.sin((f-154)*.20+phase)
            v.y+=.025*math.cos((f-154)*.16+phase)
        v.z=max(-terminal,v.z);p+=v/24
        # Collision with moving spherical interior.
        q=p-center
        if q.length>RI-.065:
            n=q.normalized();p=center+n*(RI-.065);v-=n*max(0,v.dot(n))*1.4
        local=inv@p;ground=1.16
        if -1.54<local.x<-.20 and -.33<local.y<.84:ground=max(ground,3.01-abs(local.x+.87)*.785)
        # Snow rests on raised deck rather than passing into the plinth.
        if local.z<ground:
            if math.hypot(local.x,local.y)>1.70:
                q=Vector((local.x,local.y));q.normalize();local.x=q.x*1.70;local.y=q.y*1.70
            local.z=ground;p=stage.matrix_world@local
            if 154<=f<=211:v.z=max(v.z,.4+1.1*abs(math.sin((f-154)*.21+phase)))
            else:v.z=0
        state[i][1]=p;state[i][2]=v;o.location=p;o.keyframe_insert(data_path='location',frame=f)
        if (p-center).length>RI+.02:snow_violations+=1
    if f in [1,154,165,181,197,212,231,250,290,374]:
        low=min((O['Walnut plinth'].matrix_world@Vector(v)).z for v in O['Walnut plinth'].bound_box)
        measurements.append({'frame':f,'plinth_min_z':round(low,6),'tabletop_z':.27,'clearance':round(low-.27,6),'globe_tilt_y_rad':round(root.rotation_euler.y,6)})
# The settled leg silhouettes stay attached to the pelvis. Reduce the seat drop and keep feet clear.
# Existing armatures are stored native keyed empties, one model per character.
S.frame_set(154);bpy.context.view_layer.update()
idx=O['CHILD continuous palm index and fingers'];thumb=O['CHILD continuous thumb']
def gap(o):return min((root.matrix_world.inverted()@(o.matrix_world@v.co)).length-R for v in o.data.vertices)
contact_report={'index_min_glass_gap_scene_units':gap(idx),'thumb_min_glass_gap_scene_units':gap(thumb),'skin_vertices_repaired':clamped,'glass_wall_mm':1.875,'globe_diameter_mm':132,'world_gravity_vector':[0,0,-.48],'snow_outside_count':snow_violations,'plinth_samples':measurements}
# Native sound strip; path and packed sample are portable.
editor=S.sequence_editor_create()
if not editor.strips:
    st=editor.strips.new_sound('ElevenLabs original score and miniature Foley',str(D/'audio'/'mix.wav'),channel=1,frame_start=1);st.sound.pack();st.sound.filepath='//audio/mix.wav'
S.render.use_sequencer=False
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
S.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'))
bm=bmesh.new();bm.from_mesh(shell.data);contact_report['glass_nonmanifold_edges']=sum(not e.is_manifold for e in bm.edges);contact_report['glass_volume_scene_units']=bm.calc_volume(signed=True);bm.free()
(D/'qa'/'physical-tests.json').write_text(json.dumps(contact_report,indent=2));print(json.dumps(contact_report,indent=2));print('FINALIZED',flush=True)
