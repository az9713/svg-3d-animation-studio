"""Build two editable SVG design sheets and transfer their cubic handles to Blender."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json, subprocess, sys
from svgpathtools import parse_path, Line, CubicBezier, QuadraticBezier
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
def wing():
    return [
        ('silk','#397b73','M 4 47 C 12 24 24 2 63 -5 C 94 -11 113 -11 121 -3 C 130 13 117 34 100 52 C 86 64 64 70 45 69 C 24 69 11 57 4 47 Z'),
        ('marginal-band','#173d45','M 21 54 C 50 70 85 61 105 40 C 118 27 122 13 121 1 C 130 14 117 39 100 53 C 72 78 38 74 21 54 Z'),
        ('ivory-scallop','#f6d9a2','M 12 47 C 38 55 57 48 78 31 C 90 22 101 15 115 11 C 98 22 93 26 80 39 C 58 60 30 59 12 47 Z'),
        ('eye-rim','#183640','M 54 18 C 64 4 84 2 93 11 C 102 21 90 36 79 38 C 65 42 45 35 54 18 Z'),
        ('eye-gold','#e8af4b','M 58 20 C 67 9 83 7 89 14 C 96 23 86 32 77 34 C 65 37 52 32 58 20 Z'),
        ('eye-night','#174e58','M 63 21 C 66 14 77 13 81 18 C 87 23 79 30 73 30 C 64 30 59 27 63 21 Z'),
        ('eye-spark','#fff2d0','M 65 20 C 65 16 71 14 74 16 C 76 19 73 22 69 23 C 66 23 64 22 65 20 Z'),
        ('lower-wing','#29594f','M 7 51 C 27 64 52 75 78 65 C 86 77 70 89 59 86 C 58 95 46 96 40 88 C 31 90 24 82 24 77 C 15 74 12 62 7 51 Z'),
        ('lower-light','#d6a251','M 21 65 C 40 77 52 81 69 76 C 57 87 36 82 21 65 Z')]
def ice():
    return [
        ('apron','#f7e7be','M 50 15 C 62 12 78 22 82 43 C 88 68 75 85 54 89 C 34 92 16 80 16 59 C 16 40 26 22 38 18 C 42 16 46 15 50 15 Z'),
        ('collar','#168c91','M 17 39 C 34 49 60 53 80 36 L 82 45 C 70 61 43 64 17 50 Z'),
        ('tail','#d56346','M 52 54 C 58 55 62 54 67 52 L 72 72 L 64 70 L 61 76 Z'),
        ('scarf','#db6647','M 17 40 C 35 50 63 49 80 33 L 82 40 C 66 58 42 61 16 48 Z'),
        ('star','#fff0bf','M 46 58 L 48 64 L 55 64 L 50 68 L 52 74 L 46 71 L 41 75 L 42 68 L 37 65 L 44 64 Z')]
for slug,parts in [('the-last-desk-lamp',wing()),('one-counterweight-short',ice())]:
    d=ROOT/slug
    if len(sys.argv)>2 and slug!=sys.argv[2]:continue
    d.mkdir(exist_ok=True)
    w,h=(640,400)
    group='translate(40 46) scale(4.3 3.5)' if slug.startswith('the-last') else 'translate(72 -29) scale(5 4.5)'
    svg=d/'design.svg'
    if '--from-svg' not in sys.argv:
        svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="640" height="400" viewBox="0 0 640 400"><g transform="'+group+'">'+''.join(f'<path id="{i}" fill="{c}" d="{p}"/>' for i,c,p in parts)+'</g></svg>')
    data=[]
    for node in ET.parse(svg).getroot().iter('{http://www.w3.org/2000/svg}path'):
        segs=[]
        for seg in parse_path(node.attrib['d']):
            if isinstance(seg,CubicBezier): a,b=seg.control1,seg.control2
            elif isinstance(seg,Line): a,b=seg.start,seg.end
            else: raise ValueError(type(seg))
            segs.append([[v.real,v.imag] for v in [seg.start,a,b,seg.end]])
        data.append(dict(name=node.attrib['id'],color=node.attrib['fill'],segments=segs))
    (d/'curves.json').write_text(json.dumps(data))
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True)
        page=b.new_page(viewport=dict(width=w,height=h));page.goto(svg.as_uri())
        page.locator('svg').screenshot(path=str(d/'design.png'),omit_background=True);b.close()
    helper=Path(sys.argv[1])
    r=subprocess.run([sys.executable,str(helper),str(svg),str(d/'design.png'),'--width',str(w),'--height',str(h)],check=True,capture_output=True,text=True)
    (d/'svg-budget.json').write_text(r.stdout)
