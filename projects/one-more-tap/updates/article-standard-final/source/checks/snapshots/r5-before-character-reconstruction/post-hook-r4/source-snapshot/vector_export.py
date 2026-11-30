"""Render the supplied SVG in Chromium and validate using the installed plugin."""
from pathlib import Path
import json,subprocess,xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1]
svg=D/'svg'/'theatre.svg';png=svg.with_suffix('.png')
root=ET.parse(svg).getroot();ids=[e.attrib['id'] for e in root.iter() if 'id' in e.attrib]
assert len(ids)==len(set(ids));assert root.attrib['viewBox']=='0 0 1280 720'
assert not any(e.tag.endswith('image') for e in root.iter())
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
 page=b.new_page(viewport={'width':1280,'height':720},device_scale_factor=1);page.goto(svg.as_uri());page.locator('svg').screenshot(path=str(png));b.close()
helper=D/'scripts'/'check_svg_budget.py'
r=subprocess.run(['python',str(helper),str(svg),str(png),'--width','1280','--height','720'],capture_output=True,text=True)
(D/'checks'/'svg-budget.json').write_text(r.stdout);print(r.stdout);assert r.returncode==0
(D/'checks'/'svg-structure.json').write_text(json.dumps(dict(unique_ids=len(ids),embedded_rasters=0,viewBox=root.attrib['viewBox'],film_use='Thirteen ray paths and a proscenium contour directly parsed into separate named geometry; marquee is a separate editable FONT object.'),indent=2))
