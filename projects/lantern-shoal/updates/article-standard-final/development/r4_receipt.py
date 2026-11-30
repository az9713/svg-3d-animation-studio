"""Bind the current diagnostic handoff to source/native/audio bytes."""
from pathlib import Path
import json,hashlib,datetime
R=Path(__file__).resolve().parent;D=R/'checks'/'r4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
art=[R/p for p in ['make_assets.py','r3_assets.py','r4_assets.py','r3_vector_geometry.py','build_scene.py','vector-geometry.json']]+list((R/'svg').glob('*.svg'))
native=R/'lantern-shoal.blend';latest=max(p.stat().st_mtime for p in art);images=list(D.glob('*.png'))
audio={p.name:sha(p) for p in (R/'audio').iterdir() if p.is_file()};old={p.name:sha(p) for p in (R/'frozen-r2d'/'audio').iterdir() if p.is_file()}
assert audio==old
assert native.stat().st_mtime>=latest
assert all(p.stat().st_mtime>=native.stat().st_mtime for p in images),'Stale diagnostic image'
frozen=json.loads((R/'frozen-r2d'/'SNAPSHOT.json').read_text())
assert all(sha(R/'frozen-r2d'/p)==digest for p,digest in frozen['sha256'].items()),'Frozen historical snapshot changed'
receipt={'created':datetime.datetime.now().isoformat(),'status':'UNVERIFIED_PENDING_INDEPENDENT_JUDGE','native':{'path':str(native),'sha256':sha(native),'bytes':native.stat().st_size},'art_sources_sha256':{str(p.relative_to(R)):sha(p) for p in art},'evidence_sha256':{str(p.relative_to(R)):sha(p) for p in images},'all_images_postdate_native_and_art_sources':True,'cached_audio_byte_identical_to_r2d':True,'frozen_r2d_snapshot_hashes_still_match':True,'audio_sha256':audio,'budget_check':json.loads((R/'svg-validation.json').read_text()),'diagnostic_limits':'1280x720 CPU8sample color frames and Workbench no-texture relief evidence; no full animation, no GPU, no new API or media generation','frame_count':384,'fps':24,'rendered_context_frames':[1,110,198,290,309,326,345,378], 'actual_support_measurement':'checks/r4/actual-supports-all-frames.json'}
frozen3=json.loads((R/'frozen-r3'/'SNAPSHOT.json').read_text())
assert all(sha(R/'frozen-r3'/p)==digest for p,digest in frozen3['sha256'].items())
receipt['frozen_r3_snapshot_hashes_still_match']=True
(D/'delivery-receipt.json').write_text(json.dumps(receipt,indent=2));print('Bound',len(images),'images to native and',len(art),'art sources; cached audio and frozen snapshot unchanged')
