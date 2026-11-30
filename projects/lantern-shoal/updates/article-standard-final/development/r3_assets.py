"""Authored woodcut families. Called by make_assets; paths remain editable SVG."""
import math, json
INK='#173d46'; GOLD='#edb83b'; RED='#c44c40'
def rebuild(asset):
 for who,c,light,dark in [('dad',GOLD,'#ffdb70','#ac742c'),('boy',RED,'#f17b49','#852f35')]:
  # Contour carries shoulder, fitted waist, asymmetrical skirt and raised collar.
  body=f'''<path fill="{c}" d="M149 69 Q168 57 194 64 L216 61 Q246 63 257 87 L263 146 L250 195 L281 284 Q253 309 215 303 L194 296 L164 310 L119 287 L139 198 L132 133Z"/>
  <path fill="{dark}" stroke="none" d="M151 82 L166 114 L156 173 L169 214 L151 282 L121 287 L139 198 L133 132Z M216 73 L231 117 L223 195 L247 272 L232 297 L214 293 L208 210Z"/>
  <path fill="{light}" stroke="none" d="M160 76 L182 74 L190 105 L174 166 L166 137Z M180 177 L192 153 L198 211 L180 271 L165 287Z M237 98 L248 122 L241 163 L233 145Z"/>
  <path fill="none" stroke="{INK}" stroke-width="3.4" d="M196 73 L205 145 L201 220 L213 296 M144 205 L175 211 L169 253 Q153 265 141 253Z M224 209 L251 205 L260 245 L232 253Z"/>
  <path fill="{INK}" stroke="none" d="M155 118 L164 163 L159 149Z M144 182 L153 197 L143 195Z M174 267 L184 236 L180 272Z M241 270 L250 278 L260 281 L247 278Z M225 161 L233 188 L227 176Z M131 277 L151 290 L169 291 L147 296Z"/>
  <path fill="{light}" stroke="none" d="M148 216 L169 218 L165 222 L147 220Z M229 214 L248 211 L249 215 L232 219Z"/>
  <g fill="#efcf84" stroke="{INK}" stroke-width="2"><ellipse cx="201" cy="112" rx="4" ry="5"/><ellipse cx="203" cy="166" rx="4" ry="5"/><ellipse cx="205" cy="219" rx="4" ry="5"/></g>'''
  asset(who+'-body',body)
  beard='<path fill="#3a4140" d="M146 188 L161 201 L174 214 Q203 232 234 207 L244 191 L241 215 Q219 250 193 244 Q160 241 149 215Z"/><path fill="#af694d" stroke="none" d="M181 207 Q203 215 224 201 L217 217 Q201 228 186 218Z"/>' if who=='dad' else '<path fill="#df875c" stroke="none" d="M153 193 Q170 185 178 198 Q171 216 155 209Z M223 196 Q239 188 243 202 L232 212Z"/>'
  asset(who+'-head',f'''<path fill="{c}" d="M117 250 L104 220 L110 176 Q115 111 148 86 Q172 61 205 68 Q249 70 270 113 L287 184 L278 243 L252 255 L232 230 L148 232Z"/>
  <path fill="{light}" stroke="none" d="M116 215 L124 166 Q131 112 162 91 Q188 76 214 80 Q165 89 143 127 L127 196 L131 237Z"/>
  <path fill="{dark}" stroke="none" d="M253 105 L270 159 L271 217 L254 245 L243 228 L252 180Z"/>
  <path fill="{INK}" d="M136 231 L127 191 Q130 134 154 116 Q185 86 222 105 Q256 123 261 171 L249 229 L220 247 L169 244Z"/>
  <path fill="#edb17a" d="M147 158 Q145 123 177 117 Q213 104 238 133 L249 174 L244 205 Q226 235 200 238 Q169 231 154 207 L144 184Z"/>
  <path fill="#ffd39a" stroke="none" d="M158 158 Q160 133 187 126 Q213 120 229 143 L233 178 L221 198 L201 210 L178 199 L165 181Z"/>
  <path fill="#283a3b" d="M142 173 Q133 139 157 116 Q189 89 220 108 Q250 120 250 161 L235 149 L222 124 Q199 149 177 146 L166 160 L158 150 L153 177Z"/>
  <path fill="#567073" stroke="none" d="M153 137 Q168 112 195 112 L173 123Z M185 131 L214 115 L204 128Z"/>
  <path fill="#edb17a" d="M150 177 Q134 163 135 184 Q137 202 152 201Z"/>{beard}
  <path fill="{INK}" stroke="none" d="M162 164 Q174 152 186 164 L176 161Z M214 161 Q225 151 236 164 L226 160Z"/>
  <ellipse fill="{INK}" cx="177" cy="177" rx="4.2" ry="6"/><ellipse fill="{INK}" cx="228" cy="175" rx="4.2" ry="6"/>
  <path fill="none" stroke="#a36548" stroke-width="2.5" d="M204 176 L199 192 Q205 196 211 190"/>
  <path fill="none" stroke="{INK}" stroke-width="3" d="M184 205 Q202 222 225 202"/>
  <path fill="none" stroke="{INK}" stroke-width="2" d="M117 216 L129 238 M121 207 L131 225 M256 121 L269 177 M254 132 L261 159"/>
  <path fill="{c}" d="M145 234 L163 222 L193 246 L184 267 L158 254Z M245 223 L257 238 L218 266 L200 246Z"/>''')
  # Separate sleeve and forearm both share rounded elbow overlap disks.
  asset(who+'-elbow',f'<ellipse fill="{c}" cx="175" cy="175" rx="37" ry="27"/><path fill="{dark}" stroke="none" d="M143 179 Q171 196 206 178 Q191 201 161 197Z"/><path fill="{light}" stroke="none" d="M147 165 Q164 150 187 157 L179 163Z"/>',350,350)
  asset(who+'-upper',f'''<path fill="{c}" d="M134 31 Q167 14 191 36 Q204 53 206 87 L217 177 Q206 204 175 196 L158 172 L126 76Z"/><path fill="{dark}" stroke="none" d="M135 48 L157 80 L175 173 L191 191 L175 196 L158 172Z"/><path fill="{light}" stroke="none" d="M157 38 L176 40 L188 108 L180 136 L167 74Z"/><path fill="{INK}" stroke="none" d="M168 115 L181 150 L177 170 L173 141Z M195 153 L207 176 L192 185 L201 173Z"/>''',350,350)
  asset(who+'-forearm',f'''<path fill="{c}" d="M150 43 Q172 22 194 40 L217 172 L207 221 L165 221 L151 191 L141 87Z"/><path fill="{dark}" stroke="none" d="M150 61 L166 103 L175 186 L167 212 L156 190Z"/><path fill="{light}" stroke="none" d="M172 48 L185 50 L199 135 L190 156Z"/><path fill="{INK}" stroke="none" d="M173 174 L198 190 L182 188Z M167 159 L180 175 L171 172Z"/><path fill="{c}" d="M164 207 L215 204 L214 229 L168 234Z"/><path fill="{light}" stroke="none" d="M170 211 L208 210 L209 214 L172 218Z"/><path fill="#e9a36d" d="M172 233 L212 229 L227 249 Q233 261 225 269 L210 278 Q195 281 184 272 L171 258 L160 252 Q155 241 162 239 L174 244Z"/><path fill="none" stroke="#975d47" stroke-width="2" d="M186 242 L211 247 M190 252 L214 256 M193 261 L208 265"/>''',350,350)
  asset(who+'-arm',f'<path fill="{c}" d="M135 30 Q179 8 203 45 L226 233 Q207 254 171 243 L125 88Z"/><path fill="#edb17a" d="M180 248 L224 248 L235 279 L210 308 L181 292Z"/>',350,350)
  asset(who+'-leg',f'''<path fill="#3e6371" d="M135 31 L206 34 L204 121 L219 210 L202 251 L146 249 L139 210 L145 127Z"/><path fill="#254550" stroke="none" d="M137 38 L155 70 L164 132 L157 202 L168 236 L146 247 L139 210 L145 127Z"/><path fill="#70888a" stroke="none" d="M177 47 L191 42 L188 125 L203 201 L191 214 L182 158 L179 113Z"/><path fill="{INK}" stroke="none" d="M151 174 L170 200 L159 198Z M187 133 L199 155 L191 151Z M166 100 L174 123 L165 116Z"/><path fill="#203d46" d="M143 222 L209 220 L216 267 Q250 269 267 287 L268 307 L133 306 L137 279Z"/><path fill="#487078" stroke="none" d="M150 235 L200 231 L202 241 L150 245Z M147 283 L190 285 L212 295 L145 296Z"/><path fill="#142f39" d="M134 299 L269 299 L269 311 L133 310Z"/><path fill="none" stroke="#9caa96" stroke-width="2" d="M155 250 L157 277 M218 285 L248 291"/>''',350,350)
 # Ferry: raked stem, curved sheer, transom, enclosed wheelhouse and open bow deck.
 b=['''<path fill="#183f4a" d="M30 220 Q226 247 472 240 L938 208 L905 296 Q857 331 748 340 Q371 371 130 319 L75 276Z"/>
 <path fill="#a94136" d="M75 276 Q335 339 905 281 L905 296 Q857 331 748 340 Q371 371 130 319Z"/>
 <path fill="#37616a" stroke="none" d="M43 230 L114 255 L152 307 L215 324 L132 309 L82 270Z M488 253 L893 227 L873 258 L523 282Z"/>
 <path fill="#e7c58d" d="M32 212 Q257 239 505 228 L939 199 L945 213 Q476 270 29 229Z"/>
 <path fill="#b38553" d="M78 204 L827 178 L910 206 Q482 252 63 219Z"/>
 <path fill="#e8dab5" d="M156 102 L719 89 L800 169 L828 211 L128 224Z"/>
 <path fill="#9faf9e" d="M719 89 L800 169 L828 211 L751 216 L736 129Z"/>
 <path fill="#f5dfaf" d="M131 84 L704 66 L748 87 L731 105 L140 123 L112 108Z"/>
 <path fill="#a47b4f" d="M140 113 L731 96 L735 110 L142 129Z"/>
 <path fill="#284e58" d="M173 135 L268 131 L265 198 L164 205Z M304 130 L393 127 L391 193 L300 198Z M425 126 L514 123 L515 187 L423 193Z M547 123 L631 121 L644 182 L547 186Z M670 120 L711 120 L749 178 L680 181Z"/>
 <path fill="#f1c475" stroke="none" d="M181 141 L202 140 L172 193 L171 174Z M331 136 L348 134 L305 190 L305 171Z M450 131 L465 131 L429 181 L429 165Z M565 128 L580 127 L552 170 L551 151Z M687 126 L698 127 L725 170 L712 171Z"/>
 <path fill="none" stroke="#b58b53" stroke-width="5" d="M221 134 L218 201 M349 130 L347 194 M469 126 L470 190 M590 123 L595 185 M695 121 L718 179"/>
 <path fill="#254751" d="M638 200 L640 142 L664 140 L680 196Z"/><path fill="none" stroke="#d7b57d" stroke-width="3" d="M645 191 L647 150 L660 150 L672 190 M660 174 L664 174"/>
 <path fill="none" stroke="#173d46" stroke-width="4" d="M147 209 Q471 216 750 194 M141 219 Q460 232 777 205"/>
 <path fill="none" stroke="#c07a53" stroke-width="2" d="M154 293 Q493 344 887 292 M135 285 Q472 325 892 279 M194 317 Q528 351 863 310"/>
 <path fill="none" stroke="#6b8988" stroke-width="2" d="M139 263 L175 297 M204 271 L236 306 M297 278 L315 312 M393 280 L409 313 M491 278 L501 312 M589 273 L596 307 M687 267 L693 301 M785 256 L790 291 M869 239 L860 277"/>
 <path fill="#294b50" d="M80 200 L101 198 L105 215 L79 217Z M863 185 L887 184 L892 199 L864 201Z"/>
 <path fill="none" stroke="#d1b47c" stroke-width="6" d="M61 188 Q105 197 141 196 M797 182 L914 178 M73 192 L72 218 M119 196 L117 222 M811 182 L817 213 M861 181 L867 208 M908 179 L916 204"/>
 <path fill="none" stroke="#d6bd88" stroke-width="5" d="M150 64 L697 48 M153 86 L155 64 M222 84 L223 63 M291 83 L292 60 M360 81 L361 58 M429 79 L430 56 M498 77 L499 54 M567 75 L568 52 M636 73 L637 50 M695 70 L696 49"/>
 <path fill="#3c5759" d="M407 62 L413 17 L425 17 L429 62Z"/><path fill="#e1b879" d="M395 14 L436 14 L437 24 L393 24Z"/>
 <path fill="none" stroke="#294b50" stroke-width="5" d="M352 72 L351 4 M350 14 L468 14"/>
 <path fill="#294b50" d="M463 14 L487 15 L483 43 L461 40Z"/>''']
 b.append('<path fill="#173d46" d="M395 120 L424 120 L428 225 L393 228Z"/><path fill="#b29160" d="M401 126 L418 125 L422 220 L400 222Z"/><path fill="#284e58" d="M405 132 L414 132 L416 172 L404 173Z"/><path fill="none" stroke="#e1c58d" stroke-width="2" d="M398 227 L430 224 M400 182 L403 182 M400 142 L402 142 M401 209 L403 209"/>')
 for x,y in [(272,240),(737,219)]:
  b.append(f'<circle fill="#e9cf97" stroke="#a54739" stroke-width="10" cx="{x}" cy="{y}" r="26"/><circle fill="#284e58" stroke="#d5ad6d" stroke-width="3" cx="{x}" cy="{y}" r="13"/>')
 # Broad wood pigment slashes, economical and surface-specific.
 for x in range(180,850,63):b.append(f'<path fill="#92a899" stroke="none" d="M{x} 263 l26 -3 l-17 6Z"/>')
 asset('boat',''.join(b),1000,400)
 # Foreground quay is a constructed top, fascia, individual piles and bracket ends.
 p=['<path fill="#ad8851" d="M0 0H1280V180H0Z"/><path fill="#5e665e" d="M0 180H1280V350H0Z"/><path fill="#d2af6f" d="M0 165H1280V185H0Z"/>']
 for j,y in enumerate([0,34,68,103,137]):
  p.append(f'<path fill="none" stroke="#263f45" stroke-width="3" d="M0 {y} H1280"/>')
  for x in range(-100+j*43,1280,240):
   p.append(f'<path fill="#8a6948" stroke="none" d="M{x+30} {y+10} l142 -3 l-42 6 l-78 2Z"/><path fill="none" stroke="#4d5146" stroke-width="2" d="M{x} {y} v34 M{x+5} {y+5} v4 M{x+5} {y+26} v4"/>')
 for y in [231,292]:
  p.append(f'<path fill="none" stroke="#263f45" stroke-width="4" d="M0 {y}H1280"/>')
  for x in range((y%3)*45,1280,128):p.append(f'<path fill="none" stroke="#344c50" stroke-width="3" d="M{x} {y-45} v44"/>')
 for x in [43,307,566,842,1121]:
  p.append(f'<path fill="#3c4846" d="M{x} 181 l43 -2 l-2 171 h-44Z"/><path fill="#6e6b52" stroke="none" d="M{x+5} 189 l10 1 l-1 160 h-8Z"/><path fill="#233e43" d="M{x-4} 188 l52 -1 v14 l-52 3Z M{x-4} 296 l49 -1 v12 l-49 3Z"/><path fill="none" stroke="#9c936a" stroke-width="2" d="M{x+20} 210 l-3 67 M{x+25} 211 l3 36"/>')
 asset('pier',''.join(p),1280,350)
 # Harbor variation is explicit: pitched gables, broad sail loft, hipped shed,
 # deep doors, side reveals, roof courses, piers, stone and framed lamps.
 h=['<path fill="#203f4b" d="M0 290 L896 233 L971 287 L877 345 L552 413 L255 524 L0 585Z"/><path fill="#566c70" d="M0 338 L895 253 L947 285 L550 388 L233 498 L0 553Z"/>']
 for i,(x,y,s,wall,roof,kind) in enumerate([(-46,344,1.16,'#887b60','#a55038',0),(101,326,1.04,'#3d656c','#273f4d',1),(235,298,.92,'#bb9c6c','#6b493f',2),(352,286,.81,'#496e70','#b06540',0),(463,270,.70,'#849084','#344c53',1),(556,255,.60,'#56757a','#9d513b',2),(633,244,.51,'#9c9472','#394a52',0),(700,236,.44,'#526f76','#985d40',1),(756,229,.37,'#8a927c','#3d4b52',2),(805,225,.32,'#57747b','#95533b',0)]):
  top=-212 if kind==0 else -192 if kind==1 else -181
  roofpath=f'M-13 -145 L55 {top} L143 -151 L131 -135 L57 {top+23} L0 -129Z' if kind!=2 else 'M-12 -145 L13 -191 L106 -196 L144 -149 L131 -135 L103 -175 L17 -170 L0 -129Z'
  h.append(f'<g transform="translate({x} {y}) scale({s})"><path fill="{wall}" d="M4 -147 L58 {top+14} L127 -145 L124 21 L5 32Z"/><path fill="#294a55" d="M89 -159 L127 -145 L124 21 L89 27Z"/><path fill="{roof}" d="{roofpath}"/><path fill="none" stroke="#d4ad78" stroke-width="3" d="M0 -137 L57 {top+13} L133 -144 M8 -125 L8 26 M89 -152 L89 26"/>')
  for k in range(5):
   yy=-121+k*30
   h.append(f'<path fill="none" stroke="#304b52" stroke-width="2.7" d="M12 {yy} l72 -5 M93 {yy-4} l26 -6"/>')
  if kind==1:
   h.append('<path fill="#173b46" d="M21 -65 L76 -70 L76 24 L21 29Z"/><path fill="#607d7b" d="M30 -58 L42 -60 L42 24 L30 26Z"/><path fill="none" stroke="#c2aa79" stroke-width="3" d="M18 -65 L79 -71 M18 30 L79 24"/>')
  else:
   h.append('<path fill="#173b46" d="M31 -23 L65 -26 L66 25 L31 28Z"/><path fill="#4c6667" d="M39 -18 L57 -20 L58 23 L39 25Z"/><path fill="none" stroke="#d3af77" stroke-width="3" d="M28 -25 L68 -29 M28 29 L69 25"/>')
  for wx,wy in [(24,-123),(60,-126)]+([] if kind==1 else [(24,-73),(60,-76)]):
   h.append(f'<path fill="#172f3a" d="M{wx-3} {wy-3} l29 -2 v37 l-29 3Z"/><path fill="#e8b35f" d="M{wx+1} {wy+2} l19 -1 v25 l-19 2Z"/><path fill="none" stroke="#775d40" stroke-width="2.5" d="M{wx+10} {wy} v29 M{wx} {wy+15} l21 -1"/>')
  for k in range(4):h.append(f'<path fill="none" stroke="#273f48" stroke-width="2" d="M{10+k*18} {-148-k*7} l23 -24"/>')
  h.append('<path fill="#42545a" d="M95 -200 l13 3 v43 l-13 -9Z"/><path fill="#d0a16b" d="M91 -204 l23 5 v8 l-23 -6Z"/></g>')
 for i,(x,y,w) in enumerate([(0,526,265),(249,424,223),(452,357,167),(624,309,133)]):
  h.append(f'<path fill="#ae986f" d="M{x} {y} l{w} -49 l35 12 l{-w} 57Z"/><path fill="#3d5860" d="M{x} {y+20} l{w+35} -57 v39 l{-w-35} 64Z"/>')
  for j in range(6):
   px=x+j*w/6;py=y-j*49/6
   h.append(f'<path fill="none" stroke="#263f48" stroke-width="2" d="M{px:.1f} {py+22:.1f} l36 -7 v21 M{px:.1f} {py+43:.1f} l37 -9"/><path fill="#806a4d" d="M{px+4:.1f} {py+29:.1f} l8 -2 v42 l-8 3Z"/>')
 for x,y,s in [(26,291,1),(175,274,.87),(312,259,.74),(444,246,.62),(558,231,.5),(671,219,.38)]:
  h.append(f'<g transform="translate({x} {y}) scale({s})"><path fill="none" stroke="#183b45" stroke-width="5" d="M0 0 V-78 L30 -85 V-65"/><path fill="#a78550" d="M-5 -12 h10 v15 H-5Z"/><path fill="#173a45" d="M15 -69 L31 -78 L46 -69 L43 -28 L18 -27Z"/><path fill="#efc16b" d="M21 -65 h18 v31 H21Z"/><path fill="none" stroke="#7f603b" stroke-width="2" d="M30 -65 v31 M22 -48 h16"/></g>')
 asset('harbor',''.join(h),1000,700)
