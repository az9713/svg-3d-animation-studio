"""Ground the enlarged waving extras on the actual roof deck; mirrored in builder."""
import bpy
from pathlib import Path
R=Path(__file__).resolve().parent;S=bpy.context.scene;ship=bpy.data.objects['FERRY / moored']
for f in range(1,385):
 S.frame_set(f)
 for j in range(1,7):
  o=bpy.data.objects[f'FERRY / moored passenger {j}'];o.location.z=.75;o.keyframe_insert('location',frame=f)
m=bpy.data.materials.new('upper deck rail brass');m.use_nodes=True;n=m.node_tree.nodes;n.clear();em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.77,.65,.41,1);out=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(em.outputs[0],out.inputs[0])
def line(name,points,radius):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for p,(x,z) in zip(sp.points,points):p.co=(x,-1.4,z,1)
 o=bpy.data.objects.new(name,cu);S.collection.objects.link(o);o.parent=ship;cu.materials.append(m)
line('upper deck front rail',[(-2.05,1.12),(1.94,1.12)],.022)
for xx in [-2,-1.35,-.7,-.05,.6,1.25,1.9]:line('upper deck rail support',[(xx,.73),(xx,1.12)],.014)
S.frame_set(345);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'lantern-shoal.blend'))
