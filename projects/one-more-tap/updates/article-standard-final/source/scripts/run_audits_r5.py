import bpy,runpy,sys,json,traceback
from pathlib import Path
D=Path(__file__).resolve().parents[1];rows=[]
for name,args in [('grip_audit_r5.py',['r5-inspection']),('hem_audit_r5.py',['r5-inspection']),('tool_hanger_audit_r5.py',['r5-inspection']),('proof.py',['measure']),('audio_contact_audit_r5.py',[])]:
 sys.argv=['blender','--']+args
 try:runpy.run_path(str(D/'scripts'/name),run_name='__main__');rows.append({'script':name,'executed':True})
 except Exception as e:rows.append({'script':name,'executed':False,'error':str(e)});traceback.print_exc()
(D/'checks'/'r5-audit-execution.json').write_text(json.dumps(rows,indent=2));print('R5_AUDITS_EXECUTED',rows,flush=True)
