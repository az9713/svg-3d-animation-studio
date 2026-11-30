"""Rebake original motion at integer and half frames; preserve analytic contacts."""
from pathlib import Path
import bpy,sys,math
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));from motion import pose,layer
S=bpy.context.scene
for sample in range(767):
 f=1+sample*.5
 for name,(x,y,a,sx,sy) in pose(f).items():
  o=bpy.data.objects[name];o.location.x=x;o.location.y=-y;o.rotation_euler.z=-math.radians(a);o.scale=(max(.000001,sx),max(.000001,sy),1)
  for prop in ['location','rotation_euler','scale']:o.keyframe_insert(prop,frame=f)
for side in ['far','near']:bpy.data.objects['knight.leg.'+side+'.upper']['anatomical_note']='Profile boots point +X. Both knees use anterior pole; fixed ankle and boot brace datums retained.'
# Match the original SVG->native build's revised far-leg stock order. Actual
# artwork heel/toe vertices already point right; the greave had hidden the toe.
order={name:i for i,name in enumerate(sorted(pose(1),key=layer))}
for name in ['knight.leg.far.upper','knight.leg.far.lower','knight.boot.far']:
 for child in bpy.data.objects[name].children:
  child.location.z=order[name]*30+child.location.z%30
S.frame_set(181);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'Open Wide, Your Majesty.blend'))
