"""Review completed exports once as part of this screening batch."""
from pathlib import Path
import subprocess,time,sys
from studio_review import films,checksum
import json
root=Path(__file__).resolve().parent
deadline=time.monotonic()+3*3600
completed=set();attempts={}
while len(completed)<len(films) and time.monotonic()<deadline:
    for slug in films:
        project=root/slug
        movie=project/'film.mp4';receipt=project/'receipts.zip'
        if not movie.is_file() or not receipt.is_file() or receipt.stat().st_size<200:continue
        if time.time()-max(x.stat().st_mtime for x in (movie,receipt))<10:continue
        out=root/'screening'/slug;out.mkdir(parents=True,exist_ok=True)
        prev=out/'independent-playback.json'
        if prev.exists():
            report=json.loads(prev.read_text())
            if checksum(movie)==report['sha256'] and checksum(receipt)==report['receipt_sha256']:
                completed.add(slug);continue
        sig=(movie.stat().st_mtime_ns,receipt.stat().st_mtime_ns)
        if attempts.get(slug)==sig:continue
        attempts[slug]=sig
        with (out/'studio-review.log').open('w',encoding='utf8') as log:
            r=subprocess.run([sys.executable,str(root/'studio_review.py'),slug],cwd=root,stdout=log,stderr=subprocess.STDOUT)
        print(slug,'passed' if r.returncode==0 else 'review needs attention',flush=True)
        if r.returncode==0:completed.add(slug)
    if len(completed)<len(films):time.sleep(8)
print('Reviewed',sorted(completed),flush=True)
if completed != set(films):
    raise SystemExit('At least one film lacks a passing playback receipt')

