"""Portable source/receipt package. Explicit allowlist; never touches project credentials."""
from pathlib import Path
import zipfile,json,hashlib
D=Path(__file__).resolve().parent
files=[*D.glob('*.py'),D/'README.md',D/'Open Wide, Your Majesty.blend',D/'proof.mp4',D/'contact-sheet.jpg',*D.glob('0?-*.png'),*D.glob('art/*.svg'),D/'art/master.json',*D.glob('audio/*.mp3'),*D.glob('audio/*.json'),*D.glob('qa/*.json'),D/'qa/proof-contact-sheet.jpg']
files=sorted(set(p for p in files if p.is_file() and p!=D/'qa/package-manifest.json'))
env=(D.parents[2] if len(D.parents)>2 else D.parent)/'.env'
if env.exists():
 from dotenv import dotenv_values
 secret=next((v for k,v in dotenv_values(env).items() if k.lower()=='elevenlabs_api_key'),None)
 if secret:
  assert all(secret.encode() not in p.read_bytes() for p in files),'A credential was found in a proposed package entry'
manifest=[dict(file=p.relative_to(D).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
(D/'qa/package-manifest.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(D/'receipts.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in files:z.write(p,p.relative_to(D).as_posix())
 z.write(D/'qa/package-manifest.json','qa/package-manifest.json')
with zipfile.ZipFile(D/'receipts.zip') as z:
 assert z.testzip() is None
 assert not any(Path(n).name.lower()=='.env' for n in z.namelist())
 assert not any('api-key' in n.lower() for n in z.namelist())
assert (D/'receipts.zip').stat().st_size<10*1024**2
print(json.dumps(dict(receipts_bytes=(D/'receipts.zip').stat().st_size,entries=len(files)+1,sha256=hashlib.sha256((D/'receipts.zip').read_bytes()).hexdigest(),crc='passed',credentials='No .env, keys or authentication files included'),indent=2))
