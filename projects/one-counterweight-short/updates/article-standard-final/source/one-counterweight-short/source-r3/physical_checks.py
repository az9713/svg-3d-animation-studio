"""Bounded evaluated-surface checks and explicit rejecting controls.

Tests actual soles, deck, cushions, head, bell-shell and clapper meshes.
This is not a general collision solver or continuous-time feasibility proof.
"""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent;s=bpy.context.scene
out=D/'checks'/'final-r3';out.mkdir(parents=True,exist_ok=True)
names=['Pip','Dot','Kit','Captain']
beam=bpy.data.objects['Seesaw axle'];deck=bpy.data.objects['Rigid cedar balance plank'];shell=bpy.data.objects['Harbor bell'];head=bpy.data.objects['Captain round head'];clapper=bpy.data.objects['Brass clapper']
feet=[[o for o in bpy.data.objects[n+' support'].children if o.name.startswith('Planted webbed foot')] for n in names]
def verts(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh()
    vs=[ev.matrix_world@v.co for v in mesh.vertices];fs=[list(p.vertices) for p in mesh.polygons]
    ev.to_mesh_clear();return vs,fs
def tree(obj):
    v,f=verts(obj);return BVHTree.FromPolygons(v,f,all_triangles=False),v
def surface_gap(a,b):
    ta,va=tree(a);tb,vb=tree(b)
    return min([tb.find_nearest(v)[3] for v in va]+[ta.find_nearest(v)[3] for v in vb]),bool(ta.overlap(tb))
def sole_query(foot,offset=0):
    vs,_=verts(foot);tb,_=tree(deck)
    up=beam.matrix_world.to_3x3()@Vector((0,0,1));g=[]
    # Query every evaluated bottom/edge vertex against the actual deck.
    local=[beam.matrix_world.inverted()@v for v in vs]
    low=min(v.z for v in local)
    for v,loc in zip(vs,local):
        if loc.z<low+.004:
            p=v+up*offset
            hit=tb.ray_cast(p+up*.25,-up,.6)
            if hit[0] is not None:g.append((p-hit[0]).dot(up))
    return min(g) if g else None
res={'samples':575,'sampling':'integer and half frames 1..288','failures':[],'scope':'Evaluated sole-to-deck support, travel angle, fixed camera/scenery, board-stop surface clearance, Captain head-to-shell clearance and frame204 clapper contact. No whole-body scene collision approval.','native_sha256':hashlib.sha256((D/'scene.blend').read_bytes()).hexdigest()}
maximum_support=0;min_sole=1e6;min_shell=1e6;min_stop=1e6;max_angle=0;max_step=0;last=None
camera=s.camera.matrix_world.copy();static=[o for o in bpy.data.objects if o.name.startswith('R3') and not o.parent]
fixed={o.name:o.matrix_world.copy() for o in static};shell_collisions=[]
for k in range(575):
    f=1+k/2;s.frame_set(math.floor(f),subframe=f%1)
    support=[]
    for label,pair in zip(names,feet):
        gs=[sole_query(o) for o in pair]
        if any(g is None for g in gs):res['failures'].append({'frame':f,'check':'sole over deck','actor':label});continue
        min_sole=min(min_sole,*gs);nearest=min(abs(g) for g in gs);maximum_support=max(maximum_support,nearest)
        if nearest>.003 or min(gs)<-.003:res['failures'].append({'frame':f,'check':'sole support','actor':label,'gaps':gs})
    angle=beam.rotation_euler.y;max_angle=max(max_angle,abs(math.degrees(angle)))
    if last is not None:max_step=max(max_step,abs(math.degrees(angle-last)))
    last=angle
    if abs(angle)>math.radians(9.65)+.0002:res['failures'].append({'frame':f,'check':'travel limit'})
    if (s.camera.matrix_world.translation-camera.translation).length>1e-5:res['failures'].append({'frame':f,'check':'camera moved'})
    for o in static:
        if max(abs(a-b) for rowa,rowb in zip(o.matrix_world,fixed[o.name]) for a,b in zip(rowa,rowb))>1e-6:res['failures'].append({'frame':f,'check':'scenery drift','object':o.name})
    gap,collision=surface_gap(head,shell);min_shell=min(min_shell,gap)
    if collision:shell_collisions.append(f)
    for cushion in [o for o in bpy.data.objects if o.name.startswith('Rubber end cushion')]:
        gap,collision=surface_gap(deck,cushion);min_stop=min(min_stop,gap)
        if collision:res['failures'].append({'frame':f,'check':'deck-cushion intersection'})
s.frame_set(204)
contact,contact_collision=surface_gap(head,clapper)
if contact>.02:res['failures'].append({'frame':204,'check':'head-clapper distance','gap':contact})
if shell_collisions:res['failures'].append({'check':'Captain head-shell intersection','frames':shell_collisions})
# Known-bad controls deliberately break support and crown clearance in memory only.
valid=sole_query(feet[0][0]);raised=sole_query(feet[0][0],.03);sunken=sole_query(feet[0][0],-.03)
orig=shell.location.copy();shell.location.z-=.40;bpy.context.view_layer.update();badgap,badcollision=surface_gap(head,shell);shell.location=orig;bpy.context.view_layer.update()
controls={'valid_sole_gap':valid,'raised_sole_gap':raised,'sunken_sole_gap':sunken,'raised_rejected':raised is None or abs(raised)>.003,'sunken_rejected':sunken is None or sunken<-.003,'shell_lowered_0.4_intersects_head':badcollision,'shell_control_gap':badgap}
res.update(max_nearest_actual_sole_gap=maximum_support,min_actual_sole_gap=min_sole,min_head_shell_surface_gap=min_shell,min_deck_cushion_surface_gap=min_stop,max_abs_board_angle_deg=max_angle,max_angular_change_deg_per_half_frame=max_step,frame204_actual_head_clapper_gap=contact,frame204_head_clapper_intersects=contact_collision,rejecting_controls=controls,all_controls_reject=controls['raised_rejected'] and controls['sunken_rejected'] and badcollision)
res['bounded_checks_passed']=not res['failures'] and res['all_controls_reject']
(out/'physical-checks.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))
