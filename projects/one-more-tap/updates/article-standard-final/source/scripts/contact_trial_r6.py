"""Apply the bounded r6 contact plan to the native r5 actor; no external assets.
Also invoked by build.py --r6-contact after its existing reconstruction hook.
"""
import bpy, sys, math, json, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'scripts'))
import contact_plan_r6 as plan
S=bpy.context.scene
OUT=D/'checks'/'r6-contact-trial';OUT.mkdir(exist_ok=True)
BASE=D/'checks/r5-failed-controls/f1ab-before-physical-reblock/One More Tap.blend'
base_hash=hashlib.sha256(BASE.read_bytes()).hexdigest()
root=bpy.data.objects['JO MASTER'];rig=bpy.data.objects['JO anatomical deformation']
booleans=[]
for ob in bpy.data.objects:
    for mod in ob.modifiers:
        if mod.type=='BOOLEAN':booleans.append((mod,mod.show_viewport));mod.show_viewport=False
root.animation_data_clear()
# Keep the real standing deck and rail geometry fixed; reconstruct regularly spaced
# cylindrical crosspieces. This is one initial staging change, never an animated fix.
silver=bpy.data.materials['Brushed silver']
for ob in list(bpy.data.objects):
    if ob.name.startswith('Hatch ladder rung'):bpy.data.objects.remove(ob,do_unlink=True)
for i,z in enumerate(plan.RUNG_Z):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.035,depth=.72,location=(1.52,1.05,z),rotation=(0,math.pi/2,0))
    ob=bpy.context.object;ob.name='R6 rung %02d'%i;ob.data.materials.append(silver)
    bevel=ob.modifiers.new('Welded tread arris','BEVEL');bevel.width=.002;bevel.segments=2
    for p in ob.data.polygons:p.use_smooth=True
    ob['fixed_support']=True;ob['functional_parts']='solid round tread; rail-to-tread lap joint; bevelled ends; opposed fixed rails'
feet={}
for side in (-1,1):
    shoe=bpy.data.objects['JO tap shoe'+str(side)];sole=bpy.data.objects['JO silver tap plate'+str(side)]
    for ob in (shoe,sole):ob.parent=None;ob.animation_data_clear();ob.scale=(1,1,1)
    feet[side]=(shoe,sole)

previous={}
bake_frames=sorted(set([i/2 for i in range(2,769)]+[i/16 for i in range(260*16,378*16+1)]))
for index,f in enumerate(bake_frames):
    S.frame_set(int(f),subframe=f-int(f))
    r,yaw=plan.root(f);root.location=r;root.rotation_euler=(0,0,yaw);root.scale=(1,1,1)
    root.keyframe_insert(data_path='location',frame=f);root.keyframe_insert(data_path='rotation_euler',frame=f)
    inv=Matrix.Rotation(-yaw,3,'Z');R=Vector(r)
    for side in (-1,1):
        h,k,a=[inv@(Vector(p)-R) for p in plan.limb(f,side)]
        hinge=(k-h).cross(a-k).normalized();desired={}
        for part,start,end in [('thigh',h,k),('shin',k,a)]:
            name=part+str(side);y=(end-start).normalized();x=hinge;z=x.cross(y).normalized()
            M=Matrix((x,y,z)).transposed().to_4x4();M.translation=start;desired[name]=M
            bone=rig.data.bones[name];pb=rig.pose.bones[name]
            base=desired[bone.parent.name]@bone.parent.matrix_local.inverted()@bone.matrix_local if bone.parent else bone.matrix_local
            pb.matrix_basis=base.inverted()@M
            pb.scale=(1,1,1)
            if name in previous and pb.rotation_quaternion.dot(previous[name])<0:pb.rotation_quaternion.negate()
            previous[name]=pb.rotation_quaternion.copy()
            for attr in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=attr,frame=f)
        fp=plan.foot(f,side);p=Vector(fp['position'])
        for ob in feet[side]:
            ob.location=p+(Vector((0,0,-.086)) if ob==feet[side][1] else Vector())
            ob.rotation_euler=(0,0,fp['yaw']);ob.keyframe_insert(data_path='location',frame=f);ob.keyframe_insert(data_path='rotation_euler',frame=f)
    if index%250==0:print('R6_BAKE_PROGRESS',f,flush=True)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
S['r6_contact_scope']='JO legs/contact reblock only. Arms, skin/clothing and artistic acceptance UNVERIFIED.'
S['r6_failed_control_sha256']=base_hash
for mod,value in booleans:mod.show_viewport=value
S.frame_set(316);bpy.context.view_layer.update()
target=OUT/'One More Tap-r6-contact.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(target))
(OUT/'contact-plan.json').write_text(json.dumps({'failed_control_sha256':base_hash,'native_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),D/'scripts/contact_plan_r6.py',D/'scripts/build.py']},'leg_length_m':plan.LEG_LENGTH,'rung_z_m':plan.RUNG_Z,'steps':[dict(raw_side=s,anatomical_side='RIGHT' if s<0 else 'LEFT',release=a,settle=b,ankle_m=p,yaw_rad=y,support=n) for s,a,b,p,y,n in plan.STEPS],'scope':S['r6_contact_scope'],'pipeline':'existing SVG -> original build.py -> original reconstruct_r5.py -> opt-in private contact reblock -> native Blender -> local Workbench evidence'},indent=2))
print('R6_CONTACT_NATIVE',target,flush=True)
