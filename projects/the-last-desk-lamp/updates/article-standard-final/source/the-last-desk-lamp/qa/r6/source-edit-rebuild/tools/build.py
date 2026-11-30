"""Scene primitives for both films. All distances are in the same Blender unit."""
import bpy, math, json, os, sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,radians
ROOT=Path(__file__).resolve().parents[1]
slug=sys.argv[sys.argv.index('--')+1]
D=ROOT/slug
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'
sc.eevee.taa_render_samples=128
sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.render.fps=24;sc.frame_start=1;sc.frame_end=288
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
sc.render.filepath='//frames/'
sc.eevee.use_raytracing=True
sc.world=bpy.data.worlds.new('Studio atmosphere');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.20,.24,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.38
sc.view_settings.view_transform='AgX'
mats={}
def rgb(c):
    vals=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals)+(1,)
def mat(c,metal=0,rough=.48,emit=0):
    key=(c,metal,rough,emit)
    if key not in mats:
        m=bpy.data.materials.new(c+' enamel');m.diffuse_color=rgb(c);m.use_nodes=True
        n=m.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',rgb(c)),('Metallic',metal),('Roughness',rough),('Emission Color',rgb(c)),('Emission Strength',emit)]:n.inputs[k].default_value=v
        mats[key]=m
    return mats[key]
def place(o,name,pos,m=None,parent=None):
    o.name=name;o.parent=parent;o.location=pos
    if m:o.data.materials.append(m)
    return o
def root(name,pos=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);return place(o,name,pos,parent=parent)
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def ball(name,pos,scale,m,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16);o=place(bpy.context.object,name,pos,m,parent);o.scale=scale;smooth(o);return o
def box(name,pos,dim,m,bev=0,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1);o=place(bpy.context.object,name,pos,m,parent)
    for v in o.data.vertices:
        for i in range(3):v.co[i]*=dim[i]
    if bev:
        b=o.modifiers.new('Rounded edges','BEVEL');b.width=bev;b.segments=3
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o
def bar(name,a,b,r,m,parent=None,r2=None):
    a,b=Vector(a),Vector(b);v=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=36,radius1=r,radius2=r if r2 is None else r2,depth=v.length)
    o=place(bpy.context.object,name,(a+b)/2,m,parent)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
def line(name,pts,rad,m,parent=None):
    cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.bevel_depth=rad;cv.bevel_resolution=2
    s=cv.splines.new('POLY');s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts):p.co=(*co,1)
    o=bpy.data.objects.new(name,cv);sc.collection.objects.link(o);return place(o,name,(0,0,0),m,parent)
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,typ,pos,power,color,size,target=None,parent=None):
    data=bpy.data.lights.new(name,typ);data.energy=power;data.color=rgb(color)[:3]
    o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);place(o,name,pos,parent=parent)
    if typ=='AREA':data.shape='DISK';data.size=size
    if typ in ['SPOT','POINT']:data.shadow_soft_size=size
    if target:look(o,target)
    return o
def cam(pos,target,scale):
    bpy.ops.object.camera_add(location=pos);o=bpy.context.object;o.name='Locked story camera';look(o,target);o.data.type='ORTHO';o.data.ortho_scale=scale;sc.camera=o;return o
def svg_layer(part,mapper,parent,thickness=.006):
    name=part['name'];cv=bpy.data.curves.new('SVG / '+name,'CURVE');cv.dimensions='2D';cv.fill_mode='BOTH';cv.resolution_u=12;cv.extrude=thickness;cv.bevel_depth=.002
    s=cv.splines.new('BEZIER');segs=part['segments'];s.bezier_points.add(len(segs)-1)
    for i,p in enumerate(s.bezier_points):
        p.handle_left_type=p.handle_right_type='FREE'
        p.co=mapper(*segs[i][0]);p.handle_left=mapper(*segs[i-1][2]);p.handle_right=mapper(*segs[i][1])
    s.use_cyclic_u=True;o=bpy.data.objects.new('SVG / '+name,cv);sc.collection.objects.link(o);place(o,'SVG / '+name,(0,0,0),mat(part['color']),parent);return o
def key(o,prop,frame):o.keyframe_insert(data_path=prop,frame=frame)
def ramp(f,a,b):
    t=max(0,min(1,(f-a)/(b-a)));return t*t*(3-2*t)
def textobj(name,body,pos,size,m,rot=(0,0,0),parent=None):
    cv=bpy.data.curves.new(name,'FONT');cv.body=body;cv.size=size;cv.align_x='CENTER';cv.extrude=.001
    o=bpy.data.objects.new(name,cv);sc.collection.objects.link(o);place(o,name,pos,m,parent);o.rotation_euler=rot;return o
def save():
    sc.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'),compress=True)
def surface_detail(material, scale, stretch, dark_hex, light_hex, depth, distance):
    nodes=material.node_tree.nodes
    links=material.node_tree.links
    shader=nodes['Principled BSDF']
    coordinates=nodes.new('ShaderNodeTexCoord')
    mapping=nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY'
    mapping.inputs[1].default_value=stretch
    links.new(coordinates.outputs['Object'],mapping.inputs[0])
    noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3;noise.inputs['Roughness'].default_value=.66
    links.new(mapping.outputs[0],noise.inputs['Vector'])
    color=nodes.new('ShaderNodeValToRGB')
    color.color_ramp.elements[0].position=.22;color.color_ramp.elements[0].color=rgb(dark_hex)
    color.color_ramp.elements[1].position=.79;color.color_ramp.elements[1].color=rgb(light_hex)
    links.new(noise.outputs['Fac'],color.inputs[0]);links.new(color.outputs['Color'],shader.inputs['Base Color'])
    bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=depth
    bump.inputs['Distance'].default_value=distance
    links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],shader.inputs['Normal'])

if slug=='the-last-desk-lamp':
    exec(compile((ROOT/'tools'/'lamp.py').read_text(),str(ROOT/'tools'/'lamp.py'),'exec'))
else:
    exec(compile((ROOT/'tools'/'ice.py').read_text(),str(ROOT/'tools'/'ice.py'),'exec'))
save()
