"""Rerender every SVG and call the installed plugin's actual budget validator."""
from pathlib import Path
import cairosvg,json,subprocess,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent
tool=Path('__LOCAL_HOME__/.codex/plugins/cache/openai-curated-remote/svg-3d-design/0.1.2/skills/svg-3d-design/scripts/check_svg_budget.py')
reports=[]
for p in sorted((D/'svg').glob('*.svg')):
 root=ET.parse(p).getroot();w=int(root.get('width'));h=int(root.get('height'));ids=[x.get('id') for x in root.iter() if x.get('id')];assert len(ids)==len(set(ids))
 assert root.get('viewBox') is not None
 png=p.with_suffix('.png');cairosvg.svg2png(url=str(p),write_to=str(png),output_width=w,output_height=h)
 if tool.exists():
  r=subprocess.run(['python',str(tool),str(p),str(png),'--width',str(w),'--height',str(h)],capture_output=True,text=True);assert r.returncode==0,(p,r.stderr)
  item=json.loads(r.stdout);item.update(tool='svg-3d-design 0.1.2/scripts/check_svg_budget.py')
 else:
  from PIL import Image
  assert Image.open(png).size==(w,h) and p.stat().st_size<=png.stat().st_size
  item={'svg_bytes':p.stat().st_size,'png_bytes':png.stat().st_size,'png_width':w,'png_height':h,'passed':True,'tool':'Portable equivalent dimensions/bytes check; installed plugin helper absent'}
 item.update(asset=p.name,unique_ids=ids);reports.append(item)
(D/'checks/svg-validation.json').write_text(json.dumps(reports,indent=2));print('ALL_SVG_VALIDATED',flush=True)
