from pathlib import Path
import subprocess,json,xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1]
HELP=(Path.home()/'.codex/plugins/cache/openai-curated-remote/svg-3d-design/0.1.2/skills/svg-3d-design/scripts/check_svg_budget.py')
reports=[]
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",headless=True)
    for f in (D/'svg').glob('*.svg'):
        root=ET.parse(f).getroot();w,h=map(int,[root.attrib['width'],root.attrib['height']]);page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
        page.goto(f.as_uri());page.screenshot(path=str(f.with_suffix('.png')));page.close()
        r=subprocess.run(['python',str(HELP),str(f),str(f.with_suffix('.png')),'--width',str(w),'--height',str(h)],capture_output=True,text=True)
        reports.append({'asset':f.name,'exit':r.returncode,'helper_output':r.stdout,'helper_error':r.stderr})
    browser.close()
(D/'qa'/'svg-validation.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))

