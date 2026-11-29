"""Final material repair, also incorporated in build_scene.py for reproducibility."""
from pathlib import Path
import bpy
R=Path(__file__).resolve().parent;m=bpy.data.materials['shoreline-feather'];n=m.node_tree.nodes;lk=m.node_tree.links
tex=next(x for x in n if x.type=='TEX_IMAGE');uv=next(x for x in n if x.type=='TEX_COORD');mix=next(x for x in n if x.type=='MIX_SHADER');clamp=next(x for x in n if x.type=='CLAMP');line=next(x for x in n if x.type=='MATH' and x.operation=='GREATER_THAN');line.inputs[1].default_value=.006
shifted=n.new('ShaderNodeVectorMath');shifted.operation='ADD';lk.new(uv.outputs['UV'],shifted.inputs[0]);shifted.inputs[1].default_value=(.012,0,0)
neighbor=n.new('ShaderNodeTexImage');neighbor.image=tex.image;lk.new(shifted.outputs[0],neighbor.inputs[0]);inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1;lk.new(line.outputs[0],inv.inputs[1])
paint=n.new('ShaderNodeMixRGB');lk.new(inv.outputs[0],paint.inputs[0]);lk.new(tex.outputs['Color'],paint.inputs[1]);lk.new(neighbor.outputs['Color'],paint.inputs[2]);em=next(x for x in n if x.type=='EMISSION');lk.new(paint.outputs[0],em.inputs[0]);lk.new(clamp.outputs[0],mix.inputs[0]);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'lantern-shoal.blend'))
