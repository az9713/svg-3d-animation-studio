from pathlib import Path
p=Path('scripts/reconstruct_r5.py');s=p.read_text();a=s.index('def rig_mesh(');b=s.index('\ndef make_actor',a)
s=s[:a]+'''def volume_distance(p,rings):
 z=max(rings[0][0],min(rings[-1][0],p.z));rx,ry,cy=rings[-1][1:]
 for left,right in zip(rings,rings[1:]):
  if left[0]<=z<=right[0]:
   t=(z-left[0])/(right[0]-left[0]);rx=left[1]+(right[1]-left[1])*t;ry=left[2]+(right[2]-left[2])*t;cy=left[3]+(right[3]-left[3])*t;break
 radial=math.sqrt((p.x/rx)**2+((p.y-cy)/ry)**2);horizontal=max(0,(radial-1)*min(rx,ry));vertical=max(rings[0][0]-p.z,0,p.z-rings[-1][0]);return math.sqrt(horizontal*horizontal+vertical*vertical)

def rig_mesh(o,rig,rest,endpoints_map,body,kind):
 groups={n:o.vertex_groups.new(name=n) for n in endpoints_map};worker=o.name.startswith('JO ')
 trunk=[(1.045,.203,.145,0),(1.10,.225,.156,0),(1.26,.24 if worker else .186,.157,0),(1.46,.29 if worker else .235,.175,0),(1.59,.31 if worker else .277,.155,0),(1.66,.24,.135,0),(1.72,.096,.084,0)]
 seat=[(.91,.13,.105,.022),(.96,.205,.17,.025),(1.04,.253,.18,.018),(1.12,.26,.173,.006),(1.17,.239,.16,0)]
 for vertex in o.data.vertices:
  p=vertex.co;weights={}
  if kind=='upper':
   # A waist point belongs to the trunk because it is on that volume, not because of its X alone.
   d=volume_distance(p,trunk);weights[body]=1.5*exp(-d*d/.0016)
   for side in [-1,1]:
    for part,radius in [('upperarm',.08 if worker else .065),('forearm',.055 if worker else .045)]:
     name=part+str(side);distance,_=segment_distance(p,*endpoints_map[name]);outside=max(0,distance-radius);weights[name]=exp(-outside*outside/.0016)
  else:
   # The continuous seat/crotch has a smooth bilateral field; there is no abrupt X=0 limb switch.
   d=volume_distance(p,seat);weights[body]=(1+2*max(0,1-abs(p.x)/.18))*exp(-d*d/.0016)
   for side in [-1,1]:
    for part,radius in [('thigh',.105 if worker else .085),('shin',.075 if worker else .06)]:
     name=part+str(side);distance,_=segment_distance(p,*endpoints_map[name]);outside=max(0,distance-radius);weights[name]=exp(-outside*outside/.0016)
  total=sum(weights.values())
  for name,w in weights.items():
   if w/total>.00001:groups[name].add([vertex.index],w/total,'REPLACE')
 mod=o.modifiers.new('Continuous native anatomical deformation','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 sub=o.modifiers.new('Sculpt surface refinement','SUBSURF');sub.levels=1;sub.render_levels=1
''' +s[b:]
s=s.replace("  world_matrix=root.matrix_world@hand.matrix_local;clearances=[]", "  bpy.context.view_layer.update();world_matrix=hand.matrix_world.copy();clearances=[]")
p.write_text(s)
p=Path('scripts/build.py');s=p.read_text().replace('(322,0),(328,-.35),(332,-.30)', '(322,0),(326,-.36),(328,-.35),(332,-.30)');p.write_text(s)
