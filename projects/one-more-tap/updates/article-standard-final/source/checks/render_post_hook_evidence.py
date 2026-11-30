"""Render current native evidence using existing production diagnostic scripts."""
import bpy, hashlib, json, sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
native=D/'One More Tap.blend'
expected='a859db29c2a91743268fdae1807e79c5ed83516e38e471565476f96e45b9880f'
assert hashlib.sha256(native.read_bytes()).hexdigest()==expected
out=D/'checks'/'post-hook-r4';out.mkdir(exist_ok=True)
for name in ['actor_evidence.py','hanger_evidence.py','brace_evidence.py','final_proof_render.py']:
    bpy.ops.wm.open_mainfile(filepath=str(native))
    source=D/'scripts'/name
    code=source.read_text(encoding='utf-8')
    code=code.replace("out=D/'checks'/'actors-r4-final'", "out=D/'checks'/'post-hook-r4'")
    code=code.replace("out=D/'checks'/'exit-proof-r4'", "out=D/'checks'/'post-hook-proof-r4'")
    code=code.replace("'final-proof-render-receipt-r4.json'", "'post-hook-proof-render-receipt-r4.json'")
    sys.argv=[str(source)]
    exec(compile(code,str(source),'exec'),{'__file__':str(source),'__name__':'__main__'})
    print('CURRENT_NATIVE_EVIDENCE_BATCH_OK',name,flush=True)
assert hashlib.sha256(native.read_bytes()).hexdigest()==expected
ledger={'native_sha256':expected,'scope':'Fresh current-native actor, hanger, brace and exact48frame proof evidence. Existing production diagnostic scripts; no asset changes/native save.',
 'script_sha256':{str((D/'scripts'/n).relative_to(D)):hashlib.sha256((D/'scripts'/n).read_bytes()).hexdigest() for n in ['actor_evidence.py','hanger_evidence.py','brace_evidence.py','final_proof_render.py']},
 'images_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('*.png')}}
(out/'render-ledger.json').write_text(json.dumps(ledger,indent=2),encoding='utf-8')
print('POST_HOOK_EVIDENCE_TERMINAL_SUCCESS',flush=True)
