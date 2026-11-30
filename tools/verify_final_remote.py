"""Finish the prepared seven-film publication and verify actual public bytes."""
from pathlib import Path
import argparse, hashlib, json, subprocess, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

p=argparse.ArgumentParser();p.add_argument('payload_commit');p.add_argument('--repo',default='az9713/svg-3d-animation-studio');a=p.parse_args()
ROOT=Path(__file__).resolve().parents[1]
release=json.loads((ROOT/'publication/final-seven-release.json').read_bytes());tag=release['tag']
assert json.loads((ROOT/'publication/final-seven-privacy.json').read_bytes())['passed']
deadline=time.monotonic()+14400
def api(path):return json.loads(subprocess.check_output(['gh','api','repos/'+a.repo+'/'+path],stderr=subprocess.PIPE))
def wait(fn):
    while time.monotonic()<deadline:
        try:
            result=fn()
            if result:return result
        except (URLError,subprocess.CalledProcessError,TimeoutError,OSError):pass
        time.sleep(20)
    raise TimeoutError('Publication verification deadline reached; inspect retained process/log state.')

wait(lambda:api('git/ref/heads/main')['object']['sha']==a.payload_commit)
print('Remote main matches '+a.payload_commit,flush=True)
def uploaded():
    rel=next(x for x in api('releases') if x['tag_name']==tag)
    assets={x['name']:x for x in api('releases/'+str(rel['id'])+'/assets')}
    if len(assets)!=7:return None
    for row in release['projects']:
        x=assets.get(row['archive'])
        if not x or x['state']!='uploaded':return None
        assert x['size']==row['archive_bytes'] and x.get('digest')=='sha256:'+row['archive_sha256'],row['slug']
    return rel
rel=wait(uploaded)
if rel['draft']:
    subprocess.run(['gh','release','edit',tag,'--repo',a.repo,'--target',a.payload_commit,'--draft=false','--latest=false'],check=True)
published=api('releases/tags/'+tag);assert not published['draft']
assert api('git/ref/tags/'+tag)['object']['sha']==a.payload_commit
print('Published release with seven matching archive digests.',flush=True)
def deployment():
    for run in api('actions/workflows/pages.yml/runs?head_sha='+a.payload_commit)['workflow_runs']:
        if run['conclusion']=='success':return run['html_url']
        if run['status']=='completed' and run['conclusion'] not in ['cancelled','skipped']:raise RuntimeError('Pages failed: '+run['html_url'])
    return None
run=wait(deployment);base='https://az9713.github.io/svg-3d-animation-studio/'
rows=[]
for row in release['projects']:
    page=base+row['edition']+'/'
    def movie():
        with urlopen(page+'film.mp4',timeout=120) as f:return hashlib.file_digest(f,'sha256').hexdigest()==row['movie_sha256']
    assert wait(movie)
    with urlopen(page,timeout=60) as f:assert b'src="film.mp4"' in f.read()
    asset=next(x for x in published['assets'] if x['name']==row['archive'])
    def reachable():
        request=Request(asset['browser_download_url'],headers={'Range':'bytes=0-3','User-Agent':'SVG-3D-publication-check'})
        with urlopen(request,timeout=120) as f:return f.read(4)==b'PK\x03\x04'
    assert wait(reachable)
    rows.append({'project':row['slug'],'player_url':page,'film_sha256':row['movie_sha256'],'served_movie_sha256_verified':True,'source_archive_url':asset['browser_download_url'],'source_archive_bytes':asset['size'],'source_archive_sha256':row['archive_sha256'],'github_archive_digest_verified':True,'anonymous_archive_signature_verified':True})
    print('Verified public movie and source download: '+row['slug'],flush=True)
receipt={'payload_commit':a.payload_commit,'release_tag':tag,'release_url':published['html_url'],'release_target_verified':True,'successful_pages_run':run,'projects':rows,'passed':True,'privacy_report':'final-seven-privacy.json','scope':'Exact served movie hashes, GitHub archive SHA-256/size and anonymous ZIP signatures. This receipt does not include its own future commit identity.'}
(ROOT/'publication/final-seven-remote.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('FINAL_SEVEN_PUBLICATION_AND_LIVE_BYTES_VERIFIED',flush=True)
