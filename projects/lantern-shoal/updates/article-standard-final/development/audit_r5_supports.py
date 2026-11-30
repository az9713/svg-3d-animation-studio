"""Saved-native contact audit: actual sole/deck/post contours, all 384 frames."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;D=R/'checks/r5';D.mkdir(exist_ok=True);S=bpy.context.scene
# Cloth mesh evaluation is irrelevant to shoe/deck contours and bone transforms.
# Disable that expensive derived geometry only in this unsaved measurement session;
# skeleton animation and every measured sole/deck/post object remain untouched.
for ob in bpy.data.objects:
 if 'continuous sleeve / vector' in ob.name:
  for modifier in ob.modifiers:modifier.show_viewport=False
passengers=[o for o in bpy.data.objects if o.get('deck_passenger')]
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.get('editable_svg_envelope')]
def descendants(root):
 out=[]
 for o in root.children:out.append(o);out.extend(descendants(o))
 return out
solemap={p.name:[o for o in descendants(p) if o.type=='MESH' and o.get('svg_fill')=='#142f39'] for p in passengers}
assert len(passengers)==12 and all(len(s)==2 for s in solemap.values())
rows=[];maxgap=0;maxoutside=0;maxwrist=0
for f in range(1,385):
 S.frame_set(f);row={'frame':f,'passengers':[]}
 for p in passengers:
  vessel=p.parent;inv=vessel.matrix_world.inverted();deck=bpy.data.objects[p['deck_support']]
  deckpoints=[inv@deck.matrix_world@v.co for v in deck.data.vertices]
  deckz=sum(v.z for v in deckpoints)/len(deckpoints);xmin=min(v.x for v in deckpoints);xmax=max(v.x for v in deckpoints);ymin=min(v.y for v in deckpoints);ymax=max(v.y for v in deckpoints)
  shoes=[]
  for sole in solemap[p.name]:
   verts=[inv@sole.matrix_world@v.co for v in sole.data.vertices];bottom=min(v.z for v in verts);contact=[v for v in verts if v.z<bottom+1e-5]
   gap=bottom-deckz;outside=max(max(xmin-v.x,v.x-xmax,ymin-v.y,v.y-ymax,0) for v in contact)
   maxgap=max(maxgap,abs(gap));maxoutside=max(maxoutside,outside)
   shoes.append({'sole':sole.name,'sole_bottom_z_local':bottom,'actual_deck_z_local':deckz,'gap_z':gap,'footprint_outside_actual_deck':outside,'contact_x_range':[min(v.x for v in contact),max(v.x for v in contact)]})
  row['passengers'].append({'name':p.name,'vessel':vessel.name,'actual_deck_object':deck.name,'shoes':shoes})
 for rig in rigs:
  elbow=bpy.data.objects[rig.parent.name.replace(' shoulder',' elbow')]
  native=rig.matrix_world@rig.pose.bones['forearm'].tail;wrist=elbow.matrix_world@Vector((0,0,-.38))
  maxwrist=max(maxwrist,math.hypot(native.x-wrist.x,native.z-wrist.z))
 rows.append(row)
posts=[]
for ob in bpy.data.objects:
 if not ob.get('deck_support') or ob.get('deck_passenger'):continue
 inv=ob.parent.matrix_world.inverted();deck=bpy.data.objects[ob['deck_support']];deckz=sum((inv@deck.matrix_world@v.co).z for v in deck.data.vertices)/len(deck.data.vertices)
 if ob.type=='CURVE':bottom=min((inv@ob.matrix_world@Vector(p.co[:3])).z for p in ob.data.splines[0].points)
 elif ob.type=='MESH':bottom=min((inv@ob.matrix_world@v.co).z for v in ob.data.vertices)
 else:continue
 posts.append({'name':ob.name,'bottom_z_local':bottom,'deck_z_local':deckz,'gap_z':bottom-deckz})
report={'frames':384,'crowd_instances':len(passengers),'sole_measurements':384*len(passengers)*2,'all_passenger_names':[p.name for p in passengers],'max_absolute_sole_gap':maxgap,'max_sole_footprint_outside_actual_deck':maxoutside,'stanchion_and_footplate_contacts':posts,'max_stanchion_or_plate_gap':max(abs(p['gap_z']) for p in posts),'continuous_cloth_rigs':len(rigs),'max_native_wrist_to_hand_chain_error_xz':maxwrist,'samples':rows,'limits':'Actual saved mesh sole contours and native transforms measured in each vessel local coordinate system. Deck surface is native shallow geometry joined to SVG roof/deck rim. Posts/foot plates attach to deck/rim in projected X/Z; this is deliberate 2.5D staging, not engineering validation. Arms/waving cannot translate soles because shoulder and cloth bones are separate from planted root/hip controls.'}
(D/'actual-supports-all-frames.json').write_text(json.dumps(report,indent=2))
assert maxgap<1e-4 and maxoutside<1e-4
assert report['max_stanchion_or_plate_gap']<1e-4
assert maxwrist<1e-4
print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2));print('ACTUAL_SUPPORTS_ALL_384_PASS',flush=True)
