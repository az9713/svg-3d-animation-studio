"""Run with local Blender: blender -b -t 3 --python build.py"""
from pathlib import Path
import bpy,sys,json,math,os
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from motion import pose,layer
data=json.loads((D/'art/master.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Open Wide • editable manuscript stage'
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1;s.frame_end=384
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=30
s.render.threads_mode='FIXED';s.render.threads=2
s.display.shading.light='FLAT';s.display.shading.color_type='MATERIAL'
s.display.shading.show_shadows=False;s.display.shading.show_cavity=False;s.display.shading.show_specular_highlight=False
s.display.shading.show_object_outline=False;s.display.shading.background_type='WORLD'
s.world=bpy.data.worlds.new('Folio surround');s.world.color=(.3,.3,.3);s.view_settings.view_transform='Standard';s.view_settings.look='None'
s.display.render_aa='16';s.render.film_transparent=False
s.unit_settings.system='NONE'
camera=bpy.data.objects.new('Orthographic folio camera',bpy.data.cameras.new('Manuscript • 1280 units'))
bpy.context.collection.objects.link(camera);s.camera=camera
camera.data.type='ORTHO';camera.data.ortho_scale=1280;camera.location=(640,-360,4000)
camera.data.clip_end=5000;camera.data.clip_start=.1
groups={};materials={}
def color(h):
 vals=[int(h[i:i+2],16)/255 for i in [1,3,5]]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in vals)+(1,)
def mat(h):
 if h not in materials:
  m=bpy.data.materials.new('Pigment '+h);m.diffuse_color=color(h);materials[h]=m
 return materials[h]
for name,info in data['groups'].items():
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o)
 o.empty_display_type='PLAIN_AXES';o.empty_display_size=8
 o['source_svg_group']=name;o['rig']='Shared manuscript rig; baked 24fps from motion.py'
 groups[name]=o
group_order={n:i for i,n in enumerate(sorted(groups,key=layer))};local_order={n:0 for n in groups}
for idx,item in enumerate(data['shapes']):
 name=item['group'];local_order[name]+=1
 pts=item['points'];g=groups[name];z=group_order[name]*30+local_order[name]*.05
 if item['fill']:
  vv=[Vector((x,-y,0)) for x,y in pts]
  if len(vv)>2 and (vv[-1]-vv[0]).length<.001:vv=vv[:-1]
  tris=tessellate_polygon([vv]);lookup={(v.x,v.y,v.z):i for i,v in enumerate(vv)}
  faces=[tuple(v if isinstance(v,int) else lookup[tuple(v)] for v in tri) for tri in tris]
  mesh=bpy.data.meshes.new(item['name']+' • SVG surface');mesh.from_pydata(vv,[],faces);mesh.materials.append(mat(item['fill']))
  o=bpy.data.objects.new(item['name'],mesh);bpy.context.collection.objects.link(o);o.parent=g;o.location.z=z
  o['svg_path']=item['d'];o['svg_fill']=item['fill']
 if item['stroke'] and item['width']>0:
  cv=bpy.data.curves.new(item['name']+' • ink contour','CURVE');cv.dimensions='3D';cv.resolution_u=1
  cv.bevel_depth=item['width']/2;cv.bevel_resolution=1;cv.resolution_u=1;cv.use_fill_caps=True
  sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
  for p,(x,y) in zip(sp.points,pts):p.co=(x,-y,0,1)
  sp.use_cyclic_u=item['closed'];cv.materials.append(mat(item['stroke']))
  o=bpy.data.objects.new(item['name']+' • outline',cv);bpy.context.collection.objects.link(o);o.parent=g;o.location.z=z+.02
font=bpy.data.fonts.load('C:/Windows/Fonts/georgia.ttf')
def title(name,text,y,size,space):
 cv=bpy.data.curves.new(name,'FONT');cv.body=text;cv.font=font;cv.size=size;cv.align_x='CENTER';cv.space_character=space
 cv.materials.append(mat('#68452e'))
 o=bpy.data.objects.new(name,cv);bpy.context.collection.objects.link(o);o.location=(640,-y,1400)
title('Illuminated title','OPEN WIDE, YOUR MAJESTY',71,28,1.2)
title('Colophon','A SMALL ACT OF CHIVALRY · XVI',699,12,1.4)
for sample in range(767):
 f=1+sample*.5
 for name,(x,y,a,sx,sy) in pose(f).items():
  o=groups[name];o.location.x=x;o.location.y=-y;o.rotation_euler.z=-math.radians(a);o.scale=(max(.000001,sx),max(.000001,sy),1)
  for prop in ['location','rotation_euler','scale']:o.keyframe_insert(prop,frame=f)
for action in bpy.data.actions:
 for lay in action.layers:
  for strip in lay.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
for f,label in [(1,'A matter of honour'),(40,'The lance revealed'),(90,'Sword put aside'),(139,'Boot on lower tooth'),(181,'Both hands locked'),(215,'Tip clears'),(261,'Smoke ring'),(322,'Next patient'),(360,'Roll up the sleeves')]:s.timeline_markers.new(label,frame=f)
s['design']='Original lapis, vermilion, beaten gold illuminated manuscript; editable SVG meshes, no raster character substitution'
s['contact']='Lance grip datums and boot brace are computed in motion.py; see qa/physical-tests.json'
s.render.filepath='//frames/film-'
s.frame_set(181)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Open Wide, Your Majesty.blend'))
for f,name in [(64,'01-the-inconvenience'),(181,'02-the-heave'),(365,'03-the-next-patient')]:
 s.frame_set(f);s.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
print('BUILT_AND_KEYFRAMES_RENDERED',len(bpy.data.objects),flush=True)
