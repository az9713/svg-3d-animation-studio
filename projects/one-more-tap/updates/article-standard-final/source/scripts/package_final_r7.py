"""Local-only exact source/audio/native/evidence archive with CRC + SHA-256.
No publication; archives contain private path records in historical receipts.
"""
from pathlib import Path
import hashlib,json,zipfile,zlib,datetime
D=Path(__file__).resolve().parents[1];OUT=D/'checks/r7-final'
archive=D/'One More Tap-r7-FINAL-SOURCES-LOCAL-ONLY.zip'
files=[]
for p in D.rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(D);parts=rel.parts
 if '__pycache__' in parts or p.suffix in ('.pyc','.blend1','.zip','.pem','.pfx') or p.name.startswith('.env'):continue
 if parts[0] in ('screening','motion'):continue
 if len(parts)>1 and parts[0]=='checks' and parts[1] in ('r7-svg-edit-control','isolated-rebuild-r5'):continue
 if any(part in ('frames','proof-frames','exit-frames','r7-frames') for part in parts):continue
 if p.name in ('archive-inventory.json','archive-verification.json'):continue
 files.append(p)
inventory=[]
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in sorted(files):
  data=p.read_bytes();name=p.relative_to(D).as_posix();digest=hashlib.sha256(data).hexdigest();crc='%08x'%(zlib.crc32(data)&0xffffffff)
  z.writestr(name,data);inventory.append({'path':name,'bytes':len(data),'sha256':digest,'crc32':crc})
 manifest={'privacy':'LOCAL ONLY — historical raw private paths retained; original public-scene sanitation has NOT been verified; do not publish this archive.','final_native_sha256':'19eeb9d2b525814a6791d58e69aef409de6c48139a3bbfdcc57f9c976f2cd08e','files':inventory}
 z.writestr('ARCHIVE-INVENTORY.json',json.dumps(manifest,indent=2))
(OUT/'archive-inventory.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(archive) as z:
 bad=z.testzip();verified=[]
 for row in inventory:
  data=z.read(row['path']);verified.append(hashlib.sha256(data).hexdigest()==row['sha256'] and '%08x'%(zlib.crc32(data)&0xffffffff)==row['crc32'])
 receipt={'archive':archive.name,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'bytes':archive.stat().st_size,'members':len(z.infolist()),'payload_files':len(inventory),'all_crc_and_sha256_verified':all(verified) and bad is None,'bad_crc_member':bad,'privacy':manifest['privacy'],'scope':'Exact final native, original canonical and retained earlier native/source/evidence versions, current helpers, editable SVG, references, cached audio; omitted caches, duplicate isolated rebuild trees and screening outputs. Parent render/review records may be later additions and are outside this frozen source package.'}
(OUT/'archive-verification.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
