"""Explicit file inventory/source archive; never recursively packages itself."""
from pathlib import Path
import hashlib,importlib.util,json,shutil,zipfile
D=Path(__file__).resolve().parents[1];ROOT=D.parent;out=D/'final-r3';out.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('public_scene',ROOT/'tools'/'public_scene.py');public=importlib.util.module_from_spec(spec);spec.loader.exec_module(public)
native=(D/'scene.blend').read_bytes();cleaned,count=public.clean(native);(out/'scene.blend').write_bytes(cleaned)
entries={}
for name in ['build.py','ice.py','vectors.py','check_scene.py','check_svg_budget.py','sound.py','finish.py','verify_proof.py','second_angle.py','public_scene.py','REBUILD.md']:
 entries['tools/'+name]=(ROOT/'tools'/name).read_bytes()
for p in sorted((D/'source-r3').glob('*.py')):entries[D.name+'/source-r3/'+p.name]=p.read_bytes()
for name in ['design.svg','design.png','curves.json','motion.json','svg-budget.json','FINAL-CHANGELOG.md']:
 entries[D.name+'/'+name]=(D/name).read_bytes()
for p in sorted((D/'audio').iterdir()):
 if p.is_file() and p.suffix in ['.json','.wav','.mp3']:entries[D.name+'/audio/'+p.name]=p.read_bytes()
entries[D.name+'/scene.blend']=cleaned
entries[D.name+'/references/construction-design-reference.png']=(D/'references'/'r3'/'construction-design-reference.png').read_bytes()
ledger=[dict(path=name,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()) for name,blob in sorted(entries.items())]
(out/'source-helper-inventory.json').write_text(json.dumps(ledger,indent=2))
entries['source-helper-inventory.json']=(out/'source-helper-inventory.json').read_bytes()
archive=out/'editable-source-final-r3.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,blob in sorted(entries.items()):z.writestr(name,blob)
with zipfile.ZipFile(archive) as z:
 bad=z.testzip();assert bad is None
 crc=[dict(path=x.filename,crc32=hex(x.CRC),bytes=x.file_size) for x in z.infolist()]
count_checked=public.verify(archive)
(out/'archive-crc.json').write_text(json.dumps(crc,indent=2))
receipt=dict(archive=archive.name,bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),members=count_checked,crc_test='all members readable; no bad CRC',private_path_scan='passed original public_scene.verify',frozen_native_sha256=hashlib.sha256(native).hexdigest(),public_native_sha256=hashlib.sha256(cleaned).hexdigest(),native_path_fields_cleaned=count,geometry_change='none; fixed-width native path-field sanitation only',notes='Article reference images, private text sources, credentials, environment files, historical evidence and final movies are excluded. Exact generated construction reference retained.')
(out/'package-receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
