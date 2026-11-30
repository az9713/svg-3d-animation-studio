"""One final bounded SVG construction pass: stair bearing and embrace hand."""
from pathlib import Path
import xml.etree.ElementTree as ET
R=Path(__file__).resolve().parent;NS={'s':'http://www.w3.org/2000/svg'}
ET.register_namespace('','http://www.w3.org/2000/svg')

def rebuild(asset):
    # Only the foreground reunion contact hand uses this master. Its wrist width
    # and cuff entry are identical to the retained Dad hand; the palm turns around
    # the child's coat edge instead of ending in four splayed hanging digits.
    asset('dad-embrace-hand','''<path id="embrace-turned-palm-and-grouped-fingers" fill="#e9a36d" d="M155 42 L191 42 L193 66 Q206 68 218 78 Q234 84 240 94 Q242 101 236 104 Q230 106 223 100 L208 93 Q217 100 227 105 Q234 109 231 115 Q227 121 217 115 L202 105 Q210 113 220 119 Q226 125 221 130 Q215 134 206 127 L191 114 Q181 115 168 108 Q158 102 155 94 L143 92 Q134 90 134 83 Q136 77 143 80 L155 83 L150 66Z"/><path fill="#f7c58d" stroke="none" d="M161 48 L183 48 L185 72 Q202 73 216 84 L224 93 Q206 88 198 92 Q181 103 163 92 L158 79Z"/><path fill="none" stroke="#975d47" stroke-width="2" d="M199 91 Q210 94 222 100 M194 102 Q205 108 216 115 M185 109 Q194 117 205 126 M155 85 Q163 90 169 96"/>''',350,350)
    root=ET.parse(R/'svg'/'harbor.svg').getroot();g=root.find('s:g',NS)
    old=list(g)[-13:]
    assert old[0].get('fill')=='#385962','Expected the original R5 final stair profile'
    for e in old:g.remove(e)
    A=(268,431-(268-201)*29/118);B=(312,431-(312-201)*29/118)
    fragments=[]
    # Landing top shares the exact last riser lower edge, then projects forward.
    ax=A[0]+56;ay=A[1]+80;bx=B[0]+56;by=B[1]+80
    fragments.append(f'<path id="stair-bottom-landing-bearing" fill="#ad9669" d="M{ax} {ay} L{bx} {by} L{bx+26} {by+13} L{ax+20} {ay+15}Z"/>')
    fragments.append(f'<path id="stair-landing-thick-front-fascia" fill="#3d5a61" d="M{ax+20} {ay+15} L{bx+26} {by+13} V{by+23} L{ax+20} {ay+25}Z"/>')
    fragments.append(f'<path id="stair-seated-cheek-stringer" fill="#385962" d="M{B[0]-6} {B[1]-5} L{B[0]+8} {B[1]+9} L{bx+2} {by+4} L{bx-8} {by+7} L{B[0]-8} {B[1]+23}Z"/>')
    # Flat underside bearing, connected to a visible landing pile/collar.
    fragments.append(f'<path id="stair-landing-support-pile" fill="#76654c" d="M{bx+6} {by+21} L{bx+17} {by+20} L{bx+15} {by+62} L{bx+3} {by+65}Z"/>')
    fragments.append(f'<path id="stair-landing-pile-collar" fill="#183d47" d="M{bx+1} {by+22} L{bx+21} {by+20} V{by+27} L{bx+1} {by+30}Z"/>')
    for k in range(4):
        x=A[0]+14*k;y=A[1]+20*k;xx=B[0]+14*k;yy=B[1]+20*k
        fragments.append(f'<path id="stair-riser-{k}" fill="#597078" d="M{x+14} {y+12} L{xx+14} {yy+12} V{yy+20} L{x+14} {y+20}Z"/>')
        fragments.append(f'<path id="stair-tread-{k}" fill="#bda77a" d="M{x} {y} L{xx} {yy} L{xx+14} {yy+12} L{x+14} {y+12}Z"/>')
        fragments.append(f'<path fill="none" stroke="#264852" stroke-width="2" d="M{x+14} {y+12} L{xx+14} {yy+12}"/>')
    body=''.join(ET.tostring(e,encoding='unicode') for e in g)+''.join(fragments)
    asset('harbor',body,1000,700)
