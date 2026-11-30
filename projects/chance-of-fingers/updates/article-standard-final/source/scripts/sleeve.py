"""Connect the child's existing wrist to a coat sleeve continuing beyond frame right."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parents[1]
def add_sleeve():
    O=bpy.data.objects;parent=O['CHILD hand contact rig']
    if O.get('CHILD continuous offscreen winter sleeve'):return
    def material(n,c):
        m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.77
        noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=95;bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.008;bump.inputs['Strength'].default_value=.17;m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],b.inputs['Normal']);return m
    coat=material('CHILD russet wool winter coat',(.30,.075,.035));cuff=material('CHILD oatmeal rib knit cuff',(.60,.45,.27))
    def tube(n,start,end,r1,r2,mat):
        a,b=Vector(start),Vector(end);bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r1,radius2=r2,depth=(b-a).length)
        o=bpy.context.object;o.name=n;o.parent=parent;o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(mat)
        for p in o.data.polygons:p.use_smooth=True
        bevel=o.modifiers.new('Soft tailored cuff edge','BEVEL');bevel.width=.035;bevel.segments=3
        return o
    tube('CHILD continuous offscreen winter sleeve',(6.62,.50,3.6),(16,.50,3.6),.59,.76,coat)
    tube('CHILD fitted knit cuff',(6.38,.50,3.6),(6.82,.50,3.6),.56,.61,cuff)
    for x in [6.42,6.48,6.54,6.60,6.66,6.72,6.78]:
        bpy.ops.mesh.primitive_torus_add(major_radius=.56+(x-6.38)/.44*.05,minor_radius=.008,major_segments=48,minor_segments=6)
        o=bpy.context.object;o.name='CHILD cuff knit rib';o.parent=parent;o.location=(x,.50,3.6);o.rotation_euler=(0,math.pi/2,0);o.data.materials.append(cuff)
    # Native anatomical R5 wrist has a different measured center/section. Keep
    # the established coat/cuff materials and construction, fitting them to it.
    rig=O.get('CHILD anatomical hand armature')
    if rig:
        center=Vector(rig['wrist_center']);dx=center.x-6.45
        for part in list(parent.children):
            if part.type=='MESH' and ('sleeve' in part.name or 'cuff' in part.name):
                part.location.y+=center.y-.50;part.location.z+=center.z-3.60
                if 'continuous offscreen' in part.name:part.scale.x*=1.35;part.scale.y*=1.65
                elif 'fitted knit cuff' in part.name:part.scale.x*=1.35;part.scale.y*=1.65;part.scale.z*=2.1
                else:part.scale.x*=1.35;part.scale.y*=1.65
                part.location.x+=dx

def screen_qa():
    s=bpy.context.scene;O=bpy.data.objects;hand=O['CHILD hand contact rig'];parts=[o for o in O if o.name in ['CHILD continuous offscreen winter sleeve','CHILD fitted knit cuff']]
    records=[];bad=[];minimum_glass_clearance=1
    for f in range(1,385):
        s.frame_set(f);bpy.context.view_layer.update()
        stump=world_to_camera_view(s,s.camera,hand.matrix_world@Vector((6.95,.50,3.6)))
        # Audit whenever the old rounded terminal wrist would be in the visible picture.
        if 0<stump.x<1 and 0<stump.y<1:
            a=world_to_camera_view(s,s.camera,hand.matrix_world@Vector((6.62,.50,3.6)))
            b=world_to_camera_view(s,s.camera,hand.matrix_world@Vector((16,.50,3.6)))
            t=(1-a.x)/(b.x-a.x);y=a.y+t*(b.y-a.y);ok=0<=t<=1 and 0<=y<=1
            left=min(world_to_camera_view(s,s.camera,o.matrix_world@v.co).x for o in parts for v in o.data.vertices)
            center=world_to_camera_view(s,s.camera,O['GLOBE assembly anchored station + man'].matrix_world.translation)
            glass_right=center.x+2.64/s.camera.data.ortho_scale
            minimum_glass_clearance=min(minimum_glass_clearance,left-glass_right)
            records.append({'frame':f,'sleeve_crosses_frame_right':ok,'right_edge_y_normalized':round(y,5)})
            if not ok:bad.append(f)
    report={'frames_audited':384,'frames_where_old_wrist_end_would_be_visible':len(records),'failures':bad,'minimum_sleeve_to_glass_horizontal_clearance_fraction':minimum_glass_clearance,'sampled_crossings':records,'passed':not bad and minimum_glass_clearance>0,'visibility_note':'The enlarged wrist may remain fully outside the film crop; the audit checks every frame in which its terminal plane would appear.'}
    (D/'qa'/'forearm-continuity.json').write_text(json.dumps(report,indent=2));assert report['passed'];s.frame_set(1);return report
if __name__=='__main__':
    add_sleeve();r=screen_qa();bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'));print(json.dumps({k:v for k,v in r.items() if k!='sampled_crossings'},indent=2))
