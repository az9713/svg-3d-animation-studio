import json, hashlib, pathlib, cv2, subprocess, datetime
from PIL import Image, ImageDraw
root=pathlib.Path(r'__WORKSPACE__')
b=root/'film-atlas/article-standard-r2/one-more-tap/checks/post-hook-r4'
out=b/'independent-review'
m=json.loads((b/'review-manifest.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
checks=[]
for kind in ['sources','files']:
 for v in m[kind]:
  p=pathlib.Path(v['path']); st=p.stat(); actual=sha(p)
  checks.append(dict(kind=kind,path=str(p),sha256=actual,expected_sha256=v['sha256'],hash_matches=actual==v['sha256'],mtime=st.st_mtime,expected_mtime=v['mtime'],mtime_matches=abs(st.st_mtime-v['mtime'])<.001,bytes=st.st_size,expected_bytes=v.get('bytes'),size_matches=(st.st_size==v['bytes']) if 'bytes' in v else None))
inv=json.loads((b/'root-inventory.json').read_text())
cap=cv2.VideoCapture(m['proof']); frames=[]
while True:
 ok,frame=cap.read()
 if not ok:break
 frames.append(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
cap.release()
for ix,f in enumerate(frames):Image.fromarray(f).save(out/f'proof-native-{300+ix:03}.png')
for start in range(0,len(frames),12):
 sheet=Image.new('RGB',(1920,4*386),(24,24,24)); d=ImageDraw.Draw(sheet)
 for j,f in enumerate(frames[start:start+12]):
  x=(j%3)*640;y=(j//3)*386
  sheet.paste(Image.fromarray(f),(x,y+26));d.text((x+10,y+6),f'Native {300+start+j} / excerpt {start+j:02}',fill='white')
 sheet.save(out/f'sequential-{300+start:03}-{min(347,311+start):03}.png')
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',m['proof']]))
strict=subprocess.run(['ffmpeg','-v','error','-xerror','-i',m['proof'],'-f','null','-'],capture_output=True,text=True)
v={'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'native_sha256':sha(m['native']),'expected_native_sha256':m['native_sha256'],'inventory_sha256':sha(b/'root-inventory.json'),'inventory_native_matches':inv['native_sha256']==sha(m['native']),'inventory_object_count_reported':inv['object_count'],'inventory_entries_actual':len(inv['entries']),'checks':checks,'all_hashes_match':all(c['hash_matches'] for c in checks),'all_mtimes_match':all(c['mtime_matches'] for c in checks),'decoded_frame_count':len(frames),'decoded_dimensions':list(frames[0].shape[:2][::-1]),'native_frames':list(range(300,300+len(frames))),'strict_decode_exit_code':strict.returncode,'strict_decode_stderr':strict.stderr,'ffprobe':probe,'limitations':['Sources hashed as bytes only; no source contents inspected.','No render process replay or new render.','Native-time frame identity relies on manifest mapping; video itself does not embed native frame numbers.','Audio receipt checks excerpt provenance; no perceptual listening assessment.']}
(out/'verified-evidence.json').write_text(json.dumps(v,indent=2))
print(json.dumps({k:v[k] for k in ['native_sha256','inventory_entries_actual','all_hashes_match','all_mtimes_match','decoded_frame_count','decoded_dimensions','strict_decode_exit_code']},indent=2))
print('inventory generated_by',inv.get('generated_by'))
print('source/file checks',len(checks),'source max mtime',max(x['mtime'] for x in checks if x['kind']=='sources'),'native mtime',pathlib.Path(m['native']).stat().st_mtime)
