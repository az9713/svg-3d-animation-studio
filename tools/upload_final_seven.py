"""Upload only sealed, hash-verified bundles to an existing draft release."""
import argparse, concurrent.futures, hashlib, json, subprocess, time
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('stage',type=Path);p.add_argument('--repo',default='az9713/svg-3d-animation-studio');p.add_argument('--tag',default='seven-films-final-capped');a=p.parse_args()
def api(path):return json.loads(subprocess.check_output(['gh','api','repos/'+a.repo+'/'+path]))
release=next(r for r in api('releases') if r['tag_name']==a.tag)
assert release['draft'],'Uploads are restricted to the prepared draft release.'
slugs=['lantern-shoal','ocean-downstairs','open-wide','one-more-tap','chance-of-fingers','the-last-desk-lamp','one-counterweight-short']
deadline=time.monotonic()+14400
def upload(slug):
    while True:
        file=a.stage/(slug+'-export-row.json')
        try:row=json.loads(file.read_bytes())
        except (FileNotFoundError,json.JSONDecodeError):row={}
        if row.get('native_equivalence_passed'):break
        if time.monotonic()>deadline:raise TimeoutError('Sealed export not ready: '+slug)
        time.sleep(5)
    path=a.stage/row['archive']
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['archive_sha256']
    print('Uploading '+path.name+' ('+str(round(path.stat().st_size/1048576))+' MiB)',flush=True)
    for attempt in range(3):
        existing=next((x for x in api('releases/'+str(release['id'])+'/assets') if x['name']==path.name),None)
        if existing and existing['state']=='uploaded' and existing['size']==row['archive_bytes'] and existing.get('digest')=='sha256:'+row['archive_sha256']:break
        result=subprocess.run(['gh','release','upload',a.tag,str(path),'--repo',a.repo,'--clobber'],timeout=10800)
        if result.returncode:time.sleep(5)
    else:raise RuntimeError('Upload failed: '+slug)
    final=next(x for x in api('releases/'+str(release['id'])+'/assets') if x['name']==path.name)
    assert final['size']==row['archive_bytes'] and final.get('digest')=='sha256:'+row['archive_sha256'] and final['state']=='uploaded'
    print('Verified remote SHA-256: '+slug,flush=True)
    return {'project':slug,'name':path.name,'bytes':final['size'],'sha256':row['archive_sha256'],'url':final['browser_download_url'],'github_digest_verified':True}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(upload,slugs))
receipt={'release_id':release['id'],'tag':a.tag,'draft_uploads_complete':True,'assets':rows}
(a.stage/'github-upload-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('ALL_SEVEN_REMOTE_ASSET_DIGESTS_VERIFIED',flush=True)
