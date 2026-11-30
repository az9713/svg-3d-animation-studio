"""Editable economical SVG production masters; resvg exports used by Blender."""
from pathlib import Path
import json, sys, importlib.util, xml.etree.ElementTree as ET
import resvg_py
R=Path(__file__).resolve().parent
for folder in ['svg','textures','checks','frames','audio']:(R/folder).mkdir(exist_ok=True)
DEFS='''<defs><linearGradient id="coat" x2="1" y2=".6"><stop stop-color="#ffdf77"/><stop offset=".43" stop-color="#edb83b"/><stop offset="1" stop-color="#a96423"/></linearGradient><linearGradient id="red" x2="1" y2=".8"><stop stop-color="#f68d61"/><stop offset=".4" stop-color="#c44c40"/><stop offset="1" stop-color="#762b32"/></linearGradient><linearGradient id="skin" x2=".8" y2="1"><stop stop-color="#ffe0a8"/><stop offset=".6" stop-color="#e9a36d"/><stop offset="1" stop-color="#b87251"/></linearGradient><linearGradient id="blue" x2=".8" y2="1"><stop stop-color="#61828d"/><stop offset="1" stop-color="#183748"/></linearGradient><linearGradient id="white" x2=".2" y2="1"><stop stop-color="#fff0cc"/><stop offset="1" stop-color="#9cafa9"/></linearGradient><radialGradient id="lamp"><stop stop-color="#fff9bd"/><stop offset=".5" stop-color="#ffd25b"/><stop offset="1" stop-color="#e69b33" stop-opacity="0"/></radialGradient></defs>'''
def asset(name,body,w=400,h=400):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}<g stroke="#263f4b" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>'
 p=R/'svg'/f'{name}.svg';p.write_text(s,encoding='utf8');(R/'textures'/f'{name}.png').write_bytes(resvg_py.svg_to_bytes(svg_string=s))
for who,col in [('dad','coat'),('boy','red')]:
 asset(who+'-body',f'<path fill="url(#{col})" d="M151 68 Q200 43 247 71 L280 286 Q199 317 120 286Z"/><path fill="none" stroke="#fff3ad" stroke-width="5" opacity=".6" d="M162 81 Q145 165 143 272"/><path fill="none" stroke="#6d3c2d" d="M209 72 L215 288 M148 229 Q169 241 188 225 L184 261 Q167 273 147 260 M232 226 L259 222 L265 259 L239 265"/><path fill="#e8c687" d="M198 95h9v9h-9z M202 146h9v9h-9z M205 198h9v9h-9z"/>')
 hair='<path fill="#343d3b" d="M135 179 Q118 111 152 92 Q193 65 231 106 L250 155 L226 139 L216 109 Q202 145 174 143 L153 159Z"/>'
 beard='<path fill="#54463d" d="M151 188 Q157 245 206 245 Q240 238 245 200 L227 217 Q201 231 179 213 L169 188Z"/><path fill="#e7a372" stroke="none" d="M179 193 Q208 204 228 190 L222 214 Q195 224 180 211Z"/>' if who=='dad' else ''
 asset(who+'-head',f'<path fill="url(#{col})" d="M111 251 Q84 177 121 105 Q162 39 224 70 Q285 89 280 169 L276 252Z"/><path fill="#5c573f" d="M137 245 Q111 174 142 115 Q181 75 226 110 Q265 144 247 245Z"/><path fill="url(#skin)" d="M141 141 Q146 104 200 108 Q246 112 250 156 L248 200 Q238 246 201 250 Q155 237 145 199Z"/>{hair}{beard}<path fill="none" stroke="#624e3b" d="M160 163 Q172 156 184 163 M214 160 Q228 156 237 164 M202 169 L197 190 L211 192"/><ellipse fill="#263c43" cx="173" cy="177" rx="5" ry="7"/><ellipse fill="#263c43" cx="227" cy="177" rx="5" ry="7"/><circle fill="#ffefc5" stroke="none" cx="175" cy="175" r="1.8"/><circle fill="#ffefc5" stroke="none" cx="229" cy="175" r="1.8"/><path fill="#7e3f37" stroke="#7e3f37" d="M184 208 Q203 224 226 206 Q209 236 188 218Z"/><path fill="none" stroke="#ffdc9d" d="M154 186 Q159 198 166 201"/>')
 asset(who+'-arm',f'<path fill="url(#{col})" d="M135 30 Q179 8 203 45 L226 233 Q207 254 171 243 L125 88Z"/><path stroke="#f8d784" fill="none" d="M144 51 L183 222"/><path fill="#4a4d42" d="M170 231 L226 225 L229 253 L176 264Z"/><path fill="url(#skin)" d="M180 257 L226 249 Q244 270 226 292 L210 308 Q191 312 181 292 L168 279Z"/><path fill="none" stroke="#a96345" d="M207 268 L214 286 M195 273 L199 291"/>',350,350)
 asset(who+'-leg','<path fill="url(#blue)" d="M130 32 L210 33 L217 239 L143 240Z"/><path fill="none" stroke="#9aa7a0" d="M148 52 L157 220"/><path fill="#203847" d="M141 220 L217 220 L222 269 Q260 266 270 291 L271 307 L134 306Z"/><path fill="#688183" stroke="none" d="M151 230h50v8h-50z"/>',350,350)
