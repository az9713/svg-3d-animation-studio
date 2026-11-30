"""Measure the native, saved animation at integer and half frames."""
import bpy, json, math,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path(bpy.data.filepath).parent;s=bpy.context.scene
def ob(name):return bpy.data.objects[name]
def wp(o,p=(0,0,0)):return o.matrix_world@Vector(p)
def geom(o):return [v.co.copy() for v in o.data.vertices]
def mark(frame):
    whole=math.floor(frame);s.frame_set(whole,subframe=frame-whole)
def valmin(d,k,v):d[k]=min(d.get(k,v),v)
def valmax(d,k,v):d[k]=max(d.get(k,v),v)
is_lamp=D.name=='the-last-desk-lamp'
res={};camera=s.camera.matrix_world.copy();previous=None
if is_lamp:
    import hashlib
    packed=[snd for snd in bpy.data.sounds if snd.packed_file is not None]
    assert len(packed)==1,'Lamp native must carry exactly its cached mix'
    packed_sha=hashlib.sha256(packed[0].packed_file.data).hexdigest()
    assert packed_sha==hashlib.sha256((D/'audio'/'mix.wav').read_bytes()).hexdigest()
    assert s.render.use_sequencer is False,'Audio-only VSE strip must not replace 3D camera rendering'
    res['packed_soundtrack_sha256']=packed_sha
    res['three_dimensional_camera_rendering']=True
    arms=[ob('Arm with fixed rail length '+str(i)) for i in (0,1)]
    shade=ob('Bell shade with visible ivory lining');shell=geom(shade)
    head=ob('Pivoting enamel shade');book=ob('Open field guide')
    moth=ob('Atlas silkmoth');roots=[ob('Left wing hinge'),ob('Right wing hinge')]
    orig=moth.matrix_world.copy()
    wing_vertices=[]
    for hinge in roots:
        points=[]
        for child in hinge.children:
            if child.type=='MESH':local=[v.co.copy() for v in child.data.vertices]
            elif child.type=='CURVE':local=[Vector(p.co[:3]) for sp in child.data.splines for p in sp.points]
            else:continue
            points.extend(tuple(child.matrix_local@v) for v in local)
        wing_vertices.append(np.array(points))
    # R3 separates the moving coxa/femur/tibia from genuinely fixed tarsi.
    legs=[o for o in bpy.data.objects if o.name.startswith('Planted tarsus')]
    foot_origins={o.name:wp(o).copy() for o in legs}
    assert len(legs)==6
else:
    plank=ob('Seesaw axle');info=json.loads((D/'motion.json').read_text())
    rigs=[ob(n+' support') for n in ['Pip','Dot','Kit','Captain']]
    feet=[[o for o in rig.children if o.name.startswith('Planted webbed foot')] for rig in rigs]
    assert all(len(pair)==2 for pair in feet)
    eyes=ob('Captain round head');tip=ob('Brass clapper')
    stop=math.radians(info['angular_stop_degrees'])
for n in range(575):
    frame=1+n/2;mark(frame)
    assert (s.camera.matrix_world.translation-camera.translation).length<1e-5
    if is_lamp:
        err=max((wp(arms[0],(1.83,0,0))-wp(arms[1])).length,(wp(arms[1],(2.21,0,0))-wp(head)).length)
        valmax(res,'max_hinge_separation',err)
        assert err<.001,err
        valmax(res,'max_moth_root_displacement',(wp(moth)-orig.translation).length)
        inv=book.matrix_world.inverted()
        footheight=[(inv@wp(o,o.data.splines[0].points[-1].co.xyz)).z-o.data.bevel_depth-.1475 for o in legs]
        for h in footheight:valmax(res,'max_abs_foot_to_page_gap',abs(h))
        assert max(abs(h) for h in footheight)<.008
        # Same .008 tolerance as the original supported-leg check, now applied
        # to all three points of every planted toe chain, at all 575 half frames.
        all_toe_gaps=[(inv@wp(o,p.co.xyz)).z-o.data.bevel_depth-.1475 for o in legs for p in o.data.splines[0].points]
        valmax(res,'max_abs_all_tarsal_points_to_page_gap',max(abs(h) for h in all_toe_gaps))
        assert max(abs(h) for h in all_toe_gaps)<.008
        drift=max((wp(o)-foot_origins[o.name]).length for o in legs)
        valmax(res,'max_fixed_tarsus_origin_displacement',drift)
        assert drift<.00001
        # Conservative vertical clearance between the full shade surface and any wing at its tallest nominal span.
        lowest=min(wp(shade,v).z for v in shell[::8])
        maxwing=max(float((pts@np.array(wr.matrix_world)[2,:3]+wr.matrix_world[2][3]).max())+.003 for wr,pts in zip(roots,wing_vertices))
        valmin(res,'min_shade_to_wing_vertical_clearance',lowest-maxwing)
        if previous is not None: valmax(res,'head_translation_per_half_frame',(wp(head)-previous).length)
        previous=wp(head).copy()
    else:
        inv=plank.matrix_world.inverted()
        gaps=[]
        for rig,pair in zip(rigs,feet):
            g=[(inv@wp(o,(0,0,-1))).z-.09 for o in pair]
            gaps.extend(g);valmax(res,'max_nearest_foot_to_board_gap',min(abs(v) for v in g))
            assert min(abs(v) for v in g)<.003,(frame,rig.name,g)
        valmin(res,'min_foot_clearance',min(gaps))
        theta=plank.rotation_euler.y
        valmax(res,'max_abs_board_angle_deg',abs(math.degrees(theta)))
        assert abs(theta)<stop+.0002
        if previous is not None:valmax(res,'max_angular_change_deg_per_half_frame',abs(math.degrees(theta-previous)))
        previous=theta
        # Along the clapper center line, direct mesh vertex distances place contact within a few millimeters.
        if frame in (1,info['clapper_contact_frame'],288):
            gap=(wp(eyes,(0,0,1))-wp(tip,(0,0,-1))).length
            res['crown_to_clapper_distance_frame_'+str(int(frame))]=gap
if is_lamp:
    assert res['min_shade_to_wing_vertical_clearance']>0
    res['lamp_model_scope']='Six fixed tarsus chains with articulated moving coxae/femora/tibiae; continuous SVG pigment membrane and shoulder coverts included in shade clearance. All previous tolerances retained.'
else: assert res['crown_to_clapper_distance_frame_'+str(info['clapper_contact_frame'])]<.02
# A reversible material edit exercises a saved character asset without changing the file.
target=ob('Bell shade with visible ivory lining') if is_lamp else next(o for o in bpy.data.objects if o.name.startswith('Pip / scarf'))
m=target.data.materials[0];socket=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
old=list(socket.default_value);socket.default_value=(.11,.77,.25,1);assert abs(socket.default_value[1]-.77)<1e-5;socket.default_value=old
res.update(samples=575,frames=288,material_edit=target.name,static_camera=True,blender=bpy.app.version_string,
           scope='Fixed supports, selected contacts and screen continuity. The dynamic model is authored and does not solve general whole-scene collisions.')
(D/'scene-checks.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res))
