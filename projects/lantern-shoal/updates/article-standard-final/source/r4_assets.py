"""Resolved contour relationships: cloth envelopes, attached decks, harbor clusters."""
INK='#173d46'
from pathlib import Path
import xml.etree.ElementTree as ET
def rebuild(asset):
 for who,c,light,dark in [('dad','#edb83b','#ffdb70','#ac742c'),('boy','#c44c40','#f17b49','#852f35')]:
  asset(who+'-sleeve',f'''<path id="continuous-cloth-envelope" fill="{c}" d="M124 40 Q143 26 174 34 Q207 38 216 72 L214 118 Q211 154 220 181 Q228 211 212 250 L208 282 Q181 292 152 279 L146 248 Q148 221 137 197 Q124 176 127 146 L113 86 Q107 59 124 40Z"/>
  <path fill="{dark}" stroke="none" d="M122 48 Q129 78 142 108 L148 159 Q141 184 157 207 L165 245 L159 276 L151 274 L146 248 Q148 221 137 197 Q124 176 127 146 L113 86Z"/>
  <path fill="{light}" stroke="none" d="M145 44 Q163 39 177 48 Q190 79 183 105 L176 144 L162 120 L155 82Z M186 184 Q204 201 202 225 L188 263 L176 264 Q187 230 178 208Z"/>
  <path fill="{INK}" stroke="none" d="M141 125 Q148 143 142 158 L138 147Z M151 164 Q171 172 187 165 Q176 179 156 175Z M164 182 Q180 186 197 177 L185 190 L173 188Z M205 213 L201 242 L195 253 L199 230Z"/>
  <path fill="none" stroke="{INK}" stroke-width="2" d="M128 57 Q139 76 139 94 M154 194 Q160 202 163 219 M163 263 Q181 270 207 263"/>
  <path fill="{c}" d="M151 269 Q180 280 210 270 L208 286 Q182 294 153 282Z"/><path fill="{light}" stroke="none" d="M157 274 Q181 282 204 276 L203 280 Q181 285 158 279Z"/>''',350,350)
  if who=='dad':
   hand='''<path fill="#e9a36d" d="M155 42 L196 42 L200 61 Q215 66 223 79 L228 92 Q229 101 221 103 L213 90 L207 86 L213 117 Q216 129 208 132 Q202 134 198 123 L191 104 L195 132 Q196 142 188 143 Q180 143 177 132 L170 109 L173 137 Q172 146 164 143 L155 124 L150 103 Q136 105 132 95 Q131 87 140 86 L151 89 L146 71Z"/>
   <path fill="#f8c38a" stroke="none" d="M161 48 L185 47 L189 72 Q207 76 214 90 L206 91 L190 84 L170 91 L159 80Z"/><path fill="none" stroke="#975d47" stroke-width="2" d="M155 96 Q166 89 177 96 M171 108 L178 124 M191 101 L198 119 M203 88 L212 96"/>'''
  else:
   hand='''<path fill="#edb17a" d="M154 42 L194 42 L196 67 L209 78 Q220 86 217 97 Q214 103 208 98 L198 89 L193 91 L202 110 Q205 118 198 121 Q191 124 187 115 L177 97 L176 117 Q175 126 168 124 L158 107 L149 95 L138 99 Q129 99 129 91 Q129 84 141 82 L152 86 L149 67Z"/>
   <path fill="#ffd39a" stroke="none" d="M159 48 L185 48 L186 71 L198 82 L191 87 L173 80 L160 85Z"/><path fill="none" stroke="#a36548" stroke-width="2" d="M157 92 L172 95 M177 97 L186 109 M198 87 L205 94"/>'''
  asset(who+'-hand',hand,350,350)
 # A single level walking contour is explicitly joined to the existing roof cap.
 asset('boat-deck','''<path id="walking-deck-rim" fill="#c3a16b" d="M130 61 L715 61 L735 77 L731 88 L129 105 L113 91Z"/><path fill="#f1d6a0" d="M130 61 L715 61 L735 77 L129 94 L113 91Z"/><path fill="#7c7156" stroke="none" d="M130 94 L731 77 L731 88 L129 105Z"/><path fill="none" stroke="#173d46" stroke-width="2" d="M139 72 L708 72 M175 64 L172 90 M313 64 L311 86 M479 64 L477 82 M619 64 L617 78"/>''',1000,400)
 # Landing pad and an opened boarding bay form a single visible path from ramp.
 asset('boat-landing','''<path id="boarding-landing" fill="#bd9560" d="M379 222 L438 219 L453 230 L391 238 L373 232Z"/><path fill="#e5c68f" d="M379 222 L438 219 L453 230 L391 233 L373 232Z"/><path fill="none" stroke="#173d46" stroke-width="2" d="M391 224 L402 231 M411 222 L423 230 M432 221 L445 229"/><path fill="#173d46" d="M393 129 L429 128 L432 220 L391 225Z"/><path fill="#45676c" d="M397 135 L411 135 L412 218 L395 221Z"/><path fill="#c5a06a" d="M413 133 L429 128 L435 215 L419 220Z"/><path fill="none" stroke="#edd19a" stroke-width="2" d="M392 224 L434 219 M424 176 L428 176"/>''',1000,400)
 # Keep boat identity; replace decorative floating top rails and equal hatch marks.
 ns={'s':'http://www.w3.org/2000/svg'};svg=ET.parse(Path(__file__).parent/'svg/boat.svg').getroot();group=svg.find('s:g',ns)
 for el in list(group):
  if el.get('stroke')=='#d6bd88' or el.get('fill')=='#92a899':group.remove(el)
 ET.register_namespace('','http://www.w3.org/2000/svg')
 boat=''.join(ET.tostring(el,encoding='unicode') for el in group)
 boat+='''<path fill="none" stroke="#72928c" stroke-width="2" d="M111 258 Q144 284 183 290 M203 275 Q273 292 323 288 M350 282 Q395 292 447 285 M520 273 Q585 282 643 273 M707 260 Q746 268 780 256 M809 249 L866 233"/><path fill="none" stroke="#c48055" stroke-width="2" d="M173 307 Q285 329 368 323 M424 329 Q552 333 659 319 M704 319 Q808 310 858 298"/><path fill="#234954" stroke="none" d="M169 254 L181 273 L174 270Z M337 274 L351 304 L344 299Z M540 273 L551 296 L544 290Z M754 259 L754 286 L747 292Z"/>'''
 asset('boat',boat,1000,400)
 harbor=[]
 def add(s):harbor.append(s)
 def window(x,y,w,h,lit=True):
  return f'<path fill="#173b46" d="M{x-3} {y-3} l{w+7} -3 v{h+7} l{-w-7} 3Z"/><path fill="{"#e7b363" if lit else "#52787d"}" d="M{x+2} {y+2} l{w-4} -2 v{h-3} l{-w+4} 2Z"/><path fill="none" stroke="#796341" stroke-width="2" d="M{x+w*.5} {y} v{h} M{x} {y+h*.57} l{w} -2"/>'
 add('<path fill="#203f4b" d="M0 327 L194 334 L313 303 L493 292 L621 258 L829 235 L937 267 L966 293 L815 345 L641 366 L416 438 L261 508 L0 593Z"/><path fill="#4c6970" d="M0 363 L190 369 L317 329 L485 320 L626 282 L823 258 L934 280 L824 318 L639 338 L406 409 L246 474 L0 552Z"/>')
 # Foreground sail loft: broad working gable, split loading doors, side reveal.
 add('''<path fill="#977b57" d="M-35 174 L48 101 L181 184 L172 409 L-31 443Z"/><path fill="#385963" d="M142 163 L181 184 L172 409 L132 416Z"/><path fill="#a45137" d="M-53 174 L46 79 L201 177 L188 191 L46 109 L-39 190Z"/><path fill="none" stroke="#d4a873" stroke-width="4" d="M-43 175 L46 94 L190 181 M-28 197 L-29 434 M132 169 L132 413"/>
 <path fill="#193f49" d="M14 298 L112 283 L110 418 L12 434Z"/><path fill="#607678" d="M22 306 L55 301 L54 421 L21 426Z M64 299 L104 293 L103 415 L62 420Z"/><path fill="none" stroke="#233e47" stroke-width="4" d="M24 314 L51 359 L23 414 M68 307 L101 351 L68 410"/>
 <path fill="#253e47" d="M-9 205 L124 194 L123 210 L-10 222Z M-18 267 L133 251 L131 266 L-19 284Z"/><path fill="#c19c67" d="M-19 438 L126 413 L153 430 L0 460 L-19 452Z"/>
 <path fill="none" stroke="#3c5557" stroke-width="3" d="M-14 232 L119 220 M-16 247 L120 234 M-19 290 L4 287 M-19 315 L3 311 M-18 343 L3 339 M-19 371 L3 367 M-20 399 L3 395 M143 208 L173 218 M142 251 L173 260 M140 306 L173 313 M138 361 L170 365"/>''')
 add(window(10,225,31,31));add(window(71,216,28,34))
 # Tall rear counting house and an attached low shed: unequal access levels.
 add('''<path fill="#9f9e81" d="M234 130 L294 88 L362 132 L358 307 L235 335Z"/><path fill="#365b67" d="M333 116 L362 132 L358 307 L328 316Z"/><path fill="#334a55" d="M219 130 L294 72 L374 128 L367 143 L294 98 L230 143Z"/><path fill="#ba8a59" d="M235 205 L334 189 L333 199 L235 216Z M235 275 L332 255 L330 266 L235 285Z"/>
 <path fill="#657e79" d="M160 222 L242 208 L267 234 L259 368 L158 388Z"/><path fill="#765647" d="M145 222 L236 191 L279 227 L265 243 L237 212 L151 237Z"/><path fill="#163a46" d="M184 281 L223 272 L224 373 L182 381Z"/><path fill="#ad956a" d="M193 287 L213 283 L214 370 L192 374Z"/>
 <path fill="#ba9564" d="M154 389 L263 367 L281 380 L163 407Z"/><path fill="none" stroke="#263f49" stroke-width="3" d="M168 249 L253 235 M165 266 L254 253 M161 349 L179 345 M228 330 L257 324 M228 350 L257 344"/>''')
 for args in [(250,144,25,36),(296,131,22,38),(248,223,21,35),(296,212,21,35)]:add(window(*args))
 # Broad boathouse with a dark loading arch, exposed lintel and projecting beam.
 add('''<path fill="#456a70" d="M364 207 L463 166 L561 206 L553 332 L367 369Z"/><path fill="#2d505c" d="M517 191 L561 206 L553 332 L514 341Z"/><path fill="#ab6542" d="M348 205 L462 145 L576 202 L560 215 L462 172 L360 222Z"/><path fill="#163d48" d="M391 277 Q429 236 472 263 L473 345 L390 362Z"/><path fill="#b49b6e" d="M385 275 Q431 225 480 258 L481 269 Q428 241 397 282 L398 359 L389 362Z"/>
 <path fill="#a38c61" d="M356 247 L544 215 L545 226 L356 259Z"/><path fill="#253f49" d="M373 238 L382 237 L380 268 L370 270Z M501 218 L510 218 L511 246 L501 246Z"/><path fill="none" stroke="#294b56" stroke-width="3" d="M378 283 L386 282 M379 312 L385 311 M490 275 L543 265 M490 292 L543 283 M491 311 L542 301"/>''')
 add(window(397,208,23,30));add(window(476,192,27,29,False))
 # Crooked workshop behind the boathouse; side-facing roof and offset entry.
 add('''<path fill="#b29d78" d="M548 173 L599 144 L650 167 L648 295 L552 315Z"/><path fill="#355967" d="M618 153 L650 167 L648 295 L618 302Z"/><path fill="#754c3d" d="M534 171 L591 126 L661 160 L650 175 L594 151 L543 184Z"/><path fill="#173d49" d="M571 259 L601 252 L603 305 L571 312Z"/><path fill="#8d8e72" d="M577 264 L594 260 L596 303 L577 306Z"/>''')
 add(window(563,191,22,33));add(window(601,181,16,29,False));add(window(563,235,20,15))
 # Far buildings are a grouped low inn, a narrow store and a roof turned sideways.
 add('''<path fill="#56767a" d="M675 190 L758 181 L771 258 L674 283Z"/><path fill="#8f5541" d="M662 190 L688 165 L758 160 L782 181 L774 195 L753 177 L689 181 L669 202Z"/><path fill="#a59472" d="M772 160 L797 143 L826 160 L828 244 L777 258Z"/><path fill="#344e58" d="M762 160 L795 130 L836 156 L826 169 L796 149 L772 172Z"/><path fill="#53737b" d="M834 193 L890 165 L923 179 L920 231 L839 252Z"/><path fill="#a25d40" d="M823 192 L888 150 L936 175 L925 187 L889 169 L831 204Z"/>
 <path fill="#193e49" d="M702 239 L727 234 L728 272 L702 279Z M788 211 L810 206 L811 249 L789 255Z M861 211 L879 205 L880 239 L862 244Z"/>''')
 for args in [(688,207,17,20),(726,199,19,20),(787,170,15,23),(848,193,17,17),(890,181,15,18)]:add(window(*args))
 # Authored quays: loading platform, descending stair, recessed slip and beam ends.
 add('''<path fill="#b19a6d" d="M0 459 L149 431 L185 448 L25 484 L0 480Z"/><path fill="#3a5760" d="M0 480 L185 448 L185 479 L0 521Z"/>
 <path fill="#ad9669" d="M160 407 L276 381 L300 395 L179 425Z"/><path fill="#3d5a61" d="M179 425 L300 395 L298 421 L180 453Z"/>
 <path fill="#bca77c" d="M272 409 L315 397 L342 410 L298 425Z M284 427 L329 415 L352 427 L309 442Z M296 444 L341 432 L365 445 L321 460Z M309 462 L355 450 L381 464 L335 480Z"/>
 <path fill="#46626a" d="M298 425 L342 410 V422 L309 442 L352 427 V439 L321 460 L365 445 V457 L335 480 L381 464 V481 L335 497 L309 480 L296 461 L284 444 L272 425Z"/>
 <path fill="#bc9f6d" d="M372 371 L488 348 L519 365 L401 395Z"/><path fill="#35555f" d="M401 395 L519 365 L518 394 L400 426Z"/>
 <path fill="#a58f66" d="M540 326 L655 301 L676 315 L561 342Z"/><path fill="#35545f" d="M561 342 L676 315 V336 L561 365Z"/>
 <path fill="#9d916d" d="M681 292 L790 268 L822 277 L711 306Z"/><path fill="#35535f" d="M711 306 L822 277 V295 L711 327Z"/>
 <path fill="#af9566" d="M825 255 L922 235 L942 246 L844 269Z"/><path fill="#35535f" d="M844 269 L942 246 V265 L844 289Z"/>''')
 for x,y,length in [(20,488,65),(135,466,66),(190,430,56),(277,410,52),(404,395,59),(486,374,61),(565,344,48),(644,324,43),(717,307,38),(790,287,37),(851,270,31),(920,253,29)]:
  add(f'<path fill="#76654c" d="M{x} {y} l11 -2 l-1 {length} l-12 3Z"/><path fill="#183d47" d="M{x-3} {y+7} l17 -3 v6 l-17 3Z"/><path fill="none" stroke="#a19067" stroke-width="2" d="M{x+4} {y+18} l-2 {length-22}"/>')
 for x,y,w in [(5,499,125),(183,438,100),(403,408,94),(565,351,94),(714,318,88)]:
  add(f'<path fill="none" stroke="#1f3f4c" stroke-width="2.5" d="M{x} {y} l{w} -25 M{x+28} {y-10} v15 M{x+61} {y-18} v15"/>')
 # Only three lamps, each with a different mounting relationship.
 add('''<path fill="none" stroke="#193c46" stroke-width="4" d="M112 246 V202 L148 213 V233 M348 284 V246 L373 232 L389 239 V254 M610 269 L628 250 V228"/><path fill="#dfb369" d="M137 233 L156 237 L155 271 L137 269Z M379 254 L397 252 L397 282 L379 285Z M620 228 L637 227 L636 252 L620 253Z"/><path fill="#f7d68e" stroke="none" d="M142 239 L151 241 V265 L142 264Z M384 259 L392 258 V278 L384 280Z M624 232 L632 232 V248 L624 249Z"/>''')
 asset('harbor',''.join(harbor),1000,700)
 # Board relationships respond to joints and pile locations; no regular wedge tile.
 p=['<path fill="#ad8851" d="M0 0H1280V180H0Z"/><path fill="#5e665e" d="M0 180H1280V350H0Z"/><path fill="#d2af6f" d="M0 165H1280V185H0Z"/>']
 for y,joints in [(0,[183,481,820,1130]),(35,[92,370,677,984]),(73,[246,544,874,1202]),(110,[150,433,746,1057]),(145,[327,640,1003])]:
  p.append(f'<path fill="none" stroke="#263f45" stroke-width="3" d="M0 {y}H1280"/>')
  for x in joints:p.append(f'<path fill="none" stroke="#4b4d41" stroke-width="2" d="M{x} {y} l-3 {min(35,180-y)} M{x+5} {y+7} v4 M{x+4} {y+25} v4"/>')
 for x,y,w in [(28,16,123),(219,55,97),(497,19,180),(727,92,106),(895,124,135),(1070,54,129),(358,126,155),(59,128,72),(565,91,91)]:
  p.append(f'<path fill="none" stroke="#765d40" stroke-width="2" d="M{x} {y} q{w*.26} -8 {w*.57} -2 t{w*.43} -3 M{x+8} {y+8} q{w*.24} -8 {w*.5} -4"/>')
 for x,y in [(465,50),(848,126),(191,91)]:p.append(f'<path fill="none" stroke="#765d40" stroke-width="2" d="M{x-25} {y} Q{x} {y-17} {x+21} {y} Q{x} {y+10} {x-25} {y} M{x-39} {y+5} Q{x} {y+20} {x+39} {y+3}"/>')
 for y,joints in [(230,[41,198,395,563,769,960,1167]),(289,[107,307,499,692,885,1091])]:
  p.append(f'<path fill="none" stroke="#263f45" stroke-width="4" d="M0 {y}H1280"/>')
  for x in joints:p.append(f'<path fill="none" stroke="#344c50" stroke-width="3" d="M{x} {y-44}v43"/>')
 for x in [43,307,566,842,1121]:
  p.append(f'<path fill="#3c4846" d="M{x} 178 l43 -2 l-2 174 h-44Z"/><path fill="#6e6b52" stroke="none" d="M{x+5} 189 l10 1 l-1 160 h-8Z"/><path fill="#233e43" d="M{x-4} 188 l52 -1 v14 l-52 3Z M{x-4} 296 l49 -1 v12 l-49 3Z"/><path fill="none" stroke="#9c936a" stroke-width="2" d="M{x+20} 210 l-3 67 M{x+25} 211 l3 36"/>')
 asset('pier',''.join(p),1280,350)
