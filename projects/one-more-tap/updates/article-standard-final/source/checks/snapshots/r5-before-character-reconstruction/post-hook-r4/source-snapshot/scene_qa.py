# Original saved-scene QA entrypoint; every audit is read-only with respect to the native.
import runpy,sys
from pathlib import Path
base=Path(__file__).resolve().parent;original_args=sys.argv[:]
try:
 for name in ['contact_audit.py','motion_audit.py','audio_contact_audit.py','grip_audit.py','self_contact_audit.py','hem_audit.py','tool_hanger_audit.py']:
  sys.argv=[str(base/name)]
  runpy.run_path(str(base/name),run_name='__main__')
finally:sys.argv=original_args
print('SCENE_QA_R4_ALL_OK',flush=True)