asset('drawing','<path id="drawing-paper-outline" fill="#fff0cc" d="M62 35 L334 48 L316 351 L42 329Z"/><g stroke="#d45943" fill="#f6a16b"><path d="M101 183 Q190 98 281 180 Q188 261 101 183 L70 220 L73 146Z"/><circle cx="251" cy="174" r="5" fill="#354b51"/></g><path fill="none" stroke="#b1b0a0" d="M88 278l184 13 M85 301l127 9"/>')
asset('lamp','<circle cx="200" cy="207" r="170" fill="url(#lamp)" stroke="none"/><path fill="none" stroke="#9c6639" stroke-width="12" d="M149 132 Q145 48 200 47 Q255 48 251 132"/><path fill="#e6a441" d="M144 125h112v25H144z M139 266h122v26H139z"/><path fill="#fff4a4" d="M153 150h94v116h-94z"/><path fill="none" stroke="#8d5a31" stroke-width="5" d="M155 150v116 M199 150v116 M244 150v116"/>')
asset('boat','''<path fill="url(#blue)" d="M34 241 Q309 260 945 234 L911 328 Q574 373 139 332Z"/><path fill="#ab443b" d="M71 295 Q458 338 923 293 L911 328 Q574 373 139 332Z"/><path fill="url(#white)" d="M97 128 L857 128 L916 243 Q528 288 56 246Z"/><path fill="#f1d6a7" d="M125 63h677l55 66H98Z"/><path fill="#3b535d" d="M153 88h101v94H141z M283 88h91v94h-91z M404 88h91v94h-91z M525 88h91v94h-91z M646 88h91v94h-91z M766 111h61l33 70h-94z"/><path fill="#be945d" stroke="none" d="M145 88h18v94h-18z M295 88h9v94h-9z M417 88h9v94h-9z M538 88h9v94h-9z M659 88h9v94h-9z"/><path fill="none" stroke="#735d46" stroke-width="6" d="M48 222 Q421 259 885 215 M71 204v49 M114 209v48 M887 195v54"/><path fill="none" stroke="#ded2ae" stroke-width="5" d="M31 240 Q263 268 920 234"/><g fill="#e7d0a2" stroke="#9d463b" stroke-width="13"><circle cx="740" cy="242" r="31"/><circle cx="323" cy="258" r="31"/></g><path fill="none" stroke="#394d58" stroke-width="7" d="M354 62V11 M352 27h142"/><path fill="#263e4b" d="M463 30h35v31h-35z"/><circle fill="#f6d47d" stroke="#b8884b" stroke-width="5" cx="191" cy="64" r="25"/><path fill="none" stroke="#c0b898" d="M147 301 Q534 337 894 292"/>''',1000,400)
asset('rock','<path fill="#142e40" d="M30 322 L73 243 L119 205 L137 125 L203 85 L245 148 L292 166 L342 274 L380 326Z"/><path fill="#375567" d="M137 125 L203 85 L183 237 L73 284 L119 205Z"/><path fill="#1d3d50" d="M203 85 L245 148 L292 166 L243 290 L183 237Z"/><path stroke="#d0e6da" stroke-width="8" fill="none" d="M27 317 Q82 286 135 313 T247 315 T375 321"/>')
asset('pier','<path fill="#98784e" d="M0 0H1280V182H0Z"/><path fill="#54646a" d="M0 182H1280V350H0Z"/><path stroke="#d9b97b" stroke-width="3" fill="none" d="M0 20H1280 M0 52H1280 M0 84H1280 M0 116H1280 M0 148H1280"/><path fill="none" stroke="#293f4b" stroke-width="6" d="M0 184H1280 M212 188v160 M423 188v160 M634 188v160 M845 188v160 M1056 188v160 M0 275h1280"/><path fill="none" stroke="#765b42" stroke-width="2" d="M112 0v181 M472 0v181 M832 0v181 M1192 0v181"/>',1280,350)
asset('bollard','<path fill="url(#blue)" d="M99 294h202v32H99z M145 132h110v163H145z M117 97Q198 62 282 97v50H117Z"/><path fill="none" stroke="#b5ab81" stroke-width="8" d="M132 109Q199 93 265 109 M165 157v115"/>')
asset('fish-emblem','<path fill="url(#red)" stroke="#843e31" d="M66 187 Q190 53 329 174 Q231 311 73 202 L23 269 L33 145Z"/><path fill="none" stroke="#ffdc85" stroke-width="7" d="M139 133 Q164 190 136 245 M185 109 Q214 185 186 260 M239 117 Q260 177 241 244"/><circle fill="#f4cd71" cx="282" cy="169" r="26"/><circle fill="#243c49" cx="286" cy="169" r="16"/>')
# Real authored sky-and-sea atmosphere layers, used on top of reference-textured set.
asset('fog','<path fill="#bad4d8" stroke="none" opacity=".25" d="M0 180 Q180 60 390 150 T790 140 T1280 125 V270 Q1060 220 840 265 T410 240 T0 290Z"/>',1280,400)
asset('subtitle-bg','<rect x="10" y="10" width="1260" height="94" rx="22" fill="#122b3a" fill-opacity=".86" stroke="#cfb47f" stroke-width="1"/>',1280,115)
# The distant port has its own transparent vector master. No sea pixels are carried
# in the land layer, so a moving ocean cannot reveal a mismatched raster boundary.
harbor=['<path fill="#1c3b4c" d="M0 294 Q220 316 401 276 L913 236 L972 289 L894 341 L556 412 L263 522 L0 585Z"/>',
        '<path fill="#456473" d="M0 343 L344 334 L902 260 L956 287 L547 389 L237 495 L0 553Z"/>',
        '<path fill="#264451" d="M0 443 L266 426 L572 352 L867 312 L845 335 L560 389 L250 495 L0 568Z"/>']
