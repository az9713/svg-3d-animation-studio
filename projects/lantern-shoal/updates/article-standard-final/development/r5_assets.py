"""R5 authored contour repairs; editable SVG remains the production master."""
from pathlib import Path
import xml.etree.ElementTree as ET
R=Path(__file__).parent;NS={'s':'http://www.w3.org/2000/svg'}
ET.register_namespace('','http://www.w3.org/2000/svg')
def load(name):
 root=ET.parse(R/'svg'/(name+'.svg')).getroot();return root.find('s:g',NS)
def body(g):return ''.join(ET.tostring(e,encoding='unicode') for e in g)
def rebuild(asset):
 for who,c,hi,shadow in [('dad','#edb83b','#ffdb70','#ac742c'),('boy','#c44c40','#f17b49','#852f35')]:
  asset(who+'-sleeve',f'''<path id="continuous-cloth-envelope" fill="{c}" d="M144 40 Q163 29 181 37 Q198 47 199 75 L196 129 Q191 155 201 177 L208 193 Q209 209 202 231 L199 282 Q178 289 158 280 L157 243 Q160 218 151 200 L143 189 Q138 174 144 150 L136 91 Q131 58 144 40Z"/>
  <path fill="{shadow}" stroke="none" d="M141 55 Q141 81 153 107 L158 150 Q150 176 160 189 L169 200 Q175 213 170 238 L169 280 L158 277 L157 243 Q160 218 151 200 L143 189 Q138 174 144 150 L136 91Z"/>
  <path fill="{hi}" stroke="none" d="M159 43 Q173 37 183 48 L187 97 L178 131 L167 108Z M178 197 Q195 202 195 219 L185 263 L177 265 L183 228Z"/>
  <path fill="#173d46" stroke="none" d="M148 161 Q158 170 177 164 L167 175 L156 174Z M160 185 Q175 191 190 181 L183 194 L170 195Z"/>
  <path fill="none" stroke="#173d46" stroke-width="2" d="M145 56 Q154 73 153 91 M164 245 L165 259"/>
  <path id="stitched-wrist-cuff" fill="{c}" d="M157 268 Q178 275 200 269 L199 285 Q178 291 158 282Z"/><path fill="{hi}" stroke="none" d="M163 274 Q180 280 195 274 L195 279 L164 279Z"/>''',350,350)
 asset('dad-hand','''<path fill="#e9a36d" d="M155 42 L191 42 L195 68 Q210 72 216 83 Q220 92 213 96 L201 88 L200 109 Q199 120 192 119 L185 108 L184 122 Q180 129 174 123 L168 111 L166 120 Q159 123 154 113 L150 96 L136 92 Q127 88 131 81 Q135 75 147 81 L153 82 L149 66Z"/><path fill="#f7c58d" stroke="none" d="M161 48 L183 48 L186 72 L199 80 L195 89 L178 85 L163 92 L157 80Z"/><path fill="none" stroke="#975d47" stroke-width="2" d="M160 94 L174 99 M174 104 L179 114 M190 98 L193 109 M199 82 L208 88"/>''',350,350)
 asset('boy-hand','''<path fill="#edb17a" d="M155 42 L193 42 L194 66 Q211 70 216 80 L215 100 Q212 107 205 104 L201 91 L193 87 L191 112 Q189 120 182 117 L175 104 L165 105 Q154 101 151 91 L148 72Z"/><path fill="#ffd39a" stroke="none" d="M161 48 L184 48 L185 69 L200 77 L201 86 L182 81 L165 89 L157 77Z"/><path fill="none" stroke="#a36548" stroke-width="2" d="M181 91 L184 105 M203 82 L208 92"/>''',350,350)
 asset('boy-thumb','''<path fill="#edb17a" d="M151 79 Q158 72 167 77 L181 88 Q190 92 188 100 Q185 107 178 102 L165 92 L155 93 Q146 91 151 79Z"/><path fill="#ffd39a" stroke="none" d="M156 80 Q160 77 165 81 L180 94 L177 98 L162 88 L155 88Z"/>''',350,350)
 # Open native aperture: remove closed wall/window portions, rather than paint black.
 g=load('boat')
 for e in list(g):
  d=e.get('d','');fill=e.get('fill','')
  if fill=='#e8dab5':
   e.set('d','M156 102 L375 97 L375 224 L128 224Z M449 96 L719 89 L800 169 L828 211 L449 220Z')
  if fill=='#b38553':e.set('d','M78 204 L156 200 L128 224 L63 219Z M800 169 L827 178 L910 206 L828 211Z')
  if fill=='#f1c475' or e.get('stroke') in ['#6b8988','#c07a53']:g.remove(e);continue
  if d.startswith('M173 135'):
   e.set('d','M173 135 L268 131 L265 198 L164 205Z M304 130 L366 128 L366 195 L300 198Z M462 125 L514 123 L515 187 L461 191Z M547 123 L631 121 L644 182 L547 186Z M670 120 L711 120 L749 178 L680 181Z')
  if d.startswith('M395 120') or d.startswith('M401 126') or d.startswith('M405 132') or d.startswith('M398 227'):g.remove(e);continue
  if d.startswith('M147 209'):e.set('d','M147 209 L374 211 M450 208 Q610 205 750 194 M141 219 L374 222 M450 221 Q630 220 777 205')
  if e.get('stroke') in ['#72928c','#c48055'] or fill=='#234954':g.remove(e)
 boat=body(g)+'''<path fill="#e1b769" stroke="none" d="M181 141 L202 140 L172 193 L171 174Z M331 136 L348 134 L305 190 L305 171Z M472 132 L484 130 L466 161 L465 149Z M565 128 L580 127 L552 170 L551 151Z M687 126 L698 127 L725 170 L712 171Z"/><path fill="none" stroke="#73918a" stroke-width="2.5" d="M104 262 Q327 316 900 250 M132 280 Q447 329 887 270"/><path fill="none" stroke="#c48055" stroke-width="2.5" d="M153 306 Q480 351 883 292 M197 320 Q533 354 850 310"/>'''
 asset('boat',boat,1000,400)
 asset('boat-landing','''<path id="boarding-aperture-left-jamb" fill="#be9b66" d="M370 120 L379 119 L379 222 L370 224Z"/><path id="boarding-aperture-right-jamb" fill="#be9b66" d="M448 116 L456 115 L456 222 L448 222Z"/><path fill="#e4c28a" d="M370 111 L456 107 L457 118 L370 124Z"/><path id="boarding-landing" fill="#b28e59" d="M395.178 220.964 L447.588 220.964 L459 232 L395.178 232Z"/><path fill="#e6c88d" d="M395.178 220.964 L447.588 220.964 L459 227 L395.178 227Z"/><path fill="none" stroke="#173d46" stroke-width="2" d="M403 222 L406 226 M424 222 L428 226 M444 222 L449 226"/><path id="open-door-leaf-clear-of-passage" fill="#96784e" d="M458 125 L480 140 L480 216 L458 221Z"/><path fill="#d2af73" d="M463 133 L474 141 L474 209 L463 214Z"/><path fill="#173d46" d="M465 172 h5 v5 h-5Z"/>''',1000,400)
 g=load('harbor')
 for e in list(g):
  d=e.get('d','');fill=e.get('fill','')
  if fill in ['#bca77c','#46626a'] or d.startswith('M154 389'):g.remove(e);continue
  if fill=='#ad9669':e.set('d','M160 407 L276 381 L319 402 L201 431Z')
  if fill=='#3d5a61':e.set('d','M201 431 L319 402 L319 426 L201 456Z')
 stairs=[];A=(268,431-(268-201)*29/118);B=(312,431-(312-201)*29/118)
 # Right cheek follows every tread/riser corner, with an intentional stepped silhouette.
 profile=[B]
 for k in range(4):profile.extend([(B[0]+14*(k+1),B[1]+20*k+12),(B[0]+14*(k+1),B[1]+20*(k+1))])
 profile.extend([(B[0]+63,B[1]+94),(B[0]+7,B[1]+18)])
 stairs.append('<path fill="#385962" d="M'+' L'.join(f'{x} {y}' for x,y in profile)+'Z"/>')
 for k in range(4):
  ax=A[0]+14*k;ay=A[1]+20*k;bx=B[0]+14*k;by=B[1]+20*k
  stairs.append(f'<path fill="#597078" d="M{ax+14} {ay+12} L{bx+14} {by+12} V{by+20} L{ax+14} {ay+20}Z"/>')
  stairs.append(f'<path fill="#bda77a" d="M{ax} {ay} L{bx} {by} L{bx+14} {by+12} L{ax+14} {ay+12}Z"/>')
  stairs.append(f'<path fill="none" stroke="#264852" stroke-width="2" d="M{ax+14} {ay+12} L{bx+14} {by+12}"/>')
 asset('harbor',body(g)+''.join(stairs),1000,700)
