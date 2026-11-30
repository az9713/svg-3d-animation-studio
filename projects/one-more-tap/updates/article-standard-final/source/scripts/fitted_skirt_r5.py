from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text();a=s.index("skirt.shape_key_add(name='Basis')");b=s.index("# Rail grip has its own native shape key",a)
s=s[:a]+'''def skirt_fold(co,mode,t_override=None):
 p=Vector(co);angle=math.atan2(p.y,p.x);front=max(0,-sin(angle));t=max(0,min(1,(1.20-p.z)/.41)) if t_override is None else t_override
 if mode=='seat':
  frontz=1.20+.56*sin(pi*t)+.05*t;basez=1.20-.15*t;dy=-.18*t*front
 else:
  frontz=1.20+.30*sin(pi*t)-.10*t;basez=1.20-.32*t;dy=-.43*t*front
 return Vector((p.x*(1+.15*t),p.y+dy,basez+front*front*(frontz-basez)))
skirt.shape_key_add(name='Basis');crouch=skirt.shape_key_add(name='Floor crouch draped over knees',from_mix=False)
for src,dst in zip(skirt.data.vertices,crouch.data):dst.co=skirt_fold(src.co,'floor')
for f,value in [(1,0),(243,0),(255,1),(262,1),(282,0),(384,0)]:crouch.value=value;crouch.keyframe_insert(data_path='value',frame=f)
seated=skirt.shape_key_add(name='Perched knee and seat drape',from_mix=False)
for src,dst in zip(skirt.data.vertices,seated.data):dst.co=skirt_fold(src.co,'seat')
for f,value in [(1,0),(91,0),(101,1),(140,1),(180,0),(384,0)]:seated.value=value;seated.keyframe_insert(data_path='value',frame=f)
sol=skirt.modifiers.new('Silver crepe underside and turned hem','SOLIDIFY');sol.thickness=.012;sol.offset=-1
# Every sewn hem bead follows the same angular drape function as the actual garment edge.
for o in list(bpy.data.objects):
 if o.name.startswith('ADA skirt stitched flute'):bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith('ADA sewn pearl hem'):
  base=o.location.copy();seat=skirt_fold(base,'seat',1);floor=skirt_fold(base,'floor',1);seat.z+=.008;floor.z+=.008
  for f,sv,fv in [(1,0,0),(91,0,0),(101,1,0),(140,1,0),(180,0,0),(243,0,0),(255,0,1),(262,0,1),(282,0,0),(384,0,0)]:
   o.location=base+(seat-base)*sv+(floor-base)*fv;o.keyframe_insert(data_path='location',frame=f)
''' +s[b:];p.write_text(s)
