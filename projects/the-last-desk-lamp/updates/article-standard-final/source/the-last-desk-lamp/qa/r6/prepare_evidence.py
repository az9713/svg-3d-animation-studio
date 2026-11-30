"""Create film-local R6 evidence instruments without writing frozen R5."""
from pathlib import Path

Q=Path(__file__).resolve().parent
OLD=Q.parent/'r5'
for name in ['physical.py','joint-frames.py','support-obstacles.py','hosting.py','length-control.py','book-ink-check.py']:
    if (Q/name).exists():continue
    text=(OLD/name).read_text()
    text=text.replace("O=D/'qa/r5'", "O=Path(__file__).resolve().parent")
    text=text.replace("D/'qa'/'r5'", "D/'qa'/'r6'")
    text=text.replace("D/'qa/r5'", "Path(__file__).resolve().parent")
    text=text.replace("'r5'", "'r6'")
    (Q/name).write_text(text)

text=(OLD/'diagnose.py').read_text().replace("D/'qa'/'r5'", "D/'qa'/'r6'").replace('R5','R6')
# Default is bounded cheap source inspection. Parent can request the unchanged
# matched Cycles settings for independent visual evidence after source handoff.
text=text.replace("sc.render.engine='CYCLES'", "sc.render.engine='CYCLES' if '--moth-diagnostic-cpu' in sys.argv else 'BLENDER_WORKBENCH'")
text=text.replace("for f in [1,55,100,130,141,164,188,201,222,288]:", "for f in ([1,55,100,130,141,164,188,201,222,288] if '--moth-diagnostic-cpu' in sys.argv else []):")
text=text.replace("('clay-'+name+'.png')", "(('clay-' if '--moth-diagnostic-cpu' in sys.argv else 'preview-')+name+'.png')")
text=text.replace("'clay':'Cycles CPU6 neutral material override'", "'clay':'Cycles CPU6 neutral material override' if '--moth-diagnostic-cpu' in sys.argv else 'Workbench source diagnostic only, not acceptance'")
if not (Q/'diagnose.py').exists():(Q/'diagnose.py').write_text(text)
print('Prepared R6-only instruments; R5 remains read-only')
