from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,collections,math,re
root=Path(r'__WORKSPACE__\film-atlas\article-standard-r2\ocean-downstairs\final-r4'); out=root/'independent-review'/'evidence'
p=json.loads((root/'review-inputs.json').read_text(encoding='utf-8-sig')); font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
refs=[]
for name in ['storm-to-sunrise-v2.webp','volcano-wide-v2.webp']:
 path=Path(next(x['path'] for x in p['reference_images'] if Path(x['path']).name==name)); im=Image.open(path); t=0; stamps=[]
 for i in range(im.n_frames):
  im.seek(i); im.load(); dur=im.info.get('duration',0); stamps.append({'index':i,'start_ms':t,'duration_ms':dur});t+=dur
 step=500 if name.startswith('storm') else 250
 selected=[]
 for target in range(0,t,step):
  idx=max(i for i,s in enumerate(stamps) if s['start_ms']<=target);im.seek(idx);selected.append((idx,stamps[idx]['start_ms'],im.copy().convert('RGB')))
 idx=im.n_frames-1
 if selected[-1][0]!=idx: im.seek(idx);selected.append((idx,stamps[idx]['start_ms'],im.copy().convert('RGB')))
 for part in range(0,len(selected),16):
  batch=selected[part:part+16];w,h=400,225;cols=4;can=Image.new('RGB',(cols*w,math.ceil(len(batch)/cols)*(h+27)),(20,25,28));d=ImageDraw.Draw(can)
  for j,(idx,ms,frame) in enumerate(batch):
   frame.thumbnail((w,h));x=(j%cols)*w;y=(j//cols)*(h+27);can.paste(frame,(x+(w-frame.width)//2,y+27));d.text((x+4,y+3),f'{name[:7]} idx{idx} {ms/1000:.3f}s',font=font,fill='white')
  can.save(out/f'reference-{name[:-5]}-{part//16+1}.jpg',quality=95)
 refs.append({'name':name,'frame_count':im.n_frames,'duration_ms':t,'frames':stamps})
(out/'reference-timing.json').write_text(json.dumps(refs,indent=2))
inv=json.loads(Path(p['scene_inventory']['path']).read_text(encoding='utf-8-sig')); objects=inv['objects']
labels=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner']
counts={label:sum(x['name'].startswith(label) for x in objects) for label in labels}
non=[x for x in objects if not any(x['name'].startswith(label) for label in labels)]
summary={'object_count_claim':inv['object_count'],'objects_length':len(objects),'types':dict(collections.Counter(x['type'] for x in objects)),'actor_prefix_counts':counts,'other_count':len(non),'other_entries':non,'native_sha256':inv['native_sha256'],'note':'Names classify packet inventory only. They do not prove physical connections or successful behavior.'}
(out/'inventory-reconciliation.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({'references':[{'name':r['name'],'frame_count':r['frame_count'],'duration_ms':r['duration_ms']} for r in refs],'inventory':{k:v for k,v in summary.items() if k!='other_entries'}},indent=2))
