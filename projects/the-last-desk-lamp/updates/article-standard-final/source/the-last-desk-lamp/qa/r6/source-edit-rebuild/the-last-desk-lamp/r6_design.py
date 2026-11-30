"""Editable cubic design. The SVG paths are parsed back to generate living pigment."""
from pathlib import Path
import json, math, subprocess, sys
from xml.etree import ElementTree as ET
from svgpathtools import parse_path, CubicBezier

D=Path(__file__).resolve().parent
# Coordinates are wing-local metres: front is negative y, rear positive y.
paths=[
('silk','#538a78','M .0 -.02 C .24 .005 .47 -.43 .79 -.485 C .97 -.535 1.075 -.435 1.08 -.31 C 1.085 -.25 1.006 -.223 .98 -.15 C .970 -.095 .914 -.105 .897 -.042 C .875 .019 .853 .020 .825 .069 C .765 .143 .688 .137 .60 .11 C .382 .075 .168 .038 .0 -.02 Z'),
('marginal-band','#e8a637','M .02 .005 C .28 .12 .49 .16 .65 .14 C .82 .12 .82 .03 .88 -.025 C .96 -.055 .96 -.17 1.08 -.27 C .99 -.30 .89 -.24 .83 -.14 C .73 .035 .60 .035 .48 .04 C .26 .04 .16 -.03 .02 .005 Z'),
('ivory-scallop','#f5db9f','M .015 -.015 C .24 .03 .38 .10 .56 .08 C .73 .08 .77 -.04 .84 -.12 C .92 -.24 1.00 -.29 1.08 -.265 C 1.07 -.30 1.04 -.33 .99 -.33 C .86 -.32 .79 -.22 .72 -.13 C .64 -.015 .58 .02 .47 .015 C .29 .01 .18 -.055 .015 -.015 Z'),
('eye-rim','#164b49','M .27 -.08 C .39 -.23 .49 -.40 .68 -.40 C .86 -.40 .94 -.31 .92 -.24 C .87 -.17 .77 -.08 .64 -.035 C .50 .015 .37 -.04 .27 -.08 Z'),
('eye-gold','#f0b148','M .705 -.365 C .60 -.38 .54 -.29 .57 -.205 C .60 -.115 .70 -.095 .77 -.16 C .66 -.11 .62 -.20 .64 -.27 C .65 -.32 .67 -.35 .705 -.365 Z'),
('eye-night','#164b49','M .705 -.365 C .73 -.35 .76 -.30 .755 -.26 C .745 -.215 .72 -.18 .77 -.16 C .66 -.11 .62 -.20 .64 -.27 C .65 -.32 .67 -.35 .705 -.365 Z'),
('eye-spark','#a9bd8a','M .04 -.025 C .22 -.06 .36 -.36 .62 -.43 C .83 -.49 .99 -.45 1.045 -.37 C .94 -.45 .83 -.43 .71 -.405 C .45 -.36 .25 -.025 .04 -.025 Z'),
('lower-wing','#3d7564','M .035 .015 C .18 -.018 .365 .092 .55 .15 C .735 .212 .84 .325 .80 .41 C .794 .456 .760 .446 .735 .465 C .713 .485 .724 .531 .685 .545 C .658 .558 .643 .539 .620 .562 C .593 .591 .596 .642 .552 .651 C .524 .656 .511 .631 .490 .650 C .455 .681 .433 .732 .389 .727 C .333 .721 .291 .688 .27 .66 C .214 .600 .23 .48 .19 .37 C .14 .22 .07 .11 .035 .015 Z'),
('lower-light','#b8c799','M .09 .07 C .24 .13 .44 .17 .62 .24 C .72 .28 .74 .33 .72 .38 C .68 .42 .64 .37 .61 .43 C .57 .51 .52 .46 .48 .51 C .41 .57 .35 .50 .29 .50 C .26 .39 .22 .27 .09 .07 Z'),
('hind-gold','#df9d32','M .24 .38 C .31 .43 .37 .43 .42 .44 C .50 .42 .55 .46 .59 .39 C .64 .33 .71 .38 .78 .35 C .83 .40 .78 .46 .72 .47 C .68 .47 .69 .54 .64 .54 C .59 .52 .59 .62 .53 .62 C .47 .60 .46 .68 .40 .68 C .32 .69 .27 .62 .24 .38 Z'),
('hind-ivory','#f5db9f','M .24 .47 C .30 .53 .35 .57 .40 .56 C .46 .54 .50 .59 .55 .53 C .61 .47 .64 .53 .68 .47 C .72 .43 .77 .45 .79 .40 C .794 .456 .760 .446 .735 .465 C .713 .485 .724 .531 .685 .545 C .658 .558 .643 .539 .620 .562 C .593 .591 .596 .642 .552 .651 C .524 .656 .511 .631 .490 .650 C .455 .681 .433 .732 .389 .727 C .333 .721 .291 .688 .27 .66 C .25 .62 .24 .55 .24 .47 Z')]

