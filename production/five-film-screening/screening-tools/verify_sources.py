"""Read back all editable archive members, including the native Blender file."""
from pathlib import Path
import hashlib,json,zipfile
from studio_review import films

root=Path(__file__).resolve().parent
for slug in films:
    base=root/'screening'/slug/'source'
    record=json.loads((base/'source-edition.json').read_text())
    archive=base/'Editable-source.zip'
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==record['archive_sha256']
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert all(z.read(name)==(root/slug/name).read_bytes() for name in z.namelist())
        assert record['scene'] in z.namelist() and any(name.endswith('.svg') for name in z.namelist())
    assert all(hashlib.sha256((base/e['name']).read_bytes()).hexdigest()==e['sha256'] for e in record['space_parts'])
    print(slug,'source archive matches working files')

