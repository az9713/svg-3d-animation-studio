from pathlib import Path
import zipfile,json,hashlib
R=Path(__file__).resolve().parent
files=[*R.glob('*.py'),*R.glob('*.md'),*R.glob('*qa.json'),R/'production-provenance.json',R/'requirements.txt',R/'story.json',R/'svg-validation.json',R/'alpha-review.json',R/'physical-samples.json',R/'lantern-shoal.blend',R/'proof.mp4',R/'contact-sheet.jpg',*R.glob('keyframe-*.jpg'),*(R/'svg').glob('*.svg'),*(R/'audio').glob('*.mp3'),*(R/'audio').glob('*.json')]
files=sorted(set(p for p in files if p.is_file()))
manifest={str(p.relative_to(R)).replace('\\','/'):dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files}
(R/'receipts-manifest.json').write_text(json.dumps(manifest,indent=2));files.append(R/'receipts-manifest.json')
env=R.parents[2]/'.env';secret=next((l.split('=',1)[1].strip().strip(chr(34)).strip(chr(39)) for l in env.read_text(encoding='utf-8-sig').splitlines() if l.lower().startswith('elevenlabs_api_key=')),None) if env.exists() else None
for p in files:
 assert p.suffix not in ['.env','.log','.blend1']
 if secret:assert secret.encode() not in p.read_bytes(),p.name
z=R/'receipts.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as zip:
 for p in files:zip.write(p,str(p.relative_to(R)).replace('\\','/'))
with zipfile.ZipFile(z) as zip:assert zip.testzip() is None
assert z.stat().st_size<10*1024*1024,z.stat().st_size
print('RECEIPTS_OK',len(files),'files',z.stat().st_size,'bytes; credential scan and ZIP CRC passed')
