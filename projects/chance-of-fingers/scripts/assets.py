"""Create outlined editable vector props; no raster embeds or online assets."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
import json, xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
FONT=Path('C:/Windows/Fonts/arialbd.ttf')
def letters(text,x,y,height):
    font=TTFont(FONT); glyphs=font.getGlyphSet(); cmap=font.getBestCmap(); units=font['head'].unitsPerEm; scale=height/units
    result=[];cursor=x
    for i,ch in enumerate(text):
        glyph=glyphs[cmap[ord(ch)]]; pen=SVGPathPen(glyphs);glyph.draw(pen)
        if ch!=' ':result.append(f'<path id="letter-{i}" d="{pen.getCommands()}" transform="translate({cursor:.3f},{y}) scale({scale},-{scale})" fill="#18333b"/>')
        cursor+=glyph.width*scale
    return ''.join(result),cursor-x
def make(name,text,width,height,fontheight):
    _,tw=letters(text,0,0,fontheight)
    paths,_=letters(text,(width-tw)/2,(height+fontheight*.72)/2,fontheight)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><g id="board"><path id="enamel-face" fill="#fff3d3" d="M0 0 H{width} V{height} H0 Z"/><path id="brass-inlay" fill="none" stroke="#b98737" stroke-width="5" d="M9 9 H{width-9} V{height-9} H9 Z"/></g><g id="outlined-editable-letters">{paths}</g></svg>'
    (D/'svg'/f'{name}.svg').write_text(svg,encoding='utf-8')
    # Matching normal lossless PNG preview generated from the same glyph source.
    im=Image.new('RGB',(width,height),'#fff3d3');dr=ImageDraw.Draw(im)
    dr.rectangle((9,9,width-9,height-9),outline='#b98737',width=5)
    fo=ImageFont.truetype(str(FONT),int(fontheight));dr.text((width/2,height/2),text,font=fo,fill='#18333b',anchor='mm',stroke_width=0)
    im.save(D/'svg'/f'{name}.png')
    root=ET.fromstring(svg); ids=[e.get('id') for e in root.iter() if e.get('id')]
    return dict(name=name,svg_bytes=len(svg.encode()),png_bytes=(D/'svg'/f'{name}.png').stat().st_size,ids_unique=len(ids)==len(set(ids)),dimensions=[width,height])
if __name__=='__main__':
    report=[make('dont-placard','DON\u2019T.',720,260,180),make('station-name','ALPINE 07',720,160,100)]
    (D/'qa'/'svg-assets.json').write_text(json.dumps(report,indent=2))
