"""Run the shared scene checks with actual R6 mesh tarsal sole sections.

The shared checker predates mesh tarsi and accesses Curve.splines. Keep its
packed audio, source camera, lamp hinge and clearance checks, replacing only
that representation-specific access with evaluated native ring surfaces.
"""
from pathlib import Path
import bpy,sys,json,hashlib

Q=Path(__file__).resolve().parent
R=Q.parents[2]
text=(R/'tools/check_scene.py').read_text()
old="footheight=[(inv@wp(o,o.data.splines[0].points[-1].co.xyz)).z-o.data.bevel_depth-.1475 for o in legs]"
new="footheight=[min((inv@wp(o,v.co)).z for v in o.data.vertices)-.1475 for o in legs]"
assert old in text;text=text.replace(old,new)
text=text.replace("assert max(abs(h) for h in footheight)<.008", "assert max(abs(h) for h in footheight)<.008, 'Actual native mesh sole contact exceeds retained .008 gap tolerance'")
old="all_toe_gaps=[(inv@wp(o,p.co.xyz)).z-o.data.bevel_depth-.1475 for o in legs for p in o.data.splines[0].points]"
new="all_toe_gaps=[min((inv@wp(o,v.co)).z for v in list(o.data.vertices)[i:i+12])-.1475 for o in legs for i in range(0,len(o.data.vertices),12)]"
assert old in text;text=text.replace(old,new)
text=text.replace("(D/'scene-checks.json')", "(Path(__file__).resolve().parent/'scene-checks.json')")
text=text.replace("res.update(samples=575", "res.update(native_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),samples=575")
control='--control' in sys.argv
if control:
    for o in bpy.data.objects:
        if o.name.startswith('Planted tarsus'):
            for v in o.data.vertices:v.co.z+=.02
try:
    exec(compile(text,str(R/'tools/check_scene.py')+' [film-private mesh-sole adapter]','exec'))
except AssertionError as error:
    if not control:raise
    assert 'Actual native mesh sole contact' in str(error),'Control failed for an unrelated reason'
    (Q/'known-bad-mesh-sole-control.json').write_text(json.dumps({'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'mutation':'All six actual native tarsal meshes raised .02 in memory; native not saved','instrument':'Same private original-scene adapter; retains .008 sole-gap threshold','rejected':True,'error':str(error)},indent=2))
    print('Known bad raised actual mesh soles rejected')
else:
    assert not control,'Actual mesh-sole support control was not rejected'