for row in range(5):
 y=370+row*35
 harbor.append(f'<path fill="none" stroke="#66828a" stroke-width="2" opacity=".55" d="M0 {y} Q150 {y+8} 267 {y-28} L{785-row*52} {310-row*5}"/>')
for i in range(14):
 x=i*67;y=488-i*12
 harbor.append(f'<path fill="none" stroke="#122e3e" stroke-width="3" d="M{x} {y-41} l5 43 m-11 28 l66 -25"/>')
# Distinct roof pitches and setbacks give a dense fishing town a larger rhythm.
for i,(x,y,scale,wall,roof) in enumerate([
 (-56,342,1.16,'#526779','#353f52'),(92,323,1.03,'#405c70','#7b4d42'),
 (224,298,.94,'#666d70','#3b4d60'),(347,284,.82,'#3d6072','#875141'),
 (452,271,.72,'#4b6977','#334759'),(545,257,.62,'#5b6d72','#874c40'),
 (624,245,.53,'#3e5e70','#3c4c5e'),(690,238,.46,'#58737d','#76584a'),
 (749,230,.39,'#3d5b6e','#8a5945'),(800,224,.33,'#56727f','#3a4f60')]):
 house=[f'<g transform="translate({x} {y}) scale({scale})">',
  f'<path fill="{wall}" d="M4 -151 L62 -191 L127 -146 L124 18 L5 31Z"/>',
  '<path fill="#2a4659" d="M88 -164 L127 -146 L124 18 L90 25Z"/>',
  f'<path fill="{roof}" d="M-12 -148 L59 -216 L145 -150 L132 -139 L61 -190 L1 -136Z"/>',
  '<path fill="none" stroke="#bd9270" stroke-width="2" d="M-8 -147 L59 -210 L139 -150 M9 -130 L9 23 M88 -162 L88 25"/>']
 for yy in [-124,-103,-82,-61,-40,-19,2]:
  house.append(f'<path fill="none" stroke="#273f51" stroke-width="2" d="M11 {yy} L87 {yy-5} M94 {yy-6} l25 -5"/>')
 for yy in [-118,-61]:
  for xx in [22,57]:
   house.append(f'<path fill="#edb865" stroke="#182f40" stroke-width="4" d="M{xx} {yy} l23 -2 v35 l-23 2Z"/><path fill="none" stroke="#7e5a3c" stroke-width="2" d="M{xx+11} {yy-1} v35 M{xx} {yy+17} l23 -2"/>')
 house.extend(['<path fill="#172f40" d="M32 -10 l29 -3 v35 l-29 3Z"/>',
  '<path fill="none" stroke="#d4a264" stroke-width="2" d="M-6 34 L129 18 M29 -181 l14 -14 m7 4 l14 -14 m10 7 l11 9"/>',
  '<path fill="#304657" d="M96 -201 l14 4 v39 l-14 -9Z"/>',
  '<path fill="#b88858" d="M92 -205 l23 7 v8 l-23 -8Z"/>','</g>'])
 harbor.extend(house)
