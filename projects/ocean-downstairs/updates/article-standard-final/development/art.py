"""Editable SVG artwork actually used in the film, with PNG exports."""
from pathlib import Path
import cairosvg,json,subprocess
D=Path(__file__).resolve().parent;(D/'svg').mkdir(exist_ok=True)
art={
'wave-emblem':(512,640,'''<rect id="vermilion-banner" width="512" height="640" fill="#971f18"/><rect id="bronze-border" x="18" y="18" width="476" height="604" rx="2" fill="none" stroke="#e6be73" stroke-width="7"/><g id="three-ivory-waves" fill="none" stroke="#f1dfac" stroke-width="27"><path id="wave-one" d="M60 315 Q130 265 204 315 T352 315 T470 315"/><path id="wave-two" d="M60 379 Q130 329 204 379 T352 379 T470 379"/><path id="wave-three" d="M60 443 Q130 393 204 443 T352 443 T470 443"/></g><circle id="ocean-sun" cx="258" cy="182" r="51" fill="#e6be73"/>'''),
'ray-insignia':(512,320,'''<rect id="blue-field" width="512" height="320" rx="18" fill="#073f50"/><path id="manta-wings" d="M256 144 Q191 138 39 40 Q65 147 157 207 Q214 188 256 204 Q298 188 355 207 Q447 147 473 40 Q321 138 256 144Z" fill="#cfe3d2"/><path id="manta-tail" d="M256 190 Q251 241 285 285" fill="none" stroke="#cfe3d2" stroke-width="7"/><circle id="left-eye" cx="240" cy="151" r="5" fill="#073f50"/><circle id="right-eye" cx="272" cy="151" r="5" fill="#073f50"/>''')}
reports=[]
for name,(w,h,shapes) in art.items():
 svg=D/'svg'/f'{name}.svg';png=svg.with_suffix('.png');svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{shapes}</svg>')
 cairosvg.svg2png(url=str(svg),write_to=str(png),output_width=w,output_height=h)
 tool=Path('__LOCAL_HOME__/.codex/plugins/cache/openai-curated-remote/svg-3d-design/0.1.2/skills/svg-3d-design/scripts/check_svg_budget.py')
 if tool.exists():
  result=subprocess.run(['python',str(tool),str(svg),str(png),'--width',str(w),'--height',str(h)],capture_output=True,text=True)
  reports.append({'asset':name,'svg_bytes':svg.stat().st_size,'png_bytes':png.stat().st_size,'tool':'svg-3d-design 0.1.2/scripts/check_svg_budget.py','exit':result.returncode,'report':result.stdout})
  assert result.returncode==0,result.stderr
 else:
  from PIL import Image
  assert Image.open(png).size==(w,h) and svg.stat().st_size<=png.stat().st_size
  reports.append({'asset':name,'tool':'Portable equivalent dimensions/bytes check; installed plugin helper absent','passed':True})
(D/'checks').mkdir(exist_ok=True);(D/'checks/svg-validation.json').write_text(json.dumps(reports,indent=2))
print('SVG_VALIDATION_OK')
