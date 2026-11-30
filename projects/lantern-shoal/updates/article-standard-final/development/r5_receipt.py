"""Bind r5 native, authored SVGs, diagnostics, audits and cached-audio proof."""
from pathlib import Path
import hashlib,json,datetime
R=Path(__file__).resolve().parent;D=R/'checks/r5'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
art=[R/n for n in ['make_assets.py','r3_assets.py','r4_assets.py','r5_assets.py','r3_vector_geometry.py','build_scene.py','vector-geometry.json']]+list((R/'svg').glob('*.svg'))
native=R/'lantern-shoal.blend';images=list(D.glob('*.png'));proof=list((D/'hug-proof-frames').glob('*.png'))
assert native.stat().st_mtime>=max(p.stat().st_mtime for p in art)
assert all(p.stat().st_mtime>=native.stat().st_mtime for p in images+proof)
audio={p.name:sha(p) for p in (R/'audio').iterdir() if p.is_file()}
assert audio=={p.name:sha(p) for p in (R/'frozen-r2d/audio').iterdir() if p.is_file()}
frozen={}
for folder in ['frozen-r2d','frozen-r3','frozen-r4']:
 data=json.loads((R/folder/'SNAPSHOT.json').read_text());assert all(sha(R/folder/p)==v for p,v in data['sha256'].items());frozen[folder]=sha(R/folder/'SNAPSHOT.json')
validation=[R/n for n in ['inspect_scene.py','audit_r5_supports.py','r5_physical_evidence.py','render_existing.py','diagnose_r5.py','finish_r5_proof.py','r5_receipt.py']]
artifacts=[p for p in D.iterdir() if p.is_file() and p.suffix in ['.json','.mp4'] and p.name!='delivery-receipt.json']
receipt={'created':datetime.datetime.now().isoformat(),'status':'UNVERIFIED_AWAITING_FRESH_INDEPENDENT_JUDGE','native':{'path':str(native),'sha256':sha(native),'bytes':native.stat().st_size},'art_sources_sha256':{str(p.relative_to(R)):sha(p) for p in art},'validation_sources_sha256':{str(p.relative_to(R)):sha(p) for p in validation},'evidence_sha256':{str(p.relative_to(R)):sha(p) for p in images},'proof_frame_sha256':{str(p.relative_to(R)):sha(p) for p in proof},'audit_and_proof_sha256':{str(p.relative_to(R)):sha(p) for p in artifacts},'all_images_postdate_native_and_art_sources':True,'cached_audio_byte_identical_to_r2d':True,'audio_sha256':audio,'historical_snapshot_sha256_unchanged':frozen,'actual_svg_png_budgets':json.loads((R/'svg-validation.json').read_text()),'film_frames':384,'fps':24,'context_frames':[1,110,198,290,309,326,345,378],'proof_frames':[309,356],'limits':'Deliberately shallow SVG relief. CPU3threads8sample diagnostics/proof. No full movie, paid generation, GPU render or new service.'}
receipt['manifest_sha256']=sha(R/'R5-ASSET-MANIFEST.md')
receipt['proof_decoded_sha256']={str(p.relative_to(R)):sha(p) for p in (D/'hug-proof-decoded').glob('*.jpg')}
(D/'delivery-receipt.json').write_text(json.dumps(receipt,indent=2));print('R5 bound',len(art),'art sources',len(images),'diagnostics',len(proof),'proof frames; historical snapshots/audio unchanged')
