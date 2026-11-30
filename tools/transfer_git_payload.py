"""Transfer a verified Git payload in bounded batches after a large HTTP timeout.

Uses a separate temporary index and helper branch. The working tree, main index,
payload commit and film bytes are unchanged. Main receives the original commit.
"""
import argparse, hashlib, json, os, subprocess, time
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('payload');p.add_argument('state_dir',type=Path);p.add_argument('--batch-mib',type=int,default=32);a=p.parse_args()
root=Path(__file__).resolve().parents[1];state=a.state_dir.resolve();state.mkdir(exist_ok=True)
def git(*args,env=None,input=None):return subprocess.check_output(['git',*args],cwd=root,env=env,input=input,stderr=subprocess.PIPE)
base=git('rev-parse',a.payload+'^').decode().strip();branch='publication-transfer-'+a.payload[:7]
env=os.environ.copy();env.update(GIT_INDEX_FILE=str(state/'transfer.index'),GIT_AUTHOR_NAME='SVG 3D Animation Studio',GIT_COMMITTER_NAME='SVG 3D Animation Studio',GIT_AUTHOR_EMAIL='565379+az9713@users.noreply.github.com',GIT_COMMITTER_EMAIL='565379+az9713@users.noreply.github.com')
checkpoint=state/'git-transfer-checkpoint.json'
if checkpoint.exists():
    receipt=json.loads(checkpoint.read_bytes());assert receipt['payload']==a.payload and receipt['base']==base
    parent=receipt['chunks'][-1]['commit'] if receipt['chunks'] else base
    git('read-tree',parent,env=env)
else:
    receipt={'payload':a.payload,'base':base,'helper_branch':branch,'original_failure':'Single 687.54-MiB push returned HTTP408; remote main remained at base.','batch_limit_mib':a.batch_mib,'chunks':[],'scope':'Transport only; original commit/tree and all film/source bytes unchanged.'};parent=base
    git('read-tree',base,env=env)
records=git('ls-tree','-r','-z',a.payload).split(b'\0');target={}
for record in records:
    if not record:continue
    header,name=record.split(b'\t',1);mode,kind,sha=header.split();target[name]=(mode,sha,record)
existing={}
for record in git('ls-tree','-r','-z',parent).split(b'\0'):
    if record:
        header,name=record.split(b'\t',1);mode,kind,sha=header.split();existing[name]=(mode,sha)
assert not set(existing)-set(target),'This publisher requires a non-deleting payload.'
known={line.split()[0] for line in git('rev-list','--objects',parent).splitlines()}
changes=[(name,*v) for name,v in target.items() if existing.get(name)!=v[:2]]
query=b'\n'.join(sha for _,_,sha,_ in changes)+b'\n'
sizes={line.split()[0]:int(line.split()[2]) for line in git('cat-file','--batch-check',input=query).splitlines() if len(line.split())==3}
batches=[];batch=[];size=0;seen=set(known)
for name,mode,sha,record in changes:
    extra=0 if sha in seen else sizes[sha]
    if batch and size+extra>a.batch_mib*1048576:batches.append((batch,size));batch=[];size=0
    batch.append(record);size+=extra;seen.add(sha)
if batch:batches.append((batch,size))
for records,size in batches:
    git('update-index','-z','--index-info',env=env,input=b'\0'.join(records)+b'\0')
    tree=git('write-tree',env=env).decode().strip();number=len(receipt['chunks'])+1
    message=f'Transfer verified seven-film payload {a.payload[:7]}, batch {number}\n\nTemporary transport commit; main will receive the unchanged original payload.\n'
    commit=git('commit-tree',tree,'-p',parent,env=env,input=message.encode()).decode().strip()
    git('update-ref','refs/heads/'+branch,commit)
    print(f'Transferring batch {number}: {len(records)} paths, at most {size/1048576:.1f} MiB of new blobs',flush=True)
    log=state/f'git-transfer-{number:03d}.log'
    for attempt in range(3):
        remote=git('ls-remote','origin','refs/heads/'+branch).decode().split()
        if remote and remote[0]==commit:break
        with log.open('ab') as output:
            subprocess.run(['git','-c','http.version=HTTP/1.1','-c','http.postBuffer=67108864','-c','pack.threads=2','push','--progress','origin',commit+':refs/heads/'+branch],cwd=root,stdout=output,stderr=subprocess.STDOUT,timeout=1700)
        remote=git('ls-remote','origin','refs/heads/'+branch).decode().split()
        if remote and remote[0]==commit:break
        time.sleep(5)
    else:raise RuntimeError('Bounded transfer failed; resume from checkpoint after inspecting '+log.name)
    receipt['chunks'].append({'number':number,'commit':commit,'tree':tree,'paths':len(records),'new_blob_bytes_upper_bound':size,'remote_ref_verified':True})
    checkpoint.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');parent=commit
    print(f'Batch {number} verified on GitHub.',flush=True)
assert git('rev-parse',parent+'^{tree}')==git('rev-parse',a.payload+'^{tree}'),'Final transferred tree differs from payload'
with (state/'git-main-final-push.log').open('w') as log:
    subprocess.run(['git','-c','http.version=HTTP/1.1','push','--progress','origin',a.payload+':refs/heads/main'],cwd=root,stdout=log,stderr=subprocess.STDOUT,check=True)
assert git('ls-remote','origin','refs/heads/main').decode().split()[0]==a.payload
receipt['original_payload_on_main']=True;receipt['tree_identity_verified']=True
checkpoint.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('ORIGINAL_VERIFIED_PAYLOAD_NOW_ON_REMOTE_MAIN',flush=True)
