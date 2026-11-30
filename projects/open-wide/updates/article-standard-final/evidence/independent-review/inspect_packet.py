import json, hashlib, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
base=Path(r'__WORKSPACE__\film-atlas\article-standard-r2\open-wide\final-cycle-r3')
out=base/'independent-review'; (out/'decoded').mkdir(exist_ok=True)
p=json.loads((base/'review-inputs.json').read_text())
entries=[p['film'],p['native'],*p['whole_timeline_atlases'],*p['full_size_keyframes'],*p['neutral_geometry_renders'],p['scene_inventory'],*p['reference_images'],p['rubric']]
h=[]
for e in entries:
 a=hashlib.sha256(Path(e['path']).read_bytes()).hexdigest(); h.append(dict(path=e['path'],expected=e['sha256'],actual=a,matches=a==e['sha256']))
(out/'hash-verification.json').write_text(json.dumps(h,indent=2))
subprocess.run(['ffmpeg','-v','error','-i',p['film']['path'],'-vsync','0',str(out/'decoded'/'frame-%04d.png')],check=True)
files=sorted((out/'decoded').glob('*.png'))
def sheet(selected,name,w=320,cols=4):
 h=round(w*720/1280); rows=(len(selected)+cols-1)//cols
 im=Image.new('RGB',(cols*w,rows*(h+22)), '#101820'); d=ImageDraw.Draw(im)
 for j,f in enumerate(selected):
  img=Image.open(f).convert('RGB'); img.thumbnail((w,h)); x=(j%cols)*w;y=(j//cols)*(h+22)
  im.paste(img,(x,y+22));d.text((x+5,y+4),f'{f.stem} t={(int(f.stem[-4:])-1)/24:.4f}s',fill='white')
 im.save(out/name)
for n in range(0,len(files),24):sheet(files[n:n+24],f'decoded-contact-{n//24+1:02d}.jpg')
for n,start in enumerate([133,157]):sheet(files[start-1:start+23],f'dense-{start}-{start+23}.jpg',640)
print(json.dumps({'hashes':len(h),'mismatches':[e for e in h if not e['matches']],'decoded':len(files),'sheets':16,'dense_sheets':2}))
