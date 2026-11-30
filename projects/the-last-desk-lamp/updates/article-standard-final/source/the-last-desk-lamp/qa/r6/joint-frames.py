import bpy,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
D=Path(bpy.data.filepath).parent;s=bpy.context.scene
previous={};dotmin=1.;bend={};separation=0.
# Datum centers come from the actual evaluated terminal mesh rings.
datums={}
for o in bpy.data.objects:
    if o.name.startswith(('Articulated femur','Articulated tibia')):
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();datums[o.name]=(sum((v.co for v in list(me.vertices)[:12]),Vector())/12,sum((v.co for v in list(me.vertices)[-12:]),Vector())/12);ev.to_mesh_clear()
sample_times={1+n/4 for n in range(1149)};extrema=set()
# Each scalar limb animation channel's exact cubic derivative extrema are tested
# off-grid too. Handle x is evaluated, not assumed linear in Bezier parameter.
for o in bpy.data.objects:
    if o.name not in datums:continue
    action=o.animation_data.action
    curves=[fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    for fc in curves:
        keys=list(fc.keyframe_points)
        for a,b in zip(keys,keys[1:]):
            yy=[a.co.y,a.handle_right.y,b.handle_left.y,b.co.y];xx=[a.co.x,a.handle_right.x,b.handle_left.x,b.co.x]
            aa=-yy[0]+3*yy[1]-3*yy[2]+yy[3];bb=3*yy[0]-6*yy[1]+3*yy[2];cc=-3*yy[0]+3*yy[1]
            roots=[]
            if abs(aa)<1e-12:
                if abs(bb)>1e-12:roots=[-cc/(2*bb)]
            else:
                discriminant=4*bb*bb-12*aa*cc
                if discriminant>=0:roots=[(-2*bb+discriminant**.5)/(6*aa),(-2*bb-discriminant**.5)/(6*aa)]
            for u in roots:
                if 1e-5<u<1-1e-5:
                    t=(1-u)**3*xx[0]+3*(1-u)**2*u*xx[1]+3*(1-u)*u*u*xx[2]+u**3*xx[3]
                    extrema.add(round(t,8))
sample_times.update(extrema)
for t in sorted(sample_times):
    s.frame_set(math.floor(t),subframe=t%1);bpy.context.view_layer.update()
    for side in [-1,1]:
        for k in range(3):
            ident=str((side,k));f=bpy.data.objects['Articulated femur '+ident];b=bpy.data.objects['Articulated tibia '+ident]
            hip=f.matrix_world@datums[f.name][0];knee=f.matrix_world@datums[f.name][1];other=b.matrix_world@datums[b.name][0];ankle=b.matrix_world@datums[b.name][1]
            gap=(knee-other).length
            if gap>separation:separation=gap;worst_frame=t;worst_leg=ident
            a=(knee-hip).normalized();c=(ankle-knee).normalized();normal=a.cross(c).normalized();angle=math.degrees(a.angle(c));bend[ident]=[min(bend.get(ident,[angle,angle])[0],angle),max(bend.get(ident,[angle,angle])[1],angle)]
            if ident in previous:dotmin=min(dotmin,normal.dot(previous[ident]))
            previous[ident]=normal.copy()
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'times':len(sample_times),'scalar_channel_extrema_times':len(extrema),'time_sampling':'integer and half-frame authored keys plus every unkeyed quarter midpoint and all exact cubic derivative extrema of limb transform channels; includes prior worst132.5/139.5 and adjacentquarters','joint_frame':'actual femur/tibia endpoint vectors; handedness and bend plane inherited from each authored left/right/k pole; no global Euler-sign proxy','minimum_consecutive_hinge_plane_normal_dot':dotmin,'max_femur_tibia_endpoint_separation':separation,'worst_frame':worst_frame,'worst_leg':worst_leg,'bend_angle_ranges_degrees':bend,'anatomy_scope':'insect two-link knee plus fixed ankle/tarsal orientation; no human forearm/palm analog is claimed'}
control='--control' in sys.argv
report['known_bad_control']=control
out=Path(__file__).resolve().parent/('known-bad-joint-control.json' if control else 'joint-frames.json')
out.write_text(json.dumps(report,indent=2));print(report)
if control:assert separation>1e-5,'Known bad joint sample must be rejected'
else:assert dotmin>.99 and separation<1e-5
