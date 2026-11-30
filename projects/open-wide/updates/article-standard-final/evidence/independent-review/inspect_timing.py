from PIL import Image,ImageDraw
from pathlib import Path
import json,subprocess
out=Path(r'__WORKSPACE__\film-atlas\article-standard-r2\open-wide\final-cycle-r3\independent-review')
refs=Path(r'__WORKSPACE__\article-art-direction')
result={}
for name in ['storm-to-sunrise-v2.webp','volcano-wide-v2.webp']:
 im=Image.open(refs/name); entries=[];frames=[];t=0
 for n in range(im.n_frames):
  im.seek(n);decoded=im.convert('RGB').copy();dur=im.info.get('duration',0);entries.append(dict(frame_index=n,start_ms=t,duration_ms=dur));frames.append(decoded);t+=dur
 targets=[i*500 for i in range(int(t//500)+1)]
 selected=[]
 for target in targets:
  idx=max(i for i,e in enumerate(entries) if e['start_ms']<=target);selected.append(idx)
 if len(frames)-1 not in selected:selected.append(len(frames)-1)
 w=480;h=round(w*im.height/im.width);cols=4;sheet=Image.new('RGB',(w*cols,((len(selected)+cols-1)//cols)*(h+24)),'#101820');d=ImageDraw.Draw(sheet)
 for j,idx in enumerate(selected):
  f=frames[idx];f.thumbnail((w,h));x=(j%cols)*w;y=(j//cols)*(h+24);sheet.paste(f,(x,y+24));d.text((x+4,y+4),f'i{idx} {entries[idx]["start_ms"]/1000:.3f}s',fill='white')
 sheet.save(out/(name+'.timed.jpg')); result[name]=dict(frame_count=len(frames),duration_ms=t,entries=entries,inspected_timeline_frames=selected)
(out/'reference-timing.json').write_text(json.dumps(result,indent=2))
probe=subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(out.parent/'film.mp4')],capture_output=True,text=True,check=True)
(out/'movie-probe.json').write_text(probe.stdout)
print(json.dumps({k:{'frames':v['frame_count'],'duration_ms':v['duration_ms'],'timeline_samples':len(v['inspected_timeline_frames'])} for k,v in result.items()}))

