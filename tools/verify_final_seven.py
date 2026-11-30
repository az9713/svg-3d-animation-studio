"""Verify published final-edition members; optionally verify all release members."""
from pathlib import Path
import argparse, gzip, hashlib, json, re, zipfile

ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--archive-dir',type=Path);a=p.parse_args()
    release=json.loads((ROOT/'publication/final-seven-release.json').read_bytes())
    assert len(release['projects'])==7 and release['all_five_target_count']==0
    total=0
    for project in release['projects']:
        d=ROOT/project['edition'];m=json.loads((d/'PUBLICATION-MANIFEST.json').read_bytes());entries=m['files'];names={x['path'] for x in entries}
        assert len(names)==len(entries) and m['self_excluded']
        for item in entries:
            if item['storage']=='git-and-release':
                f=d/item['path'];assert f.resolve().is_relative_to(d.resolve())
                assert f.stat().st_size==item['bytes'] and sha(f)==item['export_sha256'],(project['slug'],item['path'])
                assert f.stat().st_size<100*1024*1024,('GitHub file limit',item['path'])
                if f.suffix=='.py':compile(f.read_bytes(),str(f),'exec')
        assert sha(d/'film.mp4')==project['movie_sha256']==m['original_final_film_sha256']
        assert sha(d/'source/FINAL-SCENE.blend')==project['public_native_sha256']
        native=json.loads((d/'receipts/public-native-equivalence.json').read_bytes())
        assert native['passed'] and native['public_native_sha256']==project['public_native_sha256'] and native['original_native_sha256']==project['original_native_sha256']
        assert any(x['path'].endswith('.svg') for x in entries) and any(x['path'].endswith('.py') for x in entries)
        assert (d/'audio/final-mix.wav').is_file() and (d/'FINAL-CHANGELOG.md').is_file()
        assert any('/independent-review/' in x['path'] for x in entries)
        # Reject any public file outside the sealed member inventory.
        actual={x.relative_to(d).as_posix() for x in d.rglob('*') if x.is_file()}
        expected={x['path'] for x in entries if x['storage']=='git-and-release'}|{'PUBLICATION-MANIFEST.json'}
        assert actual==expected,('unindexed edition files',project['slug'],sorted(actual^expected))
        if a.archive_dir:
            file=a.archive_dir/project['archive'];assert file.stat().st_size==project['archive_bytes'] and sha(file)==project['archive_sha256']
            with zipfile.ZipFile(file) as z:
                assert z.testzip() is None and set(z.namelist())==names|{'PUBLICATION-MANIFEST.json'}
                assert z.read('PUBLICATION-MANIFEST.json')==(d/'PUBLICATION-MANIFEST.json').read_bytes()
                for item in entries:
                    with z.open(item['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==item['export_sha256'],item['path']
        total+=len(entries)
        print(project['slug']+': source, film, native equivalence and receipt bindings PASS',flush=True)
    print(json.dumps({'passed':True,'projects':7,'indexed_members':total,'release_archives_verified':bool(a.archive_dir),'artistic_all_five_count':0}))

if __name__=='__main__':main()
