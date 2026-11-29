"""Portable source/QA receipts; never include environment files or caches."""
from pathlib import Path
import hashlib,json,zipfile
from PIL import Image
D=Path(__file__).resolve().parent
def main():
 paths=[D/'An Ocean Downstairs.blend',D/'README.md',D/'story.json',D/'dialogue.ass',D/'proof.mp4',D/'contact-sheet.jpg',D/'requirements.txt']
 paths+=list(D.glob('*.py'))
 paths+=list((D/'svg').glob('*.svg'))+list((D/'svg').glob('*.png'))
 paths+=list((D/'audio').glob('*.mp3'))+list((D/'audio').glob('*.json'))
 paths+=[p for p in (D/'checks').glob('*.json') if p.name!='receipts-qa.json']+list((D/'checks').glob('*.png'))+list((D/'checks').glob('*.jpg'))
 # The packed .blend already carries the 3 MB source painting. Do not duplicate it.
 for p in D.glob('keyframe-*.png'):
  dest=D/'checks'/p.with_suffix('.jpg').name;Image.open(p).convert('RGB').save(dest,quality=94);paths.append(dest)
 paths=sorted(set(p for p in paths if p.exists()))
 secret_values=[]
 env=D.parents[2]/'.env'
 if env.exists():
  for line in env.read_text(encoding='utf-8-sig').splitlines():
   if '=' in line and 'KEY' in line.partition('=')[0].upper():
    value=line.partition('=')[2].strip().strip(chr(34)).strip(chr(39))
    if len(value)>12:secret_values.append(value.encode())
 manifest=[]
 with zipfile.ZipFile(D/'receipts.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in paths:
   data=p.read_bytes();assert not any(s in data for s in secret_values),f'Secret detected in {p.name}'
   assert p.name.lower() not in ('.env','credentials.json')
   name=p.relative_to(D).as_posix();z.writestr(name,data);manifest.append(dict(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
  z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
 with zipfile.ZipFile(D/'receipts.zip') as z:assert z.testzip() is None
 size=(D/'receipts.zip').stat().st_size;assert size<10*1024**2,size
 report={'bytes':size,'files':len(manifest),'sha256':hashlib.sha256((D/'receipts.zip').read_bytes()).hexdigest(),'archive_integrity':'passed','actual_project_secret_byte_scan':'passed','excluded':['.env','raw frames','development previews','master.mp4','duplicate reference.png','audio/mix.wav'],'source_painting':'Packed inside An Ocean Downstairs.blend; extract_reference.py recovers it'}
 (D/'checks/receipts-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
