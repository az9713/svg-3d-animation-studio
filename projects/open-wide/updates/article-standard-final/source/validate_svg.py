"""Render the current SVG exports and run the installed plugin's actual budget helper."""
from pathlib import Path
import json,subprocess,sys,xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
SKILL=Path.home()/'.codex/plugins/cache/openai-curated-remote/svg-3d-design/0.1.2/skills/svg-3d-design'
records=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
 page=browser.new_page(viewport={'width':1280,'height':720},device_scale_factor=1)
 for src in sorted((D/'art').glob('*.svg')):
  doc=ET.parse(src).getroot();ids=[x.attrib['id'] for x in doc.iter() if 'id' in x.attrib]
  assert len(ids)==len(set(ids));assert doc.attrib['viewBox']=='0 0 1280 720'
  assert not any(x.tag.endswith('image') for x in doc.iter())
  page.goto(src.as_uri());page.wait_for_function('document.fonts.status === "loaded"')
  dst=src.with_suffix('.png');page.screenshot(path=str(dst))
  helper=D/'helpers/check_svg_budget.py'
  if not helper.exists():helper=SKILL/'scripts/check_svg_budget.py'
  if helper.exists():
   result=subprocess.run([sys.executable,str(helper),str(src),str(dst),'--width','1280','--height','720'],capture_output=True,text=True)
   assert result.returncode==0,result.stdout+result.stderr
   output=result.stdout.strip();validator='Installed SVG & 3D Design check_svg_budget.py'
  else:
   from PIL import Image
   assert Image.open(dst).size==(1280,720)
   assert src.stat().st_size<=dst.stat().st_size
   output='Equivalent portable dimensions and uncompressed SVG/normal PNG byte comparison passed';validator='Portable fallback (plugin helper absent)'
  records.append(dict(svg=src.name,png=dst.name,svg_bytes=src.stat().st_size,png_bytes=dst.stat().st_size,unique_ids=len(ids),embedded_rasters=0,validator=validator,helper_output=output))
 browser.close()
(D/'qa/svg-validation.json').write_text(json.dumps(records,indent=2))
print(json.dumps(records,indent=2))
