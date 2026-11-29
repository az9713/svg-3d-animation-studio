"""Pack the editable Blender scene and vector designs for the project's Space."""
from pathlib import Path
import argparse, hashlib, json, sys, zipfile

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def make(slug, scene_name):
    root=Path(__file__).resolve().parent
    production=root/slug
    scene=production/scene_name
    assert scene.is_file() and scene.suffix=='.blend'
    files=[scene, production/'README.md']
    inspection=root/'screening'/slug/'native-scene.json'
    if inspection.exists():
        for dep in json.loads(inspection.read_text())['unpacked_files']:
            p=(production / dep['resolved']).resolve()
            if not dep['exists']:
                raise FileNotFoundError(f"{dep['block']} needs {p}")
            if not p.is_relative_to(production):
                raise ValueError(f"Pack or localize {dep['block']} before archiving.")
            files.append(p)
    files.extend(sorted(production.rglob('*.svg')))
    files.extend(sorted(production.rglob('*.py')))
    files=[p for p in dict.fromkeys(files) if not any(part in ('isolated-rebuild','__pycache__') for part in p.parts)]
    dest=root/'screening'/slug/'source'
    dest.mkdir(parents=True,exist_ok=True)
    archive=dest/'Editable-source.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5,strict_timestamps=False) as z:
        for path in files:z.write(path,path.relative_to(production))
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    if archive.stat().st_size<=10*1024**2:
        uploads=[archive.name]
    else:
        # Store deterministic slices of the complete ZIP inside ordinary ZIP envelopes.
        # Reassembly uses the Python standard library and verifies the result before extracting.
        join="""from pathlib import Path
import hashlib,json,zipfile
here=Path(__file__).resolve().parent
meta=json.loads((here/'source-parts.json').read_text())
out=here/'Editable-source.zip'
with out.open('wb') as dest:
    for entry in meta['parts']:
        piece=(here/entry['name']).read_bytes()
        assert hashlib.sha256(piece).hexdigest()==entry['sha256'],entry['name']
        dest.write(piece)
assert hashlib.sha256(out.read_bytes()).hexdigest()==meta['sha256']
with zipfile.ZipFile(out) as z:z.extractall(here/'Editable source')
print('Verified and extracted the editable source into the Editable source folder.')
"""
        pieces=[]
        with archive.open('rb') as f:
            while chunk:=f.read(9*1024**2):
                pieces.append((f'part-{len(pieces)+1:02}.bin',chunk))
        meta={'sha256':digest(archive),'parts':[{'name':n,'sha256':hashlib.sha256(b).hexdigest()} for n,b in pieces]}
        uploads=[]
        for n,(name,chunk) in enumerate(pieces,1):
            file=dest/f'Editable-source-{n:02}.zip'
            with zipfile.ZipFile(file,'w',zipfile.ZIP_STORED) as z:
                z.writestr(name,chunk)
                if n==1:
                    z.writestr('assemble.py',join);z.writestr('source-parts.json',json.dumps(meta))
                    z.writestr('Open the source.txt','Extract every numbered ZIP in the same folder. Run python assemble.py in that folder. It verifies and extracts Editable-source.zip.')
            uploads.append(file.name)
        assert hashlib.sha256(b''.join(b for _,b in pieces)).hexdigest()==meta['sha256']
    record={'scene':scene_name,'contents':[p.relative_to(production).as_posix() for p in files],'archive_sha256':digest(archive),'space_parts':[{'name':x,'bytes':(dest/x).stat().st_size,'sha256':digest(dest/x)} for x in uploads]}
    (dest/'source-edition.json').write_text(json.dumps(record,indent=2));print(json.dumps(record['space_parts']))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('slug');parser.add_argument('scene');args=parser.parse_args();make(args.slug,args.scene)