def source(v): return complex(4+v.real/.0081,47-v.imag/.0081)
def fmt(v):return f'{v.real:.3f} {v.imag:.3f}'
data=[]
for name,col,p in paths:
    segs=[]
    for seg in parse_path(p):
        assert isinstance(seg,CubicBezier)
        segs.append([source(v) for v in (seg.start,seg.control1,seg.control2,seg.end)])
    p='M '+fmt(segs[0][0])+''.join(' C '+' '.join(fmt(v) for v in s[1:]) for s in segs)+' Z'
    data.append((name,col,p))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="960" height="640" viewBox="0 0 960 640"><defs><g id="wing">'+''.join(f'<path id="{n}" fill="{c}" d="{p}"/>' for n,c,p in data)+'</g></defs><g transform="translate(480 290) scale(3.2 -3.2) translate(-4 -47)"><use href="#wing"/><use href="#wing" transform="translate(8 0) scale(-1 1)"/></g><g fill="#ecd59e"><path d="M462 246 Q480 224 498 246 L503 300 Q499 331 480 377 Q461 331 457 300Z"/><path d="M461 233 Q480 208 499 233 L494 253 L480 275 L466 253Z"/></g><g fill="#194b47"><path d="M465 300 Q480 292 495 300 L491 317 Q480 309 469 317Z"/><path d="M471 330 Q480 324 489 330 L485 344 Q480 339 475 344Z"/></g><g fill="#28272a"><ellipse cx="469" cy="228" rx="5" ry="7"/><ellipse cx="491" cy="228" rx="5" ry="7"/></g><g fill="none" stroke="#cc9d47" stroke-width="3"><path d="M471 223 Q445 176 403 164 M489 223 Q515 176 557 164"/></g></svg>'
(D/'design.svg').write_text(svg)
# The SVG, rather than an independent polygon copy, owns pigment and contour.
curves=[]
tree=ET.fromstring(svg)
for node in tree.findall('.//{http://www.w3.org/2000/svg}g[@id="wing"]/{http://www.w3.org/2000/svg}path'):
    segs=[[[v.real,v.imag] for v in (s.start,s.control1,s.control2,s.end)] for s in parse_path(node.attrib['d'])]
    curves.append(dict(name=node.attrib['id'],color=node.attrib['fill'],segments=segs))
(D/'curves.json').write_text(json.dumps(curves,separators=(',',':')))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True);pg=b.new_page(viewport={'width':960,'height':640});pg.goto((D/'design.svg').as_uri());pg.locator('svg').screenshot(path=str(D/'design.png'),omit_background=True);b.close()
from PIL import Image
size=Image.open(D/'design.png').size
assert size==(960,640)
assert (D/'design.svg').stat().st_size<=(D/'design.png').stat().st_size
(D/'svg-budget.json').write_text(json.dumps({'svg_bytes':(D/'design.svg').stat().st_size,'png_bytes':(D/'design.png').stat().st_size,'png_size':size,'svg_parsed_back_into_native':True},indent=2))
