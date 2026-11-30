from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,subprocess,math
root=Path(r'__WORKSPACE__\film-atlas\article-standard-r2\ocean-downstairs\final-r4')
out=root/'independent-review'/'evidence'
p=json.loads((root/'review-inputs.json').read_text(encoding='utf-8-sig'))
items={}
def collect(v):
 if isinstance(v,dict):
  if 'path' in v and 'sha256' in v: items[v['path']]=v['sha256']
  for x in v.values(): collect(x)
 elif isinstance(v,list):
  for x in v: collect(x)
collect(p)
res=[]
for path,expected in items.items():
 actual=hashlib.file_digest(open(path,'rb'),'sha256').hexdigest()
 res.append({'path':path,'expected':expected,'actual':actual,'match':actual==expected})
manifest=hashlib.sha256((root/'review-inputs.json').read_bytes()).hexdigest()
(out/'hash-verification.json').write_text(json.dumps({'manifest_sha256':manifest,'verified_files':len(res),'all_match':all(x['match'] for x in res),'files':res},indent=2))
(out/'probe.json').write_text(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p['film']['path']],text=True))
decoded=out/'decoded-frames'; decoded.mkdir(exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-i',p['film']['path'],'-vsync','0',str(decoded/'frame-%04d.png')],check=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
def sheet(paths,labels,name,cols=4,w=400,h=225):
 rows=math.ceil(len(paths)/cols); canvas=Image.new('RGB',(cols*w,rows*(h+25)),(20,25,28)); d=ImageDraw.Draw(canvas)
 for i,(path,label) in enumerate(zip(paths,labels)):
  im=Image.open(path).convert('RGB'); im.thumbnail((w,h)); x=(i%cols)*w+(w-im.width)//2;y=(i//cols)*(h+25)
  canvas.paste(im,(x,y+25));d.text(((i%cols)*w+4,y+3),label,fill='white',font=font)
 canvas.save(out/name,quality=94)
frames=sorted(decoded.glob('*.png'))
for start in range(0,len(frames),24):
 paths=frames[start:start+24];sheet(paths,[f'f{start+i+1}  {(start+i)/24:.3f}s' for i in range(len(paths))],f'all-{start+1:03}-{start+len(paths):03}.jpg')
for lo,hi in p['proof_intervals']:
 for start in range(lo,hi+1,12):
  seq=list(range(start,min(start+12,hi+1)))
  sheet([frames[n-1] for n in seq],[f'f{n} {(n-1)/24:.3f}s' for n in seq],f'proof-{lo}-{hi}-{start}-{seq[-1]}.jpg',cols=3,w=480,h=270)
for fam in p['construction_families']:
 paths=fam['render_paths']; name=fam['name'].replace(' ','-')
 sheet(paths,[Path(x).stem for x in paths],f'geometry-{name}.jpg',cols=3,w=480,h=360)
print(json.dumps({'manifest_sha256':manifest,'hash_files':len(res),'all_hashes_match':all(x['match'] for x in res),'decoded_frames':len(frames),'evidence':str(out)}))
