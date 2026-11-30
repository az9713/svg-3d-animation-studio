"""Explicit final input/source packaging, CRC and private-path checks; offline."""
from pathlib import Path
import json,hashlib,zipfile
from public_scene_r6 import clean,verify
R=Path(__file__).resolve().parent;D=R/'final-r6';D.mkdir(exist_ok=True)
raw=(R/'lantern-shoal.blend').read_bytes();sanitized,n=clean(raw);(D/'lantern-shoal.blend').write_bytes(sanitized)
names=['make_assets.py','r3_assets.py','r4_assets.py','r5_assets.py','r6_assets.py','r3_vector_geometry.py','build_scene.py','rebuild_r6.py','probe_r6.py','audit_r6.py','inspect_scene.py','audit_r5_supports.py','r5_physical_evidence.py','diagnose_r6.py','details_r6.py','source_edit_r6.py','package_final_r6.py','public_scene_r6.py','render_existing.py','requirements.txt','FINAL-CHANGELOG.md','vector-geometry.json','svg-validation.json']
entries={p:(R/p).read_bytes() for p in names}
for folder in ['svg','textures','audio']:
 for p in sorted((R/folder).iterdir()):
  if p.is_file() and p.suffix in ['.svg','.png','.json','.mp3','.wav']:entries[p.relative_to(R).as_posix()]=p.read_bytes()
entries['lantern-shoal.blend']=sanitized
ledger=[dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()) for name,blob in sorted(entries.items())]
(D/'source-helper-inventory.json').write_text(json.dumps(ledger,indent=2));entries['source-helper-inventory.json']=(D/'source-helper-inventory.json').read_bytes()
archive=D/'editable-source-final-r6.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,blob in sorted(entries.items()):z.writestr(name,blob)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 crc=[dict(path=x.filename,bytes=x.file_size,crc32=hex(x.CRC)) for x in z.infolist()]
checked=verify(archive);(D/'archive-crc.json').write_text(json.dumps(crc,indent=2))
receipt=dict(archive=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),members=checked,crc_test='all members readable; no bad CRC',private_path_scan='original public_scene.verify passed',working_native_sha256=hashlib.sha256(raw).hexdigest(),public_native_sha256=hashlib.sha256(sanitized).hexdigest(),native_path_fields_cleaned=n,geometry_change='none; fixed-width path sanitation only',limits='No credentials, environment files, private text sources, historical evidence, standalone article references or movies. Existing production reference/pigment textures and cached audio retain original rights limitations.')
(D/'package-receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
