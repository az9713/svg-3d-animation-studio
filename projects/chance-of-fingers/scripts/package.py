"""Allowlisted portable receipt archive, with CRC/hash and live-key exclusion checks."""
from pathlib import Path
import zipfile,hashlib,json
D=Path(__file__).resolve().parents[1]
files=[D/'scene.blend',D/'README.md',D/'proof.mp4',D/'contact-sheet.jpg']
files+=list((D/'scripts').glob('*.py'))+list((D/'svg').glob('*'))
files+=list((D/'audio').glob('*.mp3'))+list((D/'audio').glob('*.json'))
files+=[f for f in (D/'qa').glob('*.json') if f.name not in ['receipts-qa.json']]
files=[f for f in files if f.is_file()]
manifest={str(f.relative_to(D)).replace('\\','/'):{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in files}
zpath=D/'receipts.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for f in files:z.write(f,str(f.relative_to(D)))
    z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
values=[];env=D.parents[2]/'.env'
if env.is_file():
    for line in env.read_text(encoding='utf-8-sig').splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            value=line.split('=',1)[1].strip().strip('"').strip("'")
            if len(value)>12:values.append(value.encode())
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    assert not any(Path(n).name.startswith('.env') for n in z.namelist())
    for name in z.namelist():
        data=z.read(name);assert not any(v in data for v in values),'Credential exclusion failed'
report={'bytes':zpath.stat().st_size,'MiB':zpath.stat().st_size/1024**2,'under_10_MiB':zpath.stat().st_size<10*1024**2,'crc_passed':True,'project_credentials_excluded':True,'entries':len(manifest)+1,'sha256':hashlib.sha256(zpath.read_bytes()).hexdigest(),'wav_note':'Stereo mix is packed inside scene.blend. Cached MP3 stems plus scripts/audio.py recreate audio/mix.wav offline.'}
(D/'qa'/'receipts-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['under_10_MiB']