# Quays, timber piles and warm hanging lanterns stop at their actual silhouettes.
for i,(x,y,w) in enumerate([(0,526,265),(249,424,223),(452,357,167),(624,309,133)]):
 harbor.append(f'<path fill="#7f795f" d="M{x} {y} l{w} -49 l35 12 l{-w} 57Z"/><path fill="#3c5660" d="M{x} {y+20} l{w+35} -57 v19 l{-w-35} 64Z"/>')
 for j in range(5):
  px=x+j*w/5;py=y-j*49/5
  harbor.append(f'<path fill="none" stroke="#b6a078" stroke-width="2" d="M{px:.1f} {py:.1f} l32 13"/><path fill="none" stroke="#233d4c" stroke-width="5" d="M{px:.1f} {py+24:.1f} v24"/>')
for x,y,s in [(31,292,1),(171,277,.9),(308,260,.8),(437,249,.65),(552,234,.55),(668,218,.4)]:
 harbor.append(f'<g transform="translate({x} {y}) scale({s})"><path fill="none" stroke="#273c47" stroke-width="4" d="M0 0 V-67 Q0 -80 12 -78 l17 5 v15"/><ellipse fill="#daa34e" cx="29" cy="-45" rx="14" ry="20"/><path fill="#ffe4a0" stroke="#875c38" stroke-width="2" d="M18 -60 h22 v29 H18Z"/><path fill="none" stroke="#a26c37" stroke-width="2" d="M29 -60 v29 M17 -45 h24"/></g>')
for x,y,s in [(43,596,1.05),(307,475,.70),(527,390,.47)]:
 harbor.append(f'<g transform="translate({x} {y}) scale({s})"><path fill="#986b50" d="M-36 -23 Q34 -8 151 -37 Q133 15 17 24Z"/><path fill="#274c5d" d="M-29 -17 Q45 2 144 -31 Q114 28 17 24Z"/><path fill="none" stroke="#d3bb8e" stroke-width="4" d="M-36 -23 Q34 -8 151 -37"/><path fill="none" stroke="#b69366" stroke-width="3" d="M10 -19 l12 40 M40 -18 l7 35 M75 -23 l-2 31 M110 -29 l-8 25"/><path fill="none" stroke="#cbb789" stroke-width="2" d="M20 -25 Q-15 -68 -70 -85"/></g>')
asset('harbor',''.join(harbor),1000,700)
from r3_assets import rebuild
rebuild(asset)
from r4_assets import rebuild as rebuild_r4
rebuild_r4(asset)
from r5_assets import rebuild as rebuild_r5
rebuild_r5(asset)
from r6_assets import rebuild as rebuild_r6
rebuild_r6(asset)
from r3_vector_geometry import export_geometry
export_geometry(R)
helper=R/'check_svg_budget.py'
if helper.exists():
 spec=importlib.util.spec_from_file_location('budget',helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
else:
 # Portable equivalent when the source plugin is not installed on another host.
 from PIL import Image
 from types import SimpleNamespace
 def budget(svg,png,w,h):
  with Image.open(png) as im:actual=im.size;im.verify()
  a,b=svg.stat().st_size,png.stat().st_size
  return dict(svg_bytes=a,png_bytes=b,png_width=actual[0],png_height=actual[1],dimensions_match=actual==(w,h),within_budget=a<=b,passed=actual==(w,h) and a<=b)
 mod=SimpleNamespace(check=budget)
report={}
for p in (R/'svg').glob('*.svg'):
 root=ET.parse(p).getroot();ids=[e.attrib['id'] for e in root.iter() if 'id' in e.attrib]
 result=mod.check(p,R/'textures'/(p.stem+'.png'),int(root.attrib['width']),int(root.attrib['height']));result['unique_ids']=len(ids)==len(set(ids));report[p.stem]=result
(R/'svg-validation.json').write_text(json.dumps(report,indent=2))
print('SVG assets',len(report),'budget passes',sum(r['passed'] for r in report.values()))
