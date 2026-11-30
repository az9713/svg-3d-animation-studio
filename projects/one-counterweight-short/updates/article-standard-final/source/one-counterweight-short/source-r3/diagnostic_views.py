"""Short Workbench geometry-only inspection, no saved native modification."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(bpy.data.filepath).parent;out=D/'checks'/'final-r3'/'clay';out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;s.frame_set(204);original_camera=s.camera;original_matrix=original_camera.matrix_world.copy();original_scale=original_camera.data.ortho_scale
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.use_sequencer=False
shade=s.display.shading;shade.light='STUDIO';shade.studiolight_rotate_z=.5;shade.color_type='SINGLE';shade.single_color=(.58,.58,.58);shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH';shade.show_specular_highlight=True;shade.background_type='WORLD';s.world.color=(.18,.18,.18)
meshes=[o for o in s.objects if o.type in ['MESH','CURVE','FONT']]
def descendants(o):
    return [o]+[q for c in o.children for q in descendants(c)]
families={n:[o for o in descendants(bpy.data.objects[n+' support']) if o in meshes] for n in ['Pip','Dot','Kit','Captain']}
families['bell']=[o for o in meshes if any(t in o.name for t in ['Bell mast','Mast brace','Cantilever','signal stripe','Signal finial','Hanger link','Harbor bell','Striker stem','Brass clapper','R3 bell','R3 hanger','R3 crown','R3 internal','R3 independent','R3 mast'])]
claimed=set(o for os in families.values() for o in os)
families['polar-stage']=[o for o in meshes if o.name.startswith('R3') and o not in claimed]+[bpy.data.objects['Glacier inlet']]
families['seesaw-retained']=[o for o in meshes if o.name.startswith(('Trestle leg','Trestle foot','Steel axle','Brass axle cap','Fixed stop block','Rubber end cushion','Rigid cedar balance plank','Brass edge binding','Recessed deck rivet'))]
record=[]
for family,objects in families.items():
    for o in meshes:o.hide_render=o not in objects
    for view in ['front','oblique','support-detail','underside']:
        if family in ['Pip','Dot','Kit','Captain']:
            rig=bpy.data.objects[family+' support'];p=rig.matrix_world.translation;scale=rig.scale.x
            target=p+Vector((0,0,.60*scale));extent=1.75*scale
            offset={'front':Vector((0,-6,1.2)),'oblique':Vector((4,-6,1.5)),'support-detail':Vector((4,5,1.0)),'underside':Vector((3,4,-2))}[view]
        elif family=='bell':
            target=Vector((2.9,.45,2.15));extent=6.2
            offset=Vector((4,-7,1.8))
            if view=='front':offset=Vector((0,-7,.7))
            if view in ['support-detail','underside']:
                target=bpy.data.objects['Harbor bell'].matrix_world.translation+Vector((0,0,0))
                # The replacement shell vertices are in world coordinates.
                vv=bpy.data.objects['Brass clapper'].matrix_world.translation;target=vv+Vector((0,0,.19));extent=1.1
                offset=Vector((.45,-.6,-1.4)) if view=='underside' else Vector((.7,-1,.1))
        elif family=='seesaw-retained':
            target=Vector((0,0,.65));extent=9.5
            offset={'front':Vector((0,-10,1)),'oblique':Vector((5,-10,3)),'support-detail':Vector((3,-8,-1)),'underside':Vector((3,-8,-4))}[view]
            if view=='support-detail':extent=2.8;target=Vector((0,0,.65))
        else:
            target=Vector((0,2,1));extent=14.2;offset=Vector((0,-15,2)) if view=='front' else Vector((10,-16,7))
            if view=='support-detail':target=Vector((-3.7,2.7,1.2));extent=6.5;offset=Vector((3,-9,2))
            if view=='underside':
                target=Vector((0,0,.05));extent=11;offset=Vector((4,-9,-3))
                bpy.data.objects['Glacier inlet'].hide_render=True
            else:bpy.data.objects['Glacier inlet'].hide_render=False
        original_camera.location=target+offset;original_camera.rotation_euler=(target-original_camera.location).to_track_quat('-Z','Y').to_euler();original_camera.data.ortho_scale=extent
        path=out/(family+'-'+view+'.png');s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        record.append(dict(family=family,view=view,frame=204,path=path.relative_to(D).as_posix(),objects=[o.name for o in objects]))
for o in meshes:o.hide_render=False
original_camera.matrix_world=original_matrix;original_camera.data.ortho_scale=original_scale
s.render.resolution_x=1280;s.render.resolution_y=720
for frame in [39,162,204,235]:
    s.frame_set(frame);path=out.parent/('film-'+str(frame).zfill(3)+'.png');s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    record.append(dict(family='story',view='original-camera-clay',frame=frame,path=path.relative_to(D).as_posix()))
(out.parent/'diagnostic-manifest.json').write_text(json.dumps(dict(native_sha256=hashlib.sha256((D/'scene.blend').read_bytes()).hexdigest(),mode='Actual native Workbench diagnostic renders; no artistic pass claim.',renders=record),indent=2))
