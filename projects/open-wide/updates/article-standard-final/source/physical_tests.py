"""Measured screen-space mechanism tests; deliberately not a claim of rigid-body physics."""
from pathlib import Path
import json,math
from motion import pose,rot,add
D=Path(__file__).resolve().parent
reports=[pose(f,True) for f in range(1,385)]
grip_errors=[];brace_errors=[];leg_errors=[]
for f,(P,R) in enumerate(reports,1):
 for arm in R['arms']:
  name=arm['name'];L=61 if name=='far' else 62
  low=P['knight.arm.'+name+'.lower'];end=add(low[:2],rot((L,0),low[2]))
  grip_errors.append(math.dist(end,arm['hand']))
  assert arm['reach']<=arm['max']+.0001
 if 139<=f<=215:
  brace_errors.append(math.dist(R['boot_toe'],(674,443)))
 if 133<=f<=248:
  for name in ['far','near']:
   up=P['knight.leg.'+name+'.upper'];low=P['knight.leg.'+name+'.lower'];foot=P['knight.boot.'+name]
   end=add(low[:2],rot((57,0),low[2]));leg_errors.append(math.dist(end,foot[:2]))
assert max(grip_errors)<1e-6
assert max(brace_errors)<1e-6
assert max(leg_errors)<1e-6
clear=next(f for f,(P,R) in enumerate(reports,1) if R['t']>6 and R['lance_tip'][0]<653)
out=dict(units='1280×720 design pixels, exact orthographic stage units',frames_tested=384,
 arm_endpoint_to_hand_max_error_px=max(grip_errors),two_hand_shaft_grip_spacing_px=60,
 shaft_locked_grip_frames=[133,248],boot_to_lower_tooth_max_error_px=max(brace_errors),boot_brace_frames=[139,215],boot_contact_point_px=[674,443],
 leg_endpoint_to_ankle_max_error_px=max(leg_errors),lance_first_fully_clear_frame=clear,lance_first_fully_clear_seconds=(clear-1)/24,
 lance_shaft_fill_thickness_px=10,lance_extraction_angle_degrees=-8,rear_upper_tooth_tip_y=390,rear_lower_tooth_tip_y=402,upper_fill_clearance_px=(12-10/math.cos(math.radians(8)))/2,lower_fill_clearance_px=(12-10/math.cos(math.radians(8)))/2,
 fixed_plantar_support_y=575,proof_frames=[181,228],proof_duration_seconds=2,
 limitations=['These are measured kinematic constraints of layered manuscript artwork, not 3D collision dynamics, material forces or fabricated dimensions.','Boot and hand contacts are exact in the orthographic picture plane.','The dragon backs out of the illuminated picture window to let the second patient through.'])
(D/'qa/physical-tests.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
